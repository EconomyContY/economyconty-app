"""
Componentes visuais reutilizáveis de alto contraste e estética executiva para o EconomyContY.
"""

import streamlit as st


def render_cabecalho_pagina(
    icone: str,
    titulo: str,
    subtitulo: str = "",
    tag: str = "ECONOMYCONTY • GESTÃO FINANCEIRA",
    cor_destaque: str = "#FFD86B",
    badge_direita: str = "",
):
    """
    Renderiza um cabeçalho executivo vibrante, de alto contraste e 100% responsivo:
    - Emoji colorido nítido dentro de um medalhão iluminado (nunca vira quadrado branco!).
    - Sem tag <h1> crua do Streamlit (elimina o ícone cinza 🔗 de âncora).
    - Título branco brilhante com luz dourada e subtítulo nítido em #DCEEF2.
    """
    badge_html = ""
    if badge_direita:
        badge_html = (
            f'<div class="notranslate" translate="no" style="'
            f'background: rgba(255, 216, 107, 0.14); '
            f'border: 1px solid rgba(255, 216, 107, 0.45); '
            f'border-radius: 999px; padding: 6px 14px; '
            f'font-size: 0.78rem; color: #FFF3C4; font-weight: 700; '
            f'white-space: nowrap; box-shadow: 0 2px 10px rgba(0,0,0,0.22);">'
            f'{badge_direita}</div>'
        )

    subtitulo_html = ""
    if subtitulo:
        subtitulo_html = (
            f'<div style="margin-top: 5px; color: #DCEEF2; font-size: 0.92rem; '
            f'line-height: 1.42; font-weight: 400;">{subtitulo}</div>'
        )

    tag_html = ""
    if tag:
        tag_html = (
            f'<div class="notranslate" translate="no" style="'
            f'font-size: 0.70rem; font-weight: 800; letter-spacing: 1.3px; '
            f'text-transform: uppercase; color: {cor_destaque}; margin-bottom: 3px;">'
            f'{tag}</div>'
        )

    st.html(
        f'<div style="'
        f'background: linear-gradient(135deg, rgba(18, 68, 86, 0.92) 0%, rgba(10, 34, 44, 0.96) 100%); '
        f'border: 1px solid rgba(255, 216, 107, 0.34); '
        f'border-left: 5px solid {cor_destaque}; '
        f'border-radius: 16px; '
        f'padding: 16px 20px; '
        f'margin-bottom: 18px; '
        f'box-shadow: 0 10px 28px rgba(0, 0, 0, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.08); '
        f'display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">'
        f'<div style="display: flex; align-items: center; gap: 16px; flex: 1; min-width: 240px;">'
        f'<div class="notranslate" translate="no" style="'
        f'width: 54px; height: 54px; border-radius: 14px; flex-shrink: 0; '
        f'background: linear-gradient(145deg, rgba(255, 216, 107, 0.24) 0%, rgba(194, 163, 92, 0.10) 100%); '
        f'border: 1.5px solid rgba(255, 216, 107, 0.58); '
        f'box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28), 0 0 14px rgba(255, 216, 107, 0.16); '
        f'display: flex; align-items: center; justify-content: center; '
        f'font-size: 1.75rem; line-height: 1;">{icone}</div>'
        f'<div style="min-width: 0;">'
        f'{tag_html}'
        f'<div style="'
        f'font-family: \'Playfair Display\', \'Cinzel\', Georgia, serif; '
        f'font-size: clamp(1.38rem, 2.4vw, 1.92rem); '
        f'font-weight: 800; color: #FFFFFF; line-height: 1.18; '
        f'letter-spacing: -0.01em; '
        f'text-shadow: 0 2px 16px rgba(255, 216, 107, 0.24), 0 1px 3px rgba(0, 0, 0, 0.55);">'
        f'{titulo}</div>'
        f'{subtitulo_html}'
        f'</div>'
        f'</div>'
        f'{badge_html}'
        f'</div>'
    )


CSS_GRAFICOS_3D_MODERNO = """
<style>
/* Cartão Elevado com Profundidade 3D (Glassmorphism Executivo) em todos os gráficos Plotly */
[data-testid="stPlotlyChart"] {
    background: linear-gradient(155deg, rgba(16, 58, 74, 0.78) 0%, rgba(7, 24, 33, 0.94) 100%) !important;
    border: 1px solid rgba(255, 216, 107, 0.28) !important;
    border-top: 1.5px solid rgba(255, 232, 160, 0.45) !important;
    border-radius: 18px !important;
    padding: 12px 10px 6px 10px !important;
    margin-bottom: 14px !important;
    box-shadow:
        0 18px 40px rgba(0, 0, 0, 0.48),
        0 6px 14px rgba(0, 0, 0, 0.32),
        inset 0 1px 0 rgba(255, 255, 255, 0.14) !important;
    transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease !important;
    overflow: hidden !important;
}
[data-testid="stPlotlyChart"]:hover {
    transform: translateY(-2px) !important;
    border-color: rgba(255, 216, 107, 0.52) !important;
    box-shadow:
        0 24px 48px rgba(0, 0, 0, 0.56),
        0 0 22px rgba(255, 216, 107, 0.14),
        inset 0 1px 0 rgba(255, 255, 255, 0.20) !important;
}
/* Relevo e sombra projetada 3D real nas barras, fatias de rosca/pizza e curvas */
[data-testid="stPlotlyChart"] .bars .point path {
    filter: drop-shadow(0 8px 10px rgba(0, 0, 0, 0.58)) drop-shadow(0 0 5px rgba(255, 216, 107, 0.14));
    transition: filter 0.2s ease, opacity 0.2s ease;
}
[data-testid="stPlotlyChart"] .bars .point path:hover {
    filter: drop-shadow(0 12px 16px rgba(0, 0, 0, 0.72)) drop-shadow(0 0 12px rgba(255, 216, 107, 0.45));
}
[data-testid="stPlotlyChart"] .pie .slice path {
    filter: drop-shadow(0 10px 14px rgba(0, 0, 0, 0.62));
    transition: filter 0.2s ease;
}
[data-testid="stPlotlyChart"] .pie .slice path:hover {
    filter: drop-shadow(0 14px 20px rgba(0, 0, 0, 0.78)) drop-shadow(0 0 10px rgba(255, 216, 107, 0.35));
}
[data-testid="stPlotlyChart"] .scatterlayer .js-line {
    filter: drop-shadow(0 6px 10px rgba(255, 216, 107, 0.38));
}
[data-testid="stPlotlyChart"] .scatterlayer .points path {
    filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.65));
}
</style>
"""


