import sqlite3
from datetime import datetime, timedelta

NOME_BANCO = "chamados.db"


def conectar():
    conn = sqlite3.connect(NOME_BANCO)
    conn.row_factory = sqlite3.Row
    return conn


def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chamados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL,
            categoria TEXT NOT NULL,
            prioridade TEXT NOT NULL DEFAULT 'Média',
            descricao TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'aberto',
            data_criacao TEXT NOT NULL
        )
    """)

    cursor.execute("PRAGMA table_info(chamados)")
    colunas = [coluna["name"] for coluna in cursor.fetchall()]
    if "prioridade" not in colunas:
        cursor.execute(
            "ALTER TABLE chamados ADD COLUMN prioridade TEXT NOT NULL DEFAULT 'Média'"
        )

    conn.commit()
    conn.close()


def popular_dados_demo():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM chamados")
    total = cursor.fetchone()[0]

    if total == 0:
        agora = datetime.now()
        chamados_demo = [
            (
                "Mariana Costa",
                "mariana.costa@empresa.com.br",
                "Hardware",
                "Baixa",
                "Solicitação de suporte ergonômico e mouse sem fio para estação de trabalho.",
                "Resolvido",
                (agora - timedelta(hours=18)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
            (
                "Lucas Ferreira",
                "lucas.ferreira@empresa.com.br",
                "Software",
                "Média",
                "Planilha financeira apresentando lentidão ao aplicar filtros dinâmicos.",
                "Em atendimento",
                (agora - timedelta(hours=9)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
            (
                "Fernanda Almeida",
                "fernanda.almeida@empresa.com.br",
                "Acesso/Senha",
                "Alta",
                "Bloqueio de autenticação multifator após troca de aparelho corporativo.",
                "Aberto",
                (agora - timedelta(hours=4)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
            (
                "Rafael Santos",
                "rafael.santos@empresa.com.br",
                "Rede",
                "Crítica",
                "Queda intermitente no túnel VPN da filial impedindo acesso ao servidor interno.",
                "Em atendimento",
                (agora - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
            (
                "Camila Oliveira",
                "camila.oliveira@empresa.com.br",
                "Outros",
                "Média",
                "Cadastro de novo colaborador e liberação de permissões no sistema interno.",
                "Aberto",
                (agora - timedelta(minutes=35)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
        ]

        cursor.executemany(
            """
            INSERT INTO chamados (nome, email, categoria, prioridade, descricao, status, data_criacao)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            chamados_demo,
        )
        conn.commit()

    conn.close()