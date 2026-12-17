import psycopg2
import streamlit as st


def conectar():
    return psycopg2.connect(st.secrets["database_url"], connect_timeout=15)


def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()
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
    conn.commit()
    cursor.close()
    conn.close()


def adicionar_movimentacao(tipo, descricao, valor, data):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO movimentacoes (tipo, descricao, valor, data) VALUES (%s, %s, %s, %s)",
        (tipo, descricao, valor, data),
    )
    conn.commit()
    cursor.close()
    conn.close()


def listar_movimentacoes():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, tipo, descricao, valor, data FROM movimentacoes ORDER BY data DESC, id DESC"
    )
    linhas = cursor.fetchall()
    cursor.close()
    conn.close()
    return linhas


def adicionar_conta(descricao, valor, vencimento):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO contas_pagar (descricao, valor, vencimento) VALUES (%s, %s, %s)",
        (descricao, valor, vencimento),
    )
    conn.commit()
    cursor.close()
    conn.close()


def listar_contas_pendentes():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, descricao, valor, vencimento FROM contas_pagar WHERE pago = 0 ORDER BY vencimento"
    )
    linhas = cursor.fetchall()
    cursor.close()
    conn.close()
    return linhas


def marcar_conta_paga(conta_id, data_pagamento):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT descricao, valor FROM contas_pagar WHERE id = %s AND pago = 0", (conta_id,)
    )
    conta = cursor.fetchone()
    if conta:
        cursor.execute("UPDATE contas_pagar SET pago = 1 WHERE id = %s", (conta_id,))
        cursor.execute(
            "INSERT INTO movimentacoes (tipo, descricao, valor, data) VALUES (%s, %s, %s, %s)",
            ("Despesa", conta[0], conta[1], data_pagamento),
        )
    conn.commit()
    cursor.close()
    conn.close()


def apagar_movimentacao(mov_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM movimentacoes WHERE id = %s", (mov_id,))
    conn.commit()
    cursor.close()
    conn.close()