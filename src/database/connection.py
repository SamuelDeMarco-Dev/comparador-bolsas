import sqlite3
import json
from pathlib import Path
from src.config import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def inicializar_banco():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS analises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                nome_aluno TEXT NOT NULL,
                cpf_aluno TEXT,
                questionario_json TEXT NOT NULL,
                documentos_json TEXT,
                divergencias_json TEXT,
                status TEXT DEFAULT 'CONCLUIDA'
            );
        """)


def salvar_analise(
    nome_aluno: str,
    cpf_aluno: str | None,
    questionario_json: dict,
    documentos_json: list,
    divergencias_json: list,
) -> int:
    inicializar_banco()
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO analises
               (nome_aluno, cpf_aluno, questionario_json, documentos_json, divergencias_json)
               VALUES (?, ?, ?, ?, ?)""",
            (
                nome_aluno,
                cpf_aluno,
                json.dumps(questionario_json, ensure_ascii=False),
                json.dumps(documentos_json, ensure_ascii=False),
                json.dumps(divergencias_json, ensure_ascii=False),
            ),
        )
        return cursor.lastrowid


def listar_analises() -> list[sqlite3.Row]:
    inicializar_banco()
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, criado_em, nome_aluno, cpf_aluno, status FROM analises ORDER BY criado_em DESC"
        ).fetchall()


def carregar_analise(analise_id: int) -> sqlite3.Row | None:
    inicializar_banco()
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM analises WHERE id = ?", (analise_id,)
        ).fetchone()