def estilizar_grafico_3d_moderno(fig):
    """
    Aplica relevo 3D moderno, bordas iluminadas, fatia destacada e tooltip executivo
    em qualquer figura Plotly sem alterar os dados nem os eventos de clique.
    """
    if fig is None or not hasattr(fig, "data") or not hasattr(fig, "update_layout"):
        return fig
    try:
        for tr in fig.data:
            tipo = getattr(tr, "type", "")
            if tipo == "bar":
                try:
                    tr.marker.line.width = 1.4
                    tr.marker.line.color = "rgba(255, 240, 190, 0.52)"
                except Exception:
                    pass
                try:
                    tr.marker.cornerradius = 8
                except Exception:
                    pass
            elif tipo == "pie":
                try:
                    tr.marker.line.width = 2.6
                    tr.marker.line.color = "rgba(7, 24, 33, 0.94)"
                except Exception:
                    pass
                try:
                    vals = list(getattr(tr, "values", []) or [])
                    if vals and len(vals) > 1 and getattr(tr, "pull", None) is None:
                        nums = [float(v) if v is not None else 0.0 for v in vals]
                        idx_max = nums.index(max(nums))
                        tr.pull = [0.055 if i == idx_max else 0.015 for i in range(len(nums))]
                except Exception:
                    pass
            elif tipo == "scatter":
                try:
                    if hasattr(tr, "line") and tr.line is not None:
                        if not getattr(tr.line, "width", None) or tr.line.width < 3:
                            tr.line.width = 3.2
                    if hasattr(tr, "marker") and tr.marker is not None:
                        if not getattr(tr.marker, "size", None) or tr.marker.size < 8:
                            tr.marker.size = 9
                        tr.marker.line.width = 2.0
                        tr.marker.line.color = "#071821"
                except Exception:
                    pass

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            hoverlabel=dict(
                bgcolor="rgba(8, 28, 38, 0.96)",
                bordercolor="#FFD86B",
                font=dict(color="#FFFFFF", size=13),
            ),
        )
        try:
            fig.update_xaxes(gridcolor="rgba(255,255,255,0.06)", zerolinecolor="rgba(255,216,107,0.18)")
            fig.update_yaxes(gridcolor="rgba(255,255,255,0.07)", zerolinecolor="rgba(255,216,107,0.18)")
        except Exception:
            pass
    except Exception:
        pass
    return fig


def instalar_tema_graficos_3d():
    """Injeta CSS 3D Moderno e aplica estilização automática em todas as chamadas de st.plotly_chart."""
    st.html(CSS_GRAFICOS_3D_MODERNO)
    if not getattr(st.plotly_chart, "_ec_3d_patched", False):
        _orig_plotly_chart = st.plotly_chart

        def _plotly_chart_3d(figure_or_data, *args, **kwargs):
            estilizar_grafico_3d_moderno(figure_or_data)
            return _orig_plotly_chart(figure_or_data, *args, **kwargs)

        _plotly_chart_3d._ec_3d_patched = True
        st.plotly_chart = _plotly_chart_3d


def _fmt_brl(valor: float) -> str:
    return f"R$ {float(valor or 0.0):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def calcular_percentuais_503020(
    necessidades: float,
    desejos: float,
    investimentos: float,
    total_despesas: float | None = None,
) -> dict:
    """Calcula os percentuais reais e o diagnóstico de cada caixinha da Regra 50/30/20."""
    nec = max(float(necessidades or 0.0), 0.0)
    des = max(float(desejos or 0.0), 0.0)
    inv = max(float(investimentos or 0.0), 0.0)
    soma_caixas = nec + des + inv
    base = float(total_despesas) if (total_despesas is not None and float(total_despesas) > 0) else soma_caixas

    if base > 0:
        pct_nec = (nec / base) * 100.0
        pct_des = (des / base) * 100.0
        pct_inv = (inv / base) * 100.0
    else:
        pct_nec = 0.0
        pct_des = 0.0
        pct_inv = 0.0

    return {
        "nec": nec,
        "des": des,
        "inv": inv,
        "base": base,
        "pct_nec": pct_nec,
        "pct_des": pct_des,
        "pct_inv": pct_inv,
        "tem_dados": base > 0,
    }


def _svg_termometro_tubo(
    uid: str,
    pct_real: float,
    meta_pct: float,
    cor_principal: str,
    cor_clara: str,
    cor_escura: str,
    alerta_excesso: bool = False,
    tipo_meta: str = "max",
) -> str:
    """
    Desenha um termômetro real 100% em HTML + CSS puro (imune ao sanitizador DOMPurify
    do st.html que remove tags <svg>):
    - Líquido colorido de fundo subindo proporcionalmente ao percentual real (0% a 100%).
    - Haste central de vidro graduado com coluna de líquido e bulbo 3D luminoso na base.
    - Linha tracejada exata da meta (50%, 30% ou 20%) + escala graduada (0% a 100%).
    """
    pct_clamp = max(0.0, min(float(pct_real or 0.0), 100.0))

    # Cores da coluna/bulbo (vermelho vibrante quando estoura o limite)
    cor_col_topo = "#EF4444" if alerta_excesso else cor_clara
    cor_col_meio = "#DC2626" if alerta_excesso else cor_principal
    cor_col_base = "#991B1B" if alerta_excesso else cor_escura
    cor_linha_meta = "#B91C1C" if alerta_excesso else ("#0F766E" if (tipo_meta == "min" and pct_clamp >= meta_pct) else cor_principal)

    # Altura útil da haste interna (120px): 0% fica em bottom=36px (topo do bulbo), 100% em bottom=156px
    haste_px = 120.0
    base_bulbo_px = 36.0
    meta_bottom_px = base_bulbo_px + (meta_pct / 100.0) * haste_px
    onda_height_px = max(24.0, base_bulbo_px + (pct_clamp / 100.0) * haste_px)
    col_fill_pct = max(4.0, pct_clamp) if pct_clamp > 0 else 0.0

    # Marcações da escala graduada (0%, 25%, 50%, 75%, 100%)
    marcas_html = []
    for valor_m in (100, 75, 50, 25, 0):
        b_px = base_bulbo_px + (valor_m / 100.0) * haste_px
        marcas_html.append(
            f'<div style="position:absolute; left:calc(50% + 17px); bottom:{b_px - 6:.1f}px; '
            f'display:flex; align-items:center; gap:4px; z-index:4; pointer-events:none;">'
            f'<span style="width:9px; height:1.6px; background:{cor_principal}; opacity:0.65; display:inline-block; border-radius:2px;"></span>'
            f'<span style="font-size:0.64rem; font-weight:800; color:#334155; line-height:1;">{valor_m}%</span>'
            f'</div>'
        )
    marcas_str = "".join(marcas_html)

    # Bolhas sutis no líquido quando > 8%
    bolhas_html = ""
    if pct_clamp >= 8:
        bolhas_html = (
            '<div style="position:absolute; left:22%; bottom:32px; width:7px; height:7px; border-radius:50%; background:rgba(255,255,255,0.45); z-index:2;"></div>'
            '<div style="position:absolute; right:22%; bottom:46px; width:5px; height:5px; border-radius:50%; background:rgba(255,255,255,0.38); z-index:2;"></div>'
            '<div style="position:absolute; left:30%; bottom:56px; width:4px; height:4px; border-radius:50%; background:rgba(255,255,255,0.34); z-index:2;"></div>'
        )

    return (
        f'<div class="ec-thermo-chamber ec-thermo-{uid}" style="'
        f'position:relative; width:100%; height:184px; border-radius:20px; overflow:hidden; '
        f'background:linear-gradient(180deg, #FBF8F1 0%, #F1EBE0 100%); '
        f'border:1.5px solid rgba(15, 59, 76, 0.16); '
        f'box-shadow:inset 0 2px 8px rgba(15, 23, 42, 0.06);">'
        # Líquido translúcido de fundo subindo proporcionalmente ao percentual real
        f'<div style="position:absolute; left:-6%; right:-6%; bottom:0; height:{onda_height_px:.1f}px; '
        f'background:linear-gradient(180deg, {cor_col_topo}44 0%, {cor_col_meio}77 55%, {cor_col_base}99 100%); '
        f'border-top:2px solid {cor_col_meio}88; border-radius:42% 42% 0 0 / 12px 12px 0 0; '
        f'transition:height 0.4s ease; z-index:1;"></div>'
        f'{bolhas_html}'
        # Linha tracejada da Meta + pílula esquerda
        f'<div style="position:absolute; left:8px; right:8px; bottom:{meta_bottom_px:.1f}px; '
        f'border-top:2px dashed {cor_linha_meta}; opacity:0.88; z-index:3; pointer-events:none;"></div>'
        f'<div style="position:absolute; left:8px; bottom:{meta_bottom_px + 3:.1f}px; z-index:5; '
        f'background:{cor_linha_meta}; color:#FFFFFF; font-size:0.62rem; font-weight:800; '
        f'padding:2px 7px; border-radius:999px; letter-spacing:0.2px; '
        f'box-shadow:0 2px 6px rgba(0,0,0,0.18);">Meta {int(meta_pct)}%</div>'
        # Escala graduada à direita
        f'{marcas_str}'
        # Haste de vidro do termômetro (centralizada)
        f'<div style="position:absolute; left:50%; transform:translateX(-50%); bottom:30px; '
        f'width:26px; height:136px; border-radius:13px 13px 4px 4px; '
        f'background:linear-gradient(90deg, rgba(255,255,255,0.92) 0%, rgba(241,245,249,0.75) 55%, rgba(203,213,225,0.82) 100%); '
        f'border:2px solid {cor_col_meio}; box-shadow:0 4px 12px rgba(15,23,42,0.16), inset 2px 0 4px rgba(255,255,255,0.8); '
        f'z-index:4; overflow:hidden; display:flex; align-items:flex-end; justify-content:center; padding:3px;">'
        # Coluna interna de líquido subindo dentro da haste
        f'<div style="width:100%; height:{col_fill_pct:.1f}%; border-radius:8px 8px 2px 2px; '
        f'background:linear-gradient(90deg, {cor_col_topo} 0%, {cor_col_meio} 52%, {cor_col_base} 100%); '
        f'box-shadow:inset 2px 0 4px rgba(255,255,255,0.45); transition:height 0.4s ease;"></div>'
        # Reflexo vertical sutil no vidro
        f'<div style="position:absolute; top:8px; bottom:8px; left:4px; width:3px; border-radius:3px; '
        f'background:rgba(255,255,255,0.58); pointer-events:none;"></div>'
        f'</div>'
        # Bulbo circular 3D luminoso na base do termômetro
        f'<div style="position:absolute; left:50%; transform:translateX(-50%); bottom:8px; '
        f'width:42px; height:42px; border-radius:50%; background:#FFFFFF; '
        f'border:2.2px solid {cor_col_meio}; box-shadow:0 4px 12px rgba(15,23,42,0.24); '
        f'z-index:5; display:flex; align-items:center; justify-content:center;">'
        f'<div style="width:32px; height:32px; border-radius:50%; position:relative; '
        f'background:radial-gradient(circle at 35% 30%, #FFFFFF 0%, {cor_col_topo} 32%, {cor_col_meio} 72%, {cor_col_base} 100%);">'
        f'<div style="position:absolute; top:5px; left:6px; width:9px; height:6px; border-radius:50%; '
        f'background:rgba(255,255,255,0.68); transform:rotate(-25deg);"></div>'
        f'</div>'
        f'</div>'
        f'</div>'
    )


