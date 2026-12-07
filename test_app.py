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
            "nome": "Mateus",
            "email": "mateus@email.com",
            "categoria": "Hardware",
            "descricao": "Monitor sem sinal",
        },
    )
    assert resposta.status_code == 200
    assert "Chamado aberto com sucesso!" in resposta.get_data(as_text=True)


def test_abrir_chamado_campo_vazio(client):
    resposta = client.post(
        "/novo",
        data={
            "nome": "   ",
            "email": "mateus@email.com",
            "categoria": "Hardware",
            "descricao": "Monitor sem sinal",
        },
    )
    assert "Preencha todos os campos." in resposta.get_data(as_text=True)


def test_abrir_chamado_email_invalido(client):
    resposta = client.post(
        "/novo",
        data={
            "nome": "Mateus",
            "email": "email_invalido",
            "categoria": "Rede",
            "descricao": "Sem acesso a internet",
        },
    )
    assert "Informe um e-mail válido." in resposta.get_data(as_text=True)


def test_filtrar_e_buscar_chamado(client):
    client.post(
        "/novo",
        data={
            "nome": "Ana",
            "email": "ana@email.com",
            "categoria": "Software",
            "descricao": "Erro no sistema",
        },
    )
    client.post(
        "/novo",
        data={
            "nome": "Carlos",
            "email": "carlos@email.com",
            "categoria": "Rede",
            "descricao": "Wi-Fi lento",
        },
    )

    resposta_busca = client.get("/chamados?busca=Ana")
    html = resposta_busca.get_data(as_text=True)
    assert "Ana" in html
    assert "Carlos" not in html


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
        data={"status": "resolvido", "filtro": "", "busca": "Bruno"},
        follow_redirects=True,
    )
    html = resposta.get_data(as_text=True)
    assert "resolvido" in html
    assert 'value="Bruno"' in html


def test_buscar_chamado_inexistente(client):
    resposta = client.get("/chamados?busca=inexistente999")
    assert "Nenhum chamado encontrado." in resposta.get_data(as_text=True)