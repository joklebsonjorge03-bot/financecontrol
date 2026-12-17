import streamlit as st
import pandas as pd
import plotly.express as px
import hmac
from datetime import date
from database import (
    criar_tabelas,
    adicionar_movimentacao,
    listar_movimentacoes,
    adicionar_conta,
    listar_contas_pendentes,
    marcar_conta_paga,
    apagar_movimentacao,
)


st.set_page_config(page_title="FinanceControl", page_icon="💰", layout="wide")

@st.cache_resource
def iniciar_banco():
    criar_tabelas()


iniciar_banco()


def formatar_moeda(valor):
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def carregar_dataframe():
    dados = listar_movimentacoes()
    return pd.DataFrame(dados, columns=["ID", "Tipo", "Descrição", "Valor", "Data"])


# ---------- Página: Relatório mensal ----------
def pagina_relatorio():
    st.header("Dashboard")
    df = carregar_dataframe()

    if df.empty:
        st.info("Nenhuma movimentação cadastrada ainda.")
        return

    df["Mês"] = df["Data"].str[:7]
    meses = sorted(df["Mês"].unique(), reverse=True)
    mes_escolhido = st.selectbox(
        "Escolha o mês",
        meses,
        format_func=lambda m: f"{m[5:7]}/{m[:4]}",
    )
    df_mes = df[df["Mês"] == mes_escolhido]

    receitas = df_mes.loc[df_mes["Tipo"] == "Receita", "Valor"].sum()
    despesas = df_mes.loc[df_mes["Tipo"] == "Despesa", "Valor"].sum()
    saldo = receitas - despesas

    c1, c2, c3 = st.columns(3)
    c1.metric("Receitas do mês", formatar_moeda(receitas))
    c2.metric("Despesas do mês", formatar_moeda(despesas))
    c3.metric("Saldo do mês", formatar_moeda(saldo))

    resumo = pd.DataFrame(
        {"Tipo": ["Receitas", "Despesas"], "Valor": [receitas, despesas]}
    )
    grafico = px.bar(
        resumo,
        x="Tipo",
        y="Valor",
        color="Tipo",
        color_discrete_map={"Receitas": "#2e7d32", "Despesas": "#c62828"},
    )
    st.plotly_chart(grafico)

    st.subheader("Movimentações do mês")
    tabela_mes = df_mes.drop(columns=["Mês"])
    st.dataframe(tabela_mes)

    csv = tabela_mes.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Baixar relatório (CSV)",
        data=csv,
        file_name=f"relatorio_{mes_escolhido}.csv",
        mime="text/csv",
    )


# ---------- Página: Movimentações ----------
def pagina_movimentacoes():
    st.header("Nova movimentação")
    with st.form("form_movimentacao", clear_on_submit=True):
        tipo = st.selectbox("Tipo", ["Receita", "Despesa"])
        descricao = st.text_input("Descrição")
        valor = st.number_input("Valor (R$)", min_value=0.0, step=1.0, format="%.2f")
        data = st.date_input("Data", value=date.today())
        salvar = st.form_submit_button("Salvar")

    if salvar:
        if descricao.strip() == "" or valor <= 0:
            st.error("Preencha a descrição e um valor maior que zero.")
        else:
            adicionar_movimentacao(tipo, descricao.strip(), valor, data.isoformat())
            st.success("Movimentação salva!")

    st.header("Histórico")
    df = carregar_dataframe()
    if df.empty:
        st.info("Nenhuma movimentação cadastrada ainda.")
        return

    st.dataframe(df)

    st.subheader("Apagar movimentação")
    opcoes = {}
    for _, linha in df.iterrows():
        texto = (
            f'#{linha["ID"]} | {linha["Tipo"]} | {linha["Descrição"]} | '
            f'{formatar_moeda(linha["Valor"])}'
        )
        opcoes[texto] = int(linha["ID"])

    escolhida = st.selectbox("Escolha a movimentação", list(opcoes.keys()))
    confirmar = st.checkbox("Confirmo que quero apagar esta movimentação")

    if st.button("Apagar"):
        if confirmar:
            apagar_movimentacao(opcoes[escolhida])
            st.rerun()
        else:
            st.warning("Marque a confirmação antes de apagar.")


# ---------- Página: Contas a pagar ----------
def pagina_contas():
    st.header("Contas a pagar")
    with st.form("form_conta", clear_on_submit=True):
        desc_conta = st.text_input("Descrição da conta")
        valor_conta = st.number_input(
            "Valor da conta (R$)", min_value=0.0, step=1.0, format="%.2f", key="valor_conta"
        )
        vencimento = st.date_input("Vencimento", value=date.today())
        salvar_conta = st.form_submit_button("Cadastrar conta")

    if salvar_conta:
        if desc_conta.strip() == "" or valor_conta <= 0:
            st.error("Preencha a descrição e um valor maior que zero.")
        else:
            adicionar_conta(desc_conta.strip(), valor_conta, vencimento.isoformat())
            st.success("Conta cadastrada!")

    st.subheader("Pendentes")
    pendentes = listar_contas_pendentes()
    if pendentes:
        for conta_id, desc_c, valor_c, venc in pendentes:
            col1, col2, col3, col4 = st.columns([3, 2, 3, 2])
            col1.write(desc_c)
            col2.write(formatar_moeda(valor_c))
            vence = date.fromisoformat(venc)
            if vence < date.today():
                col3.write("⚠️ Vencida em " + vence.strftime("%d/%m/%Y"))
            else:
                col3.write("Vence em " + vence.strftime("%d/%m/%Y"))
            if col4.button("Marcar como paga", key=f"pagar_{conta_id}"):
                marcar_conta_paga(conta_id, date.today().isoformat())
                st.rerun()
    else:
        st.info("Nenhuma conta pendente.")


# ---------- Login ----------
def tela_login():
    st.title("💰 FinanceControl")
    st.subheader("Entre para acessar o sistema")
    with st.form("form_login"):
        usuario = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar")

    if entrar:
        usuario_ok = hmac.compare_digest(
            usuario.encode(), st.secrets["usuario"].encode()
        )
        senha_ok = hmac.compare_digest(senha.encode(), st.secrets["senha"].encode())
        if usuario_ok and senha_ok:
            st.session_state["logado"] = True
            st.rerun()
        else:
            st.error("Usuário ou senha incorretos.")


# ---------- Menu lateral ----------
if not st.session_state.get("logado", False):
    tela_login()
    st.stop()

st.title("FinanceControl")
st.sidebar.title("💰 FinanceControl")
st.sidebar.caption("Controle financeiro para pequenos negócios")

pagina = st.sidebar.radio(
    "Menu", ["Dashboard", "Movimentações", "Contas a pagar"]
)

st.sidebar.divider()
if st.sidebar.button("Sair"):
    st.session_state["logado"] = False
    st.rerun()

if pagina == "Dashboard":
    pagina_relatorio()
elif pagina == "Movimentações":
    pagina_movimentacoes()
else:
    pagina_contas()