def gerar_html_termometro_3_caixinhas(
    necessidades: float,
    desejos: float,
    investimentos: float,
    total_despesas: float | None = None,
    periodo_rotulo: str = "",
    logo_b64: str = "",
    renda_referencia: float = 0.0,
    mostrar_cabecalho_marca: bool = True,
    clicavel: bool = False,
    card_id_prefix: str = "ec_th",
) -> str:
    """
    Gera o HTML/SVG completo do Termômetro Visual da Regra 50/30/20 inspirado na arte
    oficial EconomyContY (3 tubos verticais com medalhão no topo, líquido ondulado e bulbo inferior).
    """
    calc = calcular_percentuais_503020(necessidades, desejos, investimentos, total_despesas)
    nec, des, inv = calc["nec"], calc["des"], calc["inv"]
    pct_nec, pct_des, pct_inv = calc["pct_nec"], calc["pct_des"], calc["pct_inv"]
    tem_dados = calc["tem_dados"]

    # Ícones SVG brancos nítidos nos medalhões (Casa, Coração, Cofrinho R$)
    ico_casa = (
        '<svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3 10.5L12 3l9 7.5" />'
        '<path d="M5 9.5V20a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9.5" />'
        '<path d="M9.5 21v-6h5v6" />'
        '</svg>'
    )
    ico_coracao = (
        '<svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 20.5s-7.5-4.8-9.2-9.2C1.6 8.1 3.7 4.5 7.2 4.5c2 0 3.7 1.1 4.8 2.8 1.1-1.7 2.8-2.8 4.8-2.8 3.5 0 5.6 3.6 4.4 6.8-1.7 4.4-9.2 9.2-9.2 9.2z" />'
        '</svg>'
    )
    ico_cofrinho = (
        '<svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="5.5" r="2.6" />'
        '<path d="M5.5 13.5c0-3.3 2.9-5.5 6.8-5.5 3.3 0 6.2 1.8 6.9 4.5H21v3h-1.8c-.6 1.5-1.7 2.6-3.2 3.2V21h-2.4v-1.6h-3.6V21H7.6v-2.1c-1.3-.9-2.1-2.4-2.1-4.4z" />'
        '<path d="M5.5 13.5c-1.2 0-2-.7-2-1.7" />'
        '<circle cx="16.2" cy="12.6" r="0.8" fill="#FFFFFF" />'
        '</svg>'
    )

    # Diagnósticos claros e objetivos para cada caixinha
    if not tem_dados:
        st_nec = ("⏳ Aguardando lançamentos", "#475569", "#EEF2F6")
        st_des = ("⏳ Aguardando lançamentos", "#475569", "#EEF2F6")
        st_inv = ("⏳ Aguardando lançamentos", "#475569", "#EEF2F6")
    else:
        if pct_nec > 50.0:
            st_nec = (f"⚠️ Acima em +{pct_nec - 50.0:.1f}%", "#B91C1C", "#FEE2E2")
        else:
            st_nec = ("✅ Dentro da meta (máx 50%)", "#0F766E", "#CCFBF1")

        if pct_des > 30.0:
            st_des = (f"⚠️ Acima em +{pct_des - 30.0:.1f}%", "#B91C1C", "#FEE2E2")
        else:
            st_des = ("✅ Dentro da meta (máx 30%)", "#0F766E", "#CCFBF1")

        if pct_inv >= 20.0:
            st_inv = ("🏆 Meta atingida! (≥ 20%)", "#0F766E", "#CCFBF1")
        else:
            st_inv = (f"🎯 Falta {max(20.0 - pct_inv, 0.0):.1f}% para 20%", "#92400E", "#FEF3C7")

    caixas = [
        {
            "uid": "nec",
            "titulo": "Essencial",
            "subtitulo": "Moradia, contas, alimentação e transporte",
            "pct": pct_nec,
            "meta": 50.0,
            "meta_txt": "Meta: máx 50%",
            "tipo_meta": "max",
            "valor": nec,
            "teto_renda": renda_referencia * 0.50 if renda_referencia > 0 else 0.0,
            "cor": "#114B5F",
            "cor_clara": "#2A7B96",
            "cor_escura": "#0A303E",
            "icone": ico_casa,
            "alerta": tem_dados and (pct_nec > 50.0),
            "status": st_nec,
        },
        {
            "uid": "des",
            "titulo": "Estilo de vida",
            "subtitulo": "Lazer, delivery, viagens e compras",
            "pct": pct_des,
            "meta": 30.0,
            "meta_txt": "Meta: máx 30%",
            "tipo_meta": "max",
            "valor": des,
            "teto_renda": renda_referencia * 0.30 if renda_referencia > 0 else 0.0,
            "cor": "#6B1D4A",
            "cor_clara": "#9C326F",
            "cor_escura": "#4A1032",
            "icone": ico_coracao,
            "alerta": tem_dados and (pct_des > 30.0),
            "status": st_des,
        },
        {
            "uid": "inv",
            "titulo": "Futuro",
            "subtitulo": "Reserva, investimentos e metas",
            "pct": pct_inv,
            "meta": 20.0,
            "meta_txt": "Meta: mín 20%",
            "tipo_meta": "min",
            "valor": inv,
            "teto_renda": renda_referencia * 0.20 if renda_referencia > 0 else 0.0,
            "cor": "#B58D46",
            "cor_clara": "#D8B46E",
            "cor_escura": "#8C682A",
            "icone": ico_cofrinho,
            "alerta": False,
            "status": st_inv,
        },
    ]

    cards_html = []
    for cx in caixas:
        svg_tubo = _svg_termometro_tubo(
            uid=cx["uid"],
            pct_real=cx["pct"],
            meta_pct=cx["meta"],
            cor_principal=cx["cor"],
            cor_clara=cx["cor_clara"],
            cor_escura=cx["cor_escura"],
            alerta_excesso=cx["alerta"],
            tipo_meta=cx["tipo_meta"],
        )
        cor_num = "#B91C1C" if cx["alerta"] else cx["cor"]
        pct_fmt = f"{cx['pct']:.1f}%".replace(".", ",")
        val_fmt = _fmt_brl(cx["valor"])
        st_txt, st_fg, st_bg = cx["status"]
        teto_html = ""
        if cx["teto_renda"] > 0:
            rot_t = "Alvo ideal" if cx["tipo_meta"] == "min" else "Teto ideal"
            teto_html = (
                f'<div style="font-size:0.72rem; color:#64748B; margin-top:2px;">'
                f'{rot_t}: <b>{_fmt_brl(cx["teto_renda"])}</b></div>'
            )

        # Badge de status pulsante quando estoura limite ou comemorativo quando bate 20%
        anim_badge = ""
        if cx["alerta"]:
            anim_badge = "animation: ecPulseAlert 1.7s ease-in-out infinite; border: 1.5px solid #EF4444;"
        elif cx["uid"] == "inv" and tem_dados and cx["pct"] >= 20.0:
            anim_badge = "animation: ecGlowGold 2.2s ease-in-out infinite; border: 1.5px solid #10B981;"

        cls_clicavel = " ec-thermo-clickable" if clicavel else ""
        dica_clique = (
            f'<div style="font-size:0.70rem; color:{cx["cor"]}; font-weight:700; opacity:0.85; margin-top:2px;">'
            f'🔍 Toque para revisar lançamentos</div>'
            if clicavel else ""
        )

        cards_html.append(
            f'<div id="{card_id_prefix}_{cx["uid"]}" class="ec-thermo-col{cls_clicavel}" style="position:relative; padding-top:34px; display:flex; flex-direction:column;">'
            # Medalhão circular sobreposto no topo com o percentual da meta (50%, 30%, 20%)
            f'<div style="position:absolute; top:0; left:50%; transform:translateX(-50%); z-index:6; '
            f'width:68px; height:68px; border-radius:50%; background:#FDFBF7; '
            f'border:2px solid {"#DC2626" if cx["alerta"] else cx["cor"]}; box-shadow:0 6px 16px rgba(15, 23, 42, 0.16); '
            f'display:flex; align-items:center; justify-content:center;">'
            f'<div style="width:56px; height:56px; border-radius:50%; '
            f'background:linear-gradient(145deg, {cx["cor_clara"]} 0%, {cx["cor"]} 60%, {cx["cor_escura"]} 100%); '
            f'display:flex; align-items:center; justify-content:center;">'
            f'<span style="font-family:\'Playfair Display\', Georgia, serif; font-size:1.18rem; '
            f'font-weight:900; color:#FFFFFF; letter-spacing:-0.02em; line-height:1; '
            f'text-shadow:0 1px 3px rgba(0,0,0,0.28);">{int(cx["meta"])}%</span>'
            f'</div>'
            f'</div>'
            # Corpo da cápsula do termômetro
            f'<div class="ec-thermo-body" style="flex:1; background:#FFFFFF; border:2px solid {"#DC2626" if cx["alerta"] else cx["cor"]}; border-radius:26px; '
            f'padding:44px 14px 14px 14px; text-align:center; '
            f'box-shadow:{"0 12px 28px rgba(220, 38, 38, 0.22)" if cx["alerta"] else "0 12px 26px rgba(15, 35, 45, 0.10)"}, inset 0 1px 0 rgba(255,255,255,0.9); '
            f'display:flex; flex-direction:column; justify-content:space-between; gap:8px;">'
            f'<div>'
            f'<div style="font-family:\'Playfair Display\', Georgia, serif; font-size:clamp(1.9rem, 3.2vw, 2.45rem); '
            f'font-weight:800; color:{cor_num}; line-height:1.05; letter-spacing:-0.02em;">{pct_fmt}</div>'
            f'<div style="font-family:\'Playfair Display\', Georgia, serif; font-size:1.18rem; font-weight:800; '
            f'color:{cx["cor"]}; margin-top:3px;">{cx["titulo"]}</div>'
            f'<div style="font-size:0.77rem; color:#475569; line-height:1.32; min-height:2.1rem; margin:4px auto 6px auto; max-width:205px;">'
            f'{cx["subtitulo"]}</div>'
            f'<div style="display:inline-block; background:#F8F5EE; border:1px solid rgba(194,155,89,0.45); '
            f'border-radius:999px; padding:4px 12px; font-size:0.86rem; font-weight:800; color:#0F2C38;">{val_fmt}</div>'
            f'{teto_html}'
            f'</div>'
            # Termômetro HTML/CSS real com tubo graduado, líquido e bulbo 3D
            f'<div style="margin-top:4px;">{svg_tubo}</div>'
            # Badge de status na base
            f'<div style="background:{st_bg}; color:{st_fg}; border-radius:999px; padding:5px 10px; '
            f'font-size:0.75rem; font-weight:800; letter-spacing:0.1px; {anim_badge}">{st_txt}</div>'
            f'{dica_clique}'
            f'</div>'
            f'</div>'
        )

    # Cabeçalho limpo e direto: apenas "Termômetro" (+ pílula discreta do período)
    periodo_pill = ""
    if periodo_rotulo:
        periodo_pill = (
            f'<div style="margin-top:6px;">'
            f'<span style="display:inline-block; background:#0F3B4C; color:#FFE28A; '
            f'border:1px solid #C8A562; border-radius:999px; padding:3px 13px; '
            f'font-size:0.76rem; font-weight:700; letter-spacing:0.3px;">📅 {periodo_rotulo}</span>'
            f'</div>'
        )

    cabecalho_html = (
        f'<div style="text-align:center; margin-bottom:16px;">'
        f'<div style="display:flex; align-items:center; justify-content:center; gap:12px;">'
        f'<span style="height:1.5px; width:40px; background:linear-gradient(90deg, transparent, #C8A562);"></span>'
        f'<span style="font-family:\'Playfair Display\', Georgia, serif; font-size:clamp(1.65rem, 3vw, 2.2rem); '
        f'font-weight:800; color:#0F3B4C; line-height:1.1; letter-spacing:-0.01em;">Termômetro</span>'
        f'<span style="height:1.5px; width:40px; background:linear-gradient(90deg, #C8A562, transparent);"></span>'
        f'</div>'
        f'{periodo_pill}'
        f'</div>'
    )

    aviso_vazio_html = ""
    if not tem_dados:
        aviso_vazio_html = (
            '<div style="margin-top:14px; background:#EFF6FF; border:1px solid #BFDBFE; border-radius:12px; '
            'padding:10px 14px; text-align:center; font-size:0.83rem; color:#1E3A8A; font-weight:600;">'
            '💡 Ainda não há despesas lançadas neste período. Use os atalhos abaixo para registrar seus gastos nas 3 Caixinhas ou alterne o período acima!'
            '</div>'
        )

    html = (
        '<style>'
        '@keyframes ecPulseAlert { 0%, 100% { box-shadow: 0 0 0 0 rgba(239,68,68,0.48); } 50% { box-shadow: 0 0 0 7px rgba(239,68,68,0); } }'
        '@keyframes ecGlowGold { 0%, 100% { box-shadow: 0 0 0 0 rgba(16,185,129,0.45); } 50% { box-shadow: 0 0 0 7px rgba(16,185,129,0); } }'
        '.ec-thermo-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; align-items: stretch; }'
        '.ec-thermo-clickable { cursor: pointer; transition: transform 0.16s ease; }'
        '.ec-thermo-clickable:hover { transform: translateY(-4px); }'
        '.ec-thermo-clickable:hover .ec-thermo-body { box-shadow: 0 18px 34px rgba(15, 35, 45, 0.22) !important; }'
        '@media (max-width: 760px) { '
        '  .ec-thermo-grid { grid-template-columns: 1fr; gap: 22px; } '
        '  .ec-thermo-shell { padding: 20px 14px 18px 14px !important; border-radius: 24px !important; } '
        '}'
        '</style>'
        '<div class="ec-thermo-shell notranslate" translate="no" style="'
        'background: linear-gradient(180deg, #FDFBF7 0%, #F5EFE3 100%); '
        'border: 2.5px solid #C8A562; '
        'border-radius: 32px; '
        'padding: 26px 24px 22px 24px; '
        'margin: 6px 0 18px 0; '
        'box-shadow: 0 22px 48px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.95);">'
        f'{cabecalho_html}'
        f'<div class="ec-thermo-grid">{"".join(cards_html)}</div>'
        f'{aviso_vazio_html}'
        # Rodapé oficial igual à Imagem 2
        '<div style="display:flex; justify-content:center; margin-top:18px;">'
        '<div style="display:inline-flex; align-items:center; gap:9px; background:#FFFFFF; '
        'border:1.4px solid #D7BE88; border-radius:999px; padding:7px 20px; '
        'box-shadow:0 4px 12px rgba(15, 35, 45, 0.08);">'
        '<span style="width:24px; height:24px; border-radius:50%; border:1.2px solid #C8A562; '
        'display:inline-flex; align-items:center; justify-content:center; color:#B58D46; font-size:0.82rem;">⚖️</span>'
        '<span style="font-size:0.86rem; font-weight:700; color:#0F3B4C; letter-spacing:0.15px;">'
        'Equilibre. Priorize. Construa seu futuro.</span>'
        '</div>'
        '</div>'
        '</div>'
    )
    return html


