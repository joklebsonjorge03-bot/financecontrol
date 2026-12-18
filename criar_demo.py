import getpass
import random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import bcrypt

from database import conectar, criar_tabelas

EMAIL_DEMO = "demo@demo.com"
NOME_DEMO = "Loja Demonstração"

RECEITAS = [
    (5, "Vendas - semana 1", 3200),
    (10, "Serviços prestados", 1800),
    (12, "Vendas - semana 2", 3600),
    (19, "Vendas - semana 3", 3400),
    (26, "Vendas - semana 4", 3900),
]

DESPESAS = [
    (5, "Aluguel", 1800),
    (8, "Energia elétrica", 360),
    (8, "Internet", 120),
    (15, "Fornecedores", 1450),
    (20, "Marketing", 300),
    (27, "Material de limpeza", 95),
]

FIXAS = {"Aluguel", "Internet"}

# (descrição, valor, dias a partir de hoje: negativo = já vencida)
CONTAS = [
    ("Internet", 120.00, -2),
    ("Fornecedor de embalagens", 640.00, 3),
    ("Energia elétrica", 380.00, 7),
    ("Aluguel", 1800.00, 12),
]


def hoje():
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date()


def primeiro_dia(data, meses_atras):
    ano = data.year
    mes = data.month - meses_atras
    while mes <= 0:
        mes += 12
        ano -= 1
    return data.replace(year=ano, month=mes, day=1)


def valor_com_variacao(descricao, valor):
    if descricao in FIXAS:
        return float(valor)
    return round(valor * random.uniform(0.9, 1.1), 2)


def montar_movimentacoes():
    data_hoje = hoje()
    linhas = []
    for meses_atras in (2, 1, 0):
        inicio = primeiro_dia(data_hoje, meses_atras)
        for tipo, lista in (("Receita", RECEITAS), ("Despesa", DESPESAS)):
            for dia, descricao, valor in lista:
                data = inicio.replace(day=dia)
                if data > data_hoje:
                    continue
                linhas.append(
                    (tipo, descricao, valor_com_variacao(descricao, valor), data.isoformat())
                )
    return linhas


def main():
    senha = getpass.getpass("Senha da conta demo (mínimo 8 caracteres): ")
    if len(senha) < 8:
        print("Senha muito curta. Rode de novo.")
        return

    random.seed(42)
    senha_hash = bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()

    criar_tabelas()
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM usuarios WHERE email = %s", (EMAIL_DEMO,))
    existente = cursor.fetchone()

    if existente:
        usuario_id = existente[0]
        cursor.execute("DELETE FROM movimentacoes WHERE usuario_id = %s", (usuario_id,))
        cursor.execute("DELETE FROM contas_pagar WHERE usuario_id = %s", (usuario_id,))
        cursor.execute(
            "UPDATE usuarios SET nome = %s, senha_hash = %s, idioma = 'pt', moeda = 'BRL' "
            "WHERE id = %s",
            (NOME_DEMO, senha_hash, usuario_id),
        )
    else:
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha_hash, idioma, moeda) "
            "VALUES (%s, %s, %s, 'pt', 'BRL') RETURNING id",
            (NOME_DEMO, EMAIL_DEMO, senha_hash),
        )
        usuario_id = cursor.fetchone()[0]

    movimentacoes = [(usuario_id,) + linha for linha in montar_movimentacoes()]
    cursor.executemany(
        "INSERT INTO movimentacoes (usuario_id, tipo, descricao, valor, data) "
        "VALUES (%s, %s, %s, %s, %s)",
        movimentacoes,
    )

    contas = [
        (usuario_id, descricao, valor, (hoje() + timedelta(days=dias)).isoformat())
        for descricao, valor, dias in CONTAS
    ]
    cursor.executemany(
        "INSERT INTO contas_pagar (usuario_id, descricao, valor, vencimento) "
        "VALUES (%s, %s, %s, %s)",
        contas,
    )

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Conta demo pronta: {EMAIL_DEMO} ({len(movimentacoes)} movimentações).")


main()