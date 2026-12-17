import streamlit as st

IDIOMAS = {"pt": "Português", "en": "English", "es": "Español"}
MOEDAS = {"BRL": "BRL (R$)", "USD": "USD ($)", "EUR": "EUR (€)"}
SIMBOLOS = {"BRL": "R$", "USD": "US$", "EUR": "€"}
FORMATO_DATA_INPUT = {"pt": "DD/MM/YYYY", "en": "MM/DD/YYYY", "es": "DD/MM/YYYY"}

TEXTOS = {
    "pt": {
        "subtitulo": "Controle financeiro para pequenos negócios",
        "aba_entrar": "Entrar",
        "aba_criar": "Criar conta",
        "email": "E-mail",
        "senha": "Senha",
        "nome": "Nome",
        "idioma": "Idioma",
        "moeda": "Moeda",
        "moeda_aviso": "A moeda não pode ser alterada depois.",
        "senha_nova": "Senha (mínimo 8 caracteres)",
        "senha_rep": "Repita a senha",
        "btn_entrar": "Entrar",
        "btn_criar": "Criar conta",
        "err_login": "E-mail ou senha incorretos.",
        "err_nome": "Informe o seu nome.",
        "err_email": "Informe um e-mail válido.",
        "err_senha_curta": "A senha precisa ter pelo menos 8 caracteres.",
        "err_senha_longa": "A senha pode ter no máximo 72 caracteres.",
        "err_senha_dif": "As senhas não são iguais.",
        "err_email_existe": "Já existe uma conta com esse e-mail.",
        "menu_dashboard": "📊 Dashboard",
        "menu_movimentacoes": "💸 Movimentações",
        "menu_contas": "🧾 Contas a pagar",
        "ola": "Olá, {nome}",
        "sair": "Sair",
        "dashboard": "Dashboard",
        "sem_dados": "Nenhuma movimentação cadastrada ainda.",
        "mes": "Mês",
        "receitas": "Receitas",
        "despesas": "Despesas",
        "saldo": "Saldo",
        "receitas_x_despesas": "Receitas x Despesas",
        "para_onde": "Para onde foi o dinheiro",
        "sem_despesas_mes": "Sem despesas neste mês.",
        "ver_movs_mes": "Ver movimentações do mês",
        "baixar_csv": "Baixar relatório (CSV)",
        "movimentacoes": "Movimentações",
        "aba_nova": "➕ Nova movimentação",
        "aba_hist": "📋 Histórico",
        "tipo": "Tipo",
        "tipo_receita": "Receita",
        "tipo_despesa": "Despesa",
        "valor": "Valor",
        "descricao": "Descrição",
        "data": "Data",
        "salvar_mov": "Salvar movimentação",
        "err_preencher": "Preencha a descrição e um valor maior que zero.",
        "toast_mov": "Movimentação salva!",
        "apagar_titulo": "🗑️ Apagar movimentação",
        "escolha_mov": "Escolha a movimentação",
        "confirmo_apagar": "Confirmo que quero apagar esta movimentação",
        "apagar": "Apagar",
        "aviso_confirmar": "Marque a confirmação antes de apagar.",
        "contas": "Contas a pagar",
        "nova_conta": "➕ Cadastrar nova conta",
        "desc_conta": "Descrição da conta",
        "vencimento": "Vencimento",
        "btn_conta": "Cadastrar conta",
        "toast_conta": "Conta cadastrada!",
        "total_pagar": "Total a pagar",
        "pendentes": "Pendentes",
        "sem_pendentes": "Nenhuma conta pendente.",
        "vencida_em": "⚠️ Vencida em {data}",
        "vence_em": "Vence em {data}",
        "marcar_paga": "Marcar como paga",
    },
    "en": {
        "subtitulo": "Financial control for small businesses",
        "aba_entrar": "Sign in",
        "aba_criar": "Create account",
        "email": "Email",
        "senha": "Password",
        "nome": "Name",
        "idioma": "Language",
        "moeda": "Currency",
        "moeda_aviso": "The currency cannot be changed later.",
        "senha_nova": "Password (at least 8 characters)",
        "senha_rep": "Repeat the password",
        "btn_entrar": "Sign in",
        "btn_criar": "Create account",
        "err_login": "Incorrect email or password.",
        "err_nome": "Please enter your name.",
        "err_email": "Please enter a valid email.",
        "err_senha_curta": "The password must be at least 8 characters long.",
        "err_senha_longa": "The password can have at most 72 characters.",
        "err_senha_dif": "The passwords do not match.",
        "err_email_existe": "An account with this email already exists.",
        "menu_dashboard": "📊 Dashboard",
        "menu_movimentacoes": "💸 Transactions",
        "menu_contas": "🧾 Bills to pay",
        "ola": "Hello, {nome}",
        "sair": "Log out",
        "dashboard": "Dashboard",
        "sem_dados": "No transactions yet.",
        "mes": "Month",
        "receitas": "Income",
        "despesas": "Expenses",
        "saldo": "Balance",
        "receitas_x_despesas": "Income vs. Expenses",
        "para_onde": "Where the money went",
        "sem_despesas_mes": "No expenses this month.",
        "ver_movs_mes": "View this month's transactions",
        "baixar_csv": "Download report (CSV)",
        "movimentacoes": "Transactions",
        "aba_nova": "➕ New transaction",
        "aba_hist": "📋 History",
        "tipo": "Type",
        "tipo_receita": "Income",
        "tipo_despesa": "Expense",
        "valor": "Amount",
        "descricao": "Description",
        "data": "Date",
        "salvar_mov": "Save transaction",
        "err_preencher": "Fill in the description and an amount greater than zero.",
        "toast_mov": "Transaction saved!",
        "apagar_titulo": "🗑️ Delete transaction",
        "escolha_mov": "Choose the transaction",
        "confirmo_apagar": "I confirm I want to delete this transaction",
        "apagar": "Delete",
        "aviso_confirmar": "Check the confirmation before deleting.",
        "contas": "Bills to pay",
        "nova_conta": "➕ Add a new bill",
        "desc_conta": "Bill description",
        "vencimento": "Due date",
        "btn_conta": "Add bill",
        "toast_conta": "Bill added!",
        "total_pagar": "Total to pay",
        "pendentes": "Pending",
        "sem_pendentes": "No pending bills.",
        "vencida_em": "⚠️ Overdue since {data}",
        "vence_em": "Due on {data}",
        "marcar_paga": "Mark as paid",
    },
    "es": {
        "subtitulo": "Control financiero para pequeños negocios",
        "aba_entrar": "Entrar",
        "aba_criar": "Crear cuenta",
        "email": "Correo electrónico",
        "senha": "Contraseña",
        "nome": "Nombre",
        "idioma": "Idioma",
        "moeda": "Moneda",
        "moeda_aviso": "La moneda no se puede cambiar después.",
        "senha_nova": "Contraseña (mínimo 8 caracteres)",
        "senha_rep": "Repite la contraseña",
        "btn_entrar": "Entrar",
        "btn_criar": "Crear cuenta",
        "err_login": "Correo o contraseña incorrectos.",
        "err_nome": "Indica tu nombre.",
        "err_email": "Indica un correo válido.",
        "err_senha_curta": "La contraseña debe tener al menos 8 caracteres.",
        "err_senha_longa": "La contraseña puede tener como máximo 72 caracteres.",
        "err_senha_dif": "Las contraseñas no coinciden.",
        "err_email_existe": "Ya existe una cuenta con este correo.",
        "menu_dashboard": "📊 Panel",
        "menu_movimentacoes": "💸 Movimientos",
        "menu_contas": "🧾 Cuentas por pagar",
        "ola": "Hola, {nome}",
        "sair": "Salir",
        "dashboard": "Panel",
        "sem_dados": "Aún no hay movimientos.",
        "mes": "Mes",
        "receitas": "Ingresos",
        "despesas": "Gastos",
        "saldo": "Saldo",
        "receitas_x_despesas": "Ingresos vs. Gastos",
        "para_onde": "A dónde fue el dinero",
        "sem_despesas_mes": "Sin gastos este mes.",
        "ver_movs_mes": "Ver movimientos del mes",
        "baixar_csv": "Descargar informe (CSV)",
        "movimentacoes": "Movimientos",
        "aba_nova": "➕ Nuevo movimiento",
        "aba_hist": "📋 Historial",
        "tipo": "Tipo",
        "tipo_receita": "Ingreso",
        "tipo_despesa": "Gasto",
        "valor": "Importe",
        "descricao": "Descripción",
        "data": "Fecha",
        "salvar_mov": "Guardar movimiento",
        "err_preencher": "Completa la descripción y un importe mayor que cero.",
        "toast_mov": "¡Movimiento guardado!",
        "apagar_titulo": "🗑️ Eliminar movimiento",
        "escolha_mov": "Elige el movimiento",
        "confirmo_apagar": "Confirmo que quiero eliminar este movimiento",
        "apagar": "Eliminar",
        "aviso_confirmar": "Marca la confirmación antes de eliminar.",
        "contas": "Cuentas por pagar",
        "nova_conta": "➕ Registrar nueva cuenta",
        "desc_conta": "Descripción de la cuenta",
        "vencimento": "Vencimiento",
        "btn_conta": "Registrar cuenta",
        "toast_conta": "¡Cuenta registrada!",
        "total_pagar": "Total a pagar",
        "pendentes": "Pendientes",
        "sem_pendentes": "No hay cuentas pendientes.",
        "vencida_em": "⚠️ Vencida el {data}",
        "vence_em": "Vence el {data}",
        "marcar_paga": "Marcar como pagada",
    },
}