def avaliar_alertas_termometro_503020(
    necessidades: float,
    desejos: float,
    investimentos: float,
    total_despesas: float | None = None,
) -> dict:
    """
    Avalia as regras de alerta do Termômetro 50/30/20:
    - Alerta de excesso quando Essencial > 50% ou Estilo de vida > 30%.
    - Parabéns motivacional quando Futuro (Reserva/Investimentos) >= 20%.
    """
    calc = calcular_percentuais_503020(necessidades, desejos, investimentos, total_despesas)
    tem_dados = calc["tem_dados"]
    pct_nec = calc["pct_nec"]
    pct_des = calc["pct_des"]
    pct_inv = calc["pct_inv"]

    excessos = []
    if tem_dados and pct_nec > 50.0:
        excessos.append({
            "caixinha": "Essencial (50%)",
            "pct": pct_nec,
            "meta": 50.0,
            "excesso": pct_nec - 50.0,
            "valor": calc["nec"],
        })
    if tem_dados and pct_des > 30.0:
        excessos.append({
            "caixinha": "Estilo de vida (30%)",
            "pct": pct_des,
            "meta": 30.0,
            "excesso": pct_des - 30.0,
            "valor": calc["des"],
        })

    meta_futuro_atingida = bool(tem_dados and pct_inv >= 20.0)
    return {
        "tem_dados": tem_dados,
        "alerta_limite": len(excessos) > 0,
        "excessos": excessos,
        "meta_futuro_atingida": meta_futuro_atingida,
        "pct_nec": pct_nec,
        "pct_des": pct_des,
        "pct_inv": pct_inv,
        "valor_inv": calc["inv"],
    }


