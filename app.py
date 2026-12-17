from datetime import date, datetime
from zoneinfo import ZoneInfo

import bcrypt
import pandas as pd
import plotly.express as px
import streamlit as st

from database import (
    criar_tabelas,
    criar_usuario,
    buscar_usuario_por_email,
    adicionar_movimentacao,
    listar_movimentacoes,
    adicionar_conta,
    listar_contas_pendentes,
    marcar_conta_paga,
    apagar_movimentacao,
)

st.set_page_config(page_title="FinanceControl", page_icon="💰", layout="wide")

COR_RECEITA = "#16a34a"
COR_DESPESA = "#dc2626"

IDIOMAS = {"pt": "Português", "en": "English", "es": "Español"}
MOEDAS = {
    "BRL": "Real brasileiro (R$)",
    "USD": "Dólar americano (US$)",
    "EUR": "Euro (€)",
}

st.markdown(
    """
    <style>
    .block-container { padding-top: 2.5rem; max-width: 1100px; }
    [data-testid="stMetricValue"] { font-size: 1.9rem; font-weight: 700; }
    [data-testid="stSidebar"] { border-right: 1px solid #e2e8f0; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def iniciar_banco():
    criar_tabelas()


iniciar_banco()


# ---------- Funções de apoio ----------
def hoje():
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date()


def uid():
    return st.session_state["usuario"]["id"]


def formatar_moeda(valor):
    sinal = "-" if valor < 0 else ""
    texto = f"{abs(valor):,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sinal}R$ {texto}"


def carregar_dataframe():
    dados = listar_movimentacoes(uid())
    return pd.DataFrame(dados, columns=["ID", "Tipo", "Descrição", "Valor", "Data"])


def tabela_para_exibir(df):
    tabela = df.copy()
    tabela["Valor"] = tabela["Valor"].apply(formatar_moeda)
    return tabela


def estilizar(fig, altura=320):
    fig.update_layout(
        height=altura,
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=None)
    return fig


def gerar_hash(senha):
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def senha_confere(senha, senha_hash):
    return bcrypt.checkpw(senha.encode(), senha_hash.encode())


def iniciar_sessao(id_usuario, nome, email, idioma, moeda):
    st.session_state["usuario"] = {
        "id": id_usuario,
        "nome": nome,
        "email": email,
        "idioma": idioma,
        "moeda": moeda,
    }


# ---------- Página: Dashboard ----------
def pagina_dashboard():
    st.title("Dashboard")
    df = carregar_dataframe()

    if df.empty:
        st.info("Nenhuma movimentação cadastrada ainda.")
        return

    df["Mês"] = df["Data"].str[:7]
    meses = sorted(df["Mês"].unique(), reverse=True)
    mes_escolhido = st.selectbox(
        "Mês",
        meses,
        format_func=lambda m: f"{m[5:7]}/{m[:4]}",
    )
    df_mes = df[df["Mês"] == mes_escolhido]

    receitas = df_mes.loc[df_mes["Tipo"] == "Receita", "Valor"].sum()
    despesas = df_mes.loc[df_mes["Tipo"] == "Despesa", "Valor"].sum()
    saldo = receitas - despesas

    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.metric("Receitas", formatar_moeda(receitas))
    with c2:
        with st.container(border=True):
            st.metric("Despesas", formatar_moeda(despesas))
    with c3:
        with st.container(border=True):
            st.metric("Saldo", formatar_moeda(saldo))

    col_a, col_b = st.columns(2)

    with col_a:
        with st.container(border=True):
            st.subheader("Receitas x Despesas")
            resumo = pd.DataFrame(
                {"Tipo": ["Receitas", "Despesas"], "Valor": [receitas, despesas]}
            )
            grafico = px.bar(
                resumo,
                x="Tipo",
                y="Valor",
                color="Tipo",
                color_discrete_map={"Receitas": COR_RECEITA, "Despesas": COR_DESPESA},
            )
            st.plotly_chart(estilizar(grafico))

    with col_b:
        with st.container(border=True):
            st.subheader("Para onde foi o dinheiro")
            gastos = (
                df_mes[df_mes["Tipo"] == "Despesa"]
                .groupby("Descrição", as_index=False)["Valor"]
                .sum()
            )
            if gastos.empty:
                st.info("Sem despesas neste mês.")
            else:
                rosca = px.pie(
                    gastos,
                    names="Descrição",
                    values="Valor",
                    hole=0.55,
                    color_discrete_sequence=px.colors.qualitative.Pastel,
                )
                rosca.update_traces(textinfo="label+percent")
                st.plotly_chart(estilizar(rosca))

    with st.expander("Ver movimentações do mês"):
        tabela_mes = df_mes.drop(columns=["Mês"])
        st.dataframe(tabela_para_exibir(tabela_mes), hide_index=True)
        csv = tabela_mes.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Baixar relatório (CSV)",
            data=csv,
            file_name=f"relatorio_{mes_escolhido}.csv",
            mime="text/csv",
        )


# ---------- Página: Movimentações ----------
def pagina_movimentacoes():
    st.title("Movimentações")
    aba_nova, aba_historico = st.tabs(["➕ Nova movimentação", "📋 Histórico"])

    with aba_nova:
        with st.form("form_movimentacao", clear_on_submit=True):
            c1, c2 = st.columns(2)
            tipo = c1.selectbox("Tipo", ["Receita", "Despesa"])
            valor = c2.number_input("Valor (R$)", min_value=0.0, step=1.0, format="%.2f")
            descricao = st.text_input("Descrição")
            data = st.date_input("Data", value=hoje(), format="DD/MM/YYYY")
            salvar = st.form_submit_button("Salvar movimentação", type="primary")

        if salvar:
            if descricao.strip() == "" or valor <= 0:
                st.error("Preencha a descrição e um valor maior que zero.")
            else:
                adicionar_movimentacao(
                    uid(), tipo, descricao.strip(), valor, data.isoformat()
                )
                st.toast("Movimentação salva!", icon="✅")

    with aba_historico:
        df = carregar_dataframe()
        if df.empty:
            st.info("Nenhuma movimentação cadastrada ainda.")
            return

        st.dataframe(tabela_para_exibir(df), hide_index=True)

        with st.expander("🗑️ Apagar movimentação"):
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
                    apagar_movimentacao(uid(), opcoes[escolhida])
                    st.rerun()
                else:
                    st.warning("Marque a confirmação antes de apagar.")


# ---------- Página: Contas a pagar ----------
def pagina_contas():
    st.title("Contas a pagar")

    with st.expander("➕ Cadastrar nova conta"):
        with st.form("form_conta", clear_on_submit=True):
            c1, c2 = st.columns(2)
            desc_conta = c1.text_input("Descrição da conta")
            valor_conta = c2.number_input(
                "Valor (R$)", min_value=0.0, step=1.0, format="%.2f", key="valor_conta"
            )
            vencimento = st.date_input("Vencimento", value=hoje(), format="DD/MM/YYYY")
            salvar_conta = st.form_submit_button("Cadastrar conta", type="primary")

    if salvar_conta:
        if desc_conta.strip() == "" or valor_conta <= 0:
            st.error("Preencha a descrição e um valor maior que zero.")
        else:
            adicionar_conta(uid(), desc_conta.strip(), valor_conta, vencimento.isoformat())
            st.toast("Conta cadastrada!", icon="✅")

    pendentes = listar_contas_pendentes(uid())
    total = sum(conta[2] for conta in pendentes)

    with st.container(border=True):
        st.metric("Total a pagar", formatar_moeda(total))

    st.subheader("Pendentes")
    if not pendentes:
        st.info("Nenhuma conta pendente.")
        return

    for conta_id, desc_c, valor_c, venc in pendentes:
        vence = date.fromisoformat(venc)
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([3, 2, 3, 2], vertical_alignment="center")
            col1.markdown(f"**{desc_c}**")
            col2.write(formatar_moeda(valor_c))
            if vence < hoje():
                col3.markdown(f":red[⚠️ Vencida em {vence.strftime('%d/%m/%Y')}]")
            else:
                col3.write(f"Vence em {vence.strftime('%d/%m/%Y')}")
            if col4.button("Marcar como paga", key=f"pagar_{conta_id}"):
                marcar_conta_paga(uid(), conta_id, hoje().isoformat())
                st.rerun()


# ---------- Entrar e criar conta ----------
def tela_acesso():
    _, centro, _ = st.columns([1, 1.4, 1])
    with centro:
        st.markdown("## 💰 FinanceControl")
        st.caption("Controle financeiro para pequenos negócios")
        aba_entrar, aba_criar = st.tabs(["Entrar", "Criar conta"])

        with aba_entrar:
            with st.form("form_login"):
                email = st.text_input("E-mail", key="login_email")
                senha = st.text_input("Senha", type="password", key="login_senha")
                entrar = st.form_submit_button("Entrar", type="primary")

            if entrar:
                usuario = buscar_usuario_por_email(email.strip().lower())
                if usuario and senha_confere(senha, usuario[3]):
                    iniciar_sessao(usuario[0], usuario[1], usuario[2], usuario[4], usuario[5])
                    st.rerun()
                else:
                    st.error("E-mail ou senha incorretos.")

        with aba_criar:
            with st.form("form_cadastro"):
                nome = st.text_input("Nome", key="cad_nome")
                email_novo = st.text_input("E-mail", key="cad_email")
                c1, c2 = st.columns(2)
                idioma = c1.selectbox(
                    "Idioma", list(IDIOMAS.keys()), format_func=lambda i: IDIOMAS[i]
                )
                moeda = c2.selectbox(
                    "Moeda", list(MOEDAS.keys()), format_func=lambda m: MOEDAS[m]
                )
                senha_nova = st.text_input(
                    "Senha (mínimo 8 caracteres)", type="password", key="cad_senha"
                )
                senha_rep = st.text_input(
                    "Repita a senha", type="password", key="cad_senha2"
                )
                criar = st.form_submit_button("Criar conta", type="primary")

            if criar:
                email_limpo = email_novo.strip().lower()
                if nome.strip() == "":
                    st.error("Informe o seu nome.")
                elif "@" not in email_limpo or "." not in email_limpo:
                    st.error("Informe um e-mail válido.")
                elif len(senha_nova) < 8:
                    st.error("A senha precisa ter pelo menos 8 caracteres.")
                elif len(senha_nova.encode()) > 72:
                    st.error("A senha pode ter no máximo 72 caracteres.")
                elif senha_nova != senha_rep:
                    st.error("As senhas não são iguais.")
                else:
                    novo_id = criar_usuario(
                        nome.strip(), email_limpo, gerar_hash(senha_nova), idioma, moeda
                    )
                    if novo_id is None:
                        st.error("Já existe uma conta com esse e-mail.")
                    else:
                        iniciar_sessao(novo_id, nome.strip(), email_limpo, idioma, moeda)
                        st.rerun()


# ---------- Menu lateral ----------
if "usuario" not in st.session_state:
    tela_acesso()
    st.stop()

PAGINAS = {
    "📊 Dashboard": pagina_dashboard,
    "💸 Movimentações": pagina_movimentacoes,
    "🧾 Contas a pagar": pagina_contas,
}

st.sidebar.markdown("### 💰 FinanceControl")
st.sidebar.caption(f"Olá, {st.session_state['usuario']['nome']}")
st.sidebar.divider()
escolha = st.sidebar.radio("Menu", list(PAGINAS.keys()), label_visibility="collapsed")
st.sidebar.divider()
if st.sidebar.button("Sair"):
    st.session_state.pop("usuario", None)
    st.rerun()

PAGINAS[escolha]()