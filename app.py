import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import html as _html_escape_mod
import os
import db_engine
import database
import auth
import termo_piloto
import asaas_gateway
import ui_components
from ui_components import (
    render_cabecalho_pagina,
    instalar_tema_graficos_3d,
    render_termometro_3_caixinhas,
    render_alertas_termometro_503020,
    render_aviso_contas_vencendo_hoje,
    render_prompt_incluir_lembrete_nos_lancamentos,
)

@st.cache_data(show_spinner=False)
def _ler_imagem_b64_cache(caminho_arquivo: str) -> str:
    import base64
    if os.path.exists(caminho_arquivo):
        with open(caminho_arquivo, "rb") as _f_im:
            return base64.b64encode(_f_im.read()).decode("utf-8")
    return ""

from auth import (
    init_auth_db, verificar_credenciais, cadastrar_usuario, alterar_senha,
    TERMO_ACEITE_LGPD_TEXTO, listar_usuarios_cadastrados,
    gerar_html_email_boas_vindas, gerar_texto_whatsapp_boas_vindas,
    enviar_email_boas_vindas_smtp, obter_dados_usuario, usuario_precisa_assinar_termo,
    cadastrar_participante_piloto, registrar_assinatura_termo,
    obter_assinatura_usuario, listar_assinaturas_termo, atualizar_status_email_termo,
    solicitar_codigo_recuperacao, redefinir_senha_com_codigo,
    redefinir_senha_por_cpf_termo, admin_resetar_senha_usuario,
    obter_status_assinatura_usuario, registrar_pagamento_asaas,
    obter_ultimo_pagamento_pendente, listar_pagamentos_usuario,
    listar_todos_pagamentos_asaas, ativar_plano_por_pagamento,
    atualizar_status_pagamento_asaas, sincronizar_pagamentos_usuario_asaas,
    criar_sessao_persistente, validar_sessao_persistente, revogar_sessao_persistente,
    eh_usuario_admin, usuario_tem_acesso_ativo, excluir_conta_completa,
    exportar_dados_titular_lgpd, verificar_bloqueio_tentativas, TERMO_LGPD_VERSAO
)
from database import (
    init_db, adicionar_lancamento, excluir_lancamento, 
    carregar_lancamentos, obter_resumo_kpis, processar_e_importar_csv,
    SUBCATEGORIAS_DESPESAS, SUBCATEGORIAS_RECEITAS, TODAS_SUBCATEGORIAS,
    MAPA_SUBCATEGORIA_503020, inferir_subcategoria_icone,
    ICONES_SONHOS, listar_sonhos, criar_sonho, aportar_sonho, excluir_sonho,
    obter_config_comercial, salvar_config_comercial
)
from ai_scanner import extrair_dados_recibo_ia


# Inicializar Bancos
init_auth_db()
init_db()

