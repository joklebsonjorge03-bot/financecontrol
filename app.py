import calendar
from datetime import datetime
from zoneinfo import ZoneInfo

import bcrypt
import pandas as pd
import plotly.express as px
import streamlit as st

from database import (
    criar_tabelas,
    criar_usuario,
    buscar_usuario_por_email,
    atualizar_idioma,
    adicionar_movimentacao,
    listar_movimentacoes,
    adicionar_conta,
    adicionar_contas,
    listar_contas_pendentes,
    marcar_conta_paga,
    apagar_movimentacao,
)
from i18n import (
    IDIOMAS,
    MOEDAS,
    FORMATO_DATA_INPUT,
    idioma_atual,
    t,
    formatar_moeda,
    formatar_data,
    simbolo_moeda,
)
from legal import (
    SUPORTE_EMAIL,
    SUPORTE_WHATSAPP_NUMERO,
    SUPORTE_WHATSAPP_TEXTO,
    politica_texto,
    termos_texto,
)

st.set_page_config(page_title="FinanceControl", page_icon="💰", layout="wide")

COR_RECEITA = "#16a34a"
COR_DESPESA = "#dc2626"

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


def somar_meses(data, meses):
    total = data.month - 1 + meses
    ano = data.year + total // 12
    mes = total % 12 + 1
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    return data.replace(year=ano, month=mes, day=min(data.day, ultimo_dia))


def dividir_valor(total, parcelas):
    centavos = round(total * 100)
    base = centavos // parcelas
    ultima = centavos - base * (parcelas - 1)
    return [base / 100] * (parcelas - 1) + [ultima / 100]


def uid():
    return st.session_state["usuario"]["id"]


def nome_tipo(tipo):
    return t("tipo_receita") if tipo == "Receita" else t("tipo_despesa")


def nomes_colunas():
    return {
        "Tipo": t("tipo"),
        "Descrição": t("descricao"),
        "Valor": t("valor"),
        "Data": t("data"),
    }


def carregar_dataframe():
    dados = listar_movimentacoes(uid())
    return pd.DataFrame(dados, columns=["ID", "Tipo", "Descrição", "Valor", "Data"])


def tabela_para_exibir(df):
    tabela = df.copy()
    tabela["Tipo"] = tabela["Tipo"].apply(nome_tipo)
    tabela["Valor"] = tabela["Valor"].apply(formatar_moeda)
    tabela["Data"] = tabela["Data"].apply(formatar_data)
    return tabela.rename(columns=nomes_colunas())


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


def abrir_documento(chave):
    @st.dialog(t(chave), width="large")
    def _janela():
        if idioma_atual() != "pt":
            st.caption(t("doc_pt"))
        st.markdown(politica_texto() if chave == "politica" else termos_texto())

    _janela()


def bloco_contato(local):
    st.markdown(f"**{t('ajuda_contato')}**")
    st.markdown(f"✉️ [{SUPORTE_EMAIL}](mailto:{SUPORTE_EMAIL})")
    st.markdown(
        f"💬 [WhatsApp {SUPORTE_WHATSAPP_TEXTO}](https://wa.me/{SUPORTE_WHATSAPP_NUMERO})"
    )
    if st.button(t("termos"), key=f"termos_{local}"):
        abrir_documento("termos")
    if st.button(t("politica"), key=f"politica_{local}"):
        abrir_documento("politica")


