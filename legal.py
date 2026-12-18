NOME_RESPONSAVEL = "Joklebson Jorge da Silva"  # TROQUE
DOCUMENTO_RESPONSAVEL = "13396368401"  # TROQUE
CIDADE_FORO = "São Caitano/PE"  # TROQUE

SUPORTE_EMAIL = "joklebsonjorge03@gmail.com"
SUPORTE_WHATSAPP_NUMERO = "5581993473430"
SUPORTE_WHATSAPP_TEXTO = "(81) 99347-3430"
DATA_ATUALIZACAO = "18/12/2026"


def politica_texto():
    return f"""
# Política de Privacidade

*Última atualização: {DATA_ATUALIZACAO}*

**1. Quem somos.** O FinanceControl é um sistema de controle financeiro para pequenos
negócios, operado por **{NOME_RESPONSAVEL}** (CPF/CNPJ {DOCUMENTO_RESPONSAVEL}), que é o
controlador dos dados pessoais tratados aqui, nos termos da Lei Geral de Proteção de Dados
(Lei nº 13.709/2018, a "LGPD").

**2. Dados que coletamos.**
- **Cadastro:** nome, e-mail, idioma e moeda escolhidos, e a data e hora em que você aceitou
  estes documentos.
- **Senha:** guardada apenas de forma criptografada e irreversível. Nós não conseguimos ver a
  sua senha.
- **Dados financeiros que você digita:** receitas, despesas, contas a pagar, descrições e valores.
- **Dados técnicos básicos** necessários para manter você conectado durante o uso. Não usamos
  cookies de publicidade nem ferramentas de rastreamento.

**3. Para que usamos.** Para criar e manter a sua conta, confirmar o seu acesso, mostrar os seus
relatórios, prestar suporte, corrigir problemas e melhorar o sistema, e cumprir obrigações legais.
**Não vendemos os seus dados e não os usamos para publicidade.**

**4. Bases legais.** Execução do contrato e de procedimentos preliminares (art. 7º, V da LGPD),
consentimento, quando aplicável (art. 7º, I), cumprimento de obrigação legal (art. 7º, II) e
legítimo interesse para segurança e prevenção a fraudes (art. 7º, IX).

**5. Com quem compartilhamos.** Usamos provedores de infraestrutura que tratam os dados em nosso
nome: a hospedagem do aplicativo (Streamlit Community Cloud) e o banco de dados (Neon). Os
servidores podem estar fora do Brasil, inclusive nos Estados Unidos. Ao aceitar estes
documentos, você concorda com essa transferência internacional, necessária para prestar o
serviço. Também podemos compartilhar dados com autoridades, quando a lei exigir.

**6. Por quanto tempo guardamos.** Enquanto a sua conta estiver ativa. Depois de um pedido de
exclusão, apagamos os dados em até 30 dias, salvo se a lei exigir guardá-los por mais tempo.

**7. Seus direitos.** Você pode pedir, a qualquer momento: confirmação de que tratamos seus dados,
acesso, correção, anonimização, bloqueio ou eliminação, portabilidade, informação sobre com quem
compartilhamos e revogação do consentimento (art. 18 da LGPD). Basta falar com a gente pelos
contatos abaixo. Você também pode reclamar à Autoridade Nacional de Proteção de Dados (ANPD).

**8. Segurança.** Guardamos as senhas de forma criptografada, mantemos os dados de cada conta
separados dos das demais e usamos conexões protegidas (HTTPS). Nenhum sistema é totalmente
seguro. Se ocorrer um incidente que possa causar risco relevante, comunicaremos você e a ANPD,
conforme a lei.

**9. Crianças e adolescentes.** O serviço é destinado a maiores de 18 anos e a empresas.

**10. Mudanças.** Podemos atualizar esta política. Quando a mudança for relevante, avisaremos
dentro do sistema ou por e-mail.

**11. Contato e encarregado de dados.** {NOME_RESPONSAVEL} — e-mail {SUPORTE_EMAIL} — WhatsApp
{SUPORTE_WHATSAPP_TEXTO}.
"""


def termos_texto():
    return f"""
# Termos de Uso

*Última atualização: {DATA_ATUALIZACAO}*

**1. O serviço.** O FinanceControl permite registrar receitas, despesas e contas a pagar e
acompanhar relatórios financeiros do seu negócio.

**2. Versão piloto.** O sistema está em fase piloto. Ele pode ter erros, mudar e ficar
indisponível por períodos, e **não garantimos disponibilidade contínua nem cópias de segurança**.
Recomendamos baixar os seus relatórios em CSV com frequência.

**3. Sua conta.** Você declara ser maior de 18 anos e informar dados verdadeiros. Você é
responsável por manter a senha em sigilo e por tudo o que acontecer na sua conta. Avise-nos
imediatamente se suspeitar de acesso indevido.

**4. Uso permitido.** É proibido usar o sistema para fins ilegais, tentar acessar dados de outras
contas, atacar ou sobrecarregar o serviço, ou inserir dados pessoais de terceiros sem ter base
legal para isso.

**5. Seus dados.** Os dados financeiros que você insere continuam sendo seus. Nós os usamos apenas
para prestar o serviço, conforme a Política de Privacidade.

**6. Não é consultoria.** O sistema é uma ferramenta de organização e **não substitui contador**
nem constitui aconselhamento financeiro, contábil ou fiscal. Você é responsável pelas
informações que insere e pelas decisões que toma com elas.

**7. Preço.** Durante o piloto, o uso é gratuito. Se o serviço passar a ser pago, avisaremos com
antecedência e você poderá escolher continuar ou encerrar a conta.

**8. Encerramento.** Você pode pedir o encerramento da conta e a exclusão dos dados a qualquer
momento. Podemos suspender contas que violem estes termos.

**9. Limitação de responsabilidade.** Na extensão permitida pela lei, não respondemos por danos
indiretos, lucros cessantes ou perdas decorrentes de indisponibilidade, erros ou perda de dados,
sem prejuízo dos direitos do consumidor previstos em lei.

**10. Mudanças.** Podemos atualizar estes termos. Quando a mudança for relevante, avisaremos
dentro do sistema ou por e-mail.

**11. Lei e foro.** Estes termos seguem as leis do Brasil. Quando o usuário for consumidor, vale o
foro do seu domicílio; nos demais casos, o foro da comarca de {CIDADE_FORO}.

**12. Contato.** {SUPORTE_EMAIL} — WhatsApp {SUPORTE_WHATSAPP_TEXTO}.
"""