st.set_page_config(
    page_title="EconomyContY • Inteligência Financeira",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilização Executiva Premium + Proteção Anti-Tradução do Navegador (Evita React NotFoundError removeChild)
import streamlit.components.v1 as _comp_nt_com
_comp_nt_com.html("""
<script>
try {
    const doc = window.parent.document;
    doc.documentElement.setAttribute("translate", "no");
    doc.documentElement.classList.add("notranslate");
    doc.documentElement.setAttribute("lang", "pt-BR");
    if (doc.body) {
        doc.body.setAttribute("translate", "no");
        doc.body.classList.add("notranslate");
    }
    if (!doc.querySelector('meta[name="google"]')) {
        const m = doc.createElement("meta");
        m.name = "google";
        m.content = "notranslate";
        doc.head.appendChild(m);
    }
} catch (e) {}
</script>
""", height=0)
st.html("""
<meta name="google" content="notranslate">
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

/* --- VARIÁVEIS OFICIAIS DO GUIA DE IDENTIDADE CROMÁTICA V1.0 --- */
:root {
    --verde-petroleo: #193035;       /* Fundo estrutural e institucional */
    --azul-petroleo: #0E3646;        /* Quadros técnicos e informativos */
    --azul-marinho: #16253D;         /* Rodapés e fundos especiais */
    --vinho-profundo: #4A1728;       /* Títulos expressivos e alertas estratégicos */
    --ameixa-elegante: #7D5768;      /* Apoio, subtítulos e ícones */
    --dourado-champagne: #C2A35C;    /* Ênfase: filetes, selos, números (5%) */
    --dourado-intenso: #B88A2D;      /* Destaques, hover e grafismos */
    --marfim: #F9F8F4;               /* Textos claros, respiro e composição */
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Ocultar ícone cinza de âncora (link) nos títulos do Streamlit */
[data-testid="stHeaderActionElements"], a.header-anchor {
    display: none !important;
}

/* Impede barra superior branca e botão Download invisível em celulares no modo claro */
header[data-testid="stHeader"] {
    background: rgba(10, 29, 36, 0.96) !important;
    border-bottom: 1px solid rgba(194, 163, 92, 0.18) !important;
}
header[data-testid="stHeader"] button,
header[data-testid="stHeader"] svg {
    color: #FFDE7A !important;
    fill: #FFDE7A !important;
}
[data-testid="stDownloadButton"] button,
[data-testid="stLinkButton"] a {
    background: linear-gradient(135deg, rgba(14, 54, 70, 0.95) 0%, rgba(9, 32, 42, 0.98) 100%) !important;
    color: #FFDE7A !important;
    border: 1.5px solid rgba(212, 175, 55, 0.65) !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.32) !important;
}
[data-testid="stDownloadButton"] button *,
[data-testid="stLinkButton"] a * {
    color: #FFDE7A !important;
}
[data-testid="stDownloadButton"] button:hover,
[data-testid="stLinkButton"] a:hover {
    background: linear-gradient(135deg, rgba(212, 175, 55, 0.28) 0%, rgba(14, 54, 70, 0.98) 100%) !important;
    border-color: #FFDE7A !important;
}
[data-testid="stDownloadButton"] button[kind="primary"],
[data-testid="stLinkButton"] a[kind="primary"] {
    background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 60%, #B88928 100%) !important;
    color: #041418 !important;
    border-color: #FFDE7A !important;
}
[data-testid="stDownloadButton"] button[kind="primary"] *,
[data-testid="stLinkButton"] a[kind="primary"] * {
    color: #041418 !important;
}

h1, h2, h3, .brand-title {
    font-family: 'Georgia', 'Playfair Display', serif !important;
    letter-spacing: 0.02em;
    text-transform: none !important;
    color: #FFFFFF !important;
    text-shadow: 0 2px 12px rgba(255, 216, 107, 0.22);
}

h4, h5, h6, .stMarkdown h4, .stMarkdown h5 {
    color: #FFDE7A !important;
    font-weight: 700 !important;
    text-shadow: 0 1px 3px rgba(0,0,0,0.8);
}

/* Fundo Executivo - Verde-Petróleo Profundo & Azul-Marinho */
.stApp {
    background: radial-gradient(circle at 85% 15%, #0E3646 0%, #193035 50%, #0F1D21 100%) !important;
    color: #F9F8F4 !important;
}

/* Sidebar Padronizada Estilo App Mobile (Verde-Petróleo Esmeralda & Menu Limpo) */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E3F37 0%, #16302B 55%, #102420 100%) !important;
    border-right: 1px solid rgba(194, 163, 92, 0.25) !important;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 1rem !important;
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.32rem !important;
}

/* Itens de Menu da Sidebar Estilo Drawer Mobile (1 Clique, alinhados à esquerda) */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: transparent !important;
    color: #F3F4F6 !important;
    border: none !important;
    border-left: 3px solid transparent !important;
    border-radius: 8px !important;
    padding: 9px 14px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
    box-shadow: none !important;
    letter-spacing: 0.01em !important;
    transition: all 0.18s ease !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] div[data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p {
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    color: #F3F4F6 !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255, 255, 255, 0.09) !important;
    border-left: 3px solid rgba(255, 222, 122, 0.65) !important;
    transform: translateX(2px) !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover p {
    color: #FFDE7A !important;
}

/* Item Ativo do Menu na Sidebar */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: rgba(212, 175, 55, 0.18) !important;
    color: #FFDE7A !important;
    border: 1px solid rgba(212, 175, 55, 0.35) !important;
    border-left: 4px solid #FFDE7A !important;
    border-radius: 8px !important;
    padding: 9px 14px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.22) !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] div[data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    color: #FFDE7A !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
}

/* Botão Popover (+ Lançamento Rápido) em Destaque Ouro Redondo/Pílula */
section[data-testid="stSidebar"] [data-testid="stPopover"] > div > button {
    background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 55%, #B88928 100%) !important;
    color: #041418 !important;
    font-weight: 800 !important;
    border: none !important;
    border-radius: 24px !important;
    padding: 9px 18px !important;
    box-shadow: 0 4px 14px rgba(212, 175, 55, 0.4) !important;
}
section[data-testid="stSidebar"] [data-testid="stPopover"] > div > button p {
    color: #041418 !important;
    font-weight: 800 !important;
}

/* Card de KPI */
.kpi-card {
    background: linear-gradient(135deg, rgba(25, 48, 53, 0.85) 0%, rgba(14, 54, 70, 0.9) 100%);
    border: 1px solid rgba(194, 163, 92, 0.3);
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(12px);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.kpi-card:hover {
    transform: translateY(-2px);
    border-color: #C2A35C;
    box-shadow: 0 12px 32px rgba(194, 163, 92, 0.15);
}
.kpi-label {
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #FFDE7A !important; /* Dourado Luminoso para legibilidade máxima */
    margin-bottom: 6px;
    text-shadow: 0 1px 3px rgba(0,0,0,0.8);
}
.kpi-val {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 1.65rem;
    font-weight: 800;
    color: #FFFFFF !important; /* Branco Puro para clareza máxima */
}

/* Cores de Destaque Oficiais */
.gold-text { color: #FFDE7A !important; }
.gold-intense { color: #E6CA65 !important; }
.green-text { color: #10B981 !important; }
.red-text { color: #EF4444 !important; }
.wine-text { color: #FFDE7A !important; }
.plum-text { color: #E2EEF0 !important; }

/* Botões Customizados - Dourado Champagne & Ouro Vibrante */
.stButton > button {
    background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 50%, #B88928 100%) !important;
    color: #041418 !important; /* Texto Escuro Executivo para Contraste Máximo */
    font-weight: 800 !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    transition: all 0.3s ease !important;
    letter-spacing: 0.03em !important;
    box-shadow: 0 4px 14px rgba(212, 175, 55, 0.35) !important;
}
.stButton > button:hover {
    box-shadow: 0 0 20px rgba(255, 222, 122, 0.6) !important;
    transform: scale(1.02) !important;
}

/* Botões Secundários (Atalhos de Navegação Rápida no Topo) */
.stButton > button[kind="secondary"] {
    background: rgba(14, 54, 70, 0.65) !important;
    color: #E2EEF0 !important;
    border: 1px solid rgba(194, 163, 92, 0.32) !important;
    border-radius: 8px !important;
    padding: 8px 12px !important;
    font-weight: 600 !important;
    box-shadow: none !important;
}
.stButton > button[kind="secondary"] p {
    color: #E2EEF0 !important;
    font-weight: 600 !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(194, 163, 92, 0.2) !important;
    border-color: #FFDE7A !important;
    color: #FFDE7A !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25) !important;
}
.stButton > button[kind="secondary"]:hover p {
    color: #FFDE7A !important;
}

/* Sobrescrita Específica para os Itens de Menu da Sidebar (Estilo Drawer Mobile da Referência) */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: transparent !important;
    color: #F3F4F6 !important;
    border: none !important;
    border-left: 3px solid transparent !important;
    border-radius: 8px !important;
    padding: 9px 14px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] div[data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p {
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    color: #F3F4F6 !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255, 255, 255, 0.09) !important;
    border-left: 3px solid rgba(255, 222, 122, 0.65) !important;
    transform: translateX(2px) !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover p {
    color: #FFDE7A !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: rgba(212, 175, 55, 0.18) !important;
    color: #FFDE7A !important;
    border: 1px solid rgba(212, 175, 55, 0.35) !important;
    border-left: 4px solid #FFDE7A !important;
    border-radius: 8px !important;
    padding: 9px 14px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.22) !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] div[data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    color: #FFDE7A !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
}

/* Abas de Navegação Globais */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1.5px solid rgba(212, 175, 55, 0.35) !important;
    background: rgba(4, 20, 24, 0.6) !important;
    border-radius: 10px 10px 0 0 !important;
    padding: 4px 6px !important;
}
.stTabs [data-baseweb="tab"] {
    padding: 10px 18px;
    border-radius: 8px 8px 0 0;
    transition: all 0.2s ease !important;
}
.stTabs [data-baseweb="tab"] p, 
.stTabs [data-baseweb="tab"] span {
    color: #B5D5DC !important; /* Prata Ciano Nítido */
    font-weight: 600 !important;
    font-size: 0.92rem !important;
}
.stTabs [data-baseweb="tab"]:hover p {
    color: #FFDE7A !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(212, 175, 55, 0.2) !important;
    border-bottom: 2.5px solid #FFDE7A !important;
}
.stTabs [aria-selected="true"] p, 
.stTabs [aria-selected="true"] span {
    color: #FFDE7A !important;
    font-weight: 800 !important;
}

/* Navegação da Barra Lateral (Sidebar) com Alto Contraste */
section[data-testid="stSidebar"] [data-testid="stRadio"] label,
section[data-testid="stSidebar"] [data-testid="stRadio"] label p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label span {
    color: #E2EEF0 !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    opacity: 1 !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover p {
    color: #FFDE7A !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] div[aria-checked="true"] + div p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] p {
    color: #FFDE7A !important;
    font-weight: 800 !important;
}

/* Rótulos de Formulários e Widgets Globais (Alto Contraste Ouro) */
.stSelectbox label, .stSelectbox label p,
.stMultiSelect label, .stMultiSelect label p,
.stDateInput label, .stDateInput label p,
.stNumberInput label, .stNumberInput label p,
.stTextInput label, .stTextInput label p,
.stTextArea label, .stTextArea label p,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] span {
    color: #FFDE7A !important;
    font-weight: 700 !important;
    font-size: 0.92rem !important;
    text-shadow: 0 1px 3px rgba(0,0,0,0.8) !important;
    opacity: 1 !important;
}

/* Rádio Buttons Internos das Páginas */
[data-testid="stRadio"] label p, 
[data-testid="stRadio"] label span {
    color: #F0F6F8 !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
}

/* Subtítulos e Textos Gerais Nítidos */
.stMarkdown p, .stMarkdown span {
    color: #E2EEF0;
}

/* Badges e Selos */
.brand-badge {
    background: rgba(212, 175, 55, 0.18);
    border: 1px solid rgba(212, 175, 55, 0.45);
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.76rem;
    color: #FFDE7A;
    font-weight: 700;
    display: inline-block;
}
</style>
""")

instalar_tema_graficos_3d()

COOKIE_SESSAO_COM = "ec_com_session"


def _ler_cookie_com() -> str:
    try:
        return str(st.context.cookies.get(COOKIE_SESSAO_COM, "") or "").strip()
    except Exception:
        return ""


def _gravar_cookie_com(valor: str, dias: int = 30):
    import streamlit.components.v1 as _comp_ck
    max_age = int(dias) * 86400 if valor else 0
    exp_extra = "" if valor else "; expires=Thu, 01 Jan 1970 00:00:00 GMT"
    nonce_ck = int(datetime.now().timestamp() * 1_000_000)
    _comp_ck.html(
        f"""<!-- ck:{nonce_ck} -->
        <script>
        try {{
            var isHttps = window.parent.location.protocol === "https:";
            var sec = isHttps ? "; Secure" : "";
            window.parent.document.cookie = "{COOKIE_SESSAO_COM}=" + encodeURIComponent("{valor}") + "; path=/; max-age={max_age}{exp_extra}; SameSite=Lax" + sec;
        }} catch(e) {{}}
        </script>""",
        height=0,
    )


# Gestão de Sessão do Usuário (com restauração automática segura via Cookie + Banco)
if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = False
    st.session_state.user_id = None
    st.session_state.nome_usuario = ""
    st.session_state.plano_usuario = "Gratuito"

if st.session_state.pop("_limpar_cookie_com", False):
    _gravar_cookie_com("", dias=0)
elif not st.session_state.usuario_logado:
    _tk_cookie = _ler_cookie_com()
    if _tk_cookie:
        _ok_s, _uid_s, _nome_s, _plano_s = validar_sessao_persistente(_tk_cookie)
        if _ok_s:
            try:
                _ok_sp, _msg_sp, _det_sp = sincronizar_pagamentos_usuario_asaas(_uid_s)
                if _ok_sp and _det_sp.get("plano"):
                    _plano_s = _det_sp["plano"]
                    st.session_state["toast_plano_ativado"] = _msg_sp
            except Exception:
                pass
            st.session_state.usuario_logado = True
            st.session_state.user_id = _uid_s
            st.session_state.nome_usuario = _nome_s
            st.session_state.plano_usuario = _plano_s
            st.session_state["_session_token_com"] = _tk_cookie
            if "nav_menu_comercial" not in st.session_state:
                st.session_state["nav_menu_comercial"] = "🌡️ Termômetro 50/30/20"

if st.session_state.usuario_logado and st.session_state.get("_pendente_cookie_com"):
    _tk_novo_com = st.session_state.pop("_pendente_cookie_com")
    _gravar_cookie_com(_tk_novo_com, dias=30)

# ==============================================================================
# TELA DE LOGIN & CADASTRO (MULTI-TENANT / COMERCIAL)
# ==============================================================================
if not st.session_state.usuario_logado:
    st.html("""
    <style>
    /* Fundo da Página em Esmeralda Profundo Executivo */
    .stApp {
        background: radial-gradient(circle at 75% 25%, #0B2B33 0%, #06191E 55%, #030F12 100%) !important;
    }
    .block-container {
        padding-top: max(1.5rem, calc((100vh - 660px) / 2)) !important;
        padding-bottom: 1.5rem !important;
        max-width: 1140px !important;
        margin: 0 auto !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2.2rem !important;
    }

    /* Rótulos dos Campos com Máxima Visibilidade (Ouro Imperial) */
    .stTextInput label, 
    .stTextInput label *, 
    [data-testid="stWidgetLabel"], 
    [data-testid="stWidgetLabel"] * {
        color: #FFDE7A !important;
        font-weight: 800 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.5px !important;
        text-shadow: 0 1px 4px rgba(0,0,0,0.9) !important;
        opacity: 1 !important;
    }

    /* Abas de Navegação (Opções: Entrar na Conta / Criar Nova Conta) */
    [data-baseweb="tab-list"] {
        background: rgba(3, 16, 20, 0.9) !important;
        border: 1.5px solid rgba(212, 175, 55, 0.45) !important;
        border-radius: 12px !important;
        padding: 6px !important;
        margin-bottom: 20px !important;
        gap: 8px !important;
    }
    [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(212, 175, 55, 0.25) !important;
        border-radius: 8px !important;
        padding: 10px 18px !important;
        transition: all 0.25s ease !important;
    }
    [data-baseweb="tab"] * {
        color: #E2EEF0 !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        opacity: 1 !important;
    }
    [data-baseweb="tab"]:hover {
        background: rgba(212, 175, 55, 0.2) !important;
    }
    [data-baseweb="tab"]:hover * {
        color: #FFF2C2 !important;
    }
    [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, rgba(212, 175, 55, 0.35) 0%, rgba(11, 48, 56, 0.9) 100%) !important;
        border: 1.5px solid #FFDE7A !important;
        border-bottom: 3px solid #FFDE7A !important;
        box-shadow: 0 4px 16px rgba(212, 175, 55, 0.35) !important;
    }
    [data-baseweb="tab"][aria-selected="true"] * {
        color: #FFFFFF !important;
        font-weight: 800 !important;
        text-shadow: 0 1px 4px rgba(0,0,0,0.8) !important;
    }

    /* Campos de Entrada (Harmonia Esmeralda e Borda Dourada Nítida) */
    [data-baseweb="input"], .stTextInput > div > div {
        background: rgba(5, 24, 30, 0.9) !important;
        border: 1.5px solid rgba(212, 175, 55, 0.45) !important;
        border-radius: 10px !important;
        transition: all 0.25s ease !important;
    }
    [data-baseweb="input"]:focus-within, .stTextInput > div > div:focus-within {
        border-color: #FFDE7A !important;
        box-shadow: 0 0 16px rgba(255, 222, 122, 0.5) !important;
        background: rgba(7, 34, 42, 0.98) !important;
    }
    .stTextInput input {
        background: transparent !important;
        border: none !important;
        color: #FFFFFF !important;
        font-size: 0.98rem !important;
        padding: 12px 14px !important;
        font-weight: 500 !important;
    }
    .stTextInput input::placeholder {
        color: rgba(200, 225, 230, 0.65) !important;
        opacity: 1 !important;
    }

    /* Botão Principal Ouro Nobre Vibrante */
    .stButton > button {
        background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 50%, #B88928 100%) !important;
        color: #041418 !important;
        font-weight: 800 !important;
        font-size: 0.98rem !important;
        letter-spacing: 1.2px !important;
        text-transform: uppercase !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 24px !important;
        box-shadow: 0 6px 20px rgba(212, 175, 55, 0.45) !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #FFF0B8 0%, #FFDE7A 50%, #C9972E 100%) !important;
        box-shadow: 0 8px 28px rgba(212, 175, 55, 0.65) !important;
        transform: translateY(-2px) !important;
    }
    </style>
    """)
    
    col_art, col_auth = st.columns([1, 1.15], gap="large")
    
    with col_art:
        poster_file = "manu_avatar.jpg" if os.path.exists("manu_avatar.jpg") else "logo_economyconty.jpg"
        poster_b64 = _ler_imagem_b64_cache(poster_file)
                
        if poster_b64:
            st.html(f"""
            <div class="notranslate" translate="no" style="display: flex; justify-content: center; align-items: center; height: 100%;">
                <img src="data:image/jpeg;base64,{poster_b64}" 
                     alt="Manu EconomyContY" 
                     style="max-height: 575px; width: auto; max-width: 100%; border-radius: 18px; border: 1.5px solid rgba(194, 163, 92, 0.45); box-shadow: 0 20px 48px rgba(0,0,0,0.6); object-fit: contain;" />
            </div>
            """)
        elif os.path.exists("logo_economyconty.jpg"):
            st.image("logo_economyconty.jpg", use_container_width=True)
            
    with col_auth:
        st.html("""
        <div class="notranslate" translate="no" style="margin-bottom: 16px;">
            <div style="display: inline-flex; align-items: center; gap: 6px; background: rgba(212, 175, 55, 0.18); border: 1px solid rgba(212, 175, 55, 0.45); border-radius: 20px; padding: 5px 14px; margin-bottom: 10px;">
                <span style="color: #ECC86A; font-size: 0.78rem; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase;">Portal Oficial • EconomyContY</span>
            </div>
            <div style="color: #FFFFFF; font-family: 'Cinzel', serif; font-size: 1.65rem; font-weight: 700; letter-spacing: 0.8px; line-height: 1.2; text-shadow: 0 2px 10px rgba(0,0,0,0.5);">
                Finanças & Consultoria
            </div>
            <div style="color: #B5D5DC; font-size: 0.88rem; margin-top: 5px; font-weight: 500;">
                Plataforma de Inteligência Contábil, 3 Caixinhas (50/30/20) & Gestão Patrimonial
            </div>
        </div>
        """)
        
        tab_login, tab_cadastro, tab_planos_login = st.tabs(["🔐 Entrar na Conta", "✨ Criar Conta (7 Dias Grátis)", "👑 Planos & Preços"])
        
        with tab_login:
            identificador = st.text_input("Usuário ou E-mail", key="login_user", placeholder="ex: seu.usuario ou seu@email.com")
            senha = st.text_input("Senha", type="password", key="login_pass", placeholder="••••••••")
            manter_conectado = st.checkbox(
                "🔐 Manter conectado neste dispositivo (usa cookie técnico de sessão — desmarque em dispositivos compartilhados)",
                value=True,
                key="chk_keep_logged_com",
            )
            
            if st.button("ACESSAR PLATAFORMA", use_container_width=True):
                if not identificador or not senha:
                    st.warning("Preencha todos os campos para entrar.")
                else:
                    sucesso, uid, nome, plano = verificar_credenciais(identificador, senha)
                    if sucesso:
                        try:
                            ok_sync_pg, msg_sync_pg, det_sync_pg = sincronizar_pagamentos_usuario_asaas(uid)
                            if ok_sync_pg and det_sync_pg.get("plano"):
                                plano = det_sync_pg["plano"]
                                st.session_state["toast_plano_ativado"] = msg_sync_pg
                        except Exception:
                            pass
                        if manter_conectado:
                            _tk_criado = criar_sessao_persistente(uid, dias_validade=30)
                            st.session_state["_session_token_com"] = _tk_criado
                            st.session_state["_pendente_cookie_com"] = _tk_criado
                        else:
                            st.session_state["_session_token_com"] = ""
                            st.session_state["_limpar_cookie_com"] = True
                        st.session_state.usuario_logado = True
                        st.session_state.user_id = uid
                        st.session_state.nome_usuario = nome
                        st.session_state.plano_usuario = plano
                        st.session_state["nav_menu_comercial"] = "🌡️ Termômetro 50/30/20"
                        st.rerun()
                    else:
                        _bloq_lg, _ = verificar_bloqueio_tentativas(identificador, eventos_falha=("login_falha",), janela_minutos=15, max_falhas=5)
                        if _bloq_lg:
                            st.error("⏳ Muitas tentativas incorretas seguidas. Por segurança, aguarde 15 minutos antes de tentar novamente ou use 'Esqueci minha senha'.")
                        else:
                            st.error("Credenciais inválidas. Verifique seu usuário e senha.")

            with st.expander("🔑 Esqueci minha senha (Redefinir acesso)", expanded=False):
                st.caption("Informe seu **usuário ou e-mail cadastrado** para receber um código de **6 dígitos** (válido por 15 minutos) e criar uma nova senha.")
                rec_ident = st.text_input("Usuário ou E-mail cadastrado:", value=identificador, placeholder="ex: seu.usuario ou seu@email.com", key="rec_email_ident")
                if st.button("📧 Enviar Código de 6 dígitos para meu E-mail", use_container_width=True, key="btn_enviar_cod_rec"):
                    cfg_rec = obter_config_comercial()
                    st_sec_r = None
                    try:
                        st_sec_r = st.secrets
                    except Exception:
                        st_sec_r = None
                    smtp_rec = termo_piloto.obter_credenciais_smtp_termos(cfg_banco=cfg_rec, st_secrets=st_sec_r)
                    ok_cod, msg_cod = solicitar_codigo_recuperacao(rec_ident, smtp_rec)
                    if ok_cod:
                        st.success(msg_cod)
                        st.session_state["rec_ident_ativo"] = rec_ident.strip()
                    else:
                        st.warning(msg_cod)

                st.markdown("<div style='margin: 8px 0; border-top: 1px solid rgba(255,255,255,0.12);'></div>", unsafe_allow_html=True)
                rec_cod_in = st.text_input("Código de 6 dígitos recebido no e-mail:", placeholder="Ex: 482913", key="rec_cod_6")
                rec_n1, rec_n2 = st.columns(2)
                with rec_n1:
                    rec_nova_s = st.text_input("Nova Senha (mín. 6 dígitos):", type="password", key="rec_nova_s1")
                with rec_n2:
                    rec_conf_s = st.text_input("Confirmar Nova Senha:", type="password", key="rec_nova_s2")
                if st.button("🔓 REDEFINIR MINHA SENHA AGORA", type="primary", use_container_width=True, key="btn_confirmar_cod_rec"):
                    ident_alvo = rec_ident.strip() or st.session_state.get("rec_ident_ativo", "")
                    if rec_nova_s != rec_conf_s:
                        st.error("⚠️ A confirmação da senha não confere.")
                    else:
                        ok_red, msg_red = redefinir_senha_com_codigo(ident_alvo, rec_cod_in, rec_nova_s)
                        if ok_red:
                            st.success(msg_red)
                        else:
                            st.error(msg_red)
                        
            with st.expander("📜 Consultar Termos de Uso e Aviso de Privacidade (LGPD)", expanded=False):
                st.markdown(TERMO_ACEITE_LGPD_TEXTO)

            st.html("""
            <div class="notranslate" translate="no" style="text-align: center; margin-top: 14px; font-size: 0.74rem; color: #9CA3AF;">
                <span style="color: #C2A35C; font-weight: 700; letter-spacing: 0.5px;">EconomyContY</span> • Inteligência Contábil & Gestão Financeira<br>
                <span style="font-size: 0.70rem; color: #6B7280;">© Todos os direitos reservados • Emanuela Freires</span>
            </div>
            """)
            
        with tab_cadastro:
            st.info("🛡️ **Garantia Incondicional de 7 Dias (CDC Art. 49):** Crie sua conta, escolha seu plano e comece hoje — se não gostar, devolvemos 100% do seu dinheiro em até 7 dias!")
            novo_nome = st.text_input("Seu Nome Completo", key="cad_nome", placeholder="Ex: João da Silva")
            novo_user = st.text_input("Escolha um Nome de Usuário", key="cad_user", placeholder="Ex: joao.silva")
            novo_email = st.text_input("Seu E-mail", key="cad_email", placeholder="Ex: joao@email.com")
            nova_senha = st.text_input("Crie uma Senha (mín. 6 dígitos; recomendamos 8+ com letras e números)", type="password", key="cad_pass", placeholder="••••••••")
            
            with st.expander(f"📜 Ler Termos de Uso, LGPD e Política de Cancelamento & Reembolso (Versão {TERMO_LGPD_VERSAO})", expanded=False):
                st.markdown(TERMO_ACEITE_LGPD_TEXTO)
                
            declaro_18 = st.checkbox(
                "✅ Declaro ter 18 anos ou mais (ou ser legalmente emancipado(a)).",
                value=False,
                key="cad_maior_18"
            )
            aceite_lgpd = st.checkbox(
                "✅ Li e concordo expressamente com os Termos de Uso, Privacidade (LGPD) e Política de Cancelamento e Reembolso (7 dias) do EconomyContY.",
                value=False,
                key="cad_aceite_lgpd"
            )
            
            if st.button("CRIAR MINHA CONTA", use_container_width=True):
                if not novo_nome or not novo_user or not nova_senha:
                    st.warning("Preencha nome, usuário e senha para cadastrar.")
                elif not declaro_18:
                    st.warning("⚠️ O EconomyContY é exclusivo para maiores de 18 anos. Marque a caixa de declaração de maioridade para continuar.")
                elif not aceite_lgpd:
                    st.warning("⚠️ Para criar sua conta, é obrigatório ler e marcar expressamente o aceite dos Termos de Uso, Privacidade (LGPD) e Política de Cancelamento & Reembolso.")
                else:
                    ok, msg, uid = cadastrar_usuario(
                        novo_user,
                        novo_nome,
                        novo_email,
                        nova_senha,
                        aceitou_termos=aceite_lgpd,
                        maior_18=declaro_18,
                    )
                    if ok:
                        st.success(msg)
                        html_bv_novo = gerar_html_email_boas_vindas(
                            nome_participante=novo_nome,
                            usuario_login=novo_user.strip().lower(),
                            email_destino=novo_email
                        )
                        st.download_button(
                            label=f"📩 Baixar Meu Cartão/E-mail de Boas-Vindas ({novo_nome.split()[0]})",
                            data=html_bv_novo.encode("utf-8"),
                            file_name=f"boas_vindas_{novo_user.strip().lower()}.html",
                            mime="text/html",
                            use_container_width=True,
                            key="dl_bv_cadastro"
                        )
                    else:
                        st.error(msg)

        with tab_planos_login:
            from database import obter_config_comercial as _obter_cfg_login
            _cfg_l = _obter_cfg_login()
            _wpp_num_l = "".join(c for c in _cfg_l.get("whatsapp_comercial", "") if c.isdigit()) or "5561996104437"
            if _wpp_num_l == "5562999999999":
                _wpp_num_l = "5561996104437"
            _url_mensal_l = _cfg_l.get("link_checkout_mensal") or f"https://wa.me/{_wpp_num_l}?text=Ol%C3%A1%20Emanuela!%20Quero%20assinar%20o%20Plano%20Mensal%20do%20EconomyContY"
            _url_anual_l = _cfg_l.get("link_checkout_anual") or f"https://wa.me/{_wpp_num_l}?text=Ol%C3%A1%20Emanuela!%20Quero%20garantir%20a%20Oferta%20de%20Lan%C3%A7amento%20Anual%20({(_cfg_l['preco_anual_por'])})%20do%20EconomyContY"
            _url_vip_l = _cfg_l.get("link_checkout_vip") or f"https://wa.me/{_wpp_num_l}?text=Ol%C3%A1%20Emanuela!%20Quero%20o%20Plano%20VIP%20(App%20%2B%20Consultoria%20Financeira%20e%20IRPF)"

            st.markdown(f"""
            <div class="notranslate" translate="no" style="display:flex; flex-direction:column; gap:10px; margin-top:4px;">
                <div style="background: rgba(14, 54, 70, 0.70); border: 1px solid rgba(255,255,255,0.16); border-left: 4px solid #38BDF8; border-radius: 12px; padding: 11px 14px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:800; color:#FFFFFF; font-size:0.95rem;">📅 1. Plano App Mensal</span>
                        <span style="font-weight:800; color:#38BDF8; font-size:1.05rem;">{_cfg_l['preco_mensal']}/mês</span>
                    </div>
                    <div style="font-size:0.78rem; color:#CBD5E1; margin-top:3px;">
                        Acesso completo às 3 Caixinhas 50/30/20, Scanner IA, Faturas, Lembretes e Patrimônio (sem fidelidade).
                    </div>
                </div>
                <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.22) 0%, rgba(14, 54, 70, 0.90) 100%); border: 2px solid #10B981; border-radius: 12px; padding: 12px 14px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:800; color:#FFFFFF; font-size:0.98rem;">🔥 2. Plano App Anual (Oferta Lançamento)</span>
                        <span style="background:#10B981; color:#041418; font-weight:800; font-size:0.68rem; padding:2px 8px; border-radius:999px;">MAIS ESCOLHIDO</span>
                    </div>
                    <div style="margin-top:4px;">
                        <span style="text-decoration:line-through; color:#94A3B8; font-size:0.80rem;">De {_cfg_l['preco_anual_de']}</span>
                        <span style="font-weight:900; color:#FFDE7A; font-size:1.20rem; margin-left:6px;">Por {_cfg_l['preco_anual_por']}/ano</span>
                        <span style="color:#E2EEF0; font-size:0.76rem;"> ({_cfg_l['parcela_anual']})</span>
                    </div>
                    <div style="font-size:0.78rem; color:#E2EEF0; margin-top:3px;">
                        App completo o ano inteiro + <b>Simulador de IRPF (Saúde/Educação/INSS)</b> + Consultora IA Manu.
                    </div>
                </div>
                <div style="background: linear-gradient(135deg, rgba(212, 175, 55, 0.22) 0%, rgba(14, 54, 70, 0.92) 100%); border: 2px solid #D4AF37; border-radius: 12px; padding: 12px 14px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:800; color:#FFDE7A; font-size:0.98rem;">👑 3. VIP: App Anual + Consultoria & IRPF</span>
                        <span style="background:#D4AF37; color:#041418; font-weight:800; font-size:0.68rem; padding:2px 8px; border-radius:999px;">COM MENTORIA</span>
                    </div>
                    <div style="margin-top:4px;">
                        <span style="text-decoration:line-through; color:#94A3B8; font-size:0.80rem;">De {_cfg_l['preco_vip_de']}</span>
                        <span style="font-weight:900; color:#FFFFFF; font-size:1.20rem; margin-left:6px;">Por {_cfg_l['preco_vip_por']}/ano</span>
                        <span style="color:#FFDE7A; font-size:0.76rem;"> ({_cfg_l['parcela_vip']})</span>
                    </div>
                    <div style="font-size:0.78rem; color:#E2EEF0; margin-top:3px;">
                        1 Ano de App + <b>Setup Assistido de Extratos/Faturas</b> + <b>Sessão de Diagnóstico Financeiro 50/30/20 & Planejamento IRPF com Emanuela Freires</b>.
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
            cp_l1, cp_l2 = st.columns(2)
            with cp_l1:
                st.link_button(f"🔥 Assinar Anual ({_cfg_l['preco_anual_por']})", _url_anual_l, use_container_width=True, type="primary")
            with cp_l2:
                st.link_button(f"👑 Quero VIP + Consultoria", _url_vip_l, use_container_width=True)
            st.link_button(f"📅 Assinar Plano Mensal ({_cfg_l['preco_mensal']}/mês)", _url_mensal_l, use_container_width=True)
                        
    st.stop()

# ==============================================================================
# ÁREA LOGADA DO USUÁRIO
# ==============================================================================
user_id = st.session_state.user_id
nome_usuario = st.session_state.nome_usuario
_cache_usr = st.session_state.get("_cache_dados_usr")
if not _cache_usr or _cache_usr.get("id") != user_id:
    _cache_usr = obter_dados_usuario(user_id) or {"id": user_id, "usuario": "", "email": "", "nome": nome_usuario, "exige_termo_piloto": 0, "termo_piloto_assinado": 1}
    st.session_state["_cache_dados_usr"] = _cache_usr
_dados_usr_atual = _cache_usr

# ------------------------------------------------------------------------------
# GATE DE ASSINATURA ELETRÔNICA DO TERMO DO TESTE PILOTO (SEM PRECISAR DE GOV.BR)
# ------------------------------------------------------------------------------
if st.session_state.get("termo_recem_assinado_info"):
    _info_rec = st.session_state["termo_recem_assinado_info"]
    st.markdown(f"""
    <div style="max-width: 820px; margin: 18px auto 14px auto; background: linear-gradient(135deg, rgba(16, 185, 129, 0.22) 0%, rgba(14, 54, 70, 0.96) 100%); border: 2px solid #10B981; border-radius: 18px; padding: 26px 28px; box-shadow: 0 16px 38px rgba(0,0,0,0.45);">
        <div style="font-size: 0.78rem; color: #34D399; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase;">
            ✅ ASSINATURA ELETRÔNICA CONFIRMADA • ECONOMYCONTY
        </div>
        <h2 style="margin: 6px 0 8px 0; color: #FFFFFF; font-size: 1.7rem;">
            Obrigada, {_info_rec['nome_assinante']}! Seu acesso ao Teste Piloto está liberado!
        </h2>
        <p style="color: #E2EEF0; font-size: 0.92rem; line-height: 1.55; margin-bottom: 12px;">
            Seu <b>Termo de Participação e Uso — Teste Piloto EconomyContY</b> foi assinado eletronicamente e registrado com validade jurídica (<b>Protocolo:</b> <code>{_info_rec['protocolo']}</code> • <b>Data/Hora:</b> {_info_rec['assinado_em']}).
        </p>
        <div style="background: rgba(0,0,0,0.28); border-radius: 10px; padding: 10px 14px; font-size: 0.82rem; color: #FFDE7A;">
            📧 <b>Envio do Documento:</b> {_info_rec['email_msg']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    c_ok1, c_ok2, c_ok3 = st.columns([0.6, 1.4, 1.4])
    with c_ok2:
        st.download_button(
            label="📥 Baixar Minha Cópia do Termo Assinado (PDF)",
            data=_info_rec["pdf_bytes"],
            file_name=_info_rec["nome_arquivo"],
            mime="application/pdf",
            use_container_width=True,
            key="btn_dl_termo_recem_assinado"
        )
    with c_ok3:
        if st.button("🚀 ENTRAR NO ECONOMYCONTY AGORA", type="primary", use_container_width=True, key="btn_entrar_pos_termo"):
            st.session_state.pop("termo_recem_assinado_info", None)
            st.session_state.pop("_cache_dados_usr", None)
            st.session_state["nav_menu_comercial"] = "✍️ Lançamentos"
            st.rerun()
    st.stop()

_precisa_termo_agora = bool(_dados_usr_atual.get("exige_termo_piloto") == 1 and _dados_usr_atual.get("termo_piloto_assinado") == 0)
if _precisa_termo_agora:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #112D30 0%, #0A2229 100%); border: 1.5px solid #C2A35C; border-radius: 16px; padding: 22px 26px; margin-bottom: 16px; box-shadow: 0 12px 30px rgba(0,0,0,0.4);">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <div style="font-size: 0.76rem; color: #C2A35C; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase;">
                    ECONOMY CONTY • ASSINATURA ELETRÔNICA NO APLICATIVO (SEM GOV.BR)
                </div>
                <h1 style="margin: 4px 0 0 0; font-size: 1.65rem; font-weight: 800; color: #FFFFFF;">
                    📜 {termo_piloto.TITULO_TERMO_PILOTO}
                </h1>
            </div>
            <span style="background: rgba(16,185,129,0.20); border: 1px solid #10B981; color: #34D399; padding: 5px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 700;">
                👤 Participante: {nome_usuario}
            </span>
        </div>
        <div style="margin-top: 10px; font-size: 0.88rem; color: #D7E6E9;">
            Olá, <b>{_html_escape_mod.escape(str(nome_usuario.split()[0] if nome_usuario else ''))}</b>! Para facilitar sua participação, <b>você não precisa assinar pelo GOV.BR</b>. Basta ler o termo abaixo, marcar o aceite e confirmar sua assinatura eletrônica aqui mesmo — o PDF assinado é gerado automaticamente e enviado para a equipe da <b>Emanuela Freires</b>.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Renderiza todas as 9 cláusulas em cartão Marfim legível (usando st.html para nunca virar bloco de código Markdown)
    partes_clausulas = []
    for tit_cl, txt_cl in termo_piloto.SECOES_TERMO_PILOTO:
        partes_clausulas.append(
            f'<div style="margin-bottom: 12px;">'
            f'<div style="font-weight: 800; color: #112D30; font-size: 0.92rem; margin-bottom: 3px;">{tit_cl}</div>'
            f'<div style="color: #1F2F33; font-size: 0.87rem; line-height: 1.52; text-align: justify;">{txt_cl}</div>'
            f'</div>'
        )
    html_clausulas = "".join(partes_clausulas)

    st.html(
        f'<div style="background: #F7F4ED; border: 2px solid #C2A35C; border-radius: 14px; padding: 24px 28px; margin-bottom: 18px; max-height: 440px; overflow-y: auto; box-shadow: 0 8px 24px rgba(0,0,0,0.25); font-family: Plus Jakarta Sans, Segoe UI, Arial, sans-serif;">'
        f'<div style="font-size: 1.08rem; font-weight: 900; color: #112D30; border-bottom: 2px solid #C2A35C; padding-bottom: 8px; margin-bottom: 14px;">'
        f'{termo_piloto.TITULO_TERMO_PILOTO}'
        f'</div>'
        f'{html_clausulas}'
        f'<div style="margin-top: 14px; padding-top: 10px; border-top: 1px solid #D5CEBE; font-size: 0.78rem; color: #52676C;">'
        f'Emanuela Freires • EconomyContY • Termo resumido (1 página) • Validade jurídica: MP nº 2.200-2/2001 e Lei nº 14.063/2020.'
        f'</div>'
        f'</div>'
    )

    st.markdown("### ✍️ Assinatura Eletrônica do Participante")
    with st.form("form_assinatura_termo_piloto"):
        chk_gravacao = st.checkbox(
            f"🎥 [Seção 3.1 — Opcional] {termo_piloto.TEXTO_AUTORIZACAO_GRAVACAO}",
            value=True,
            help="Você pode marcar ou desmarcar esta opção sem qualquer prejuízo à sua participação ou à consultoria."
        )
        chk_aceite_piloto = st.checkbox(
            f"✅ [Obrigatório] {termo_piloto.TEXTO_ACEITE_OBRIGATORIO}",
            value=False
        )

        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        col_as1, col_as2, col_as3 = st.columns([1.4, 1.0, 1.2])
        with col_as1:
            nome_ass_in = st.text_input("Nome Completo do Participante *", value=nome_usuario)
        with col_as2:
            cpf_ass_in = st.text_input("CPF (para constar no documento) *", placeholder="Ex: 000.000.000-00")
        with col_as3:
            email_ass_in = st.text_input(
                "Seu E-mail (receber cópia do PDF)",
                value=_dados_usr_atual.get("email", ""),
                placeholder="seuemail@exemplo.com"
            )

        assinatura_digitada = st.text_input(
            "✍️ Assinatura Eletrônica (digite seu nome completo abaixo para assinar) *",
            placeholder=f"Digite: {nome_usuario}"
        )

        col_btn_ass1, col_btn_ass2 = st.columns([2.2, 0.8])
        with col_btn_ass1:
            submit_assinar = st.form_submit_button("✍️ ASSINAR TERMO ELETRONICAMENTE E LIBERAR MEU ACESSO", type="primary", use_container_width=True)
        with col_btn_ass2:
            submit_sair = st.form_submit_button("🚪 Sair da Conta", use_container_width=True)

        if submit_sair:
            _tk_sair_t = st.session_state.pop("_session_token_com", "") or _ler_cookie_com()
            if _tk_sair_t:
                revogar_sessao_persistente(_tk_sair_t)
            st.session_state["_limpar_cookie_com"] = True
            st.session_state.usuario_logado = False
            st.session_state.user_id = None
            st.session_state.nome_usuario = ""
            st.rerun()

        if submit_assinar:
            cpf_limpo = "".join(c for c in cpf_ass_in if c.isdigit())
            if not chk_aceite_piloto:
                st.error("⚠️ Para prosseguir, marque a caixa obrigatória de ACEITE do Termo de Participação e Uso.")
            elif len(nome_ass_in.strip()) < 5:
                st.error("⚠️ Informe seu nome completo.")
            elif len(cpf_limpo) != 11:
                st.error("⚠️ Informe um CPF válido com 11 dígitos (somente números ou no formato 000.000.000-00).")
            elif len(assinatura_digitada.strip()) < 4:
                st.error("⚠️ Digite seu nome no campo 'Assinatura Eletrônica' para confirmar a assinatura.")
            else:
                cpf_formatado = f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:]}"
                agora_dt = datetime.now()
                agora_iso = agora_dt.strftime("%Y-%m-%d %H:%M:%S")
                agora_br = agora_dt.strftime("%d/%m/%Y %H:%M:%S")
                prot_termo, hash_termo = termo_piloto.gerar_protocolo_e_hash(
                    nome_assinante=nome_ass_in.strip(),
                    usuario=_dados_usr_atual.get("usuario", ""),
                    cpf=cpf_formatado,
                    email_participante=email_ass_in.strip(),
                    autoriza_gravacao=chk_gravacao,
                    assinado_em_iso=agora_iso,
                )
                pdf_bytes = termo_piloto.gerar_pdf_termo_assinado(
                    nome_assinante=nome_ass_in.strip(),
                    usuario=_dados_usr_atual.get("usuario", ""),
                    cpf=cpf_formatado,
                    email_participante=email_ass_in.strip(),
                    autoriza_gravacao=chk_gravacao,
                    protocolo=prot_termo,
                    hash_sha256=hash_termo,
                    assinado_em_dt=agora_dt,
                    base_dir=os.path.dirname(os.path.abspath(__file__)),
                )

                # Envia automaticamente o PDF assinado para o e-mail da Emanuela (e cópia ao participante)
                cfg_smtp_bd = obter_config_comercial()
                st_sec_obj = None
                try:
                    st_sec_obj = st.secrets
                except Exception:
                    st_sec_obj = None
                smtp_cfg = termo_piloto.obter_credenciais_smtp_termos(cfg_banco=cfg_smtp_bd, st_secrets=st_sec_obj)
                enviado_ok, msg_email_env = termo_piloto.enviar_termo_assinado_email(
                    pdf_bytes=pdf_bytes,
                    nome_assinante=nome_ass_in.strip(),
                    usuario=_dados_usr_atual.get("usuario", ""),
                    cpf=cpf_formatado,
                    email_participante=email_ass_in.strip(),
                    autoriza_gravacao=chk_gravacao,
                    protocolo=prot_termo,
                    hash_sha256=hash_termo,
                    assinado_em_str=agora_br,
                    smtp_cfg=smtp_cfg,
                )

                registrar_assinatura_termo(
                    user_id=user_id,
                    usuario=_dados_usr_atual.get("usuario", ""),
                    nome_assinante=nome_ass_in.strip(),
                    cpf=cpf_formatado,
                    email_participante=email_ass_in.strip(),
                    autoriza_gravacao=chk_gravacao,
                    protocolo=prot_termo,
                    hash_sha256=hash_termo,
                    assinado_em=agora_iso,
                    pdf_bytes=pdf_bytes,
                    email_enviado=enviado_ok,
                    email_status=msg_email_env,
                )

                nome_arq_limpo = "".join(c if c.isalnum() else "_" for c in nome_ass_in.strip()).strip("_")[:40] or "participante"
                st.session_state["termo_recem_assinado_info"] = {
                    "nome_assinante": nome_ass_in.strip(),
                    "protocolo": prot_termo,
                    "assinado_em": agora_br,
                    "pdf_bytes": pdf_bytes,
                    "nome_arquivo": f"Termo_Piloto_EconomyContY_{nome_arq_limpo}_{prot_termo}.pdf",
                    "email_msg": msg_email_env if enviado_ok else "Documento assinado e arquivado com sucesso na plataforma da Emanuela Freires (você já pode baixar sua cópia em PDF abaixo).",
                }
                st.session_state.pop("_cache_dados_usr", None)
                st.rerun()

    st.stop()

# Barra Lateral Estilo App Mobile (Referência de Mercado: Perfil + Saldo no Topo + Menu 1 Clique)
if "nav_menu_comercial" not in st.session_state:
    st.session_state["nav_menu_comercial"] = "🌡️ Termômetro 50/30/20"
if "nav_redirect_menu" in st.session_state and st.session_state["nav_redirect_menu"]:
    st.session_state["nav_menu_comercial"] = st.session_state.pop("nav_redirect_menu")

# Calcula o Saldo da Sidebar em 1 única consulta SQL agregada ultrarrápida
try:
    _saldo_atual_sb = float(database.obter_saldo_rapido_sidebar(user_id, ano=2026))
except Exception:
    _saldo_atual_sb = 0.0

_saldo_sb_fmt = f"R$ {_saldo_atual_sb:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
if _saldo_sb_fmt.endswith(",00"):
    _saldo_sb_curto = _saldo_sb_fmt[:-3]
else:
    _saldo_sb_curto = _saldo_sb_fmt

manu_face_b64 = _ler_imagem_b64_cache("manu_face.png")

with st.sidebar:
    if manu_face_b64:
        avatar_html = f'<img src="data:image/png;base64,{manu_face_b64}" style="width: 54px; height: 54px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.35); object-fit: cover; margin-right: 14px; box-shadow: 0 2px 10px rgba(0,0,0,0.3);" />'
    else:
        avatar_html = '<div style="width: 54px; height: 54px; border-radius: 50%; background: #C2A35C; color: #193035; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 1.1rem; margin-right: 14px;">EC</div>'
        
    st.markdown(f"""
    <div class="notranslate" translate="no" style="padding: 6px 4px 16px 4px; margin-bottom: 10px; border-bottom: 1px solid rgba(255, 255, 255, 0.15); display: flex; align-items: center;">
        {avatar_html}
        <div style="overflow: hidden;">
            <div style="font-weight: 600; font-size: 1.12rem; color: #FFFFFF; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{_html_escape_mod.escape(str(nome_usuario or ''))}</div>
            <div style="font-size: 0.94rem; color: #E2EEF0; margin-top: 3px; font-weight: 500;">Saldo: <b style="color: #FFDE7A;">{_saldo_sb_curto}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)

    # --- MENU EM BLOCOS COLORIDOS HARMÔNICOS (PALETA EXECUTIVA ECONOMYCONTY) ---
    BLOCOS_MENU_COM = [
        {
            "id": "guia",
            "titulo": "PRIMEIROS PASSOS",
            "cor": "#38BDF8",
            "bg_bloco": "rgba(56, 189, 248, 0.09)",
            "borda_bloco": "rgba(56, 189, 248, 0.32)",
            "bg_btn": "rgba(12, 44, 62, 0.62)",
            "bg_ativo": "rgba(56, 189, 248, 0.28)",
            "itens": [
                ("📖  Guia: Como Usar o App", "📖 Guia de Como Usar"),
                ("💬  Central de Dúvidas", "💬 Central de Dúvidas"),
            ],
        },
        {
            "id": "metas",
            "titulo": "ORGANIZAÇÃO & METAS",
            "cor": "#C084FC",
            "bg_bloco": "rgba(168, 85, 247, 0.10)",
            "borda_bloco": "rgba(192, 132, 252, 0.34)",
            "bg_btn": "rgba(38, 22, 58, 0.58)",
            "bg_ativo": "rgba(168, 85, 247, 0.30)",
            "itens": [
                ("📝  Lembretes & Anotações", "📝 Lembretes & Anotações"),
                ("🎯  Planejando o Futuro", "🎯 Sonhos & Caixinhas"),
            ],
        },
        {
            "id": "dia",
            "titulo": "DIA A DIA FINANCEIRO",
            "cor": "#34D399",
            "bg_bloco": "rgba(16, 185, 129, 0.10)",
            "borda_bloco": "rgba(52, 211, 153, 0.34)",
            "bg_btn": "rgba(9, 44, 38, 0.62)",
            "bg_ativo": "rgba(16, 185, 129, 0.28)",
            "itens": [
                ("✍️  Lançamentos", "✍️ Lançamentos"),
                ("📸  Scanner de Cupom (IA)", "📸 Scanner de Cupom"),
                ("✏️  Editar Lançamentos", "📊 Extrato e Alertas"),
                ("📂  Importar Extrato Bancário", "📂 Importar CSV"),
                ("💳  Controle Cartão de Crédito", "💳 Faturas de Cartão"),
            ],
        },
        {
            "id": "visao",
            "titulo": "VISÃO & PATRIMÔNIO",
            "cor": "#F0C75E",
            "bg_bloco": "rgba(212, 175, 55, 0.11)",
            "borda_bloco": "rgba(240, 199, 94, 0.38)",
            "bg_btn": "rgba(44, 38, 16, 0.56)",
            "bg_ativo": "rgba(212, 175, 55, 0.30)",
            "itens": [
                ("🌡️  Termômetro 50/30/20", "🌡️ Termômetro 50/30/20"),
                ("🪙  Painel & Gráficos", "🏠 Painel Principal"),
                ("📊  Meu Patrimônio", "💼 Meu Patrimônio"),
            ],
        },
        {
            "id": "conta",
            "titulo": "CONTA & PLANOS",
            "cor": "#F472B6",
            "bg_bloco": "rgba(190, 60, 120, 0.11)",
            "borda_bloco": "rgba(244, 114, 182, 0.34)",
            "bg_btn": "rgba(54, 18, 38, 0.58)",
            "bg_ativo": "rgba(219, 39, 119, 0.28)",
            "itens": [
                ("👑  Planos & Consultoria VIP", "👑 Planos & Consultoria"),
                ("⚙️  Configurações", "⚙️ Minha Conta"),
            ],
        },
    ]

    _css_blocos_com = ["<style>"]
    for _bl in BLOCOS_MENU_COM:
        _k = f"bloco_menu_com_{_bl['id']}"
        _css_blocos_com.append(f"""
        section[data-testid="stSidebar"] .st-key-{_k} {{
            background: {_bl['bg_bloco']} !important;
            border: 1px solid {_bl['borda_bloco']} !important;
            border-left: 4px solid {_bl['cor']} !important;
            border-radius: 13px !important;
            padding: 8px 8px 6px 8px !important;
            margin-bottom: 10px !important;
            gap: 4px !important;
        }}
        section[data-testid="stSidebar"] .st-key-{_k} .stButton > button[kind="secondary"] {{
            background: {_bl['bg_btn']} !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-left: 3px solid {_bl['cor']} !important;
            border-radius: 9px !important;
            padding: 8px 12px !important;
            margin: 1px 0 !important;
        }}
        section[data-testid="stSidebar"] .st-key-{_k} .stButton > button[kind="secondary"]:hover {{
            background: {_bl['bg_ativo']} !important;
            border-color: {_bl['cor']} !important;
            transform: translateX(2px) !important;
        }}
        section[data-testid="stSidebar"] .st-key-{_k} .stButton > button[kind="primary"] {{
            background: {_bl['bg_ativo']} !important;
            border: 1.5px solid {_bl['cor']} !important;
            border-left: 5px solid {_bl['cor']} !important;
            border-radius: 9px !important;
            padding: 8px 12px !important;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28) !important;
        }}
        section[data-testid="stSidebar"] .st-key-{_k} .stButton > button[kind="primary"] p {{
            color: #FFFFFF !important;
            font-weight: 800 !important;
        }}
        """)
    _css_blocos_com.append("</style>")
    st.html("".join(_css_blocos_com))

    menu_atual = st.session_state.get("nav_menu_comercial", "🌡️ Termômetro 50/30/20")
    for _bl in BLOCOS_MENU_COM:
        with st.container(key=f"bloco_menu_com_{_bl['id']}"):
            st.html(
                f'<div class="notranslate" translate="no" style="font-size: 0.68rem; font-weight: 800; '
                f'letter-spacing: 1.1px; color: {_bl["cor"]}; text-transform: uppercase; '
                f'padding: 1px 4px 3px 4px; display: flex; align-items: center; gap: 6px;">'
                f'<span style="width: 7px; height: 7px; border-radius: 50%; background: {_bl["cor"]}; display: inline-block;"></span>'
                f'{_bl["titulo"]}</div>'
            )
            for rotulo_visivel, chave_destino in _bl["itens"]:
                ativo = (menu_atual == chave_destino)
                if st.button(
                    rotulo_visivel,
                    key=f"btn_nav_sb_{chave_destino}",
                    use_container_width=True,
                    type="primary" if ativo else "secondary"
                ):
                    st.session_state["nav_menu_comercial"] = chave_destino
                    if chave_destino == "✍️ Lançamentos":
                        st.session_state["cx_modo_formulario"] = False
                        st.session_state["cx_aba_natureza"] = "RENDA"
                        st.session_state["cx_caixinha_aberta"] = None
                    st.session_state["_acao_sidebar_com"] = ("recolher", int(datetime.now().timestamp() * 1_000_000))
                    st.rerun()

    st.markdown("<div style='margin: 8px 0; border-top: 1px solid rgba(255,255,255,0.12);'></div>", unsafe_allow_html=True)

    # --- AÇÕES RÁPIDAS DO MENU (COMPARTILHAR / AVALIAR / CONTATO - IGUAL À REFERÊNCIA) ---
    if "painel_util_sb" not in st.session_state:
        st.session_state["painel_util_sb"] = None

    if st.button("🔗  Compartilhar com amigos", key="btn_sb_share", use_container_width=True, type="secondary"):
        st.session_state["painel_util_sb"] = None if st.session_state["painel_util_sb"] == "share" else "share"
        st.rerun()
    if st.session_state["painel_util_sb"] == "share":
        st.code(
            "👑 Conheça o EconomyContY • Inteligência Financeira & Patrimonial!\n"
            "Acesse e teste gratuitamente: https://economyconty.streamlit.app",
            language="markdown"
        )

    if st.button("⭐  Avalie o aplicativo", key="btn_sb_rate", use_container_width=True, type="secondary"):
        st.session_state["painel_util_sb"] = None if st.session_state["painel_util_sb"] == "rate" else "rate"
        st.rerun()
    if st.session_state["painel_util_sb"] == "rate":
        nota_app = st.select_slider("Sua nota:", options=["⭐", "⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐⭐⭐"], value="⭐⭐⭐⭐⭐", key="sl_rate_sb")
        if st.button("Enviar Avaliação", key="btn_send_rate_sb", use_container_width=True, type="primary"):
            st.toast(f"💛 Obrigado pela avaliação {nota_app}!")
            st.session_state["painel_util_sb"] = None
            st.rerun()

    if st.button("✉️  Entre em contato com a equipe", key="btn_sb_contact", use_container_width=True, type="secondary"):
        st.session_state["painel_util_sb"] = None if st.session_state["painel_util_sb"] == "contact" else "contact"
        st.rerun()
    if st.session_state["painel_util_sb"] == "contact":
        from urllib.parse import quote as _url_quote_sb
        _cfg_sb_wpp = obter_config_comercial()
        _num_wpp_sb = "".join(ch for ch in str(_cfg_sb_wpp.get("whatsapp_comercial") or "5561996104437") if ch.isdigit())
        if _num_wpp_sb and not _num_wpp_sb.startswith("55") and len(_num_wpp_sb) in (10, 11):
            _num_wpp_sb = "55" + _num_wpp_sb
        _msg_wpp_sb = f"Olá! Sou {st.session_state.get('nome_usuario', '')} e tenho uma dúvida sobre o EconomyContY.".strip()
        _url_wpp_sb = f"https://wa.me/{_num_wpp_sb or '5561996104437'}?text={_url_quote_sb(_msg_wpp_sb)}"
        st.link_button("📲 WhatsApp (61) 99610-4437", _url_wpp_sb, use_container_width=True, type="primary")
        if st.button("💬 Central de Dúvidas", key="btn_sb_ir_central_duv", use_container_width=True):
            st.session_state["nav_menu_comercial"] = "💬 Central de Dúvidas"
            st.session_state["_acao_sidebar_com"] = ("recolher", int(datetime.now().timestamp() * 1_000_000))
            st.rerun()

    if st.button("🚪  Sair da Conta", key="btn_sb_logout", use_container_width=True, type="secondary"):
        _tk_sair = st.session_state.pop("_session_token_com", "") or _ler_cookie_com()
        if _tk_sair:
            revogar_sessao_persistente(_tk_sair)
        st.session_state["_limpar_cookie_com"] = True
        st.session_state.usuario_logado = False
        st.session_state.user_id = None
        st.session_state.nome_usuario = ""
        st.rerun()

    agora_sync_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    st.markdown(f"""
    <div class="notranslate" translate="no" style="margin-top: 18px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.1); display: flex; align-items: center; justify-content: space-between; font-size: 0.78rem; color: #B5D5DC;">
        <span>🔄 {agora_sync_str}</span>
        <span style="color: #C2A35C; font-weight: 700;">EconomyContY</span>
    </div>
    """, unsafe_allow_html=True)

menu = st.session_state.get("nav_menu_comercial", "🌡️ Termômetro 50/30/20")
user_id = st.session_state.user_id
nome_usuario = st.session_state.nome_usuario

# --- BARRA SUPERIOR MINIMALISTA: BOTÃO VOLTAR PARA O MENU + PÁGINA ATUAL ---
st.html("""
<style>
.st-key-btn_voltar_menu_topo_com button {
    border-radius: 12px !important;
    padding: 8px 16px !important;
    min-height: 40px !important;
    font-size: 0.90rem !important;
    font-weight: 800 !important;
    background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 60%, #B88928 100%) !important;
    color: #041418 !important;
    border: 1px solid #FFDE7A !important;
    box-shadow: 0 4px 14px rgba(212, 175, 55, 0.35) !important;
    transition: transform 0.14s ease, box-shadow 0.14s ease !important;
}
.st-key-btn_voltar_menu_topo_com button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 18px rgba(212, 175, 55, 0.50) !important;
}
@media (max-width: 768px) {
    .main .block-container {
        padding-top: 2.2rem !important;
        padding-left: 0.75rem !important;
        padding-right: 0.75rem !important;
    }
}
</style>
""")

col_btn_menu_com, _ = st.columns([1.2, 2.8], vertical_alignment="center")
with col_btn_menu_com:
    if st.button("☰ Voltar para o Menu", key="btn_voltar_menu_topo_com", use_container_width=True):
        st.session_state["_acao_sidebar_com"] = ("abrir", int(datetime.now().timestamp() * 1_000_000))
        st.rerun()

# Controle automático da Sidebar (Recolher ao escolher opção do menu / Abrir ao clicar em Voltar para o Menu) + Auto-Scroll
_acao_sb_com = st.session_state.pop("_acao_sidebar_com", None)
_menu_mudou_com = (st.session_state.get("_ultimo_menu_com") != menu)
if _menu_mudou_com:
    st.session_state["_ultimo_menu_com"] = menu

if _acao_sb_com or _menu_mudou_com:
    _modo_sb_com = _acao_sb_com[0] if _acao_sb_com else "scroll"
    _nonce_sb_com = _acao_sb_com[1] if _acao_sb_com else int(datetime.now().timestamp() * 1_000_000)
    import streamlit.components.v1 as _comp_scroll
    _comp_scroll.html(
        f"""<!-- nonce: {_nonce_sb_com} -->
        <script>
        (function() {{
            var modo = "{_modo_sb_com}";
            var clicou = false;
            function clicarEl(el) {{
                if (!el) return false;
                var btn = (el.tagName === "BUTTON") ? el : el.querySelector("button");
                if (btn) {{ btn.click(); return true; }}
                el.click();
                return true;
            }}
            function rolarTopo(doc) {{
                try {{
                    var mainEl = doc.querySelector('section.main') || doc.querySelector('[data-testid="stAppViewContainer"]');
                    if (mainEl) mainEl.scrollTo({{top: 0, behavior: 'instant'}});
                    window.parent.scrollTo({{top: 0, behavior: 'instant'}});
                }} catch(e) {{}}
            }}
            function executar() {{
                if (clicou) return;
                try {{
                    var doc = window.parent.document;
                    if (modo === "recolher" || modo === "scroll") {{
                        rolarTopo(doc);
                    }}
                    if (modo === "recolher") {{
                        var btnCol = doc.querySelector('[data-testid="stSidebarCollapseButton"] button')
                            || doc.querySelector('button[aria-label="Collapse sidebar"]')
                            || doc.querySelector('[data-testid="stSidebarCollapseButton"]');
                        if (btnCol && clicarEl(btnCol)) {{
                            clicou = true;
                        }}
                    }} else if (modo === "abrir") {{
                        var btnExp = doc.querySelector('[data-testid="stExpandSidebarButton"]')
                            || doc.querySelector('button[aria-label="Expand sidebar"]')
                            || doc.querySelector('[data-testid="collapsedControl"] button')
                            || doc.querySelector('[data-testid="stSidebarCollapsedControl"] button');
                        if (btnExp && clicarEl(btnExp)) {{
                            clicou = true;
                        }}
                    }}
                }} catch(e) {{}}
            }}
            [0, 100, 250, 500].forEach(function(ms) {{
                setTimeout(executar, ms);
            }});
        }})();
        </script>""",
        height=0
    )

# Verificação de Validade de Trial / Assinatura Comercial (Paywall Suave Asaas)
_acesso_usr = usuario_tem_acesso_ativo(user_id)
if _acesso_usr.get("plano"):
    st.session_state.plano_usuario = _acesso_usr["plano"]

if _acesso_usr["liberado"] and _acesso_usr.get("em_trial"):
    _d_rest_t = _acesso_usr.get("dias_restantes")
    _txt_dias_t = f"restam **{_d_rest_t} dia(s)**" if (_d_rest_t is not None and _d_rest_t > 0) else "**último dia grátis!**"
    c_tr_msg, c_tr_btn = st.columns([3.0, 1.0], vertical_alignment="center")
    with c_tr_msg:
        st.info(f"🎁 **Período de Avaliação Grátis (7 dias):** {_txt_dias_t} (até `{_acesso_usr.get('plano_expira_em', '')}`). Garanta o **Plano Anual por R$ 97,00** e mantenha seu controle o ano inteiro!")
    with c_tr_btn:
        if st.button("👑 Assinar Agora", key="btn_trial_banner_go", type="primary", use_container_width=True):
            st.session_state["nav_menu_comercial"] = "👑 Planos & Consultoria"
            st.rerun()

if not _acesso_usr["liberado"] and ("Planos" not in menu and "Consultoria" not in menu and "Minha Conta" not in menu and "Central de Dúvidas" not in menu):
    _titulo_pw = (
        "Bem-vindo(a)! Escolha seu plano para liberar seu acesso"
        if _acesso_usr["motivo"] == "aguardando_assinatura"
        else ("Seu período de avaliação terminou!" if _acesso_usr["motivo"] == "trial_expirado" else "Sua assinatura do EconomyContY venceu!")
    )
    _desc_pw = (
        "Escolha o plano ideal (Pix ou Cartão pelo Asaas) e o seu acesso completo é liberado <b>automaticamente na hora</b>.<br>"
        "🛡️ <b>Garantia Incondicional de 7 Dias (CDC Art. 49):</b> não gostou, cancelamento e reembolso de <b>100%</b> sem burocracia!"
        if _acesso_usr["motivo"] == "aguardando_assinatura"
        else "Fique tranquilo(a): <b>todos os seus lançamentos, metas e patrimônio continuam 100% salvos e protegidos</b>.<br>Escolha seu plano abaixo (Pix ou Cartão pelo Asaas) e o seu acesso volta a ser liberado <b>automaticamente na hora</b>!"
    )
    st.html(f"""
    <div style="background: linear-gradient(145deg, rgba(16, 62, 78, 0.94), rgba(8, 28, 38, 0.98)); border: 2px solid #FFD86B; border-radius: 18px; padding: 26px 24px; margin: 12px 0 18px 0; text-align: center; box-shadow: 0 16px 38px rgba(0,0,0,0.45);">
        <div style="font-size: 2.2rem; margin-bottom: 6px;">👑</div>
        <div style="font-size: 1.45rem; font-weight: 800; color: #FFFFFF; margin-bottom: 6px;">
            {_titulo_pw}
        </div>
        <div style="font-size: 0.94rem; color: #DCEEF2; max-width: 640px; margin: 0 auto; line-height: 1.55;">
            {_desc_pw}
        </div>
    </div>
    """)
    c_pw1, c_pw2 = st.columns(2)
    with c_pw1:
        if st.button("🔥 VER PLANOS E LIBERAR MEU ACESSO AGORA", key="btn_paywall_ir_planos", type="primary", use_container_width=True):
            st.session_state["nav_menu_comercial"] = "👑 Planos & Consultoria"
            st.rerun()
    with c_pw2:
        if st.button("🔄 Já paguei — Sincronizar meu plano agora", key="btn_paywall_sync", use_container_width=True):
            ok_pw, msg_pw, det_pw = sincronizar_pagamentos_usuario_asaas(user_id)
            if ok_pw:
                st.session_state.plano_usuario = det_pw.get("plano", st.session_state.plano_usuario)
                st.session_state["toast_plano_ativado"] = msg_pw
                st.rerun()
            else:
                st.warning("Ainda não encontramos um pagamento confirmado. Clique em 'Ver Planos' para concluir no Pix ou Cartão.")
    st.stop()

# Notificação persistente de evolução de Sonho / Caixinha quando houver aporte recente
if st.session_state.get("alerta_aporte_sonho"):
    info_s = st.session_state.pop("alerta_aporte_sonho")
    if info_s["pct_falta"] <= 0:
        st.balloons()
        st.success(
            f"🏆 **PARABÉNS! SONHO 100% REALIZADO!** Com a aplicação de **R$ {info_s['valor_aporte']:,.2f}**, "
            f"sua Caixinha **{info_s['titulo']}** chegou a **R$ {info_s['novo_valor']:,.2f}** (Meta: R$ {info_s['valor_alvo']:,.2f})! **Falta 0,0%!**"
        )
    else:
        st.info(
            f"🎯 **Sinalizador de Sonho ({info_s['titulo']}):** Aplicação de **R$ {info_s['valor_aporte']:,.2f}** registrada na caixinha! "
            f"Saldo acumulado: **R$ {info_s['novo_valor']:,.2f}** ({info_s['pct_atingido']:.1f}% concluído) • "
            f"⏳ **Falta {info_s['pct_falta']:.1f}% (R$ {info_s['valor_falta']:,.2f}) para atingir seu sonho!**"
        )

# ------------------------------------------------------------------------------
# AVISO AUTOMÁTICO DE CONTAS VENCENDO HOJE + PERGUNTA DE INCLUSÃO NOS LANÇAMENTOS
# ------------------------------------------------------------------------------
def _enfileirar_lembrete_pago_com(id_a, desc_a, val_a, obs_a=""):
    fila = list(st.session_state.get("_lemb_recem_pagos_com") or [])
    if not any(int(x.get("id", -1)) == int(id_a) for x in fila):
        fila.append({"id": int(id_a), "descricao": str(desc_a), "valor": float(val_a or 0.0), "observacao": str(obs_a or "")})
        st.session_state["_lemb_recem_pagos_com"] = fila

try:
    _info_contas_hoje_com = database.obter_contas_vencendo_hoje(user_id)
    def _baixa_hoje_com(it_h):
        database.atualizar_status_anotacao(user_id, int(it_h["id"]), "Pago")
        _enfileirar_lembrete_pago_com(it_h["id"], it_h["descricao"], it_h.get("valor", 0.0), it_h.get("observacao", ""))
    render_aviso_contas_vencendo_hoje(
        info_hoje=_info_contas_hoje_com,
        nav_state_key="nav_menu_comercial",
        menu_atual=menu,
        key_prefix=f"aviso_hoje_com_{user_id}",
        on_dar_baixa_todas=_baixa_hoje_com,
    )
except Exception:
    pass

render_prompt_incluir_lembrete_nos_lancamentos(
    queue_key="_lemb_recem_pagos_com",
    subcategorias_despesas=SUBCATEGORIAS_DESPESAS,
    mapa_503020=MAPA_SUBCATEGORIA_503020,
    fn_inferir_subcat=inferir_subcategoria_icone,
    fn_salvar_lancamento=lambda descricao, valor, data_iso, categoria_503020, subcategoria, banco, protocolo, dedutivel: adicionar_lancamento(
        user_id=user_id,
        tipo="Despesa",
        descricao=descricao,
        valor=valor,
        data_vencimento=data_iso,
        categoria=categoria_503020,
        subcategoria=subcategoria,
        conta=banco,
        status="Pago",
        dedutivel=dedutivel,
        tributavel=0,
        origem="Lembretes",
        protocolo=protocolo,
        data_pagamento=data_iso,
    ),
    key_prefix=f"promp_lemb_com_{user_id}",
    fn_buscar_regra=lambda d, v: database.buscar_regra_aprendida(user_id, d, v),
)

# ------------------------------------------------------------------------------
# ROTEAMENTO EXECUTIVO MULTI-TENANT (ECONOMYCONTY COMERCIAL)
# ------------------------------------------------------------------------------
if "Termômetro" in menu:
    _nomes_meses_t = {
        1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
        5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
        9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
    }
    _mes_hoje_t = date.today().month
    _ano_hoje_t = date.today().year
    _anos_op_t = list(range(2024, max(_ano_hoje_t + 2, 2028)))
    _opcoes_mes_t = ["Acumulado do Ano"] + [f"{m:02d} — {_nomes_meses_t[m]}" for m in range(1, 13)]

    if "termo_home_mes_sel" not in st.session_state:
        st.session_state["termo_home_mes_sel"] = f"{_mes_hoje_t:02d} — {_nomes_meses_t[_mes_hoje_t]}"
    if "termo_home_ano_sel" not in st.session_state:
        st.session_state["termo_home_ano_sel"] = _ano_hoje_t if _ano_hoje_t in _anos_op_t else _anos_op_t[-1]

    c_tf1, c_tf2, c_tf3 = st.columns([1.6, 0.9, 1.0], vertical_alignment="bottom")
    with c_tf1:
        _mes_sel_rot = st.selectbox(
            "📅 Período do Termômetro:",
            _opcoes_mes_t,
            key="termo_home_mes_sel",
        )
    with c_tf2:
        _ano_sel_t = st.selectbox(
            "📆 Ano:",
            _anos_op_t,
            key="termo_home_ano_sel",
        )
    with c_tf3:
        _som_termo_ativo = st.toggle("🔊 Alertas sonoros", value=True, key="termo_home_som_ativo")

    _mes_int_t = None if _mes_sel_rot == "Acumulado do Ano" else int(_mes_sel_rot.split(" — ")[0])
    _periodo_rot_t = f"Acumulado de {_ano_sel_t}" if _mes_int_t is None else f"{_nomes_meses_t[_mes_int_t]} / {_ano_sel_t}"

    _res_termo = database.obter_resumo_termometro_503020(user_id=user_id, ano=int(_ano_sel_t), mes=_mes_int_t)
    _renda_ref_t = 0.0
    if _mes_int_t is not None:
        try:
            _renda_ref_t = float(database.obter_renda_mensal_usuario(user_id) or 0.0)
        except Exception:
            _renda_ref_t = 0.0
        if _renda_ref_t <= 0 and _res_termo["total_entradas"] > 0:
            _renda_ref_t = _res_termo["total_entradas"]
    elif _res_termo["total_entradas"] > 0:
        _renda_ref_t = _res_termo["total_entradas"]

    render_alertas_termometro_503020(
        necessidades=_res_termo["necessidades"],
        desejos=_res_termo["desejos"],
        investimentos=_res_termo["investimentos"],
        total_despesas=_res_termo["total_despesas"],
        periodo_chave=f"com_{_ano_sel_t}_{_mes_int_t}",
        som_ativo=_som_termo_ativo,
        permitir_baloes=True,
        key_prefix="termo_com",
    )

    def _revisar_caixinha_termometro_com(cat_503020_alvo: str):
        if _mes_int_t is None:
            dt_ini_t = date(int(_ano_sel_t), 1, 1)
            dt_fim_t = date(int(_ano_sel_t), 12, 31)
        else:
            dt_ini_t = date(int(_ano_sel_t), int(_mes_int_t), 1)
            dt_fim_t = (pd.Timestamp(int(_ano_sel_t), int(_mes_int_t), 1) + pd.offsets.MonthEnd(1)).date()
        st.session_state["filtro_extrato_base"] = "Data do Pagamento"
        st.session_state["filtro_extrato_preset"] = "Personalizado (Calendário)"
        st.session_state["filtro_extrato_custom_range"] = (dt_ini_t, dt_fim_t)
        st.session_state["filtro_extrato_status"] = "Todos"
        st.session_state["filtro_extrato_tipo"] = "Despesa"
        st.session_state["filtro_extrato_subcat"] = "Todas as Categorias"
        st.session_state["filtro_extrato_banco"] = "Todos"
        st.session_state["filtro_extrato_busca"] = cat_503020_alvo
        st.session_state["modo_tabela_extrato"] = "✏️ Tabela Editável (Reclassificar Categorias)"
        st.session_state["atalho_grafico_ativo"] = f"Termômetro: {cat_503020_alvo} ({_periodo_rot_t})"
        st.session_state["nav_menu_comercial"] = "📊 Extrato e Alertas"
        st.rerun()

    _logo_termo_b64 = _ler_imagem_b64_cache("logo_economyconty.jpg")
    render_termometro_3_caixinhas(
        necessidades=_res_termo["necessidades"],
        desejos=_res_termo["desejos"],
        investimentos=_res_termo["investimentos"],
        total_despesas=_res_termo["total_despesas"],
        periodo_rotulo=_periodo_rot_t,
        logo_b64=_logo_termo_b64,
        renda_referencia=_renda_ref_t,
        mostrar_cabecalho_marca=True,
        on_revisar_categoria=_revisar_caixinha_termometro_com,
        key_prefix="ec_th_com",
    )

    if _mes_int_t is not None and _res_termo["total_despesas"] <= 0:
        _res_ano_chk = database.obter_resumo_termometro_503020(user_id=user_id, ano=int(_ano_sel_t), mes=None)
        if _res_ano_chk["total_despesas"] > 0:
            if st.button(f"📊 Ver Termômetro Acumulado de {_ano_sel_t}", key="btn_termo_ver_ano", use_container_width=True):
                st.session_state["termo_home_mes_sel"] = "Acumulado do Ano"
                st.rerun()

    st.markdown("<div style='height:4px;'></div>", unsafe_allow_html=True)
    ca_t1, ca_t2, ca_t3, ca_t4 = st.columns(4)
    with ca_t1:
        if st.button("✍️ Lançamentos", key="btn_home_ir_lanc", type="primary", use_container_width=True):
            st.session_state["cx_modo_formulario"] = False
            st.session_state["cx_aba_natureza"] = "RENDA"
            st.session_state["nav_menu_comercial"] = "✍️ Lançamentos"
            st.rerun()
    with ca_t2:
        if st.button("📸 Scanner de Cupom (IA)", key="btn_home_ir_scan", use_container_width=True):
            st.session_state["nav_menu_comercial"] = "📸 Scanner de Cupom"
            st.rerun()
    with ca_t3:
        if st.button("📂 Importar Extrato Bancário", key="btn_home_ir_csv", use_container_width=True):
            st.session_state["nav_menu_comercial"] = "📂 Importar CSV"
            st.rerun()
    with ca_t4:
        if st.button("🪙 Painel & Gráficos", key="btn_home_ir_painel", use_container_width=True):
            st.session_state["nav_menu_comercial"] = "🏠 Painel Principal"
            st.rerun()

elif "Painel Principal" in menu:
    import modules.painel as _m_painel
    _m_painel.render_painel_principal(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Scanner" in menu:
    import modules.lancamentos as _m_lanc
    _m_lanc.render_lancamentos(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64, aba_foco="scanner")

elif "Importar CSV" in menu:
    import modules.lancamentos as _m_lanc
    _m_lanc.render_lancamentos(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64, aba_foco="csv")

elif "Lançamentos" in menu:
    import modules.lancamentos as _m_lanc
    _m_lanc.render_lancamentos(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Extrato" in menu:
    import modules.extrato as _m_ext
    _m_ext.render_extrato(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Fatura" in menu:
    import modules.faturas as _m_fat
    _m_fat.render_faturas(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Patrimônio" in menu:
    import modules.patrimonio as _m_pat
    _m_pat.render_patrimonio(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Sonhos" in menu:
    import modules.sonhos as _m_son
    _m_son.render_sonhos(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Lembretes" in menu or "Anotações" in menu:
    import database as _db_lemb
    render_cabecalho_pagina(
        icone="📝",
        titulo="Bloco de Anotações & Lembretes de Contas",
        subtitulo="Anote suas despesas e datas de vencimento para nunca esquecer de pagar nenhuma conta • <b>Independente do Extrato e do Saldo</b>",
        tag="AGENDA PESSOAL DE VENCIMENTOS",
        cor_destaque="#34D399",
    )

    st.markdown("""
    <div style="background: rgba(16, 185, 129, 0.10); border: 1px solid rgba(16, 185, 129, 0.35); border-left: 4px solid #10B981; border-radius: 10px; padding: 10px 16px; margin-bottom: 18px; font-size: 0.84rem; color: #E2EEF0;">
        🔒 <b>Bloco 100% Independente:</b> Tudo o que você anotar aqui funciona como sua agenda pessoal de vencimentos e rascunhos. <b>Não altera o seu Saldo nem os gráficos do Painel Principal.</b>
    </div>
    """, unsafe_allow_html=True)

    def _extrair_dia_venc_c(val_raw, padrao=10) -> int:
        try:
            s = str(val_raw).strip()
            if s.isdigit():
                return max(1, min(31, int(s)))
            if "-" in s or "/" in s:
                return max(1, min(31, int(pd.to_datetime(s).day)))
            return max(1, min(31, int(float(s))))
        except Exception:
            return padrao

    # --- DIRECIONADOR DE MÊS / COMPETÊNCIA (PRESERVA HISTÓRICO MÊS A MÊS) ---
    _nomes_mes_lc = {
        1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
        5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
        9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
    }
    _hoje_dt_c = date.today()
    hoje_dia_c = _hoje_dt_c.day
    if "lemb_com_mes" not in st.session_state:
        st.session_state["lemb_com_mes"] = _hoje_dt_c.month
    if "lemb_com_ano" not in st.session_state:
        st.session_state["lemb_com_ano"] = _hoje_dt_c.year

    def _lemb_com_ir_anterior():
        _m_cur, _a_cur = int(st.session_state["lemb_com_mes"]), int(st.session_state["lemb_com_ano"])
        if _m_cur == 1:
            st.session_state["lemb_com_mes"], st.session_state["lemb_com_ano"] = 12, max(2024, _a_cur - 1)
        else:
            st.session_state["lemb_com_mes"] = _m_cur - 1

    def _lemb_com_ir_proximo():
        _m_cur, _a_cur = int(st.session_state["lemb_com_mes"]), int(st.session_state["lemb_com_ano"])
        if _m_cur == 12:
            st.session_state["lemb_com_mes"], st.session_state["lemb_com_ano"] = 1, _a_cur + 1
        else:
            st.session_state["lemb_com_mes"] = _m_cur + 1

    cn_prev, cn_mes, cn_ano, cn_next, cn_sync = st.columns([0.85, 1.35, 0.85, 0.85, 1.55], vertical_alignment="bottom")
    with cn_prev:
        st.button("⬅️ Anterior", key="btn_lemb_com_prev", use_container_width=True, on_click=_lemb_com_ir_anterior)
    with cn_mes:
        _mes_lemb_c = st.selectbox(
            "📅 Mês de Referência:",
            list(range(1, 13)),
            format_func=lambda m: f"{m:02d} — {_nomes_mes_lc[m]}",
            key="lemb_com_mes",
        )
    with cn_ano:
        _anos_lemb_c = list(range(2024, max(_hoje_dt_c.year + 3, 2029)))
        if int(st.session_state["lemb_com_ano"]) not in _anos_lemb_c:
            st.session_state["lemb_com_ano"] = _hoje_dt_c.year
        _ano_lemb_c = st.selectbox("📆 Ano:", _anos_lemb_c, key="lemb_com_ano")
    with cn_next:
        st.button("Próximo ➡️", key="btn_lemb_com_next", use_container_width=True, on_click=_lemb_com_ir_proximo)

    _mes_ref_sel_c = f"{int(_ano_lemb_c):04d}-{int(_mes_lemb_c):02d}"
    _mes_ref_hoje_c = _hoje_dt_c.strftime("%Y-%m")

    # Ao navegar para um mês novo (atual ou futuro) ainda vazio, replica automaticamente as contas fixas mensais sem apagar o histórico anterior
    if _mes_ref_sel_c >= _mes_ref_hoje_c:
        _copiados_auto_c = _db_lemb.copiar_recorrentes_para_mes(user_id, _mes_ref_sel_c, apenas_se_vazio=True)
        if _copiados_auto_c > 0:
            st.toast(f"🔁 {_copiados_auto_c} conta(s) fixa(s) mensal(is) carregada(s) para {_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c}!", icon="📅")

    with cn_sync:
        if st.button("🔁 Trazer Contas Mensais", key="btn_lemb_com_sync_rec", use_container_width=True, help="Copia para este mês as contas marcadas como 'Mensal?' do mês anterior que ainda não estejam aqui."):
            _n_cop_c = _db_lemb.copiar_recorrentes_para_mes(user_id, _mes_ref_sel_c, apenas_se_vazio=False)
            if _n_cop_c > 0:
                st.toast(f"✅ {_n_cop_c} conta(s) mensal(is) copiada(s) para {_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c}!")
                st.rerun()
            else:
                st.info("Todas as contas fixas mensais do mês anterior já estão presentes neste mês.")

    if _mes_ref_sel_c == _mes_ref_hoje_c:
        _tag_comp_c = f"📍 Mês Atual: {_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c}"
        _cor_comp_c = "#10B981"
    elif _mes_ref_sel_c < _mes_ref_hoje_c:
        _tag_comp_c = f"🗂️ Histórico Preservado: {_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c}"
        _cor_comp_c = "#38BDF8"
    else:
        _tag_comp_c = f"🗓️ Planejamento Futuro: {_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c}"
        _cor_comp_c = "#F0C75E"
    st.html(
        f'<div style="display:inline-block; background: rgba(14,54,70,0.7); border:1px solid {_cor_comp_c}; '
        f'color:{_cor_comp_c}; border-radius:999px; padding:4px 14px; font-size:0.80rem; font-weight:800; margin: 4px 0 10px 0;">'
        f'{_tag_comp_c} • Os dados de outros meses permanecem 100% salvos</div>'
    )

    df_anot_c = _db_lemb.listar_anotacoes_vencimentos(user_id, mes_ref=_mes_ref_sel_c)
    if not df_anot_c.empty:
        df_anot_c["dia_num"] = df_anot_c["data_vencimento"].apply(lambda x: _extrair_dia_venc_c(x, hoje_dia_c))
        df_anot_c["ordem_status"] = df_anot_c["status_lembrete"].apply(lambda s: 0 if str(s) == "Pendente" else 1)
        df_anot_c = df_anot_c.sort_values(["ordem_status", "dia_num", "id"], ascending=[True, True, False]).reset_index(drop=True)

    qtd_urg_c, val_urg_c = 0, 0.0
    qtd_p7_c, val_p7_c = 0, 0.0
    qtd_pend_c, val_pend_c = 0, 0.0
    qtd_pg_c = 0

    if not df_anot_c.empty:
        for _, r_ac in df_anot_c.iterrows():
            st_lc = str(r_ac.get("status_lembrete", "Pendente"))
            v_ec = float(r_ac.get("valor_estimado") or 0.0)
            dia_vc = int(r_ac.get("dia_num", hoje_dia_c))
            if _mes_ref_sel_c < _mes_ref_hoje_c:
                dias_rc = -1
            elif _mes_ref_sel_c > _mes_ref_hoje_c:
                dias_rc = 30
            else:
                dias_rc = dia_vc - hoje_dia_c
            if st_lc == "Pendente":
                qtd_pend_c += 1
                val_pend_c += v_ec
                if dias_rc <= 0:
                    qtd_urg_c += 1
                    val_urg_c += v_ec
                elif 0 < dias_rc <= 7:
                    qtd_p7_c += 1
                    val_p7_c += v_ec
            else:
                qtd_pg_c += 1

    kc1, kc2, kc3, kc4 = st.columns(4)
    with kc1:
        st.metric("🚨 Vencem Hoje / Atrasadas", f"{qtd_urg_c} conta(s)", delta=f"R$ {val_urg_c:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), delta_color="inverse" if qtd_urg_c > 0 else "off")
    with kc2:
        st.metric("⏳ Vencem nos Próximos 7 Dias", f"{qtd_p7_c} conta(s)", delta=f"R$ {val_p7_c:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), delta_color="off")
    with kc3:
        st.metric("📌 Total Pendente no Mês", f"{qtd_pend_c} conta(s)", delta=f"R$ {val_pend_c:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), delta_color="off")
    with kc4:
        st.metric("✅ Já Pagas / Baixadas", f"{qtd_pg_c} conta(s)", delta="Concluídas", delta_color="normal")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    col_esq_c, col_dir_c = st.columns([1.45, 1.0], gap="large")

    with col_esq_c:
        st.markdown(f"### 📅 1. Anotar Conta em {_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c}")
        with st.form("form_nova_anotacao_comercial", clear_on_submit=True):
            fc1, fc2, fc3 = st.columns([1.9, 0.9, 1.0])
            with fc1:
                ac_desc = st.text_input("Despesa / Conta a Pagar *", placeholder="Ex: Luz Enel, Condomínio, Fatura Itaú, Escola...")
            with fc2:
                ac_dia = st.number_input("Dia de Vencimento *", min_value=1, max_value=31, value=hoje_dia_c, step=1, format="%d")
            with fc3:
                ac_val = st.number_input("Valor Estimado (R$)", min_value=0.0, step=10.0, format="%.2f")
            fc4, fc5 = st.columns([2.2, 1.0])
            with fc4:
                ac_obs = st.text_input("Observação / Código Pix ou Boleto (Opcional)", placeholder="Ex: Pagar via Pix, Boleto no e-mail...")
            with fc5:
                st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)
                ac_rec = st.checkbox("🔁 Repetir todo mês", value=True)
            if st.form_submit_button("➕ Adicionar ao Bloco de Vencimentos", use_container_width=True):
                if not ac_desc.strip():
                    st.warning("⚠️ Informe o nome da conta ou despesa para anotar.")
                else:
                    _db_lemb.adicionar_anotacao_vencimento(user_id, ac_desc.strip(), f"{int(ac_dia):02d}", float(ac_val), ac_obs.strip(), 1 if ac_rec else 0, mes_ref=_mes_ref_sel_c)
                    st.toast(f"📝 '{ac_desc.strip()}' anotada para o Dia {int(ac_dia):02d} ({_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c})!")
                    st.rerun()

        st.markdown("---")
        filtro_vis_c = st.radio("Exibir lembretes:", ["📌 Apenas Pendentes", "📋 Todos (Pendentes + Pagos)", "✏️ Editar Tudo em Tabela"], horizontal=True, key="rad_filtro_anot_com")

        if df_anot_c.empty:
            st.info(f"✨ Nenhuma conta anotada em {_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c}. Use o quadro acima para adicionar ou clique em **🔁 Trazer Contas Mensais**!")
        elif filtro_vis_c == "✏️ Editar Tudo em Tabela":
            st.caption("Edite descrições, dia, valores ou status — e marque a caixa **🗑️ Excluir** nas linhas que deseja remover. Depois clique em **💾 Salvar Alterações da Tabela**:")
            df_tbl_in_c = df_anot_c[["id", "descricao", "dia_num", "valor_estimado", "observacao", "status_lembrete", "recorrente_mensal"]].copy()
            df_tbl_in_c["recorrente_mensal"] = df_tbl_in_c["recorrente_mensal"].astype(bool)
            df_tbl_in_c["excluir"] = False
            df_ed_c = st.data_editor(
                df_tbl_in_c,
                column_config={
                    "id": st.column_config.NumberColumn("ID", disabled=True, width="small"),
                    "descricao": st.column_config.TextColumn("Conta / Despesa", width="medium"),
                    "dia_num": st.column_config.NumberColumn("Dia Vencimento", min_value=1, max_value=31, step=1, format="Dia %d", width="small"),
                    "valor_estimado": st.column_config.NumberColumn("Valor (R$)", format="R$ %.2f", width="small"),
                    "observacao": st.column_config.TextColumn("Observação / Pix / Boleto", width="medium"),
                    "status_lembrete": st.column_config.SelectboxColumn("Status", options=["Pendente", "Pago"], width="small"),
                    "recorrente_mensal": st.column_config.CheckboxColumn("Mensal?", width="small"),
                    "excluir": st.column_config.CheckboxColumn("🗑️ Excluir", width="small", help="Marque para excluir esta conta ao salvar"),
                },
                hide_index=True,
                use_container_width=True,
                key=f"editor_anotacoes_comercial_{_mes_ref_sel_c}"
            )
            if st.button("💾 Salvar Alterações da Tabela", type="primary", use_container_width=True, key="btn_save_tbl_anot_c"):
                status_antes_c = {int(r["id"]): str(r["status_lembrete"]) for _, r in df_anot_c.iterrows()}
                ids_excluir_c = []
                for _, r_ec in df_ed_c.iterrows():
                    id_row_c = int(r_ec["id"])
                    if bool(r_ec.get("excluir")):
                        ids_excluir_c.append(id_row_c)
                    else:
                        dia_ed_c = max(1, min(31, int(r_ec["dia_num"] or 1)))
                        novo_st_c = str(r_ec["status_lembrete"])
                        _db_lemb.atualizar_anotacao_completa(
                            user_id, id_row_c, r_ec["descricao"], f"{dia_ed_c:02d}",
                            float(r_ec["valor_estimado"] or 0.0), r_ec["observacao"], novo_st_c, 1 if r_ec["recorrente_mensal"] else 0
                        )
                        if status_antes_c.get(id_row_c) != "Pago" and novo_st_c == "Pago":
                            _enfileirar_lembrete_pago_com(id_row_c, r_ec["descricao"], r_ec["valor_estimado"], r_ec["observacao"])
                if ids_excluir_c:
                    _db_lemb.excluir_anotacoes_lote(user_id, ids_excluir_c)
                    st.success(f"✅ Alterações salvas e {len(ids_excluir_c)} lembrete(s) excluído(s)!")
                else:
                    st.success("✅ Anotações atualizadas com sucesso!")
                st.rerun()

            with st.expander("🗑️ Excluir Lembrete Específico (Atalho Rápido Celular)", expanded=False):
                opcoes_del_c = {
                    f"ID {int(r['id'])} • {r['descricao']} (Dia {int(r['dia_num']):02d} • R$ {float(r['valor_estimado'] or 0):,.2f})": int(r["id"])
                    for _, r in df_anot_c.iterrows()
                }
                sel_del_c = st.selectbox("Selecione o lembrete para excluir:", list(opcoes_del_c.keys()), key=f"sel_del_anot_c_{_mes_ref_sel_c}")
                if st.button("🗑️ Confirmar Exclusão", key="btn_conf_del_anot_c", use_container_width=True):
                    _db_lemb.excluir_anotacao_vencimento(user_id, opcoes_del_c[sel_del_c])
                    st.toast("🗑️ Lembrete excluído com sucesso!")
                    st.rerun()
        else:
            df_show_c = df_anot_c[df_anot_c["status_lembrete"] == "Pendente"] if filtro_vis_c == "📌 Apenas Pendentes" else df_anot_c
            if df_show_c.empty:
                st.success(f"🎉 Todas as contas de {_nomes_mes_lc[int(_mes_lemb_c)]}/{_ano_lemb_c} já estão marcadas como Pagas!")
            else:
                for _, r_ic in df_show_c.iterrows():
                    id_ic = int(r_ic["id"])
                    desc_ic = str(r_ic["descricao"])
                    val_ic = float(r_ic.get("valor_estimado") or 0.0)
                    obs_ic = str(r_ic.get("observacao") or "")
                    st_ic = str(r_ic.get("status_lembrete") or "Pendente")
                    rec_ic = int(r_ic.get("recorrente_mensal") or 0)
                    dia_ic = int(r_ic.get("dia_num", hoje_dia_c))
                    dt_fmt_ic = f"Dia {dia_ic:02d}/{int(_mes_lemb_c):02d}"
                    dias_ic = dia_ic - hoje_dia_c
                    if st_ic == "Pago":
                        cor_b, bg_c, b_txt, b_bg = "#10B981", "rgba(16, 185, 129, 0.08)", "✅ PAGA", "#059669"
                    elif _mes_ref_sel_c < _mes_ref_hoje_c:
                        cor_b, bg_c, b_txt, b_bg = "#EF4444", "rgba(239, 68, 68, 0.14)", "🔴 PENDENTE (MÊS ANTERIOR)", "#DC2626"
                    elif _mes_ref_sel_c > _mes_ref_hoje_c:
                        cor_b, bg_c, b_txt, b_bg = "#38BDF8", "rgba(14, 54, 70, 0.55)", "🗓️ AGENDADA", "#0284C7"
                    elif dias_ic < 0:
                        cor_b, bg_c, b_txt, b_bg = "#EF4444", "rgba(239, 68, 68, 0.14)", f"🔴 ATRASADA HÁ {abs(dias_ic)} DIA(S)", "#DC2626"
                    elif dias_ic == 0:
                        cor_b, bg_c, b_txt, b_bg = "#F59E0B", "rgba(245, 158, 11, 0.16)", "🚨 VENCE HOJE!", "#D97706"
                    elif dias_ic <= 5:
                        cor_b, bg_c, b_txt, b_bg = "#FBBF24", "rgba(251, 191, 36, 0.11)", f"⚠️ VENCE EM {dias_ic} DIA(S)", "#B45309"
                    else:
                        cor_b, bg_c, b_txt, b_bg = "#38BDF8", "rgba(14, 54, 70, 0.55)", f"🗓️ FALTAM {dias_ic} DIAS", "#0284C7"

                    val_str_ic = f"R$ {val_ic:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if val_ic > 0 else "Valor livre / a definir"
                    tag_rc = " • 🔁 Todo mês" if rec_ic else ""
                    obs_hc = f"<div style='font-size:0.80rem; color:#CBD5E1; margin-top:4px;'>💬 {obs_ic}</div>" if obs_ic else ""

                    cc_card, cc_a1, cc_a2 = st.columns([3.4, 1.05, 0.55], vertical_alignment="center")
                    with cc_card:
                        st.markdown(f"""
                        <div style="background:{bg_c}; border:1px solid rgba(255,255,255,0.12); border-left:5px solid {cor_b}; border-radius:12px; padding:10px 14px; margin-bottom:6px;">
                            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                                <div style="font-size:0.98rem; font-weight:800; color:#FFFFFF;">
                                    {desc_ic} <span style="font-size:0.76rem; color:#FFDE7A; font-weight:600;">({val_str_ic}{tag_rc})</span>
                                </div>
                                <span style="background:{b_bg}; color:#FFF; font-size:0.70rem; font-weight:800; padding:2px 9px; border-radius:999px;">
                                    {b_txt} • 📅 {dt_fmt_ic}
                                </span>
                            </div>
                            {obs_hc}
                        </div>
                        """, unsafe_allow_html=True)
                    with cc_a1:
                        if st_ic == "Pendente":
                            if st.button("✅ Paguei", key=f"btn_ok_anot_c_{id_ic}", use_container_width=True, type="primary"):
                                _db_lemb.atualizar_status_anotacao(user_id, id_ic, "Pago")
                                _enfileirar_lembrete_pago_com(id_ic, desc_ic, val_ic, obs_ic)
                                st.toast(f"✅ '{desc_ic}' (Dia {dia_ic:02d}) marcada como Paga!")
                                st.rerun()
                        else:
                            if st.button("↩️ Reabrir", key=f"btn_reopen_anot_c_{id_ic}", use_container_width=True):
                                _db_lemb.atualizar_status_anotacao(user_id, id_ic, "Pendente")
                                st.rerun()
                    with cc_a2:
                        if st.button("🗑️", key=f"btn_del_anot_c_{id_ic}", help="Excluir anotação", use_container_width=True):
                            _db_lemb.excluir_anotacao_vencimento(user_id, id_ic)
                            st.rerun()

    with col_dir_c:
        st.markdown("### 📒 2. Caderno / Rascunho Livre")
        texto_salvo_c, dt_ult_salvo_c = _db_lemb.obter_bloco_notas_livre(user_id)
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(212, 175, 55, 0.16) 0%, rgba(14, 54, 70, 0.75) 100%); border: 1px solid rgba(212, 175, 55, 0.40); border-top: 4px solid #D4AF37; border-radius: 14px; padding: 12px 16px; margin-bottom: 10px;">
            <div style="font-size: 0.90rem; font-weight: 800; color: #FFDE7A;">📌 Post-it & Anotações Gerais</div>
            <div style="font-size: 0.78rem; color: #E2EEF0; margin-top: 2px;">
                Espaço livre para anotar lembretes gerais, chaves Pix, datas de fechamento de cartões ou recados do mês.
                {f'<br><span style="color:#34D399; font-weight:700;">🕒 Última gravação: {dt_ult_salvo_c}</span>' if dt_ult_salvo_c else ''}
            </div>
        </div>
        """, unsafe_allow_html=True)
        novo_texto_livre_c = st.text_area(
            "Suas anotações livres:",
            value=texto_salvo_c,
            height=360,
            placeholder="Exemplo:\n• Dia 05: Conferir boleto do condomínio\n• Dia 10: Vencimento Cartão Itaú\n• Dia 15: Vencimento Cartão Santander...",
            key="txt_area_bloco_livre_comercial"
        )
        if st.button("💾 Salvar Caderno Livre", type="primary", use_container_width=True, key="btn_salvar_caderno_comercial"):
            _db_lemb.salvar_bloco_notas_livre(user_id, novo_texto_livre_c)
            st.success("✅ Suas anotações livres foram salvas!")
            st.rerun()

