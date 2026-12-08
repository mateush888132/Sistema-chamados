import sqlite3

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