import socket
import threading
import pytest
from playwright.sync_api import Page, expect
from werkzeug.serving import make_server

import database
from app import app


@pytest.fixture(scope="session")
def url_servidor():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    porta = sock.getsockname()[1]
    sock.close()

    server = make_server("127.0.0.1", porta, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{porta}"

    server.shutdown()


@pytest.fixture(autouse=True)
def banco_isolado(tmp_path, monkeypatch):
    banco_teste = tmp_path / "e2e_chamados.db"
    monkeypatch.setattr(database, "NOME_BANCO", str(banco_teste))
    database.criar_tabela()


def _criar_chamado_via_ui(page: Page, url_servidor: str, nome: str, email: str, categoria: str, prioridade: str, descricao: str):
    page.goto(f"{url_servidor}/novo")
    page.fill("#nome", nome)
    page.fill("#email", email)
    page.select_option("#categoria", categoria)
    page.select_option("#prioridade", prioridade)
    page.fill("#descricao", descricao)
    page.click("button[type='submit']")


def test_e2e_abrir_chamado_valido_e_ver_na_listagem(page: Page, url_servidor: str):
    _criar_chamado_via_ui(
        page,
        url_servidor,
        nome="Ana Paula",
        email="ana@empresa.com",
        categoria="Hardware",
        prioridade="Alta",
        descricao="Monitor principal não liga",
    )
    expect(page.locator(".alert-success")).to_have_text("Chamado aberto com sucesso!")

    page.click("a[href='/chamados']")
    linha = page.locator("table tbody tr").first
    expect(linha).to_contain_text("Ana Paula")
    expect(linha).to_contain_text("Hardware")
    expect(linha).to_contain_text("Alta")
    expect(linha).to_contain_text("Monitor principal não liga")
    expect(linha).to_contain_text("Aberto")


def test_e2e_validacao_campo_vazio_e_email_invalido(page: Page, url_servidor: str):
    page.goto(f"{url_servidor}/novo")
    page.fill("#nome", "   ")
    page.fill("#email", "carlos@empresa.com")
    page.select_option("#categoria", "Rede")
    page.fill("#descricao", "Sem acesso à rede")
    page.click("button[type='submit']")
    expect(page.locator(".alert-error")).to_have_text("Preencha todos os campos.")

    page.fill("#nome", "Carlos Silva")
    page.fill("#email", "email-invalido")
    page.select_option("#categoria", "Rede")
    page.fill("#descricao", "Sem acesso à rede")
    page.click("button[type='submit']")
    expect(page.locator(".alert-error")).to_have_text("Informe um e-mail válido.")


def test_e2e_filtrar_por_status_e_prioridade(page: Page, url_servidor: str):
    _criar_chamado_via_ui(page, url_servidor, "Mariana", "mariana@empresa.com", "Hardware", "Alta", "Notebook travando")
    _criar_chamado_via_ui(page, url_servidor, "Pedro", "pedro@empresa.com", "Software", "Baixa", "Atualizar leitor PDF")

    page.goto(f"{url_servidor}/chamados")
    linha_pedro = page.locator("table tbody tr", has_text="Pedro")
    linha_pedro.locator("form.inline-form select[name='status']").select_option("Resolvido")

    page.select_option("#status", "Resolvido")
    page.click("form.filter-form button[type='submit']")
    expect(page.locator("table tbody tr")).to_have_count(1)
    expect(page.locator("table tbody tr").first).to_contain_text("Pedro")

    page.click("a.btn-secondary")
    page.select_option("#prioridade", "Alta")
    page.click("form.filter-form button[type='submit']")
    expect(page.locator("table tbody tr")).to_have_count(1)
    expect(page.locator("table tbody tr").first).to_contain_text("Mariana")


def test_e2e_buscar_chamado_existente_e_inexistente(page: Page, url_servidor: str):
    _criar_chamado_via_ui(page, url_servidor, "Ricardo Gomes", "ricardo@empresa.com", "Software", "Média", "Erro ao emitir nota")
    _criar_chamado_via_ui(page, url_servidor, "Fernanda Lima", "fernanda@empresa.com", "Rede", "Crítica", "Queda de VPN")

    page.goto(f"{url_servidor}/chamados")
    page.fill("#busca", "Fernanda")
    page.click("form.filter-form button[type='submit']")
    expect(page.locator("table tbody tr")).to_have_count(1)
    expect(page.locator("table tbody tr").first).to_contain_text("Fernanda Lima")

    page.fill("#busca", "UsuarioInexistente999")
    page.click("form.filter-form button[type='submit']")
    expect(page.locator(".empty-state")).to_have_text("Nenhum chamado encontrado.")


def test_e2e_mudar_status_preserva_busca_ativa(page: Page, url_servidor: str):
    _criar_chamado_via_ui(page, url_servidor, "Bruno Alves", "bruno@empresa.com", "Acesso/Senha", "Alta", "Bloqueio de conta")

    page.goto(f"{url_servidor}/chamados")
    page.fill("#busca", "Bruno")
    page.click("form.filter-form button[type='submit']")

    linha = page.locator("table tbody tr", has_text="Bruno Alves")
    linha.locator("form.inline-form select[name='status']").select_option("Em atendimento")

    expect(page.locator("#busca")).to_have_value("Bruno")
    expect(page.locator("table tbody tr .status-badge")).to_have_text("Em atendimento")


def test_e2e_cards_metricas_batem_com_listagem(page: Page, url_servidor: str):
    page.goto(f"{url_servidor}/chamados")
    expect(page.locator(".metric-total .metric-value")).to_have_text("0")
    expect(page.locator(".metric-aberto .metric-value")).to_have_text("0")

    _criar_chamado_via_ui(page, url_servidor, "Cliente Um", "c1@empresa.com", "Hardware", "Média", "Mouse falhando")
    _criar_chamado_via_ui(page, url_servidor, "Cliente Dois", "c2@empresa.com", "Rede", "Alta", "Wi-Fi instável")

    page.goto(f"{url_servidor}/chamados")
    expect(page.locator(".metric-total .metric-value")).to_have_text("2")
    expect(page.locator(".metric-aberto .metric-value")).to_have_text("2")

    linha_c1 = page.locator("table tbody tr", has_text="Cliente Um")
    linha_c1.locator("form.inline-form select[name='status']").select_option("Resolvido")

    expect(page.locator(".metric-total .metric-value")).to_have_text("2")
    expect(page.locator(".metric-aberto .metric-value")).to_have_text("1")
    expect(page.locator(".metric-andamento .metric-value")).to_have_text("0")
    expect(page.locator(".metric-resolvido .metric-value")).to_have_text("1")

def test_e2e_prioridade_adulterada_no_formulario(page: Page, url_servidor: str):
    page.goto(f"{url_servidor}/novo")
    page.fill("#nome", "Lucas Mendes")
    page.fill("#email", "lucas@empresa.com")
    page.select_option("#categoria", "Software")
    page.locator("#prioridade option").first.evaluate("el => el.value = 'Urgentissimo'")
    page.select_option("#prioridade", "Urgentissimo")
    page.fill("#descricao", "Tentativa de envio com prioridade adulterada")
    page.click("button[type='submit']")

    expect(page.locator(".alert-error")).to_have_text("Selecione uma prioridade válida.")
