import pytest
import database
from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    banco_teste = tmp_path / "test_chamados.db"
    monkeypatch.setattr(database, "NOME_BANCO", str(banco_teste))
    database.criar_tabela()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_rota_raiz_redireciona_para_chamados(client):
    resposta = client.get("/")
    assert resposta.status_code == 302
    assert "/chamados" in resposta.headers["Location"]


def test_abrir_chamado_valido(client):
    resposta = client.post(
        "/novo",
        data={
            "nome": "Ana",
            "email": "ana@email.com",
            "categoria": "Hardware",
            "descricao": "Monitor sem sinal",
        },
    )
    assert resposta.status_code == 200
    assert "Chamado aberto com sucesso!" in resposta.get_data(as_text=True)

    listagem = client.get("/chamados")
    html = listagem.get_data(as_text=True)
    assert "Ana" in html
    assert "Monitor sem sinal" in html


def test_abrir_chamado_campo_vazio(client):
    resposta = client.post(
        "/novo",
        data={
            "nome": "   ",
            "email": "ana@email.com",
            "categoria": "Hardware",
            "descricao": "Teste",
        },
    )
    assert "Preencha todos os campos." in resposta.get_data(as_text=True)


def test_abrir_chamado_email_invalido(client):
    resposta = client.post(
        "/novo",
        data={
            "nome": "Carlos",
            "email": "emailinvalido",
            "categoria": "Rede",
            "descricao": "Sem internet",
        },
    )
    assert "Informe um e-mail válido." in resposta.get_data(as_text=True)


def test_filtrar_e_buscar_chamado(client):
    client.post(
        "/novo",
        data={
            "nome": "Ricardo",
            "email": "ricardo@email.com",
            "categoria": "Software",
            "descricao": "Erro no sistema",
        },
    )
    client.post(
        "/novo",
        data={
            "nome": "Maria",
            "email": "maria@email.com",
            "categoria": "Rede",
            "descricao": "VPN lenta",
        },
    )

    resposta = client.get("/chamados?busca=Maria")
    html = resposta.get_data(as_text=True)
    assert "Maria" in html
    assert "Ricardo" not in html


def test_mudar_status_preserva_busca(client):
    client.post(
        "/novo",
        data={
            "nome": "Bruno",
            "email": "bruno@email.com",
            "categoria": "Acesso/Senha",
            "descricao": "Resetar senha",
        },
    )

    resposta = client.post(
        "/chamados/1/status",
        data={"status": "Resolvido", "filtro": "", "busca": "Bruno"},
        follow_redirects=True,
    )
    html = resposta.get_data(as_text=True)
    assert "Resolvido" in html
    assert 'value="Bruno"' in html


def test_buscar_chamado_inexistente(client):
    resposta = client.get("/chamados?busca=NomeQueNaoExiste")
    assert "Nenhum chamado encontrado." in resposta.get_data(as_text=True)


def test_abrir_chamado_com_prioridade_critica(client):
    resposta = client.post(
        "/novo",
        data={
            "nome": "Fernanda",
            "email": "fernanda@email.com",
            "categoria": "Rede",
            "prioridade": "Crítica",
            "descricao": "Servidor principal fora do ar",
        },
    )
    assert resposta.status_code == 200
    assert "Chamado aberto com sucesso!" in resposta.get_data(as_text=True)

    listagem = client.get("/chamados")
    html = listagem.get_data(as_text=True)
    assert "Fernanda" in html
    assert "Crítica" in html


def test_abrir_chamado_prioridade_invalida(client):
    resposta = client.post(
        "/novo",
        data={
            "nome": "Lucas",
            "email": "lucas@email.com",
            "categoria": "Software",
            "prioridade": "Urgentíssimo",
            "descricao": "Teste de validação",
        },
    )
    assert "Selecione uma prioridade válida." in resposta.get_data(as_text=True)


def test_filtrar_por_prioridade(client):
    client.post(
        "/novo",
        data={
            "nome": "Mariana",
            "email": "mariana@email.com",
            "categoria": "Hardware",
            "prioridade": "Alta",
            "descricao": "Notebook não liga",
        },
    )
    client.post(
        "/novo",
        data={
            "nome": "Pedro",
            "email": "pedro@email.com",
            "categoria": "Outros",
            "prioridade": "Baixa",
            "descricao": "Troca de mouse",
        },
    )

    resposta = client.get("/chamados?prioridade=Alta")
    html = resposta.get_data(as_text=True)
    assert "Mariana" in html
    assert "Pedro" not in html

def test_cards_metricas_refletem_status_do_banco(client):
    resposta_inicial = client.get("/chamados")
    html_inicial = resposta_inicial.get_data(as_text=True)
    assert '<strong class="metric-value">0</strong>' in html_inicial

    client.post(
        "/novo",
        data={
            "nome": "Cliente 1",
            "email": "c1@email.com",
            "categoria": "Hardware",
            "prioridade": "Alta",
            "descricao": "Teclado com defeito",
        },
    )
    client.post(
        "/novo",
        data={
            "nome": "Cliente 2",
            "email": "c2@email.com",
            "categoria": "Rede",
            "prioridade": "Média",
            "descricao": "Sem acesso à pasta",
        },
    )
    client.post("/chamados/1/status", data={"status": "Resolvido"})

    resposta = client.get("/chamados?status=Aberto")
    html = resposta.get_data(as_text=True)
    assert '<strong class="metric-value">2</strong>' in html
    assert '<strong class="metric-value">1</strong>' in html

def test_abrir_chamado_descricao_muito_longa(client):
    descricao_longa = "Falha intermitente no sistema ERP. " * 60
    resposta = client.post(
        "/novo",
        data={
            "nome": "Eduardo",
            "email": "eduardo@empresa.com",
            "categoria": "Software",
            "prioridade": "Média",
            "descricao": descricao_longa,
        },
    )
    assert resposta.status_code == 200
    assert "Chamado aberto com sucesso!" in resposta.get_data(as_text=True)

    listagem = client.get("/chamados")
    assert descricao_longa.strip() in listagem.get_data(as_text=True)


def test_abrir_chamado_caracteres_especiais_e_escape_html(client):
    payload = "<script>alert('xss')</script> & \"aspas\" 'simples' çãõ"
    resposta = client.post(
        "/novo",
        data={
            "nome": "Patrícia & Co.",
            "email": "patricia@empresa.com",
            "categoria": "Outros",
            "prioridade": "Baixa",
            "descricao": payload,
        },
    )
    assert resposta.status_code == 200

    html = client.get("/chamados").get_data(as_text=True)
    assert "<script>alert('xss')</script>" not in html
    assert "&lt;script&gt;alert(&#39;xss&#39;)&lt;/script&gt;" in html
    assert "Patrícia &amp; Co." in html


def test_mudar_status_chamado_inexistente(client):
    resposta = client.post(
        "/chamados/9999/status",
        data={"status": "Resolvido"},
    )
    assert resposta.status_code == 302
    assert "/chamados" in resposta.headers["Location"]