# ---------- Página: Dashboard ----------
def pagina_dashboard():
    st.title(t("dashboard"))
    df = carregar_dataframe()

    if df.empty:
        st.info(t("sem_dados"))
        return

    df["Mês"] = df["Data"].str[:7]
    meses = sorted(df["Mês"].unique(), reverse=True)
    mes_escolhido = st.selectbox(
        t("mes"),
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
            st.metric(t("receitas"), formatar_moeda(receitas))
    with c2:
        with st.container(border=True):
            st.metric(t("despesas"), formatar_moeda(despesas))
    with c3:
        with st.container(border=True):
            st.metric(t("saldo"), formatar_moeda(saldo))

    col_a, col_b = st.columns(2)

    with col_a:
        with st.container(border=True):
            st.subheader(t("receitas_x_despesas"))
            nome_rec = t("receitas")
            nome_desp = t("despesas")
            resumo = pd.DataFrame(
                {"Tipo": [nome_rec, nome_desp], "Valor": [receitas, despesas]}
            )
            grafico = px.bar(
                resumo,
                x="Tipo",
                y="Valor",
                color="Tipo",
                color_discrete_map={nome_rec: COR_RECEITA, nome_desp: COR_DESPESA},
            )
            st.plotly_chart(estilizar(grafico))

    with col_b:
        with st.container(border=True):
            st.subheader(t("para_onde"))
            gastos = (
                df_mes[df_mes["Tipo"] == "Despesa"]
                .groupby("Descrição", as_index=False)["Valor"]
                .sum()
            )
            if gastos.empty:
                st.info(t("sem_despesas_mes"))
            else:
                rosca = px.pie(
                    gastos,
                    names="Descrição",
                    values="Valor",
                    hole=0.55,
                    color_discrete_sequence=px.colors.qualitative.Pastel,
                )
                rosca.update_traces(textinfo="percent", textposition="outside")
                figura = estilizar(rosca)
                figura.update_layout(
                    showlegend=True,
                    margin=dict(l=0, r=0, t=30, b=30),
                )
                st.plotly_chart(figura)

    with st.expander(t("ver_movs_mes")):
        tabela_mes = df_mes.drop(columns=["Mês"])
        st.dataframe(tabela_para_exibir(tabela_mes), hide_index=True)
        csv = tabela_mes.rename(columns=nomes_colunas()).to_csv(index=False)
        st.download_button(
            t("baixar_csv"),
            data=csv.encode("utf-8-sig"),
            file_name=f"{mes_escolhido}.csv",
            mime="text/csv",
        )


# ---------- Página: Movimentações ----------
def pagina_movimentacoes():
    st.title(t("movimentacoes"))
    aba_nova, aba_historico = st.tabs([t("aba_nova"), t("aba_hist")])

    with aba_nova:
        with st.form("form_movimentacao", clear_on_submit=True):
            c1, c2 = st.columns(2)
            tipo = c1.selectbox(
                t("tipo"), ["Receita", "Despesa"], format_func=nome_tipo
            )
            valor = c2.number_input(
                f"{t('valor')} ({simbolo_moeda()})",
                min_value=0.0,
                step=1.0,
                format="%.2f",
            )
            descricao = st.text_input(t("descricao"))
            data = st.date_input(
                t("data"),
                value=hoje(),
                format=FORMATO_DATA_INPUT[idioma_atual()],
            )
            salvar = st.form_submit_button(t("salvar_mov"), type="primary")

        if salvar:
            if descricao.strip() == "" or valor <= 0:
                st.error(t("err_preencher"))
            else:
                adicionar_movimentacao(
                    uid(), tipo, descricao.strip(), valor, data.isoformat()
                )
                st.toast(t("toast_mov"), icon="✅")

    with aba_historico:
        df = carregar_dataframe()
        if df.empty:
            st.info(t("sem_dados"))
            return

        st.dataframe(tabela_para_exibir(df), hide_index=True)

        with st.expander(t("apagar_titulo")):
            opcoes = {}
            for _, linha in df.iterrows():
                texto = (
                    f'#{linha["ID"]} | {nome_tipo(linha["Tipo"])} | '
                    f'{linha["Descrição"]} | {formatar_moeda(linha["Valor"])}'
                )
                opcoes[texto] = int(linha["ID"])

            escolhida = st.selectbox(t("escolha_mov"), list(opcoes.keys()))
            confirmar = st.checkbox(t("confirmo_apagar"))

            if st.button(t("apagar")):
                if confirmar:
                    apagar_movimentacao(uid(), opcoes[escolhida])
                    st.rerun()
                else:
                    st.warning(t("aviso_confirmar"))


# ---------- Página: Contas a pagar ----------
def pagina_contas():
    st.title(t("contas"))

    with st.expander(t("nova_conta")):
        with st.form("form_conta", clear_on_submit=True):
            c1, c2 = st.columns(2)
            desc_conta = c1.text_input(t("desc_conta"))
            valor_conta = c2.number_input(
                f"{t('valor')} ({simbolo_moeda()})",
                min_value=0.0,
                step=1.0,
                format="%.2f",
                key="valor_conta",
            )
            c3, c4 = st.columns(2)
            vencimento = c3.date_input(
                t("vencimento"),
                value=hoje(),
                format=FORMATO_DATA_INPUT[idioma_atual()],
            )
            parcelas = c4.number_input(
                t("parcelas"), min_value=1, max_value=60, value=1, step=1
            )
            modo = st.radio(
                t("valor_e"),
                ["total", "parcela"],
                format_func=lambda m: t("valor_total") if m == "total" else t("valor_parcela"),
                horizontal=True,
            )
            st.caption(t("parcelas_aviso"))
            salvar_conta = st.form_submit_button(t("btn_conta"), type="primary")

    if salvar_conta:
        if desc_conta.strip() == "" or valor_conta <= 0:
            st.error(t("err_preencher"))
        else:
            n = int(parcelas)
            if modo == "total":
                valores = dividir_valor(valor_conta, n)
            else:
                valores = [round(valor_conta, 2)] * n

            novas_contas = []
            for i, valor_parcela in enumerate(valores):
                if n == 1:
                    descricao = desc_conta.strip()
                else:
                    descricao = f"{desc_conta.strip()} ({i + 1}/{n})"
                data_venc = somar_meses(vencimento, i).isoformat()
                novas_contas.append((descricao, valor_parcela, data_venc))

            adicionar_contas(uid(), novas_contas)
            if n == 1:
                st.toast(t("toast_conta"), icon="✅")
            else:
                st.toast(t("toast_parcelas", n=n), icon="✅")

    pendentes = listar_contas_pendentes(uid())
    total = sum(conta[2] for conta in pendentes)

    with st.container(border=True):
        st.metric(t("total_pagar"), formatar_moeda(total))

    st.subheader(t("pendentes"))
    if not pendentes:
        st.info(t("sem_pendentes"))
        return

    for conta_id, desc_c, valor_c, venc in pendentes:
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([3, 2, 3, 2], vertical_alignment="center")
            col1.markdown(f"**{desc_c}**")
            col2.write(formatar_moeda(valor_c))
            if venc < hoje().isoformat():
                col3.markdown(f":red[{t('vencida_em', data=formatar_data(venc))}]")
            else:
                col3.write(t("vence_em", data=formatar_data(venc)))
            if col4.button(t("marcar_paga"), key=f"pagar_{conta_id}"):
                marcar_conta_paga(uid(), conta_id, hoje().isoformat())
                st.rerun()


# ---------- Entrar e criar conta ----------
def tela_acesso():
    codigos_idioma = list(IDIOMAS.keys())
    _, centro, _ = st.columns([1, 1.4, 1])
    with centro:
        st.selectbox(
            "🌐",
            codigos_idioma,
            key="idioma_tela",
            format_func=lambda i: IDIOMAS[i],
            label_visibility="collapsed",
        )
        st.markdown("## 💰 FinanceControl")
        st.caption(t("subtitulo"))
        aba_entrar, aba_criar = st.tabs([t("aba_entrar"), t("aba_criar")])

        with aba_entrar:
            with st.form("form_login"):
                email = st.text_input(t("email"), key="login_email")
                senha = st.text_input(t("senha"), type="password", key="login_senha")
                entrar = st.form_submit_button(t("btn_entrar"), type="primary")

            if entrar:
                usuario = buscar_usuario_por_email(email.strip().lower())
                if usuario and senha_confere(senha, usuario[3]):
                    iniciar_sessao(usuario[0], usuario[1], usuario[2], usuario[4], usuario[5])
                    st.rerun()
                else:
                    st.error(t("err_login"))

        with aba_criar:
            with st.form("form_cadastro"):
                nome = st.text_input(t("nome"), key="cad_nome")
                email_novo = st.text_input(t("email"), key="cad_email")
                c1, c2 = st.columns(2)
                idioma = c1.selectbox(
                    t("idioma"),
                    codigos_idioma,
                    index=codigos_idioma.index(idioma_atual()),
                    format_func=lambda i: IDIOMAS[i],
                )
                moeda = c2.selectbox(
                    t("moeda"), list(MOEDAS.keys()), format_func=lambda m: MOEDAS[m]
                )
                st.caption(t("moeda_aviso"))
                senha_nova = st.text_input(
                    t("senha_nova"), type="password", key="cad_senha"
                )
                senha_rep = st.text_input(
                    t("senha_rep"), type="password", key="cad_senha2"
                )
                aceito = st.checkbox(t("aceite"))
                criar = st.form_submit_button(t("btn_criar"), type="primary")

            if criar:
                email_limpo = email_novo.strip().lower()
                if nome.strip() == "":
                    st.error(t("err_nome"))
                elif "@" not in email_limpo or "." not in email_limpo:
                    st.error(t("err_email"))
                elif len(senha_nova) < 8:
                    st.error(t("err_senha_curta"))
                elif len(senha_nova.encode()) > 72:
                    st.error(t("err_senha_longa"))
                elif senha_nova != senha_rep:
                    st.error(t("err_senha_dif"))
                elif not aceito:
                    st.error(t("err_aceite"))
                else:
                    novo_id = criar_usuario(
                        nome.strip(), email_limpo, gerar_hash(senha_nova), idioma, moeda
                    )
                    if novo_id is None:
                        st.error(t("err_email_existe"))
                    else:
                        iniciar_sessao(novo_id, nome.strip(), email_limpo, idioma, moeda)
                        st.rerun()

        st.divider()
        bloco_contato("login")


# ---------- Menu lateral ----------
if "usuario" not in st.session_state:
    tela_acesso()
    st.stop()

PAGINAS = {
    "dashboard": pagina_dashboard,
    "movimentacoes": pagina_movimentacoes,
    "contas": pagina_contas,
}

usuario = st.session_state["usuario"]
codigos_idioma = list(IDIOMAS.keys())

st.sidebar.markdown("### 💰 FinanceControl")
st.sidebar.caption(t("ola", nome=usuario["nome"]))
st.sidebar.divider()
escolha = st.sidebar.radio(
    "Menu",
    list(PAGINAS.keys()),
    format_func=lambda chave: t(f"menu_{chave}"),
    label_visibility="collapsed",
)
st.sidebar.divider()

novo_idioma = st.sidebar.selectbox(
    "🌐",
    codigos_idioma,
    index=codigos_idioma.index(usuario["idioma"]),
    format_func=lambda i: IDIOMAS[i],
    label_visibility="collapsed",
)
if novo_idioma != usuario["idioma"]:
    atualizar_idioma(uid(), novo_idioma)
    st.session_state["usuario"]["idioma"] = novo_idioma
    st.rerun()

if st.sidebar.button(t("sair")):
    st.session_state.pop("usuario", None)
    st.rerun()

st.sidebar.divider()
with st.sidebar:
    bloco_contato("menu")

PAGINAS[escolha]()