def idioma_atual():
    usuario = st.session_state.get("usuario")
    if usuario:
        return usuario["idioma"]
    return st.session_state.get("idioma_tela", "pt")


def moeda_atual():
    usuario = st.session_state.get("usuario")
    return usuario["moeda"] if usuario else "BRL"


def t(chave, **dados):
    texto = TEXTOS[idioma_atual()].get(chave) or TEXTOS["pt"].get(chave, chave)
    return texto.format(**dados) if dados else texto


def simbolo_moeda():
    if moeda_atual() == "USD" and idioma_atual() == "en":
        return "$"
    return SIMBOLOS[moeda_atual()]


def formatar_moeda(valor):
    idioma = idioma_atual()
    sinal = "-" if valor < 0 else ""
    texto = f"{abs(valor):,.2f}"
    if idioma != "en":
        texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    simbolo = simbolo_moeda()
    if moeda_atual() == "EUR" and idioma != "en":
        return f"{sinal}{texto} {simbolo}"
    espaco = "" if idioma == "en" else " "
    return f"{sinal}{simbolo}{espaco}{texto}"


def formatar_data(data_iso):
    ano, mes, dia = str(data_iso).split("-")
    if idioma_atual() == "en":
        return f"{mes}/{dia}/{ano}"
    return f"{dia}/{mes}/{ano}"