def _script_som_termometro(tipo_som: str, nonce: int) -> str:
    """
    Gera script Web Audio API sem arquivos externos:
    - tipo_som == 'alerta': bipe duplo suave de alerta de limite ultrapassado.
    - tipo_som == 'parabens': acorde ascendente alegre de conquista (meta 20%).
    Se o navegador bloquear autoplay antes do 1º clique, registra um listener de 1 toque.
    """
    if tipo_som == "alerta":
        notas_js = "[{f:880,d:0.13,t:0.0,type:'triangle',g:0.16},{f:659.25,d:0.16,t:0.16,type:'triangle',g:0.16},{f:880,d:0.13,t:0.38,type:'triangle',g:0.14},{f:659.25,d:0.20,t:0.54,type:'triangle',g:0.14}]"
    else:
        notas_js = "[{f:523.25,d:0.14,t:0.0,type:'sine',g:0.16},{f:659.25,d:0.14,t:0.12,type:'sine',g:0.16},{f:783.99,d:0.16,t:0.24,type:'sine',g:0.17},{f:1046.5,d:0.36,t:0.37,type:'sine',g:0.18}]"

    return (
        f"<!-- som:{tipo_som}:{nonce} -->"
        "<script>"
        "(function(){"
        f"  var notas = {notas_js};"
        "  function tocarAgora(){"
        "    try{"
        "      var Ctx = window.parent.AudioContext || window.parent.webkitAudioContext || window.AudioContext || window.webkitAudioContext;"
        "      if(!Ctx) return false;"
        "      var ctx = new Ctx();"
        "      if(ctx.state === 'suspended'){ ctx.resume(); }"
        "      if(ctx.state === 'suspended') return false;"
        "      var t0 = ctx.currentTime + 0.02;"
        "      notas.forEach(function(n){"
        "        var osc = ctx.createOscillator();"
        "        var gain = ctx.createGain();"
        "        osc.type = n.type;"
        "        osc.frequency.setValueAtTime(n.f, t0 + n.t);"
        "        gain.gain.setValueAtTime(0.001, t0 + n.t);"
        "        gain.gain.exponentialRampToValueAtTime(n.g, t0 + n.t + 0.02);"
        "        gain.gain.exponentialRampToValueAtTime(0.0008, t0 + n.t + n.d);"
        "        osc.connect(gain);"
        "        gain.connect(ctx.destination);"
        "        osc.start(t0 + n.t);"
        "        osc.stop(t0 + n.t + n.d + 0.03);"
        "      });"
        "      return true;"
        "    }catch(e){ return false; }"
        "  }"
        "  if(!tocarAgora()){"
        "    var pdoc = window.parent.document;"
        "    var desbloquear = function(){"
        "      tocarAgora();"
        "      pdoc.removeEventListener('pointerdown', desbloquear, true);"
        "      pdoc.removeEventListener('keydown', desbloquear, true);"
        "    };"
        "    pdoc.addEventListener('pointerdown', desbloquear, true);"
        "    pdoc.addEventListener('keydown', desbloquear, true);"
        "  }"
        "})();"
        "</script>"
    )


