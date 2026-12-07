from flask import Flask, render_template, request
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

@app.route("/chamados")
def listar_chamados():
    conn = get_connection()
    chamados = conn.execute(
        "SELECT * FROM chamados ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return render_template("lista_chamados.html", chamados=chamados)

if __name__ == "__main__":
    app.run(debug=True)