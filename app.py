import os
import re
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
import database

app = Flask(__name__)

CATEGORIAS_VALIDAS = ["Hardware", "Software", "Rede", "Acesso/Senha", "Outros"]
PRIORIDADES_VALIDAS = ["Baixa", "Média", "Alta", "Crítica"]
STATUS_VALIDOS = ["Aberto", "Em atendimento", "Resolvido"]

database.criar_tabela()
database.popular_dados_demo()


@app.route("/")
def home():
    return redirect(url_for("listar_chamados"))


@app.route("/novo", methods=["GET", "POST"])
def novo_chamado():
    mensagem = None
    erro = None

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip()
        categoria = request.form.get("categoria", "").strip()
        prioridade = request.form.get("prioridade", "Média").strip()
        descricao = request.form.get("descricao", "").strip()

        if not nome or not email or not categoria or not descricao:
            erro = "Preencha todos os campos."
        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            erro = "Informe um e-mail válido."
        elif categoria not in CATEGORIAS_VALIDAS:
            erro = "Selecione uma categoria válida."
        elif prioridade not in PRIORIDADES_VALIDAS:
            erro = "Selecione uma prioridade válida."
        else:
            data_criacao = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn = database.conectar()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO chamados (nome, email, categoria, prioridade, descricao, status, data_criacao)
                VALUES (?, ?, ?, ?, ?, 'Aberto', ?)
                """,
                (nome, email, categoria, prioridade, descricao, data_criacao),
            )
            conn.commit()
            conn.close()
            mensagem = "Chamado aberto com sucesso!"

    return render_template(
        "novo_chamado.html",
        mensagem=mensagem,
        erro=erro,
        categorias=CATEGORIAS_VALIDAS,
        prioridades=PRIORIDADES_VALIDAS,
    )


@app.route("/chamados")
def listar_chamados():
    filtro_status = request.args.get("status", "").strip()
    filtro_prioridade = request.args.get("prioridade", "").strip()
    busca = request.args.get("busca", "").strip()

    query = "SELECT * FROM chamados WHERE 1=1"
    parametros = []

    if filtro_status in STATUS_VALIDOS:
        query += " AND status = ?"
        parametros.append(filtro_status)

    if filtro_prioridade in PRIORIDADES_VALIDAS:
        query += " AND prioridade = ?"
        parametros.append(filtro_prioridade)

    if busca:
        if busca.isdigit():
            query += " AND (id = ? OR nome LIKE ?)"
            parametros.extend([int(busca), f"%{busca}%"])
        else:
            query += " AND nome LIKE ?"
            parametros.append(f"%{busca}%")

    query += " ORDER BY id DESC"

    conn = database.conectar()
    cursor = conn.cursor()
    cursor.execute(query, parametros)
    chamados = cursor.fetchall()

    cursor.execute("SELECT status, COUNT(*) as total FROM chamados GROUP BY status")
    contagens = {linha["status"]: linha["total"] for linha in cursor.fetchall()}
    metricas = {
        "total": sum(contagens.values()),
        "abertos": contagens.get("Aberto", 0),
        "em_atendimento": contagens.get("Em atendimento", 0),
        "resolvidos": contagens.get("Resolvido", 0),
    }

    conn.close()

    return render_template(
        "lista_chamados.html",
        chamados=chamados,
        metricas=metricas,
        status_validos=STATUS_VALIDOS,
        prioridades_validas=PRIORIDADES_VALIDAS,
        status_atual=filtro_status,
        prioridade_atual=filtro_prioridade,
        busca_atual=busca,
    )


@app.route("/chamados/<int:chamado_id>/status", methods=["POST"])
def mudar_status(chamado_id):
    novo_status = request.form.get("status", "").strip().capitalize()
    filtro = request.form.get("filtro", "").strip()
    prioridade = request.form.get("prioridade", "").strip()
    busca = request.form.get("busca", "").strip()

    if novo_status in STATUS_VALIDOS:
        conn = database.conectar()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE chamados SET status = ? WHERE id = ?",
            (novo_status, chamado_id),
        )
        conn.commit()
        conn.close()

    return redirect(
        url_for(
            "listar_chamados",
            status=filtro,
            prioridade=prioridade,
            busca=busca,
        )
    )


if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=porta, debug=debug)