def gerar_html_alertas_termometro(info_alerta: dict) -> str:
    """Gera o HTML dos banners de alerta de excesso e de parabéns pela meta de 20%."""
    blocos = []

    if info_alerta.get("alerta_limite"):
        detalhes = []
        for ex in info_alerta["excessos"]:
            pct_f = f"{ex['pct']:.1f}%".replace(".", ",")
            exc_f = f"+{ex['excesso']:.1f}%".replace(".", ",")
            detalhes.append(
                f"<b>{ex['caixinha']}</b> está em <b style='color:#FCA5A5;'>{pct_f}</b> ({exc_f} acima do teto ideal)"
            )
        txt_det = " • ".join(detalhes)
        blocos.append(
            '<div class="notranslate" translate="no" style="'
            'background: linear-gradient(135deg, rgba(127, 29, 29, 0.94) 0%, rgba(69, 10, 10, 0.96) 100%); '
            'border: 1.8px solid #F87171; border-left: 6px solid #EF4444; '
            'border-radius: 16px; padding: 13px 18px; margin: 4px 0 10px 0; '
            'display: flex; align-items: center; gap: 14px; '
            'box-shadow: 0 10px 26px rgba(220, 38, 38, 0.32);">'
            '<div style="width: 44px; height: 44px; border-radius: 50%; flex-shrink: 0; '
            'background: rgba(239, 68, 68, 0.25); border: 1.5px solid #FCA5A5; '
            'display: flex; align-items: center; justify-content: center; font-size: 1.4rem;">🚨</div>'
            '<div style="flex: 1; min-width: 0;">'
            '<div style="font-size: 0.74rem; font-weight: 800; letter-spacing: 1px; text-transform: uppercase; color: #FCA5A5;">'
            'SINAL DE ALERTA • LIMITE DE DESPESAS ULTRAPASSADO</div>'
            f'<div style="font-size: 0.92rem; color: #FFFFFF; margin-top: 2px; line-height: 1.4;">'
            f'{txt_det}. Hora de revisar seus gastos para equilibrar o mês!</div>'
            '</div>'
            '</div>'
        )

    if info_alerta.get("meta_futuro_atingida"):
        pct_inv_f = f"{info_alerta['pct_inv']:.1f}%".replace(".", ",")
        val_inv_f = _fmt_brl(info_alerta.get("valor_inv", 0.0))
        blocos.append(
            '<div class="notranslate" translate="no" style="'
            'background: linear-gradient(135deg, rgba(6, 78, 59, 0.95) 0%, rgba(15, 59, 76, 0.96) 100%); '
            'border: 1.8px solid #FFD86B; border-left: 6px solid #10B981; '
            'border-radius: 16px; padding: 13px 18px; margin: 4px 0 10px 0; '
            'display: flex; align-items: center; gap: 14px; '
            'box-shadow: 0 10px 26px rgba(16, 185, 129, 0.28);">'
            '<div style="width: 44px; height: 44px; border-radius: 50%; flex-shrink: 0; '
            'background: rgba(255, 216, 107, 0.22); border: 1.5px solid #FFD86B; '
            'display: flex; align-items: center; justify-content: center; font-size: 1.45rem;">🏆</div>'
            '<div style="flex: 1; min-width: 0;">'
            '<div style="font-size: 0.74rem; font-weight: 800; letter-spacing: 1px; text-transform: uppercase; color: #FFE28A;">'
            'PARABÉNS! META DE FUTURO &amp; RESERVA ATINGIDA 🎉</div>'
            f'<div style="font-size: 0.92rem; color: #FFFFFF; margin-top: 2px; line-height: 1.4;">'
            f'Excelente disciplina! Você destinou <b style="color:#6EE7B7;">{pct_inv_f}</b> ({val_inv_f}) para sua caixinha '
            f'<b>Futuro (20%)</b>. Continue construindo seu patrimônio e sua tranquilidade!</div>'
            '</div>'
            '</div>'
        )

    return "".join(blocos)


def render_alertas_termometro_503020(
    necessidades: float,
    desejos: float,
    investimentos: float,
    total_despesas: float | None = None,
    periodo_chave: str = "",
    som_ativo: bool = True,
    permitir_baloes: bool = True,
    key_prefix: str = "termo",
):
    """
    Exibe os alertas visuais, dispara balões de parabéns quando Futuro >= 20%
    e toca o sinal sonoro (Web Audio API) sem arquivos externos.
    """
    import time as _t_al
    import streamlit.components.v1 as _comp_snd

    info = avaliar_alertas_termometro_503020(necessidades, desejos, investimentos, total_despesas)
    if not info["alerta_limite"] and not info["meta_futuro_atingida"]:
        return info

    html_alertas = gerar_html_alertas_termometro(info)
    if html_alertas:
        st.html(html_alertas)

    # Botões discretos para testar/ouvir o som a qualquer momento (também serve como fallback caso o browser bloqueie autoplay)
    som_manual = None
    c_s1, c_s2, _ = st.columns([1.25, 1.35, 2.4])
    if info["alerta_limite"]:
        with c_s1:
            if st.button("🔊 Ouvir Sinal de Alerta", key=f"{key_prefix}_btn_som_alerta", use_container_width=True):
                som_manual = "alerta"
    if info["meta_futuro_atingida"]:
        with (c_s2 if info["alerta_limite"] else c_s1):
            if st.button("🎉 Celebrar Meta 20%", key=f"{key_prefix}_btn_som_parabens", use_container_width=True):
                som_manual = "parabens"
                st.balloons()

    # Controle para não repetir balões/som infinitamente a cada clique na mesma tela
    assinatura = f"{periodo_chave}|{round(info['pct_nec'],1)}|{round(info['pct_des'],1)}|{round(info['pct_inv'],1)}"
    chave_state_som = f"_ultimo_som_{key_prefix}"
    chave_state_bal = f"_ultimos_baloes_{key_prefix}"

    if permitir_baloes and info["meta_futuro_atingida"]:
        if st.session_state.get(chave_state_bal) != assinatura:
            st.session_state[chave_state_bal] = assinatura
            st.balloons()

    tipo_tocar = som_manual
    if not tipo_tocar and som_ativo and st.session_state.get(chave_state_som) != assinatura:
        st.session_state[chave_state_som] = assinatura
        # Prioriza som de parabéns se bateu 20% sem excesso, ou alerta se estourou o limite
        if info["alerta_limite"]:
            tipo_tocar = "alerta"
        elif info["meta_futuro_atingida"]:
            tipo_tocar = "parabens"

    if tipo_tocar:
        _comp_snd.html(_script_som_termometro(tipo_tocar, int(_t_al.time() * 1000)), height=0)

    return info


