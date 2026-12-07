from flask import Flask, render_template, request, redirect, url_for
from database import criar_tabela, get_connection

app = Flask(__name__)

criar_tabela()

CATEGORIAS = ["Hardware", "Software", "Rede", "Acesso/Senha", "Outros"]


@app.route("/")
def home():
    return "Sistema de chamados funcionando!"


@app.route("/novo", methods=["GET", "POST"])
def novo_chamado():
    mensagem = None
    erro = None

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip()
        categoria = request.form.get("categoria", "").strip()
        descricao = request.form.get("descricao", "").strip()

        if not nome or not email or not categoria or not descricao:
            erro = "Preencha todos os campos."
        else:
            conn = get_connection()
            conn.execute(
                "INSERT INTO chamados (nome, email, categoria, descricao) "
                "VALUES (?, ?, ?, ?)",
                (nome, email, categoria, descricao),
            )
            conn.commit()
            conn.close()
            mensagem = "Chamado aberto com sucesso!"

    return render_template(
        "novo_chamado.html",
        categorias=CATEGORIAS,
        mensagem=mensagem,
        erro=erro,
    )

STATUS_VALIDOS = ["aberto", "em atendimento", "resolvido"]


@app.route("/chamados")
def listar_chamados():
    status = request.args.get("status", "").strip()

    conn = get_connection()
    if status in STATUS_VALIDOS:
        chamados = conn.execute(
            "SELECT * FROM chamados WHERE status = ? ORDER BY id DESC",
            (status,),
        ).fetchall()
    else:
        status = ""
        chamados = conn.execute(
            "SELECT * FROM chamados ORDER BY id DESC"
        ).fetchall()
    conn.close()

    return render_template(
        "lista_chamados.html",
        chamados=chamados,
        status_validos=STATUS_VALIDOS,
        status_atual=status,
    )

@app.route("/chamados/<int:chamado_id>/status", methods=["POST"])
def mudar_status(chamado_id):
    novo_status = request.form.get("status", "").strip()
    filtro = request.form.get("filtro", "").strip()

    if novo_status not in STATUS_VALIDOS:
        return "Status inválido.", 400

    conn = get_connection()
    conn.execute(
        "UPDATE chamados SET status = ? WHERE id = ?",
        (novo_status, chamado_id),
    )
    conn.commit()
    conn.close()

    return redirect(url_for("listar_chamados", status=filtro))

if __name__ == "__main__":
    app.run(debug=True)