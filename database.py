import psycopg2
import streamlit as st


def conectar():
    return psycopg2.connect(st.secrets["database_url"], connect_timeout=15)


def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id SERIAL PRIMARY KEY,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            idioma TEXT NOT NULL DEFAULT 'pt',
            moeda TEXT NOT NULL DEFAULT 'BRL',
            criado_em TIMESTAMP NOT NULL DEFAULT NOW()
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimentacoes (
            id SERIAL PRIMARY KEY,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            valor DOUBLE PRECISION NOT NULL,
            data TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contas_pagar (
            id SERIAL PRIMARY KEY,
            descricao TEXT NOT NULL,
            valor DOUBLE PRECISION NOT NULL,
            vencimento TEXT NOT NULL,
            pago INTEGER NOT NULL DEFAULT 0
        )
    """)
    cursor.execute(
        "ALTER TABLE movimentacoes ADD COLUMN IF NOT EXISTS usuario_id INTEGER"
    )
    cursor.execute(
        "ALTER TABLE contas_pagar ADD COLUMN IF NOT EXISTS usuario_id INTEGER"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_mov_usuario ON movimentacoes (usuario_id)"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_contas_usuario ON contas_pagar (usuario_id)"
    )
    cursor.execute(
        "ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS aceitou_termos_em TIMESTAMP"
    )
    conn.commit()
    cursor.close()
    conn.close()


# ---------- Usuários ----------
def criar_usuario(nome, email, senha_hash, idioma, moeda):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha_hash, idioma, moeda, aceitou_termos_em) "
            "VALUES (%s, %s, %s, %s, %s, NOW()) RETURNING id",
            (nome, email, senha_hash, idioma, moeda),
        )
        novo_id = cursor.fetchone()[0]
        conn.commit()
        return novo_id
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        return None
    finally:
        cursor.close()
        conn.close()


def buscar_usuario_por_email(email):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, nome, email, senha_hash, idioma, moeda FROM usuarios WHERE email = %s",
        (email,),
    )
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()
    return usuario


def atualizar_idioma(usuario_id, idioma):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE usuarios SET idioma = %s WHERE id = %s",
        (idioma, usuario_id),
    )
    conn.commit()
    cursor.close()
    conn.close()


# ---------- Movimentações ----------
def adicionar_movimentacao(usuario_id, tipo, descricao, valor, data):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO movimentacoes (usuario_id, tipo, descricao, valor, data) "
        "VALUES (%s, %s, %s, %s, %s)",
        (usuario_id, tipo, descricao, valor, data),
    )
    conn.commit()
    cursor.close()
    conn.close()


def listar_movimentacoes(usuario_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, tipo, descricao, valor, data FROM movimentacoes "
        "WHERE usuario_id = %s ORDER BY data DESC, id DESC",
        (usuario_id,),
    )
    linhas = cursor.fetchall()
    cursor.close()
    conn.close()
    return linhas


def apagar_movimentacao(usuario_id, mov_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM movimentacoes WHERE id = %s AND usuario_id = %s",
        (mov_id, usuario_id),
    )
    conn.commit()
    cursor.close()
    conn.close()


# ---------- Contas a pagar ----------
def adicionar_conta(usuario_id, descricao, valor, vencimento):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO contas_pagar (usuario_id, descricao, valor, vencimento) "
        "VALUES (%s, %s, %s, %s)",
        (usuario_id, descricao, valor, vencimento),
    )
    conn.commit()
    cursor.close()
    conn.close()


def adicionar_contas(usuario_id, contas):
    conn = conectar()
    cursor = conn.cursor()
    cursor.executemany(
        "INSERT INTO contas_pagar (usuario_id, descricao, valor, vencimento) "
        "VALUES (%s, %s, %s, %s)",
        [(usuario_id, descricao, valor, venc) for descricao, valor, venc in contas],
    )
    conn.commit()
    cursor.close()
    conn.close()


def listar_contas_pendentes(usuario_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, descricao, valor, vencimento FROM contas_pagar "
        "WHERE usuario_id = %s AND pago = 0 ORDER BY vencimento",
        (usuario_id,),
    )
    linhas = cursor.fetchall()
    cursor.close()
    conn.close()
    return linhas


def marcar_conta_paga(usuario_id, conta_id, data_pagamento):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT descricao, valor FROM contas_pagar "
        "WHERE id = %s AND usuario_id = %s AND pago = 0",
        (conta_id, usuario_id),
    )
    conta = cursor.fetchone()
    if conta:
        cursor.execute("UPDATE contas_pagar SET pago = 1 WHERE id = %s", (conta_id,))
        cursor.execute(
            "INSERT INTO movimentacoes (usuario_id, tipo, descricao, valor, data) "
            "VALUES (%s, %s, %s, %s, %s)",
            (usuario_id, "Despesa", conta[0], conta[1], data_pagamento),
        )
    conn.commit()
    cursor.close()
    conn.close()