def gerar_html_aviso_contas_hoje(info_hoje: dict) -> str:
    """Gera o banner HTML de aviso de contas vencendo HOJE (não marcadas como pagas)."""
    vence_hoje = info_hoje.get("vence_hoje") or []
    atrasadas = info_hoje.get("atrasadas") or []
    if not vence_hoje:
        return ""

    data_br = info_hoje.get("data_br", "")
    qtd = len(vence_hoje)
    total_hoje = sum(float(i.get("valor") or 0.0) for i in vence_hoje)
    itens_txt = []
    for it in vence_hoje[:5]:
        v_f = _fmt_brl(it.get("valor", 0.0)) if float(it.get("valor") or 0.0) > 0 else "valor livre"
        itens_txt.append(f"<b>{it['descricao']}</b> ({v_f})")
    if qtd > 5:
        itens_txt.append(f"<b>+{qtd - 5} conta(s)</b>")
    resumo_itens = " • ".join(itens_txt)
    total_html = f" — Total: <b style='color:#FFE28A;'>{_fmt_brl(total_hoje)}</b>" if total_hoje > 0 else ""
    extra_atraso = ""
    if atrasadas:
        extra_atraso = (
            f'<div style="font-size: 0.78rem; color: #FCA5A5; margin-top: 4px; font-weight: 700;">'
            f'🔴 Atenção: você também possui {len(atrasadas)} conta(s) em atraso neste mês.'
            f'</div>'
        )

    return (
        '<div class="notranslate" translate="no" style="'
        'background: linear-gradient(135deg, rgba(146, 64, 14, 0.94) 0%, rgba(92, 34, 8, 0.97) 100%); '
        'border: 1.8px solid #FBBF24; border-left: 6px solid #F59E0B; '
        'border-radius: 15px; padding: 12px 16px; margin: 4px 0 10px 0; '
        'display: flex; align-items: center; gap: 14px; '
        'box-shadow: 0 10px 26px rgba(217, 119, 6, 0.30);">'
        '<div style="width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0; '
        'background: rgba(251, 191, 36, 0.24); border: 1.5px solid #FDE68A; '
        'display: flex; align-items: center; justify-content: center; font-size: 1.35rem;">⏰</div>'
        '<div style="flex: 1; min-width: 0;">'
        f'<div style="font-size: 0.74rem; font-weight: 800; letter-spacing: 0.9px; text-transform: uppercase; color: #FDE68A;">'
        f'LEMBRETE DE HOJE ({data_br}) • {qtd} CONTA(S) VENCENDO HOJE SEM PAGAMENTO</div>'
        f'<div style="font-size: 0.90rem; color: #FFFFFF; margin-top: 3px; line-height: 1.4;">'
        f'{resumo_itens}{total_html}</div>'
        f'{extra_atraso}'
        '</div>'
        '</div>'
    )


def render_aviso_contas_vencendo_hoje(
    info_hoje: dict,
    nav_state_key: str,
    menu_atual: str = "",
    key_prefix: str = "aviso_hoje",
    on_dar_baixa_todas=None,
):
    """
    Exibe aviso por mensagem (banner + toast flutuante) quando houver conta vencendo hoje
    ainda não marcada como paga, com atalho direto para Lembretes ou baixa rápida.
    """
    vence_hoje = info_hoje.get("vence_hoje") or []
    if not vence_hoje:
        return

    data_br = info_hoje.get("data_br", "")
    ids_sig = ",".join(str(i["id"]) for i in vence_hoje)
    chave_disp = f"_disp_aviso_hoje_{key_prefix}"
    chave_toast = f"_toast_aviso_hoje_{key_prefix}"

    if st.session_state.get(chave_toast) != f"{data_br}|{ids_sig}":
        st.session_state[chave_toast] = f"{data_br}|{ids_sig}"
        nomes_t = ", ".join(i["descricao"] for i in vence_hoje[:3])
        if len(vence_hoje) > 3:
            nomes_t += f" (+{len(vence_hoje) - 3})"
        st.toast(f"⏰ Lembrete ({data_br}): {len(vence_hoje)} conta(s) vencendo HOJE — {nomes_t}", icon="🔔")

    if st.session_state.get(chave_disp) == f"{data_br}|{ids_sig}":
        return

    st.html(gerar_html_aviso_contas_hoje(info_hoje))

    em_lembretes = ("Lembretes" in str(menu_atual) or "Anotações" in str(menu_atual))
    c_av1, c_av2, c_av3 = st.columns([1.45, 1.35, 1.0])
    if not em_lembretes:
        with c_av1:
            if st.button("📝 Abrir Lembretes & Dar Baixa", key=f"{key_prefix}_ir_lemb", type="primary", use_container_width=True):
                st.session_state[nav_state_key] = "📝 Lembretes & Anotações"
                st.rerun()
    if on_dar_baixa_todas is not None:
        with (c_av1 if em_lembretes else c_av2):
            if st.button("✅ Marcar Todas de Hoje como Pagas", key=f"{key_prefix}_pagar_hoje", use_container_width=True):
                for it_h in vence_hoje:
                    on_dar_baixa_todas(it_h)
                st.toast("🎉 Contas de hoje marcadas como Pagas!")
                st.rerun()
    with c_av3:
        if st.button("🔕 Ocultar aviso", key=f"{key_prefix}_ocultar", use_container_width=True):
            st.session_state[chave_disp] = f"{data_br}|{ids_sig}"
            st.rerun()