elif "Central de Dúvidas" in menu or "Fale com a Manu" in menu:
    from urllib.parse import quote as _url_quote_duv
    render_cabecalho_pagina(
        icone="💬",
        titulo="Central de Dúvidas & Atendimento",
        subtitulo="Fale diretamente com a nossa equipe pelo WhatsApp ou E-mail e conheça o nosso site oficial",
        tag="ATENDIMENTO ECONOMYCONTY",
        cor_destaque="#38BDF8",
    )

    _cfg_duv_com = obter_config_comercial()
    _wpp_raw_duv = str(_cfg_duv_com.get("whatsapp_comercial") or "5561996104437").strip()
    if _wpp_raw_duv == "5562999999999":
        _wpp_raw_duv = "5561996104437"
    _wpp_dig_duv = "".join(ch for ch in _wpp_raw_duv if ch.isdigit()) or "5561996104437"
    if not _wpp_dig_duv.startswith("55") and len(_wpp_dig_duv) in (10, 11):
        _wpp_dig_duv = "55" + _wpp_dig_duv
    _wpp_exib_duv = "(61) 99610-4437" if _wpp_dig_duv.endswith("61996104437") else _wpp_raw_duv
    _saud_wpp = f"Olá! Sou {nome_usuario or 'cliente'} do EconomyContY e gostaria de tirar uma dúvida."
    _url_wpp_duv = f"https://wa.me/{_wpp_dig_duv}?text={_url_quote_duv(_saud_wpp)}"

    _email_duv = str(_cfg_duv_com.get("email_contato") or "fbconsulte@economyconty.com.br").strip()
    _site_duv = str(_cfg_duv_com.get("site_oficial") or "https://economyconty-emanuela-freires.emanuela-freimed.chatgpt.site/").strip()
    if _site_duv in ("", "https://fbconsulte.com.br", "fbconsulte.com.br"):
        _site_duv = "https://economyconty-emanuela-freires.emanuela-freimed.chatgpt.site/"
    if _site_duv and not _site_duv.startswith(("http://", "https://")):
        _site_duv = "https://" + _site_duv
    _site_exib = "Site Oficial EconomyContY • Emanuela Freires"

    c_duv1, c_duv2, c_duv3 = st.columns(3, gap="medium")

    with c_duv1:
        st.markdown(f"""
        <div style="background: linear-gradient(145deg, rgba(16, 62, 54, 0.85), rgba(7, 30, 36, 0.94)); border: 1.5px solid rgba(37, 211, 102, 0.48); border-top: 4px solid #25D366; border-radius: 18px; padding: 22px 18px; min-height: 220px; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <div style="font-size: 2rem;">📲</div>
                <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 8px;">WhatsApp Comercial</div>
                <div style="font-size: 0.95rem; font-weight: 700; color: #6EE7B7; margin-top: 4px;">{_html_escape_mod.escape(_wpp_exib_duv)}</div>
                <p style="font-size: 0.82rem; color: #D1E7EA; margin-top: 10px; line-height: 1.5;">
                    Atendimento rápido para tirar dúvidas sobre o aplicativo, importação de faturas, planos ou consultoria financeira.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.link_button("📲 Chamar no WhatsApp", _url_wpp_duv, type="primary", use_container_width=True)

    with c_duv2:
        st.markdown(f"""
        <div style="background: linear-gradient(145deg, rgba(14, 54, 70, 0.85), rgba(7, 28, 38, 0.94)); border: 1.5px solid rgba(56, 189, 248, 0.45); border-top: 4px solid #38BDF8; border-radius: 18px; padding: 22px 18px; min-height: 220px; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <div style="font-size: 2rem;">📧</div>
                <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 8px;">E-mail Oficial</div>
                <div style="font-size: 0.88rem; font-weight: 700; color: #7DD3FC; margin-top: 4px; word-break: break-word;">{_html_escape_mod.escape(_email_duv)}</div>
                <p style="font-size: 0.82rem; color: #D1E7EA; margin-top: 10px; line-height: 1.5;">
                    Envie dúvidas detalhadas, sugestões de melhoria, comprovantes ou solicitações de privacidade (LGPD).
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.link_button("📧 Enviar E-mail", f"mailto:{_email_duv}?subject=D%C3%BAvida%20EconomyContY", use_container_width=True)

    with c_duv3:
        st.markdown(f"""
        <div style="background: linear-gradient(145deg, rgba(58, 45, 14, 0.72), rgba(14, 34, 42, 0.94)); border: 1.5px solid rgba(255, 216, 107, 0.50); border-top: 4px solid #FFD86B; border-radius: 18px; padding: 22px 18px; min-height: 220px; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <div style="font-size: 2rem;">🌐</div>
                <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 8px;">Conheça Nosso Site</div>
                <div style="font-size: 0.90rem; font-weight: 700; color: #FFD86B; margin-top: 4px; word-break: break-word;">{_html_escape_mod.escape(_site_exib)}</div>
                <p style="font-size: 0.82rem; color: #E5E7EB; margin-top: 10px; line-height: 1.5;">
                    Visite o nosso site oficial e conheça nossos serviços de consultoria contábil, gestão financeira e conteúdos exclusivos!
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.link_button("🌐 Visitar Nosso Site", _site_duv, use_container_width=True)

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
    st.markdown("### ❓ Perguntas Frequentes")
    with st.expander("🌡️ Como funciona a Regra das 3 Caixinhas (50/30/20)?", expanded=False):
        st.markdown(
            "- **50% Essencial (Necessidades):** moradia, alimentação básica, saúde, transporte e contas fixas.\n"
            "- **30% Estilo de Vida (Desejos):** lazer, restaurantes, viagens, compras pessoais e assinaturas.\n"
            "- **20% Futuro (Reserva & Investimentos):** reserva de emergência, CDB, Tesouro Direto e seus sonhos."
        )
    with st.expander("💳 Como importar minha fatura de cartão de crédito em PDF?", expanded=False):
        st.markdown(
            "Acesse **💳 Controle Cartão de Crédito**, arraste o arquivo PDF da fatura de qualquer banco (Itaú, Nubank, Santander, Bradesco, BB, Caixa, Inter, C6, etc.), "
            "revise os lançamentos na prévia, exclua algum item se precisar e clique em **💳 Salvar Fatura**."
        )
    with st.expander("👑 Como atualizar meu plano ou fazer upgrade?", expanded=False):
        st.markdown(
            "Acesse **👑 Planos & Consultoria** no menu. No topo da tela você verá **Seu plano atual** e o seletor **Fazer o upgrade para**, "
            "com liberação automática via Pix ou Cartão."
        )
    with st.expander("🛡️ Meus dados financeiros são privados e seguros?", expanded=False):
        st.markdown(
            "Sim! Cada usuário acessa exclusivamente os próprios registros, as senhas são protegidas com criptografia **Argon2id** e você pode exportar ou excluir sua conta a qualquer momento em **⚙️ Configurações** (LGPD)."
        )

    from utils import render_footer_economyconty
    render_footer_economyconty()

elif "Guia" in menu:
    render_cabecalho_pagina(
        icone="📖",
        titulo="Guia Rápido: Como Utilizar o EconomyContY",
        subtitulo="Resumo simplificado do passo a passo e da função de cada aba do aplicativo",
        tag="MANUAL INTERATIVO",
        cor_destaque="#38BDF8",
    )

    GUIA_ABAS_COMERCIAL = [
        (
            "1️⃣ ✍️ Lançamentos & As 3 Caixinhas (50/30/20)",
            "Página Inicial do App",
            "#10B981",
            "É por onde tudo começa! Escolha entre <b>📤 DESPESAS</b> ou <b>📥 RENDA</b>, clique no <b>ícone circular colorido</b> dentro de uma das 3 Caixinhas (<b>50% Essencial</b>, <b>30% Estilo de Vida</b> ou <b>20% Futuro</b>), informe o valor e clique em <b>Salvar</b>. Você também pode ler cupons fiscais com o <b>📸 Scanner IA</b> ou importar extratos na aba <b>📂 Importar CSV</b>.",
            "✍️ Lançamentos",
            "✍️ Abrir Lançamentos"
        ),
        (
            "2️⃣ 🪙 Painel & Gráficos (Dashboard Executivo)",
            "Visão Geral & Termômetro 50/30/20",
            "#D4AF37",
            "Mostra o resumo das suas Entradas, Saídas, Disponibilidade em Conta e o <b>Termômetro da Regra 50/30/20</b>. No botão <b>🏦 Saldo Inicial</b> você informa quanto tinha na conta no começo do ano. <b>Dica:</b> Clique em qualquer barra dos gráficos para ver e editar os lançamentos daquela categoria na mesma hora!",
            "🏠 Painel Principal",
            "🪙 Abrir Painel & Gráficos"
        ),
        (
            "3️⃣ ✏️ Editar Lançamentos (Tabela Editável e Alertas)",
            "Consulta, Filtros e Reclassificação",
            "#38BDF8",
            "Liste todos os seus lançamentos filtrando por mês, categoria, banco ou busca por texto. Na <b>✏️ Tabela Editável</b>, basta dar 2 cliques em qualquer linha para trocar a categoria, o ícone ou mudar o status de <i>Pendente</i> para <i>Pago</i>.",
            "📊 Extrato e Alertas",
            "✏️ Abrir Editar Lançamentos"
        ),
        (
            "4️⃣ 📝 Lembretes & Anotações (Bloco Independente)",
            "Agenda de Vencimentos & Post-it",
            "#F59E0B",
            "Funciona como seu caderno pessoal para <b>não esquecer de pagar nenhuma conta</b> (não altera o saldo nem os gráficos). Basta digitar o nome da conta e o <b>Dia do Vencimento (1 a 31)</b>. Quando pagar, clique em <b>✅ Paguei</b>. Ao lado, use o <b>Caderno Livre</b> para rascunhos gerais.",
            "📝 Lembretes & Anotações",
            "📝 Abrir Lembretes & Anotações"
        ),
        (
            "5️⃣ 💳 Controle Cartão de Crédito",
            "Importação de Faturas & Melhor Dia de Compra",
            "#EC4899",
            "Descubra o melhor dia para comprar no seu cartão e faça upload das suas faturas em <b>Excel (Itaú/Nubank)</b> ou <b>PDF (Santander, inclusive com senha)</b>. O sistema classifica os itens automaticamente para você revisar antes de salvar.",
            "💳 Faturas de Cartão",
            "💳 Abrir Controle Cartão de Crédito"
        ),
        (
            "6️⃣ 📊 Meu Patrimônio & Consultor IA",
            "Investimentos, Reserva e Evolução",
            "#8B5CF6",
            "Cadastre seus saldos bancários e investimentos (CDB, Tesouro Direto, Previdência, FGTS, Cripto e Caixinhas). Acompanhe o gráfico de evolução patrimonial mês a mês e receba análises da <b>Consultora IA Manu</b>.",
            "💼 Meu Patrimônio",
            "📊 Abrir Meu Patrimônio"
        ),
        (
            "7️⃣ 🎯 Planejando o Futuro",
            "Metas Financeiras com Barra de Progresso",
            "#14B8A6",
            "Crie objetivos específicos (ex: <i>Reserva de Emergência, Viagem, Casa, Carro</i>) com valor-alvo e prazo. Sempre que guardar dinheiro, clique em <b>💰 + Aplicar na Caixinha</b> e o app mostrará exatamente quantos % faltam para realizar seu sonho!",
            "🎯 Sonhos & Caixinhas",
            "🎯 Abrir Planejando o Futuro"
        ),
        (
            "8️⃣ ⚙️ Configurações & Segurança",
            "Perfil, Chave de IA e Senha",
            "#64748B",
            "Altere sua senha de acesso, consulte os dados do seu perfil e, se desejar, configure sua chave gratuita do Google Gemini para leitura de cupons por foto.",
            "⚙️ Minha Conta",
            "⚙️ Abrir Configurações"
        ),
    ]

    for i_g in range(0, len(GUIA_ABAS_COMERCIAL), 2):
        par_g = GUIA_ABAS_COMERCIAL[i_g:i_g + 2]
        cols_g = st.columns(2, gap="medium")
        for j_g, (tit_g, sub_g, cor_g, desc_g, dest_g, lbl_btn_g) in enumerate(par_g):
            with cols_g[j_g]:
                st.markdown(f"""
                <div style="background: rgba(14, 54, 70, 0.55); border: 1px solid rgba(255,255,255,0.12); border-left: 5px solid {cor_g}; border-radius: 14px; padding: 16px 18px; margin-bottom: 8px; min-height: 165px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                        <div style="font-size: 1.05rem; font-weight: 800; color: #FFFFFF;">{tit_g}</div>
                        <span style="background: rgba(0,0,0,0.35); color: #FFDE7A; border: 1px solid rgba(212,175,55,0.35); font-size: 0.72rem; font-weight: 700; padding: 2px 9px; border-radius: 999px;">
                            {sub_g}
                        </span>
                    </div>
                    <div style="font-size: 0.85rem; color: #E2EEF0; margin-top: 10px; line-height: 1.45;">
                        {desc_g}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(lbl_btn_g, key=f"btn_guia_ir_{dest_g}", use_container_width=True):
                    st.session_state["nav_menu_comercial"] = dest_g
                    st.rerun()
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

    st.markdown("---")
    st.html("""
    <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.16), rgba(14, 54, 70, 0.88)); border: 1.5px solid rgba(52, 211, 153, 0.45); border-radius: 16px; padding: 18px 20px; margin-top: 6px;">
        <div style="font-size: 1.08rem; font-weight: 800; color: #FFFFFF; margin-bottom: 8px;">
            📱 Dica de Ouro: Instale o EconomyContY na Tela Inicial do Celular (Igual a App de Loja!)
        </div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; font-size: 0.86rem; color: #DCEEF2; line-height: 1.5;">
            <div style="background: rgba(6, 24, 32, 0.55); border-radius: 10px; padding: 12px 14px; border: 1px solid rgba(255,255,255,0.10);">
                <b style="color: #FFDE7A;">🤖 No Android (Chrome):</b><br>
                1. Toque nos <b>3 pontinhos (⋮)</b> no canto superior direito.<br>
                2. Toque em <b>"Adicionar à tela inicial"</b> (ou "Instalar app").<br>
                3. Confirme — pronto, o ícone fica direto na tela do seu celular!
            </div>
            <div style="background: rgba(6, 24, 32, 0.55); border-radius: 10px; padding: 12px 14px; border: 1px solid rgba(255,255,255,0.10);">
                <b style="color: #FFDE7A;">🍎 No iPhone (Safari):</b><br>
                1. Toque no ícone de <b>Compartilhar (⬆️)</b> na barra inferior.<br>
                2. Role para baixo e toque em <b>"Adicionar à Tela de Início"</b>.<br>
                3. Toque em <b>"Adicionar"</b> — e como o login permanece ativo, basta 1 toque para abrir!
            </div>
        </div>
    </div>
    """)

elif "Planos" in menu or "Consultoria" in menu:
    import database as _db_planos
    cfg_p = _db_planos.obter_config_comercial()
    wpp_digits = "".join(c for c in cfg_p.get("whatsapp_comercial", "") if c.isdigit()) or "5562999999999"

    url_mensal = cfg_p.get("link_checkout_mensal") or f"https://wa.me/{wpp_digits}?text=Ol%C3%A1%20Emanuela!%20Quero%20assinar%20o%20Plano%20Mensal%20({cfg_p['preco_mensal']})%20do%20EconomyContY."
    url_anual = cfg_p.get("link_checkout_anual") or f"https://wa.me/{wpp_digits}?text=Ol%C3%A1%20Emanuela!%20Quero%20garantir%20a%20Oferta%20de%20Lan%C3%A7amento%20do%20Plano%20Anual%20({cfg_p['preco_anual_por']})%20do%20EconomyContY."
    url_vip = cfg_p.get("link_checkout_vip") or f"https://wa.me/{wpp_digits}?text=Ol%C3%A1%20Emanuela!%20Quero%20contratar%20o%20Plano%20VIP%20(App%20EconomyContY%20%2B%20Consultoria%20Financeira%2050/30/20%20e%20IRPF)."
    url_duvidas = f"https://wa.me/{wpp_digits}?text=Ol%C3%A1%20Emanuela!%20Estou%20testando%20o%20EconomyContY%20e%20gostaria%20de%20tirar%20uma%20d%C3%BAvida%20sobre%20os%20planos."

    _asaas_cfg_pl = asaas_gateway.obter_config_asaas(cfg_p)
    _asaas_ativo = _asaas_cfg_pl["configurado"]
    _st_ass_usr = obter_status_assinatura_usuario(user_id)
    if _st_ass_usr.get("plano"):
        st.session_state.plano_usuario = _st_ass_usr["plano"]

    if st.session_state.get("toast_plano_ativado"):
        st.balloons()
        st.success(st.session_state.pop("toast_plano_ativado"))

    # Helper para exibir caixa de cobrança Pix/Cartão ativa com botão de verificação automática
    def _render_cobranca_asaas_ativa(pag_dict: dict):
        import base64 as _b64_pix
        st.markdown(f"""
        <div style="background: linear-gradient(145deg, rgba(16, 185, 129, 0.14), rgba(14, 54, 70, 0.90)); border: 1.5px solid #10B981; border-radius: 16px; padding: 18px 20px; margin-bottom: 14px;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                <div>
                    <span style="background:#10B981; color:#041418; font-size:0.72rem; font-weight:900; padding:3px 10px; border-radius:999px;">
                        ⏳ COBRANÇA ASAAS AGUARDANDO PAGAMENTO
                    </span>
                    <div style="font-size:1.15rem; font-weight:800; color:#FFFFFF; margin-top:6px;">
                        {pag_dict['plano_nome']} — <span style="color:#FFDE7A;">R$ {pag_dict['valor']:,.2f}</span>
                    </div>
                    <div style="font-size:0.80rem; color:#CBD5E1; margin-top:2px;">
                        Código Asaas: <code>{pag_dict['asaas_payment_id']}</code> • Forma: <b>{pag_dict['billing_type']}</b>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        c_pix_img, c_pix_act = st.columns([1.0, 1.8], vertical_alignment="center")
        with c_pix_img:
            if pag_dict.get("pix_encoded_image"):
                try:
                    img_bytes = _b64_pix.b64decode(pag_dict["pix_encoded_image"])
                    st.image(img_bytes, caption="Escaneie o QR Code no app do seu banco", width=230)
                except Exception:
                    st.info("Use o código Pix Copia e Cola ou o link seguro ao lado.")
            else:
                st.info("💳 Clique no botão **Abrir Checkout Seguro Asaas** ao lado para concluir no Cartão de Crédito ou Pix.")
        with c_pix_act:
            if pag_dict.get("pix_payload"):
                st.markdown("**📋 Pix Copia e Cola (toque no ícone no canto para copiar):**")
                st.code(pag_dict["pix_payload"], language="text")
            if pag_dict.get("invoice_url"):
                st.link_button("🔒 ABRIR FATURA / CHECKOUT SEGURO ASAAS", pag_dict["invoice_url"], use_container_width=True, type="primary")
            st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
            c_chk1, c_chk2 = st.columns([2.0, 1.0])
            with c_chk1:
                if st.button("✅ JÁ PAGUEI — VERIFICAR E LIBERAR MEU PLANO AGORA", key=f"btn_chk_pay_{pag_dict['asaas_payment_id']}", type="primary", use_container_width=True):
                    with st.spinner("Consultando confirmação no Asaas em tempo real..."):
                        ok_q, info_q, err_q = asaas_gateway.consultar_status_pagamento_asaas(pag_dict["asaas_payment_id"])
                    if not ok_q:
                        st.error(f"Não foi possível consultar agora: {err_q}")
                    elif info_q.get("aprovado"):
                        ok_at, msg_at, det_at = ativar_plano_por_pagamento(
                            pag_dict["asaas_payment_id"],
                            novo_status=info_q["status"],
                            pago_em=info_q.get("pago_em", ""),
                        )
                        if ok_at:
                            st.session_state.plano_usuario = det_at.get("plano", st.session_state.plano_usuario)
                            st.session_state["plano_checkout_sel"] = None
                            st.session_state["toast_plano_ativado"] = msg_at
                            st.rerun()
                        else:
                            st.error(msg_at)
                    elif info_q.get("cancelado"):
                        atualizar_status_pagamento_asaas(pag_dict["asaas_payment_id"], info_q["status"])
                        st.warning("Esta cobrança foi cancelada ou estornada. Você pode gerar uma nova abaixo.")
                        st.rerun()
                    else:
                        st.info(f"⏳ Status atual no Asaas: **{info_q.get('status', 'PENDING')}**. Assim que o Pix ou cartão compensar (geralmente em poucos segundos), clique novamente aqui!")
            with c_chk2:
                if st.button("🔄 Gerar outra opção", key=f"btn_cancel_view_{pag_dict['asaas_payment_id']}", use_container_width=True):
                    atualizar_status_pagamento_asaas(pag_dict["asaas_payment_id"], "CANCELLED_BY_USER")
                    st.rerun()

    # TELA DE CHECKOUT INTEGRADO ASAAS (QUANDO UM PLANO FOI CLICADO)
    _plano_ck = st.session_state.get("plano_checkout_sel")
    if _asaas_ativo and _plano_ck in asaas_gateway.PLANOS_CATALOGO:
        _p_meta = asaas_gateway.PLANOS_CATALOGO[_plano_ck]
        _val_num = asaas_gateway.parse_valor_brl(cfg_p.get(_p_meta["chave_preco"]), _p_meta["valor_padrao"])

        c_bk_ck, c_hd_ck = st.columns([1.0, 3.0], vertical_alignment="center")
        with c_bk_ck:
            if st.button("⬅️ Voltar aos Planos", key="btn_voltar_planos_ck", use_container_width=True):
                st.session_state["plano_checkout_sel"] = None
                st.rerun()
        with c_hd_ck:
            _tag_amb = "🧪 MODO SANDBOX (TESTE)" if _asaas_cfg_pl["env"] == "sandbox" else "🔒 PAGAMENTO SEGURO ASAAS"
            st.markdown(f"""
            <div style="background: rgba(14, 54, 70, 0.85); border: 1.5px solid #D4AF37; border-radius: 12px; padding: 10px 16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                <div style="font-size:1.05rem; font-weight:800; color:#FFFFFF;">
                    {_p_meta['nome']} — <span style="color:#FFDE7A;">R$ {_val_num:,.2f}</span>
                </div>
                <span style="background:#D4AF37; color:#041418; font-size:0.72rem; font-weight:900; padding:3px 10px; border-radius:999px;">{_tag_amb}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        _pag_pend_ck = obter_ultimo_pagamento_pendente(user_id)
        if _pag_pend_ck and _pag_pend_ck["plano_codigo"] == _plano_ck:
            _render_cobranca_asaas_ativa(_pag_pend_ck)
        else:
            st.caption("Preencha seus dados de cobrança abaixo. Nenhum dado de cartão é solicitado aqui — o pagamento é processado com criptografia bancária oficial do **Asaas** e seu plano é liberado automaticamente.")
            _ass_termo_usr = obter_assinatura_usuario(user_id)
            _cpf_prefill = (_ass_termo_usr or {}).get("cpf", "")
            with st.form("form_checkout_asaas"):
                ck1, ck2 = st.columns(2)
                with ck1:
                    ck_nome = st.text_input("Nome Completo *", value=_st_ass_usr.get("nome") or nome_usuario)
                    ck_cpf = st.text_input("CPF ou CNPJ *", value=_cpf_prefill, placeholder="000.000.000-00")
                with ck2:
                    ck_email = st.text_input("E-mail para Recibo *", value=_st_ass_usr.get("email") or "", placeholder="seuemail@email.com")
                    ck_tel = st.text_input("WhatsApp com DDD (Opcional)", placeholder="(62) 99999-9999")

                if _plano_ck == "mensal":
                    opcoes_forma = [
                        "⚡ Pix Instantâneo (30 dias — QR Code na hora)",
                        "💳 Assinatura Mensal Automática (Cartão ou Pix no Checkout Asaas)",
                    ]
                else:
                    opcoes_forma = [
                        "⚡ Pix à Vista (Liberação Imediata — QR Code na hora)",
                        "💳 Cartão de Crédito (à vista ou até 12x no Checkout Seguro Asaas)",
                    ]
                ck_forma = st.radio("Forma de Pagamento:", opcoes_forma, horizontal=False)
                ck_parcelas = 1
                if "Cartão de Crédito" in ck_forma:
                    ck_parcelas = st.selectbox("Número de parcelas no cartão:", list(range(1, 13)), format_func=lambda n: f"{n}x" + (" (à vista)" if n == 1 else " no cartão"))

                if st.form_submit_button(f"🔒 GERAR PAGAMENTO SEGURO — R$ {_val_num:,.2f}", type="primary", use_container_width=True):
                    if not ck_nome.strip() or not ck_cpf.strip():
                        st.warning("⚠️ Informe seu Nome Completo e CPF/CNPJ válido.")
                    else:
                        with st.spinner("Gerando cobrança segura no Asaas..."):
                            ok_cli, cus_id, err_cli = asaas_gateway.garantir_cliente_asaas(
                                nome=ck_nome,
                                cpf_cnpj=ck_cpf,
                                email=ck_email,
                                telefone=ck_tel,
                                external_reference=f"economyconty_uid_{user_id}",
                            )
                            if not ok_cli:
                                st.error(f"❌ {err_cli}")
                            else:
                                if "Pix" in ck_forma and "Assinatura" not in ck_forma:
                                    bt_escolhido = "PIX"
                                elif "Assinatura" in ck_forma:
                                    bt_escolhido = "SUBSCRIPTION"
                                else:
                                    bt_escolhido = "UNDEFINED"

                                ok_cob, dados_cob, err_cob = asaas_gateway.criar_cobranca_plano_asaas(
                                    customer_id=cus_id,
                                    plano_codigo=_plano_ck,
                                    valor=_val_num,
                                    billing_type=bt_escolhido,
                                    external_reference=f"economyconty_uid_{user_id}_{_plano_ck}",
                                    parcelas_cartao=ck_parcelas,
                                )
                                if not ok_cob:
                                    st.error(f"❌ {err_cob}")
                                else:
                                    registrar_pagamento_asaas(
                                        user_id=user_id,
                                        usuario=_st_ass_usr.get("usuario") or nome_usuario,
                                        plano_codigo=_plano_ck,
                                        plano_nome=_p_meta["nome"],
                                        valor=dados_cob["valor"],
                                        validade_dias=_p_meta["validade_dias"],
                                        billing_type=dados_cob["billing_type"],
                                        asaas_customer_id=cus_id,
                                        asaas_payment_id=dados_cob["payment_id"],
                                        asaas_subscription_id=dados_cob.get("subscription_id", ""),
                                        status=dados_cob["status"],
                                        invoice_url=dados_cob.get("invoice_url", ""),
                                        pix_payload=dados_cob.get("pix_payload", ""),
                                        pix_encoded_image=dados_cob.get("pix_encoded_image", ""),
                                    )
                                    st.rerun()
        st.stop()

    render_cabecalho_pagina(
        icone="👑",
        titulo="Planos de Assinatura & Consultoria Financeira VIP",
        subtitulo="Escolha entre usar o aplicativo no seu ritmo ou contar com o acompanhamento especializado da <b>Emanuela Freires</b> para organizar suas 3 Caixinhas e seu IRPF",
        tag="ASSINATURA & MENTORIA EXCLUSIVA",
        cor_destaque="#FFD86B",
    )

    # Banner + Painel Inteligente de Atualização / Upgrade de Plano
    _plano_nome_atual = str(_st_ass_usr.get("plano") or st.session_state.plano_usuario or "Gratuito").strip()
    _plano_low = _plano_nome_atual.lower()
    if "vip" in _plano_low or "premium" in _plano_low:
        _nivel_pl_atual = 3
    elif "anual" in _plano_low:
        _nivel_pl_atual = 2
    elif "mensal" in _plano_low:
        _nivel_pl_atual = 1
    else:
        _nivel_pl_atual = 0

    _exp_txt = ""
    if _st_ass_usr.get("plano_expira_em"):
        _dr = _st_ass_usr.get("dias_restantes")
        if _dr is not None and _dr >= 0:
            _exp_txt = f"Válido até <b>{_st_ass_usr['plano_expira_em']}</b> ({_dr} dia(s) restantes)"
        elif _dr is not None:
            _exp_txt = f"<span style='color:#FCA5A5;'>Expirado em {_st_ass_usr['plano_expira_em']} — renove ou faça upgrade ao lado!</span>"
    else:
        _exp_txt = "Acesso ativo na plataforma"

    _catalogo_upg = [
        ("mensal", 1, f"📅 Plano App Mensal ({cfg_p['preco_mensal']}/mês)", url_mensal),
        ("anual", 2, f"🚀 Plano App Anual ({cfg_p['preco_anual_por']}/ano — Economize +65%)", url_anual),
        ("vip", 3, f"👑 Plano VIP + Consultoria & IRPF ({cfg_p['preco_vip_por']}/ano)", url_vip),
    ]
    _opcoes_upg = [c for c in _catalogo_upg if c[1] > _nivel_pl_atual]
    if not _opcoes_upg:
        # Já está no nível máximo (VIP/Premium): permite renovar/estender VIP
        _opcoes_upg = [_catalogo_upg[2]]

    _col_upg_esq, _col_upg_dir = st.columns([1.15, 1.35], gap="medium", vertical_alignment="center")
    with _col_upg_esq:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(14, 54, 70, 0.88), rgba(8, 30, 38, 0.95)); border: 1.5px solid rgba(212, 175, 55, 0.55); border-left: 5px solid #FFD86B; border-radius: 16px; padding: 14px 18px; min-height: 112px; display:flex; flex-direction:column; justify-content:center;">
            <div style="font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.9px; color: #9FC0C9; font-weight: 800;">
                🎫 SEU PLANO ATUAL É:
            </div>
            <div style="font-size: 1.28rem; font-weight: 900; color: #FFDE7A; margin-top: 4px;">
                {_html_escape_mod.escape(_plano_nome_atual)}
            </div>
            <div style="font-size: 0.80rem; color: #E2EEF0; margin-top: 4px;">
                {_exp_txt}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with _col_upg_dir:
        _rotulo_upg_box = "🚀 Fazer o upgrade para:" if _nivel_pl_atual < 3 else "🔄 Renovar / Estender seu Plano:"
        _cods_upg = [c[0] for c in _opcoes_upg]
        _labels_upg = {c[0]: c[2] for c in _opcoes_upg}
        _urls_upg = {c[0]: c[3] for c in _opcoes_upg}
        _sel_upg_cod = st.selectbox(
            _rotulo_upg_box,
            options=_cods_upg,
            format_func=lambda k: _labels_upg[k],
            key="sel_upgrade_plano_com",
        )
        _txt_btn_upg = "⬆️ Fazer Upgrade Agora" if _nivel_pl_atual < 3 else "🔄 Renovar Plano VIP (+12 meses)"
        if _asaas_ativo:
            if st.button(_txt_btn_upg, type="primary", use_container_width=True, key="btn_executar_upgrade_com"):
                st.session_state["plano_checkout_sel"] = _sel_upg_cod
                st.rerun()
        else:
            st.link_button(_txt_btn_upg, _urls_upg[_sel_upg_cod], type="primary", use_container_width=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # Se houver cobrança Asaas pendente do usuário, mostra logo no topo para pagamento/liberação rápida
    if _asaas_ativo:
        _pag_pend_topo = obter_ultimo_pagamento_pendente(user_id)
        if _pag_pend_topo:
            _render_cobranca_asaas_ativa(_pag_pend_topo)

    col_pl1, col_pl2, col_pl3 = st.columns(3, gap="medium")

    with col_pl1:
        st.markdown(f"""
        <div style="background: rgba(14, 54, 70, 0.65); border: 1px solid rgba(255, 255, 255, 0.16); border-top: 4px solid #38BDF8; border-radius: 18px; padding: 22px 20px; min-height: 430px; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <span style="background: rgba(56, 189, 248, 0.18); color: #38BDF8; font-size: 0.72rem; font-weight: 800; padding: 3px 10px; border-radius: 999px; letter-spacing: 0.5px;">
                    FLEXIBILIDADE MENSAL
                </span>
                <div style="font-size: 1.25rem; font-weight: 800; color: #FFFFFF; margin-top: 10px;">
                    📅 Plano App Mensal
                </div>
                <div style="font-size: 0.82rem; color: #94A3B8; margin-top: 2px;">
                    Para quem prefere renovar mês a mês sem fidelidade
                </div>
                <div style="margin: 18px 0 14px 0; padding: 12px 0; border-top: 1px solid rgba(255,255,255,0.1); border-bottom: 1px solid rgba(255,255,255,0.1);">
                    <div style="font-size: 2.0rem; font-weight: 900; color: #FFFFFF; line-height: 1.1;">
                        {cfg_p['preco_mensal']}<span style="font-size: 0.9rem; font-weight: 500; color: #94A3B8;">/mês</span>
                    </div>
                    <div style="font-size: 0.78rem; color: #38BDF8; margin-top: 4px; font-weight: 600;">
                        Cancele quando quiser
                    </div>
                </div>
                <div style="font-size: 0.84rem; color: #E2EEF0; line-height: 1.65;">
                    ✅ <b>Método Visual das 3 Caixinhas</b> (50/30/20)<br>
                    ✅ <b>Lançamento em 1 Clique</b> + Termômetro<br>
                    ✅ <b>Importador de Faturas</b> (Excel & PDF)<br>
                    ✅ <b>Importador de Extratos CSV</b><br>
                    ✅ <b>Bloco de Lembretes</b> & Post-it Livre<br>
                    ✅ <b>Gestão de Patrimônio</b> & Sonhos<br>
                    ✅ <b>Scanner de Cupons com IA</b>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        if _asaas_ativo:
            if st.button(f"📅 Assinar Plano Mensal ({cfg_p['preco_mensal']})", key="btn_ck_asaas_mensal", use_container_width=True):
                st.session_state["plano_checkout_sel"] = "mensal"
                st.rerun()
        else:
            st.link_button(f"📅 Assinar Plano Mensal ({cfg_p['preco_mensal']})", url_mensal, use_container_width=True)

    with col_pl2:
        st.markdown(f"""
        <div style="background: linear-gradient(160deg, rgba(16, 185, 129, 0.22) 0%, rgba(14, 54, 70, 0.95) 100%); border: 2px solid #10B981; border-top: 6px solid #10B981; border-radius: 18px; padding: 22px 20px; min-height: 430px; box-shadow: 0 12px 32px rgba(16, 185, 129, 0.20); display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="background: #10B981; color: #041418; font-size: 0.72rem; font-weight: 900; padding: 3px 10px; border-radius: 999px; letter-spacing: 0.5px;">
                        🔥 OFERTA DE LANÇAMENTO
                    </span>
                    <span style="color: #FFDE7A; font-size: 0.75rem; font-weight: 800;">⭐ Mais Escolhido</span>
                </div>
                <div style="font-size: 1.28rem; font-weight: 800; color: #FFFFFF; margin-top: 10px;">
                    🚀 Plano App Anual
                </div>
                <div style="font-size: 0.82rem; color: #CBD5E1; margin-top: 2px;">
                    12 meses de controle total por menos de R$ 0,30 por dia
                </div>
                <div style="margin: 18px 0 14px 0; padding: 12px 0; border-top: 1px solid rgba(255,255,255,0.14); border-bottom: 1px solid rgba(255,255,255,0.14);">
                    <div style="font-size: 0.82rem; color: #94A3B8; text-decoration: line-through;">
                        De {cfg_p['preco_anual_de']}/ano
                    </div>
                    <div style="font-size: 2.15rem; font-weight: 900; color: #FFDE7A; line-height: 1.1;">
                        {cfg_p['preco_anual_por']}<span style="font-size: 0.9rem; font-weight: 600; color: #E2EEF0;">/ano à vista</span>
                    </div>
                    <div style="font-size: 0.80rem; color: #34D399; margin-top: 4px; font-weight: 700;">
                        ou {cfg_p['parcela_anual']} no cartão
                    </div>
                </div>
                <div style="font-size: 0.84rem; color: #FFFFFF; line-height: 1.65;">
                    ✅ <b>Tudo do Plano Mensal</b> durante 12 meses<br>
                    ✅ <b>Simulador Anual de IRPF Integrado</b> (Saúde, Educação, INSS e Dedução Legal vs. Simplificada)<br>
                    ✅ <b>Consultora IA Manu</b> para análise de carteira<br>
                    ✅ <b>Comparativo com CDI, Selic e IPCA</b> (Banco Central)<br>
                    ✅ <b>Gráficos Interativos</b> com edição em 1 clique<br>
                    ✅ <b>Economia imediata de mais de 65%</b> sobre o mensal
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        if _asaas_ativo:
            if st.button(f"🔥 Garantir Oferta Anual ({cfg_p['preco_anual_por']})", key="btn_ck_asaas_anual", use_container_width=True, type="primary"):
                st.session_state["plano_checkout_sel"] = "anual"
                st.rerun()
        else:
            st.link_button(f"🔥 Garantir Oferta Anual ({cfg_p['preco_anual_por']})", url_anual, use_container_width=True, type="primary")

    with col_pl3:
        st.markdown(f"""
        <div style="background: linear-gradient(160deg, rgba(212, 175, 55, 0.24) 0%, rgba(14, 54, 70, 0.96) 100%); border: 2px solid #D4AF37; border-top: 6px solid #FFDE7A; border-radius: 18px; padding: 22px 20px; min-height: 430px; box-shadow: 0 12px 32px rgba(212, 175, 55, 0.22); display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="background: linear-gradient(90deg, #FFDE7A, #D4AF37); color: #041418; font-size: 0.72rem; font-weight: 900; padding: 3px 10px; border-radius: 999px; letter-spacing: 0.5px;">
                        👑 APP + CONSULTORIA VIP
                    </span>
                    <span style="color: #FFDE7A; font-size: 0.75rem; font-weight: 800;">Vagas Limitadas</span>
                </div>
                <div style="font-size: 1.25rem; font-weight: 800; color: #FFDE7A; margin-top: 10px;">
                    👑 App + Mentoria & IRPF
                </div>
                <div style="font-size: 0.82rem; color: #E2EEF0; margin-top: 2px;">
                    Você não precisa fazer sozinho(a): acompanhamento direto com <b>Emanuela Freires</b>
                </div>
                <div style="margin: 18px 0 14px 0; padding: 12px 0; border-top: 1px solid rgba(212,175,55,0.28); border-bottom: 1px solid rgba(212,175,55,0.28);">
                    <div style="font-size: 0.82rem; color: #94A3B8; text-decoration: line-through;">
                        De {cfg_p['preco_vip_de']}
                    </div>
                    <div style="font-size: 2.15rem; font-weight: 900; color: #FFFFFF; line-height: 1.1;">
                        {cfg_p['preco_vip_por']}<span style="font-size: 0.9rem; font-weight: 600; color: #FFDE7A;">/pacote anual</span>
                    </div>
                    <div style="font-size: 0.80rem; color: #FFDE7A; margin-top: 4px; font-weight: 700;">
                        ou {cfg_p['parcela_vip']} no cartão
                    </div>
                </div>
                <div style="font-size: 0.84rem; color: #FFFFFF; line-height: 1.65;">
                    👑 <b>1 Ano de Acesso Completo ao EconomyContY</b><br>
                    👑 <b>Implantação Assistida:</b> apoio para importar seus primeiros extratos e faturas de cartão<br>
                    👑 <b>Diagnóstico Individual 50/30/20:</b> análise personalizada das suas 3 Caixinhas e metas<br>
                    👑 <b>Planejamento Tributário de IRPF:</b> revisão das suas despesas dedutíveis para pagar menos imposto ou restituir mais<br>
                    👑 <b>Suporte Prioritário via WhatsApp</b>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        if _asaas_ativo:
            if st.button(f"👑 Quero o Plano VIP + Consultoria ({cfg_p['preco_vip_por']})", key="btn_ck_asaas_vip", use_container_width=True, type="primary"):
                st.session_state["plano_checkout_sel"] = "vip"
                st.rerun()
        else:
            st.link_button(f"👑 Quero o Plano VIP + Consultoria ({cfg_p['preco_vip_por']})", url_vip, use_container_width=True, type="primary")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
    c_gar, c_wpp = st.columns([2.2, 1.0], vertical_alignment="center")
    with c_gar:
        st.markdown("""
        <div style="background: rgba(16, 185, 129, 0.10); border: 1px solid rgba(16, 185, 129, 0.35); border-radius: 12px; padding: 12px 18px; font-size: 0.85rem; color: #E2EEF0;">
            🛡️ <b>Garantia Incondicional de 7 Dias (CDC Art. 49) + Segurança LGPD:</b> Assine com tranquilidade e, se não ficar 100% satisfeito(a), solicite o cancelamento e <b>reembolso integral (100%)</b> em até 7 dias corridos sem burocracia.
        </div>
        """, unsafe_allow_html=True)
    with c_wpp:
        st.link_button("💬 Tirar Dúvidas no WhatsApp", url_duvidas, use_container_width=True)

    with st.expander("📜 Política Completa de Cancelamento e Reembolso (CDC Art. 49)", expanded=False):
        st.markdown(
            "- **Direito de Arrependimento (7 dias corridos):** reembolso de **100%** do valor pago se solicitado em até 7 dias corridos após a compra pelo WhatsApp **(61) 99610-4437** ou e-mail **fbconsulte@economyconty.com.br**.\n"
            "- **Prazo do Estorno:** **Pix** devolvido em até **5 dias úteis** na conta de origem; **Cartão de Crédito** estornado imediatamente no gateway **Asaas** e creditado conforme o fechamento da fatura do cartão.\n"
            "- **Cancelamento Após 7 Dias (Sem Multa / Sem Fidelidade):** você pode cancelar a renovação a qualquer momento; seu acesso segue ativo até o fim do período já pago, sem nova cobrança no próximo ciclo.\n"
            "- **Plano VIP + Consultoria Individual:** caso a sessão individual de consultoria já tenha sido efetivamente realizada dentro dos 7 dias, o estorno observará a proporcionalidade dos serviços ainda não prestados."
        )

    _hist_pags_u = listar_pagamentos_usuario(user_id)
    if _hist_pags_u:
        with st.expander(f"🧾 Histórico de Meus Pagamentos ({len(_hist_pags_u)})", expanded=False):
            for _hp in _hist_pags_u:
                _ic_hp = "✅" if _hp["plano_ativado"] else ("⏳" if _hp["status"] in ("PENDING", "OVERDUE") else "❌")
                st.markdown(
                    f"{_ic_hp} **{_hp['plano_nome']}** — R$ {_hp['valor']:,.2f} • `{_hp['billing_type']}` • "
                    f"Status: `{_hp['status']}` • Em: `{_hp['criado_em']}`"
                )

elif "Minha Conta" in menu:
    _eh_admin_cfg = eh_usuario_admin(user_id)
    _st_ass_cfg = obter_status_assinatura_usuario(user_id)
    render_cabecalho_pagina(
        icone="⚙️",
        titulo="Minha Conta & Segurança",
        subtitulo="Gerencie seus dados de acesso, sua assinatura, privacidade LGPD e preferências do aplicativo",
        tag="CONFIGURAÇÕES & PRIVACIDADE LGPD",
        cor_destaque="#FFD86B",
    )
    
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        _exp_cfg_html = (
            f"<div style='color: #34D399; font-size: 0.82rem; margin-top: 4px;'>Validade: até {_st_ass_cfg['plano_expira_em']}</div>"
            if _st_ass_cfg.get("plano_expira_em") else ""
        )
        st.markdown(f"""
            <div class='kpi-card' style='margin-bottom: 16px;'>
                <div class='kpi-label'>Perfil do Usuário</div>
                <div style='font-size: 1.2rem; font-weight: 700; color: #FFFFFF;'>{_html_escape_mod.escape(str(nome_usuario or ''))}</div>
                <div style='color: #94A3B8; font-size: 0.85rem; margin-top: 4px;'>ID da Conta: #{user_id}</div>
                <div style='color: #D4AF37; font-size: 0.85rem; margin-top: 4px;'>Plano Atual: {_st_ass_cfg.get('plano', st.session_state.plano_usuario)}</div>
                {_exp_cfg_html}
            </div>
        """, unsafe_allow_html=True)

        if _eh_admin_cfg:
            _st_db = db_engine.obter_status_banco()
            if _st_db["tipo"] == "postgresql":
                st.success(f"☁️ **Banco Permanente Ativo (PostgreSQL Nuvem):** `{_st_db['host']}` — senhas, termos e lançamentos salvos de forma definitiva.")
            elif _st_db["em_nuvem_streamlit"]:
                st.warning(
                    "⚠️ **Atenção (Modo Temporário na Nuvem):** O app está usando SQLite local sem `DATABASE_URL` nos Secrets do Streamlit Cloud. "
                    "Configure `DATABASE_URL` (Neon PostgreSQL) em *App Settings → Secrets* para que senhas, termos e lançamentos nunca se percam."
                )
            else:
                st.info("💻 **Banco Local Ativo (SQLite):** `financas_comercial.db` (ambiente local no computador).")
        else:
            if st.button("👑 Gerenciar Meu Plano / Assinatura", key="btn_cfg_ir_planos", type="primary", use_container_width=True):
                st.session_state["nav_menu_comercial"] = "👑 Planos & Consultoria"
                st.rerun()

        with st.expander("📱 Instalar EconomyContY na Tela Inicial do Celular", expanded=False):
            st.markdown(
                "- **Android (Chrome):** toque em **⋮** (canto superior direito) ➔ **Adicionar à tela inicial**.\n"
                "- **iPhone (Safari):** toque em **Compartilhar (⬆️)** ➔ **Adicionar à Tela de Início**."
            )
        
        st.markdown("#### 🤖 Inteligência Artificial (Visão de Cupom)")
        with st.expander("Configurar Chave Google Gemini API (Opcional)", expanded=False):
            st.markdown("<p style='font-size: 0.82rem; color: #94A3B8;'>Para habilitar leitura multimodal em tempo real com precisão máxima pelo modelo Gemini 1.5 Flash, insira sua chave gratuita do Google AI Studio.</p>", unsafe_allow_html=True)
            gemini_key_input = st.text_input("Chave Gemini API", value=st.session_state.get("gemini_api_key", ""), type="password", placeholder="AIzaSy...")
            if st.button("SALVAR CHAVE DE IA"):
                st.session_state.gemini_api_key = gemini_key_input.strip()
                st.success("Chave de IA configurada com sucesso!")
        
    with col_p2:
        st.markdown("#### 🔒 Alterar Senha")
        with st.form("form_change_pass"):
            senha_atual = st.text_input("Senha Atual", type="password")
            nova_senha = st.text_input("Nova Senha (mín. 6 dígitos)", type="password")
            conf_senha = st.text_input("Confirmar Nova Senha", type="password")
            
            if st.form_submit_button("ATUALIZAR SENHA", use_container_width=True):
                if nova_senha != conf_senha:
                    st.error("A confirmação da senha não confere.")
                else:
                    ok, msg = alterar_senha(user_id, senha_atual, nova_senha)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

        st.markdown("#### 🛡️ Segurança & Privacidade (LGPD)")
        st.markdown("""
            <div style='background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.4); border-radius: 10px; padding: 12px 16px; margin-bottom: 10px; font-size: 0.84rem; color: #E2EEF0;'>
                ✅ <b>Proteção LGPD Ativa:</b> Seus dados são isolados por <code>user_id</code>, trafegam com criptografia HTTPS/TLS e sua senha é protegida com <code>Argon2id</code>.<br>
                📧 <b>Privacidade / DPO:</b> <code>fbconsulte@economyconty.com.br</code> • 📱 <b>WhatsApp:</b> (61) 99610-4437
            </div>
        """, unsafe_allow_html=True)
        with st.expander(f"📜 Visualizar Termos de Uso & Aviso de Privacidade (LGPD — v{TERMO_LGPD_VERSAO})", expanded=False):
            st.markdown(TERMO_ACEITE_LGPD_TEXTO)

        import json as _json_lgpd_exp
        _pacote_lgpd_usr = exportar_dados_titular_lgpd(user_id)
        st.download_button(
            label="📥 Baixar Cópia Completa dos Meus Dados (Portabilidade LGPD — JSON)",
            data=_json_lgpd_exp.dumps(_pacote_lgpd_usr, ensure_ascii=False, indent=2, default=str).encode("utf-8"),
            file_name=f"meus_dados_economyconty_lgpd_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json",
            use_container_width=True,
            key="dl_portabilidade_lgpd_usr",
        )

        with st.expander("🗑️ Excluir Minha Conta e Todos os Meus Dados Definitivamente (Art. 18 LGPD)", expanded=False):
            st.warning(
                "⚠️ **Atenção — Ação Irreversível:** Ao confirmar abaixo, sua conta e **todos os seus dados financeiros** "
                "(lançamentos, faturas, metas, patrimônio, lembretes, regras e credenciais) serão apagados definitivamente do banco ativo. "
                "Recomendamos exportar seu extrato antes, se desejar manter uma cópia."
            )
            with st.form("form_excluir_conta_lgpd"):
                senha_exc = st.text_input("Digite sua senha atual para confirmar:", type="password", key="exc_conta_senha")
                texto_exc = st.text_input("Digite a palavra EXCLUIR em maiúsculas:", placeholder="EXCLUIR", key="exc_conta_palavra")
                ciente_exc = st.checkbox(
                    "Estou ciente de que esta exclusão é permanente e não poderá ser desfeita.",
                    value=False,
                    key="exc_conta_ciente",
                )
                if st.form_submit_button("🗑️ EXCLUIR MINHA CONTA DEFINITIVAMENTE", use_container_width=True):
                    if not ciente_exc:
                        st.error("⚠️ Marque a caixa de ciência para prosseguir com a exclusão da conta.")
                    elif texto_exc.strip() != "EXCLUIR":
                        st.error("⚠️ Digite exatamente a palavra EXCLUIR para confirmar.")
                    elif not senha_exc:
                        st.error("⚠️ Informe sua senha atual.")
                    else:
                        ok_exc, msg_exc = excluir_conta_completa(user_id, senha_exc)
                        if ok_exc:
                            _tk_exc = st.session_state.pop("_session_token_com", "") or _ler_cookie_com()
                            if _tk_exc:
                                revogar_sessao_persistente(_tk_exc)
                            st.session_state["_limpar_cookie_com"] = True
                            st.session_state.usuario_logado = False
                            st.session_state.user_id = None
                            st.session_state.nome_usuario = ""
                            st.success(msg_exc)
                            st.rerun()
                        else:
                            st.error(msg_exc)

    # 🔒 BLINDAGEM DE SEGURANÇA (LGPD): Painéis administrativos exclusivos para a administradora
    if not _eh_admin_cfg:
        st.stop()

    st.markdown("---")
    st.html("""
    <div style="background: linear-gradient(90deg, rgba(212, 175, 55, 0.22), rgba(14, 54, 70, 0.85)); border: 1.5px solid #FFD86B; border-radius: 12px; padding: 10px 16px; margin-bottom: 12px; font-size: 0.90rem; color: #FFF8E1; font-weight: 800;">
        🔐 Área Administrativa Exclusiva (Visível somente para Emanuela Freires)
    </div>
    """)
    st.markdown("#### 👑 Configuração Comercial da Vitrine de Planos (Kiwify / Hotmart / Asaas / WhatsApp)")
    st.caption("Configure abaixo os preços exibidos na aba **👑 Planos & Consultoria VIP** e cole os links do seu checkout (Kiwify, Hotmart, Asaas ou Mercado Pago). Se deixar o link em branco, o botão do plano abrirá automaticamente uma conversa no seu WhatsApp Comercial já com a mensagem preenchida!")

    import database as _db_cfg_adm
    cfg_atual_adm = _db_cfg_adm.obter_config_comercial()
    with st.expander("💳 Editar Preços, WhatsApp e Links de Pagamento dos 3 Planos", expanded=False):
        with st.form("form_config_comercial_planos"):
            c_adm1, c_adm2, c_adm3 = st.columns(3)
            with c_adm1:
                st.markdown("**📅 1. Plano App Mensal**")
                in_p_mensal = st.text_input("Preço Mensal:", value=cfg_atual_adm["preco_mensal"])
                in_l_mensal = st.text_input("Link Checkout Mensal (Kiwify/Hotmart):", value=cfg_atual_adm["link_checkout_mensal"], placeholder="https://pay.kiwify.com.br/...")
            with c_adm2:
                st.markdown("**🔥 2. Plano App Anual (Lançamento)**")
                in_p_anual_de = st.text_input("Preço Original Riscado (De):", value=cfg_atual_adm["preco_anual_de"])
                in_p_anual_por = st.text_input("Preço Oferta Anual (Por):", value=cfg_atual_adm["preco_anual_por"])
                in_parc_anual = st.text_input("Texto Parcelamento Anual:", value=cfg_atual_adm["parcela_anual"])
                in_l_anual = st.text_input("Link Checkout Anual (Kiwify/Hotmart):", value=cfg_atual_adm["link_checkout_anual"], placeholder="https://pay.kiwify.com.br/...")
            with c_adm3:
                st.markdown("**👑 3. Plano VIP (App + Consultoria & IRPF)**")
                in_p_vip_de = st.text_input("Preço Original VIP Riscado (De):", value=cfg_atual_adm["preco_vip_de"])
                in_p_vip_por = st.text_input("Preço Oferta VIP (Por):", value=cfg_atual_adm["preco_vip_por"])
                in_parc_vip = st.text_input("Texto Parcelamento VIP:", value=cfg_atual_adm["parcela_vip"])
                in_l_vip = st.text_input("Link Checkout VIP (Kiwify/Hotmart):", value=cfg_atual_adm["link_checkout_vip"], placeholder="https://pay.kiwify.com.br/...")

            in_wpp_com = st.text_input(
                "📲 Seu WhatsApp Comercial com DDD (usado na Central de Dúvidas e nos planos sem link externo):",
                value=cfg_atual_adm.get("whatsapp_comercial", "5561996104437"),
                placeholder="Ex: 5561996104437"
            )
            c_ct1, c_ct2 = st.columns(2)
            with c_ct1:
                in_email_com = st.text_input(
                    "📧 E-mail da Central de Dúvidas:",
                    value=cfg_atual_adm.get("email_contato", "fbconsulte@economyconty.com.br"),
                    placeholder="Ex: fbconsulte@economyconty.com.br"
                )
            with c_ct2:
                in_site_com = st.text_input(
                    "🌐 Site Oficial (convite na Central de Dúvidas):",
                    value=cfg_atual_adm.get("site_oficial", "https://economyconty-emanuela-freires.emanuela-freimed.chatgpt.site/"),
                    placeholder="Ex: https://economyconty-emanuela-freires.emanuela-freimed.chatgpt.site/"
                )
            if st.form_submit_button("💾 SALVAR CONFIGURAÇÕES COMERCIAIS & LINKS DE VENDA", use_container_width=True):
                _db_cfg_adm.salvar_config_comercial({
                    "preco_mensal": in_p_mensal,
                    "preco_anual_de": in_p_anual_de,
                    "preco_anual_por": in_p_anual_por,
                    "parcela_anual": in_parc_anual,
                    "preco_vip_de": in_p_vip_de,
                    "preco_vip_por": in_p_vip_por,
                    "parcela_vip": in_parc_vip,
                    "whatsapp_comercial": in_wpp_com,
                    "email_contato": in_email_com,
                    "site_oficial": in_site_com,
                    "link_checkout_mensal": in_l_mensal,
                    "link_checkout_anual": in_l_anual,
                    "link_checkout_vip": in_l_vip,
                })
                st.success("✅ Preços e links de pagamento atualizados com sucesso na Vitrine de Planos!")
                st.rerun()

    st.markdown("---")
    st.markdown("#### 🎥 Avatar em Videoconferência da Manu (Modelo Híbrido: Loop Grátis / D-ID / HeyGen)")
    st.caption("Por padrão, a videoconferência da Manu roda no **modo Loop Animado + Voz + Legendas (Custo R$ 0/usuário)**. Quando desejar ativar sincronia labial sílaba por sílaba (ex.: exclusivo para clientes VIP), basta conectar sua chave **D-ID** ou **HeyGen** abaixo.")
    with st.expander("🎬 Configurar Lip-Sync em Tempo Real da Manu (Simli AI / D-ID / HeyGen)", expanded=False):
        st.caption(
            "💡 **Mais barato e em tempo real:** **Simli AI** (~R$ 0,06/min + **50 min/mês grátis** para testar). "
            "Crie conta em `app.simli.com`, suba a imagem `manu_personagem_chat.jpg` (ou `manu_face.png`) para gerar o **Face ID**, e cole abaixo!"
        )
        with st.form("form_config_avatar_video_adm"):
            op_prov_av = ["loop_gratis", "simli", "did", "heygen"]
            rot_prov_av = {
                "loop_gratis": "🎥 Videoconferência em Loop + Voz HD + Legendas (Custo R$ 0)",
                "simli": "⚡ Simli AI — Lip-Sync ao Vivo em Tempo Real (~R$ 0,06/min • Recomendado)",
                "did": "🤩 D-ID Talks API (Lip-Sync por vídeo — ~R$ 2,50/min)",
                "heygen": "🤩 HeyGen Interactive Avatar (Streaming ao vivo — Pago por minuto)",
            }
            prov_atual = cfg_atual_adm.get("avatar_video_provedor", "loop_gratis")
            if prov_atual not in op_prov_av:
                prov_atual = "loop_gratis"
            in_prov_av = st.selectbox(
                "Modo de vídeo da Manu:",
                op_prov_av,
                index=op_prov_av.index(prov_atual),
                format_func=lambda k: rot_prov_av[k],
            )
            in_key_av = st.text_input(
                "🔑 Chave de API (Simli / D-ID / HeyGen — ou configure SIMLI_API_KEY nos Secrets):",
                value=cfg_atual_adm.get("avatar_video_api_key", ""),
                type="password",
                placeholder="Cole aqui sua SIMLI_API_KEY (ou D-ID / HeyGen)",
            )
            in_face_av = st.text_input(
                "🪪 Face ID da Manu na Simli AI (ou configure SIMLI_FACE_ID nos Secrets):",
                value=cfg_atual_adm.get("avatar_video_face_id", ""),
                placeholder="Ex.: 14c60d62-6ebf-424d-b626-1f4f91c33b04",
            )
            in_src_av = st.text_input(
                "🖼️ URL pública da foto da Manu (apenas se usar D-ID):",
                value=cfg_atual_adm.get("avatar_video_source_url", ""),
                placeholder="Ex.: https://raw.githubusercontent.com/.../manu_personagem_chat.jpg",
            )
            in_vip_av = st.checkbox(
                "👑 Proteger margem: usar Lip-Sync pago (Simli/D-ID/HeyGen) apenas para clientes VIP e Admin (demais usam Loop Grátis)",
                value=str(cfg_atual_adm.get("avatar_video_apenas_vip", "1")) != "0",
            )
            if st.form_submit_button("💾 SALVAR CONFIGURAÇÃO DE VIDEOCONFERÊNCIA DA MANU", use_container_width=True):
                _db_cfg_adm.salvar_config_comercial({
                    "avatar_video_provedor": in_prov_av,
                    "avatar_video_api_key": in_key_av.strip(),
                    "avatar_video_face_id": in_face_av.strip(),
                    "avatar_video_source_url": in_src_av.strip(),
                    "avatar_video_apenas_vip": "1" if in_vip_av else "0",
                })
                st.success("✅ Configuração da Videoconferência da Manu salva com sucesso!")
                st.rerun()

    st.markdown("---")
    st.markdown("#### 💳 Gateway de Pagamentos Asaas (Pix, Cartão & Liberação Automática de Planos)")
    st.caption("Conecte sua conta **Asaas** para gerar QR Code Pix, Cartão até 12x e Assinaturas Mensais direto dentro da aba **👑 Planos**, liberando automaticamente o plano do cliente no Neon PostgreSQL assim que o pagamento for confirmado.")

    _asaas_adm = asaas_gateway.obter_config_asaas(cfg_atual_adm)
    tab_as_cfg, tab_as_vendas, tab_as_guia = st.tabs([
        "⚙️ Conectar & Testar Asaas",
        "💰 Vendas & Assinaturas",
        "📖 Passo a Passo Asaas",
    ])

    with tab_as_cfg:
        if _asaas_adm["configurado"]:
            _lbl_orig = "Secrets do Streamlit Cloud (Recomendado)" if _asaas_adm["origem"] == "secrets" else ("Variável de Ambiente" if _asaas_adm["origem"] == "env" else "Banco Neon/SQLite")
            _lbl_amb = "🚀 PRODUÇÃO (Dinheiro Real)" if _asaas_adm["env"] == "production" else "🧪 SANDBOX (Ambiente de Testes Gratuito)"
            st.success(f"✅ **Gateway Asaas Conectado** • Ambiente: **{_lbl_amb}** • Origem da Chave: `{_lbl_orig}`")
        else:
            st.info("🔌 Gateway Asaas ainda não conectado. Cole sua chave `ASAAS_API_KEY` nos **Secrets do Streamlit Cloud** (recomendado) ou informe abaixo para testar agora.")

        with st.form("form_config_asaas_adm"):
            ca1, ca2 = st.columns([1.0, 2.0])
            with ca1:
                _idx_env_as = 1 if _asaas_adm["env"] == "production" else 0
                in_as_env = st.selectbox(
                    "Ambiente Asaas:",
                    ["sandbox", "production"],
                    index=_idx_env_as,
                    format_func=lambda x: "🧪 Sandbox (Testes Gratuitos)" if x == "sandbox" else "🚀 Produção (Dinheiro Real)",
                    help="O app também detecta automaticamente pelo prefixo da chave ($aact_hmlg_ = Sandbox | $aact_prod_ = Produção)."
                )
            with ca2:
                in_as_key = st.text_input(
                    "🔑 Chave API do Asaas (opcional se já salvou ASAAS_API_KEY nos Secrets):",
                    value=cfg_atual_adm.get("asaas_api_key", ""),
                    type="password",
                    placeholder="$aact_hmlg_... ou $aact_prod_..."
                )
            cb_as1, cb_as2 = st.columns(2)
            with cb_as1:
                btn_salvar_as = st.form_submit_button("💾 Salvar Configuração Asaas", use_container_width=True)
            with cb_as2:
                btn_testar_as = st.form_submit_button("🧪 Salvar e Testar Conexão Agora", use_container_width=True)

            if btn_salvar_as or btn_testar_as:
                _db_cfg_adm.salvar_config_comercial({
                    "asaas_env": in_as_env,
                    "asaas_api_key": in_as_key.strip(),
                })
                if btn_testar_as:
                    chave_teste = in_as_key.strip() or _asaas_adm["api_key"]
                    ok_as, msg_as, _ = asaas_gateway.testar_conexao_asaas(api_key=chave_teste, env=in_as_env)
                    if ok_as:
                        st.success(f"✅ {msg_as}")
                    else:
                        st.error(f"❌ {msg_as}")
                else:
                    st.success("✅ Configuração Asaas salva com sucesso!")
                    st.rerun()

    with tab_as_vendas:
        todos_pags_as = listar_todos_pagamentos_asaas()
        pagos_as = [p for p in todos_pags_as if p["plano_ativado"]]
        pend_as = [p for p in todos_pags_as if p["status"] in ("PENDING", "AWAITING_RISK_ANALYSIS", "OVERDUE") and not p["plano_ativado"]]
        receita_conf = sum(p["valor"] for p in pagos_as)

        km_a1, km_a2, km_a3 = st.columns(3)
        km_a1.metric("💰 Receita Confirmada", f"R$ {receita_conf:,.2f}")
        km_a2.metric("✅ Pagamentos Liberados", f"{len(pagos_as)}")
        km_a3.metric("⏳ Aguardando Pagamento", f"{len(pend_as)}")

        if pend_as and _asaas_adm["configurado"]:
            if st.button("🔄 Sincronizar Todos os Pendentes com o Asaas Agora", key="btn_sync_all_asaas", use_container_width=True, type="primary"):
                liberados_n = 0
                with st.spinner("Consultando cobranças pendentes no Asaas..."):
                    for pp in pend_as:
                        ok_s, info_s, _ = asaas_gateway.consultar_status_pagamento_asaas(pp["asaas_payment_id"])
                        if ok_s and info_s.get("aprovado"):
                            ok_at, _, _ = ativar_plano_por_pagamento(pp["asaas_payment_id"], novo_status=info_s["status"], pago_em=info_s.get("pago_em", ""))
                            if ok_at:
                                liberados_n += 1
                        elif ok_s and info_s.get("status") and info_s["status"] != pp["status"]:
                            atualizar_status_pagamento_asaas(pp["asaas_payment_id"], info_s["status"])
                st.success(f"✅ Sincronização concluída! {liberados_n} plano(s) liberado(s) automaticamente.")
                st.rerun()

        if not todos_pags_as:
            st.caption("Nenhuma cobrança gerada pelo Gateway Asaas ainda. Assim que um cliente clicar em assinar na aba **👑 Planos**, o pedido aparecerá aqui em tempo real.")
        else:
            for p_it in todos_pags_as[:30]:
                cor_p_it = "#10B981" if p_it["plano_ativado"] else ("#F59E0B" if p_it["status"] in ("PENDING", "OVERDUE") else "#94A3B8")
                ic_p_it = "✅ PAGO & LIBERADO" if p_it["plano_ativado"] else f"⏳ {p_it['status']}"
                st.markdown(f"""
                <div style="background: rgba(14,54,70,0.55); border: 1px solid {cor_p_it}; border-left: 5px solid {cor_p_it}; border-radius: 10px; padding: 10px 14px; margin-bottom: 8px; font-size: 0.85rem;">
                    <b>{p_it['nome']}</b> (<code>@{p_it['usuario']}</code>) • <b>{p_it['plano_nome']}</b> — <span style="color:#FFDE7A; font-weight:800;">R$ {p_it['valor']:,.2f}</span>
                    &nbsp;|&nbsp; <span style="color:{cor_p_it}; font-weight:800;">{ic_p_it}</span>
                    <div style="color:#94A3B8; font-size:0.76rem; margin-top:2px;">
                        Asaas ID: <code>{p_it['asaas_payment_id']}</code> • Forma: {p_it['billing_type']} • Criado: {p_it['criado_em']}{(' • Pago em: ' + p_it['pago_em']) if p_it['pago_em'] else ''}
                    </div>
                </div>
                """, unsafe_allow_html=True)

    with tab_as_guia:
        st.markdown("""
        **Como ativar seus recebimentos no Asaas em 3 passos:**
        1. **Crie sua conta gratuita:**
           - Para **testar sem gastar nada (Sandbox):** acesse `https://sandbox.asaas.com`
           - Para **receber dinheiro real (Produção):** acesse `https://www.asaas.com` (CPF ou CNPJ/MEI)
        2. **Gere sua Chave de API:**
           - Dentro do painel do Asaas, vá em **Integrações** ➔ **Chaves de API** ➔ **Gerar nova chave de API** e copie a chave (começa com `$aact_hmlg_...` no Sandbox ou `$aact_prod_...` em Produção).
        3. **Cole nos Secrets do Streamlit Cloud (mais seguro):**
           - Em `https://share.streamlit.io` ➔ `⋮` ➔ **Settings** ➔ **Secrets**, adicione:
           ```toml
           ASAAS_API_KEY = "$aact_prod_SUA_CHAVE_AQUI"
           ```
           *(O EconomyContY detecta automaticamente se é Sandbox ou Produção pelo prefixo da chave!)*
        """)

    st.markdown("---")
    st.markdown("#### 📜 Central de Termos Piloto Assinados, Acessos & Envio Automático por E-mail")

    # Se o usuário logado assinou o termo, exibe o botão da própria cópia em PDF
    minha_assinatura = obter_assinatura_usuario(user_id)
    if minha_assinatura:
        col_ma1, col_ma2 = st.columns([2.2, 1.0], vertical_alignment="center")
        with col_ma1:
            st.success(
                f"✅ **Seu Termo Piloto está assinado eletronicamente!** "
                f"Protocolo: `{minha_assinatura['protocolo']}` • Assinado em: `{minha_assinatura['assinado_em']}`"
            )
        with col_ma2:
            st.download_button(
                label="📥 Baixar Meu Termo Assinado (PDF)",
                data=minha_assinatura["pdf_blob"],
                file_name=f"Termo_Piloto_EconomyContY_{minha_assinatura['usuario']}_{minha_assinatura['protocolo']}.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="btn_dl_meu_termo_cfg"
            )

    tab_t_status, tab_t_novo, tab_t_smtp = st.tabs([
        "📋 Status & PDFs Assinados",
        "➕ Criar Acesso Participante Piloto",
        "📧 Configurar E-mail Automático (Receber PDFs)"
    ])

    with tab_t_status:
        usuarios_pil = listar_usuarios_cadastrados()
        assinaturas_all = listar_assinaturas_termo()
        mapa_assin_uid = {a["user_id"]: a for a in assinaturas_all}

        participantes_piloto = [u for u in usuarios_pil if u["usuario"] not in ("demo", "emanuela")]
        qtd_ass = sum(1 for u in participantes_piloto if u["termo_piloto_assinado"] == 1 or u["id"] in mapa_assin_uid)
        qtd_pend_t = len(participantes_piloto) - qtd_ass

        kt1, kt2, kt3 = st.columns(3)
        kt1.metric("👥 Participantes Piloto Cadastrados", f"{len(participantes_piloto)} / 10")
        kt2.metric("✅ Termos Assinados", f"{qtd_ass}")
        kt3.metric("⏳ Aguardando Assinatura", f"{qtd_pend_t}")

        if not participantes_piloto:
            st.info("Nenhum participante piloto cadastrado ainda.")
        else:
            st.caption("Assim que cada participante entra no aplicativo e assina, o **PDF oficial assinado** aparece aqui para download imediato e é enviado automaticamente para o seu e-mail.")
            cfg_smtp_now = _db_cfg_adm.obter_config_comercial()
            st_sec_cfg = None
            try:
                st_sec_cfg = st.secrets
            except Exception:
                st_sec_cfg = None
            smtp_cfg_now = termo_piloto.obter_credenciais_smtp_termos(cfg_banco=cfg_smtp_now, st_secrets=st_sec_cfg)

            for u_p in participantes_piloto:
                ass_u = mapa_assin_uid.get(u_p["id"])
                c_tp1, c_tp2, c_tp3 = st.columns([2.4, 1.0, 1.0], vertical_alignment="center")
                with c_tp1:
                    if ass_u:
                        grav_tag = "🎥 Gravação: SIM" if ass_u["autoriza_gravacao"] else "🎥 Gravação: NÃO"
                        em_tag = "📧 Enviado ao e-mail" if ass_u["email_enviado"] else "📁 Salvo no painel"
                        st.markdown(f"""
                        <div style="background: rgba(16,185,129,0.12); border: 1px solid rgba(16,185,129,0.35); border-left: 4px solid #10B981; border-radius: 10px; padding: 10px 14px; margin-bottom: 6px;">
                            <div style="font-weight: 800; color: #FFFFFF; font-size: 0.94rem;">✅ {ass_u['nome_assinante']} <span style="color:#94A3B8; font-weight:500;">(@{u_p['usuario']})</span></div>
                            <div style="font-size: 0.78rem; color: #CBD5E1; margin-top: 2px;">
                                CPF: <b>{ass_u['cpf']}</b> • Assinado em: <b>{ass_u['assinado_em']}</b> • {grav_tag} • {em_tag} • Protocolo: <code>{ass_u['protocolo']}</code>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="background: rgba(245,158,11,0.10); border: 1px solid rgba(245,158,11,0.35); border-left: 4px solid #F59E0B; border-radius: 10px; padding: 10px 14px; margin-bottom: 6px;">
                            <div style="font-weight: 800; color: #FFFFFF; font-size: 0.94rem;">⏳ {u_p['nome']} <span style="color:#FFDE7A; font-weight:600;">(Usuário: {u_p['usuario']})</span></div>
                            <div style="font-size: 0.78rem; color: #CBD5E1; margin-top: 2px;">
                                Aguardando 1º acesso para assinatura eletrônica do Termo Piloto dentro do app.
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                with c_tp2:
                    if ass_u:
                        st.download_button(
                            label="📥 Baixar PDF",
                            data=ass_u["pdf_blob"],
                            file_name=f"Termo_Piloto_{u_p['usuario']}_{ass_u['protocolo']}.pdf",
                            mime="application/pdf",
                            use_container_width=True,
                            key=f"dl_pdf_adm_{ass_u['id']}"
                        )
                    else:
                        st.caption("Aguardando assinatura do termo")
                        with st.popover("🔑 Resetar Senha", use_container_width=True):
                            nova_s_adm = st.text_input("Nova senha temporária:", value="", type="password", placeholder="Mín. 6 caracteres", key=f"adm_rst_s_{u_p['id']}")
                            if st.button("Confirmar Reset", type="primary", use_container_width=True, key=f"btn_adm_rst_{u_p['id']}"):
                                ok_ar, msg_ar = admin_resetar_senha_usuario(u_p["id"], nova_s_adm)
                                if ok_ar:
                                    st.success(msg_ar)
                                else:
                                    st.error(msg_ar)
                with c_tp3:
                    if ass_u:
                        if st.button("📧 Enviar p/ E-mail", key=f"btn_reenv_pdf_{ass_u['id']}", use_container_width=True):
                            ok_re, msg_re = termo_piloto.enviar_termo_assinado_email(
                                pdf_bytes=ass_u["pdf_blob"],
                                nome_assinante=ass_u["nome_assinante"],
                                usuario=ass_u["usuario"],
                                cpf=ass_u["cpf"],
                                email_participante=ass_u["email_participante"],
                                autoriza_gravacao=ass_u["autoriza_gravacao"],
                                protocolo=ass_u["protocolo"],
                                hash_sha256=ass_u["hash_sha256"],
                                assinado_em_str=ass_u["assinado_em"],
                                smtp_cfg=smtp_cfg_now,
                            )
                            atualizar_status_email_termo(ass_u["id"], ok_re, msg_re)
                            if ok_re:
                                st.success(msg_re)
                            else:
                                st.warning(msg_re)
                    else:
                        with st.popover("📲 Convite WhatsApp", use_container_width=True):
                            st.code(
                                f"Olá, {u_p['nome'].split()[0]}! 👑\n\n"
                                f"Para facilitar (sem precisar usar o GOV.BR!), já liberei seu acesso ao Teste Piloto do *EconomyContY* e coloquei o Termo de Participação para você assinar direto dentro do aplicativo em 10 segundos:\n\n"
                                f"🔗 *Link:* https://economyconty.streamlit.app\n"
                                f"👤 *Usuário:* `{u_p['usuario']}`\n"
                                f"🔑 *Senha inicial:* `piloto2026`\n\n"
                                f"Assim que entrar, vai aparecer o Termo na tela — é só confirmar seu nome e CPF e clicar em *Assinar Eletronicamente* para liberar o app! Qualquer dúvida, me chama aqui. 💛\n"
                                f"— *Emanuela Freires • EconomyContY*",
                                language="markdown"
                            )

    with tab_t_novo:
        st.caption("Crie rapidamente o acesso de mais participantes do Teste Piloto (até 10 participantes). No 1º login, o Termo de Participação e Uso aparecerá automaticamente para assinatura eletrônica.")
        with st.form("form_criar_participante_piloto", clear_on_submit=True):
            cn1, cn2 = st.columns(2)
            with cn1:
                pil_nome = st.text_input("Nome Completo do Participante *", placeholder="Ex: João da Silva")
                pil_user = st.text_input("Usuário de Login (sem espaços) *", placeholder="Ex: joao.silva")
            with cn2:
                pil_email = st.text_input("E-mail do Participante (Opcional)", placeholder="Ex: joao@email.com")
                pil_senha = st.text_input("Senha Inicial *", value="", type="password", placeholder="Defina uma senha inicial (mín. 6 caracteres)")
            if st.form_submit_button("➕ CRIAR ACESSO DE TESTE PILOTO", use_container_width=True):
                if not pil_nome.strip() or not pil_user.strip() or not pil_senha.strip():
                    st.warning("⚠️ Preencha Nome Completo, Usuário e Senha Inicial.")
                else:
                    ok_pil, msg_pil, _ = cadastrar_participante_piloto(pil_user, pil_nome, pil_senha, pil_email)
                    if ok_pil:
                        st.success(msg_pil)
                        st.rerun()
                    else:
                        st.error(msg_pil)

    with tab_t_smtp:
        st.caption("Configure abaixo para receber automaticamente no seu e-mail o **PDF oficial assinado** no exato momento em que cada participante assinar o termo dentro do aplicativo.")
        cfg_smtp_ed = _db_cfg_adm.obter_config_comercial()
        with st.form("form_config_smtp_termos"):
            cs1, cs2 = st.columns(2)
            with cs1:
                in_email_dest = st.text_input(
                    "📥 Seu E-mail que receberá os PDFs Assinados *",
                    value=cfg_smtp_ed.get("email_destino_termos", "emanuela.freimed@gmail.com"),
                    placeholder="emanuela.freimed@gmail.com"
                )
                in_smtp_rem = st.text_input(
                    "📤 E-mail Remetente SMTP (Ex: seu Gmail)",
                    value=cfg_smtp_ed.get("smtp_remetente", "emanuela.freimed@gmail.com"),
                    placeholder="emanuela.freimed@gmail.com"
                )
                in_smtp_pass = st.text_input(
                    "🔑 Senha de App (16 dígitos do Google / Outlook)",
                    value=cfg_smtp_ed.get("smtp_senha_app", ""),
                    type="password",
                    help="No Gmail: Conta Google -> Segurança -> Verificação em 2 etapas -> Senhas de app (gera uma senha de 16 letras segura só para o app)."
                )
            with cs2:
                in_smtp_srv = st.text_input(
                    "🌐 Servidor SMTP",
                    value=cfg_smtp_ed.get("smtp_servidor", "smtp.gmail.com"),
                    help="Gmail: smtp.gmail.com (porta 587) | Outlook/Hotmail: smtp-mail.outlook.com (porta 587)"
                )
                in_smtp_port = st.text_input(
                    "🔌 Porta SMTP",
                    value=cfg_smtp_ed.get("smtp_porta", "587")
                )
            c_sm_b1, c_sm_b2 = st.columns(2)
            with c_sm_b1:
                salvar_smtp_btn = st.form_submit_button("💾 Salvar Configuração de E-mail Automático", use_container_width=True)
            with c_sm_b2:
                testar_smtp_btn = st.form_submit_button("🧪 Salvar e Enviar PDF de Teste Agora", use_container_width=True)

            if salvar_smtp_btn or testar_smtp_btn:
                _db_cfg_adm.salvar_config_comercial({
                    "email_destino_termos": in_email_dest,
                    "smtp_remetente": in_smtp_rem,
                    "smtp_senha_app": in_smtp_pass,
                    "smtp_servidor": in_smtp_srv,
                    "smtp_porta": in_smtp_port,
                })
                if testar_smtp_btn:
                    pdf_teste = termo_piloto.gerar_pdf_termo_assinado(
                        nome_assinante="Teste de Envio Automático — EconomyContY",
                        usuario="teste.piloto",
                        cpf="000.000.000-00",
                        email_participante="",
                        autoriza_gravacao=True,
                        base_dir=os.path.dirname(os.path.abspath(__file__)),
                    )
                    ok_tst, msg_tst = termo_piloto.enviar_termo_assinado_email(
                        pdf_bytes=pdf_teste,
                        nome_assinante="Teste de Envio Automático — EconomyContY",
                        usuario="teste.piloto",
                        cpf="000.000.000-00",
                        email_participante="",
                        autoriza_gravacao=True,
                        protocolo="EC-TESTE-OK",
                        hash_sha256="TESTE-DE-VERIFICACAO-SMTP-ECONOMYCONTY",
                        assinado_em_str=datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                        smtp_cfg={
                            "email_destino": in_email_dest,
                            "smtp_email": in_smtp_rem,
                            "smtp_senha": in_smtp_pass,
                            "smtp_servidor": in_smtp_srv,
                            "smtp_porta": int(in_smtp_port or 587),
                        }
                    )
                    if ok_tst:
                        st.success(msg_tst)
                    else:
                        st.error(msg_tst)
                else:
                    st.success("✅ Configuração de e-mail automático salva com sucesso!")

    st.markdown("---")
    st.markdown("#### 🛡️ Segurança de Dados (LGPD) & Termo de Aceite do Programa de Testes")
    st.markdown("""
        <div style='background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.4); border-radius: 10px; padding: 12px 16px; margin-bottom: 12px; font-size: 0.86rem; color: #E2EEF0;'>
            ✅ <b>Status de Conformidade:</b> Termos de Uso e Aviso de Privacidade (LGPD &amp; CDC) v3.0 ativos. Dados isolados por <code>user_id</code> e senhas protegidas com <code>Argon2id</code>.
        </div>
    """, unsafe_allow_html=True)
    with st.expander("📜 Visualizar Termos de Uso e Aviso de Privacidade (LGPD)", expanded=False):
        st.markdown(TERMO_ACEITE_LGPD_TEXTO)

    st.markdown("---")
    st.markdown("#### ✉️ Central de E-mails & Convites Personalizados por Usuário")
    st.caption("Selecione qualquer usuário cadastrado na plataforma (ou digite um novo convidado) para gerar o **E-mail HTML Oficial na paleta da marca** e a **mensagem de WhatsApp** personalizados com o nome, login e e-mail exclusivos dele.")

    usuarios_lista = listar_usuarios_cadastrados()
    opcoes_usr = {"✍️ Preencher Convidado Manualmente": None}
    for u in usuarios_lista:
        email_tag = f" ({u['email']})" if u['email'] else ""
        opcoes_usr[f"👤 {u['nome']} — @{u['usuario']}{email_tag}"] = u

    col_em1, col_em2 = st.columns([1.2, 1.8])
    with col_em1:
        escolha_u = st.selectbox("Selecionar Usuário Cadastrado:", list(opcoes_usr.keys()), key="sel_usr_email_pers")
        dados_u = opcoes_usr[escolha_u]

        val_nome_p = dados_u["nome"] if dados_u else ""
        val_login_p = dados_u["usuario"] if dados_u else ""
        val_email_p = dados_u["email"] if dados_u else ""
        val_senha_p = "123456" if (dados_u and dados_u["usuario"] == "demo") else "Definida no seu cadastro (Argon2id)"

        p_nome = st.text_input("Nome do Participante:", value=val_nome_p, placeholder="Ex: Carlos Mendes", key="em_p_nome")
        p_login = st.text_input("Usuário de Login (@):", value=val_login_p, placeholder="Ex: carlos.mendes", key="em_p_login")
        p_email = st.text_input("E-mail do Participante:", value=val_email_p, placeholder="Ex: carlos@empresa.com", key="em_p_email")
        p_link = st.text_input("Link Oficial do App:", value="https://economyconty.streamlit.app", key="em_p_link")
        p_senha_txt = st.text_input("Texto de Senha exibido no E-mail:", value=val_senha_p, key="em_p_senha")

        _logins_existentes = {u["usuario"].strip().lower() for u in usuarios_lista}
        _login_digitado_norm = p_login.strip().lower()
        if _login_digitado_norm and _login_digitado_norm not in _logins_existentes:
            st.warning(
                f"⚠️ **Atenção:** o usuário **`{_login_digitado_norm}`** ainda **NÃO existe no sistema** "
                "(esta seção apenas gera o texto do convite). Clique no botão abaixo para criar o acesso agora:"
            )
            if st.button(
                f"➕ CRIAR CONTA DE ACESSO PARA @{_login_digitado_norm} AGORA",
                type="primary",
                use_container_width=True,
                key="btn_criar_acesso_central_convites"
            ):
                _senha_criar = p_senha_txt.strip()
                if not p_nome.strip():
                    st.error("Preencha o Nome do Participante antes de criar o acesso.")
                elif not _senha_criar or "Argon2id" in _senha_criar or "SHA-256" in _senha_criar or len(_senha_criar) < 6:
                    st.error("Digite uma senha inicial com pelo menos 6 caracteres no campo 'Texto de Senha exibido no E-mail' (ex: piloto2026).")
                else:
                    ok_cc, msg_cc, _ = cadastrar_participante_piloto(_login_digitado_norm, p_nome.strip(), _senha_criar, p_email.strip())
                    if ok_cc:
                        st.success(msg_cc)
                        st.rerun()
                    else:
                        st.error(msg_cc)
        elif _login_digitado_norm:
            st.success(f"✅ A conta **`@{_login_digitado_norm}`** já está criada e ativa para login no sistema.")

        html_personalizado = gerar_html_email_boas_vindas(
            nome_participante=p_nome or "Participante Convidado",
            usuario_login=p_login or "demo",
            email_destino=p_email,
            link_app=p_link,
            senha_exibicao=p_senha_txt
        )
        txt_whats_personalizado = gerar_texto_whatsapp_boas_vindas(
            nome_participante=p_nome or "Participante Convidado",
            usuario_login=p_login or "demo",
            link_app=p_link,
            senha_exibicao=p_senha_txt
        )

        nome_arq_usr = (p_login.strip().lower() if p_login.strip() else "convidado").replace(" ", "_")
        st.download_button(
            label=f"📥 Baixar E-mail HTML de {(p_nome or 'Convidado').split()[0]} ({nome_arq_usr}.html)",
            data=html_personalizado.encode("utf-8"),
            file_name=f"email_boas_vindas_{nome_arq_usr}.html",
            mime="text/html",
            use_container_width=True,
            key="btn_dl_html_pers"
        )

        with st.expander("📲 Copiar Convite Personalizado para WhatsApp", expanded=False):
            st.code(txt_whats_personalizado, language="markdown")

        with st.expander("🚀 Enviar Direto por E-mail (SMTP Gmail / Outlook)", expanded=False):
            st.caption("Envie o e-mail HTML diretamente daqui usando sua conta Gmail/Outlook (use uma 'Senha de App' do Google).")
            smtp_rem = st.text_input("Seu E-mail Remetente:", placeholder="seuemail@gmail.com", key="smtp_rem_in")
            smtp_pass = st.text_input("Senha de App (16 caracteres):", type="password", key="smtp_pass_in")
            smtp_srv = st.text_input("Servidor SMTP:", value="smtp.gmail.com", key="smtp_srv_in")
            if st.button("📨 DISPARAR E-MAIL PERSONALIZADO AGORA", use_container_width=True, key="btn_send_smtp_pers"):
                with st.spinner(f"Enviando e-mail personalizado para {p_email}..."):
                    ok_env, msg_env = enviar_email_boas_vindas_smtp(
                        destinatario_email=p_email,
                        nome_participante=p_nome or "Participante",
                        usuario_login=p_login or "demo",
                        link_app=p_link,
                        smtp_email=smtp_rem,
                        smtp_senha_app=smtp_pass,
                        smtp_servidor=smtp_srv,
                        senha_exibicao=p_senha_txt
                    )
                    if ok_env:
                        st.success(msg_env)
                    else:
                        st.error(msg_env)

    with col_em2:
        st.markdown(f"**🖼️ Pré-visualização ao Vivo do E-mail de `{(p_nome or 'Participante Convidado')}`:**")
        import streamlit.components.v1 as components
        components.html(html_personalizado, height=680, scrolling=True)