def render_prompt_incluir_lembrete_nos_lancamentos(
    queue_key: str,
    subcategorias_despesas: list,
    mapa_503020: dict,
    fn_inferir_subcat,
    fn_salvar_lancamento,
    key_prefix: str = "promp_lemb",
    fn_buscar_regra=None,
):
    """
    Abre um POP-UP modal centralizado (@st.dialog) sempre que o usuário marcar uma conta
    como Paga nos Lembretes, perguntando com botões Sim / Não se deseja incluí-la nos
    Lançamentos Financeiros (Extrato & Termômetro 50/30/20).
    """
    from datetime import date as _dt_date
    import uuid as _uuid_l

    fila = st.session_state.get(queue_key) or []
    if not fila:
        return

    item_atual = fila[0]
    id_atual = item_atual.get("id", 0)
    chave_expand = f"_expand_{key_prefix}_{id_atual}"

    def _descartar_ao_fechar():
        f_cur = list(st.session_state.get(queue_key) or [])
        if f_cur:
            f_cur.pop(0)
        st.session_state[queue_key] = f_cur
        st.session_state.pop(chave_expand, None)

    @st.dialog(
        "💸 Incluir nos Lançamentos Financeiros?",
        width="small",
        dismissible=True,
        on_dismiss=_descartar_ao_fechar,
    )
    def _popup_incluir_despesa():
        f_agora = list(st.session_state.get(queue_key) or [])
        if not f_agora:
            st.rerun()
            return
        it = f_agora[0]
        restantes = len(f_agora) - 1
        desc_item = str(it.get("descricao") or "").strip()
        val_item = float(it.get("valor") or 0.0)
        obs_item = str(it.get("observacao") or "").strip()
        val_fmt = _fmt_brl(val_item) if val_item > 0 else "valor a informar"
        extra_fila = f" • (+{restantes} na fila)" if restantes > 0 else ""

        st.html(
            '<div class="notranslate" translate="no" style="'
            'background: linear-gradient(135deg, #0D3542 0%, #071F28 100%); '
            'border: 1.5px solid #FFD86B; border-left: 5px solid #10B981; '
            'border-radius: 14px; padding: 14px 16px; margin-bottom: 14px;">'
            f'<div style="font-size: 0.72rem; font-weight: 800; letter-spacing: 0.9px; text-transform: uppercase; color: #6EE7B7;">'
            f'✅ CONTA MARCADA COMO PAGA{extra_fila}</div>'
            f'<div style="font-size: 1.05rem; font-weight: 800; color: #FFFFFF; margin-top: 5px; line-height: 1.35;">'
            f'Você quer incluir <span style="color:#FFE28A;">"{desc_item}"</span> ({val_fmt}) nos Lançamentos Financeiros?</div>'
            '<div style="font-size: 0.82rem; color: #CBD5E1; margin-top: 5px;">'
            'Ao clicar em <b>Sim</b>, ela entra como <b>Despesa Paga</b> no seu Extrato e atualiza o Termômetro 50/30/20.</div>'
            '</div>'
        )

        if not st.session_state.get(chave_expand, False):
            c_sim, c_nao = st.columns(2, gap="medium")
            with c_sim:
                if st.button("✅ Sim", key=f"{key_prefix}_pop_sim_{id_atual}", type="primary", use_container_width=True):
                    st.session_state[chave_expand] = True
                    st.rerun()
            with c_nao:
                if st.button("✖️ Não", key=f"{key_prefix}_pop_nao_{id_atual}", use_container_width=True):
                    f_agora.pop(0)
                    st.session_state[queue_key] = f_agora
                    st.session_state.pop(chave_expand, None)
                    st.rerun()
            if restantes > 0:
                if st.button(f"✖️ Não incluir nenhuma ({restantes + 1} contas)", key=f"{key_prefix}_pop_nao_todas_{id_atual}", use_container_width=True):
                    st.session_state[queue_key] = []
                    st.session_state.pop(chave_expand, None)
                    st.rerun()
        else:
            regra_lemb = fn_buscar_regra(desc_item, val_item) if callable(fn_buscar_regra) else None
            if regra_lemb and regra_lemb.get("subcategoria") in subcategorias_despesas:
                sub_sug = regra_lemb["subcategoria"]
            else:
                sub_sug = fn_inferir_subcat(f"{desc_item} {obs_item}", "Despesa", "")
            idx_sub = subcategorias_despesas.index(sub_sug) if sub_sug in subcategorias_despesas else 0
            with st.form(f"form_pop_incluir_{key_prefix}_{id_atual}"):
                in_desc = st.text_input("Descrição do Lançamento:", value=desc_item)
                fc1, fc2 = st.columns(2)
                with fc1:
                    in_val = st.number_input("Valor Pago (R$):", min_value=0.0, value=float(val_item), step=10.0, format="%.2f")
                with fc2:
                    in_dt = st.date_input("Data do Pagamento:", value=_dt_date.today())
                in_sub = st.selectbox("Categoria com Ícone:", subcategorias_despesas, index=idx_sub)
                in_banco = st.text_input("Conta / Banco:", value="Itaú")

                b_conf, b_canc = st.columns(2)
                with b_conf:
                    ok_incluir = st.form_submit_button("💾 Confirmar e Salvar", type="primary", use_container_width=True)
                with b_canc:
                    canc_incluir = st.form_submit_button("✖️ Cancelar", use_container_width=True)

                if ok_incluir:
                    if not in_desc.strip() or in_val <= 0:
                        st.warning("⚠️ Informe uma descrição e um valor maior que R$ 0,00.")
                    else:
                        cat_50 = mapa_503020.get(in_sub, "Necessidade (50%)")
                        ded_flag = 1 if ("Saúde" in in_sub or "Educação" in in_sub) else 0
                        dt_iso = in_dt.strftime("%Y-%m-%d")
                        prot = f"LEMB-{str(_uuid_l.uuid4())[:6].upper()}"
                        fn_salvar_lancamento(
                            descricao=in_desc.strip(),
                            valor=float(in_val),
                            data_iso=dt_iso,
                            categoria_503020=cat_50,
                            subcategoria=in_sub,
                            banco=in_banco.strip() or "Itaú",
                            protocolo=prot,
                            dedutivel=ded_flag,
                        )
                        f_agora.pop(0)
                        st.session_state[queue_key] = f_agora
                        st.session_state.pop(chave_expand, None)
                        st.toast(f"💸 '{in_desc.strip()}' ({_fmt_brl(in_val)}) incluída nos Lançamentos!", icon="✅")
                        st.rerun()
                elif canc_incluir:
                    f_agora.pop(0)
                    st.session_state[queue_key] = f_agora
                    st.session_state.pop(chave_expand, None)
                    st.rerun()

    _popup_incluir_despesa()


def render_termometro_3_caixinhas(
    necessidades: float,
    desejos: float,
    investimentos: float,
    total_despesas: float | None = None,
    periodo_rotulo: str = "",
    logo_b64: str = "",
    renda_referencia: float = 0.0,
    mostrar_cabecalho_marca: bool = True,
    on_revisar_categoria=None,
    key_prefix: str = "ec_th",
):
    """
    Renderiza o componente visual dos 3 Termômetros da Regra 50/30/20 via st.html.
    Quando on_revisar_categoria(categoria_503020) é informado, clicar em qualquer um
    dos 3 termômetros (ou nos botões de revisão logo abaixo) leva direto para a tela
    Editar Lançamentos já filtrada naquela caixinha!
    """
    clicavel = on_revisar_categoria is not None
    st.html(
        gerar_html_termometro_3_caixinhas(
            necessidades=necessidades,
            desejos=desejos,
            investimentos=investimentos,
            total_despesas=total_despesas,
            periodo_rotulo=periodo_rotulo,
            logo_b64=logo_b64,
            renda_referencia=renda_referencia,
            mostrar_cabecalho_marca=mostrar_cabecalho_marca,
            clicavel=clicavel,
            card_id_prefix=key_prefix,
        )
    )
    if clicavel:
        st.html(
            f"""<style>
            .st-key-{key_prefix}_btn_nec button {{ background: linear-gradient(135deg, #114B5F, #0A303E) !important; color: #FFFFFF !important; border: 1.5px solid #2A7B96 !important; border-radius: 12px !important; font-weight: 800 !important; }}
            .st-key-{key_prefix}_btn_des button {{ background: linear-gradient(135deg, #6B1D4A, #4A1032) !important; color: #FFFFFF !important; border: 1.5px solid #9C326F !important; border-radius: 12px !important; font-weight: 800 !important; }}
            .st-key-{key_prefix}_btn_inv button {{ background: linear-gradient(135deg, #B58D46, #8C682A) !important; color: #FFFFFF !important; border: 1.5px solid #D8B46E !important; border-radius: 12px !important; font-weight: 800 !important; }}
            </style>"""
        )
        ct1, ct2, ct3 = st.columns(3, gap="medium")
        with ct1:
            if st.button("🔍 Revisar Essencial (50%)", key=f"{key_prefix}_btn_nec", use_container_width=True):
                on_revisar_categoria("Necessidade (50%)")
        with ct2:
            if st.button("🔍 Revisar Estilo de vida (30%)", key=f"{key_prefix}_btn_des", use_container_width=True):
                on_revisar_categoria("Desejo (30%)")
        with ct3:
            if st.button("🔍 Revisar Futuro (20%)", key=f"{key_prefix}_btn_inv", use_container_width=True):
                on_revisar_categoria("Investimento (20%)")

        import streamlit.components.v1 as _comp_th_clk
        _comp_th_clk.html(
            f"""
            <script>
            (function(){{
                function vincular(){{
                    var doc = window.parent.document;
                    ["nec","des","inv"].forEach(function(u){{
                        var card = doc.getElementById("{key_prefix}_" + u);
                        if(!card || card.dataset.thBound === "1") return;
                        card.dataset.thBound = "1";
                        card.addEventListener("click", function(){{
                            var btn = doc.querySelector('.st-key-{key_prefix}_btn_' + u + ' button');
                            if(btn) btn.click();
                        }});
                    }});
                }}
                [0, 120, 350].forEach(function(t){{ setTimeout(vincular, t); }});
            }})();
            </script>
            """,
            height=0,
        )


