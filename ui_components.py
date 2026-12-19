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
    Gera o SVG de um termômetro real integrado ao líquido ondulado da arte EconomyContY:
    - Fundo com líquido ondulado + bolhas subindo conforme o percentual real (0% a 100%).
    - Haste central de vidro graduado (0%, 25%, 50%, 75%, 100%) com coluna de líquido e bulbo 3D na base.
    - Linha tracejada marcando exatamente a meta (50%, 30% ou 20%).
    """
    pct_clamp = max(0.0, min(float(pct_real or 0.0), 100.0))

    # Coordenadas do tubo de medição (Y=18 -> 100%, Y=148 -> 0%, altura útil = 130px)
    y_topo = 18.0
    y_base = 148.0
    h_util = y_base - y_topo  # 130px

    y_nivel = y_base - (pct_clamp / 100.0) * h_util
    y_meta = y_base - (meta_pct / 100.0) * h_util

    # Altura mínima visível de líquido no fundo da cápsula (para manter o bulbo elegante mesmo em 0%)
    y_onda = min(y_nivel, 152.0) if pct_clamp > 0 else 156.0
    y_onda_c1 = max(y_onda - 6.0, 10.0)
    y_onda_c2 = min(y_onda + 6.0, 170.0)

    # Cor da coluna quando estoura limite (Essencial > 50% ou Estilo > 30%)
    cor_col_topo = "#DC2626" if alerta_excesso else cor_clara
    cor_col_meio = "#B91C1C" if alerta_excesso else cor_principal
    cor_bulbo_a = "#EF4444" if alerta_excesso else cor_clara
    cor_bulbo_b = "#991B1B" if alerta_excesso else cor_escura

    # Altura preenchida da haste central do termômetro (vai do nível até o bulbo em y=164)
    col_y = y_nivel if pct_clamp > 0 else y_base
    col_h = max(164.0 - col_y, 6.0)

    # Rótulo da linha da meta
    meta_rotulo = f"Meta {int(meta_pct)}%"
    y_meta_txt = max(y_meta - 4.0, 14.0)

    # Marcações da escala graduada (0%, 25%, 50%, 75%, 100%)
    marcas_svg = []
    for valor_m in (100, 75, 50, 25, 0):
        ym = y_base - (valor_m / 100.0) * h_util
        marcas_svg.append(
            f'<line x1="126" y1="{ym:.1f}" x2="136" y2="{ym:.1f}" stroke="{cor_principal}" stroke-opacity="0.55" stroke-width="1.4" stroke-linecap="round" />'
            f'<text x="140" y="{ym + 3.5:.1f}" font-size="9.5" font-weight="700" fill="#475569" font-family="Plus Jakarta Sans, Arial, sans-serif">{valor_m}%</text>'
        )
    # Risquinhos intermediários de termômetro (a cada 12.5%)
    for valor_sub in (12.5, 37.5, 62.5, 87.5):
        ys = y_base - (valor_sub / 100.0) * h_util
        marcas_svg.append(
            f'<line x1="126" y1="{ys:.1f}" x2="131.5" y2="{ys:.1f}" stroke="{cor_principal}" stroke-opacity="0.32" stroke-width="1.0" stroke-linecap="round" />'
        )
    marcas_str = "".join(marcas_svg)

    # Bolhas sutis acima do bulbo quando há líquido
    bolhas_svg = ""
    if pct_clamp >= 8:
        bolhas_svg = (
            f'<circle cx="72" cy="{min(y_onda + 18, 158):.1f}" r="2.6" fill="#FFFFFF" fill-opacity="0.40" />'
            f'<circle cx="152" cy="{min(y_onda + 26, 162):.1f}" r="2.0" fill="#FFFFFF" fill-opacity="0.34" />'
            f'<circle cx="88" cy="{min(y_onda + 34, 166):.1f}" r="1.7" fill="#FFFFFF" fill-opacity="0.30" />'
        )

    # Cor da linha da meta
    cor_linha_meta = "#B91C1C" if alerta_excesso else ("#0F766E" if (tipo_meta == "min" and pct_clamp >= meta_pct) else cor_principal)

    return (
        f'<svg viewBox="0 0 220 194" width="100%" style="display:block; max-width:230px; margin:0 auto; overflow:visible;">'
        f'<defs>'
        f'<clipPath id="clip_caps_{uid}"><rect x="6" y="4" width="208" height="184" rx="20" ry="20" /></clipPath>'
        f'<linearGradient id="grad_wave_{uid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{cor_clara}" stop-opacity="0.30" />'
        f'<stop offset="100%" stop-color="{cor_escura}" stop-opacity="0.52" />'
        f'</linearGradient>'
        f'<linearGradient id="grad_col_{uid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{cor_col_topo}" />'
        f'<stop offset="50%" stop-color="{cor_col_meio}" />'
        f'<stop offset="100%" stop-color="{cor_bulbo_b}" />'
        f'</linearGradient>'
        f'<radialGradient id="grad_bulb_{uid}" cx="38%" cy="32%" r="65%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.85" />'
        f'<stop offset="32%" stop-color="{cor_bulbo_a}" />'
        f'<stop offset="100%" stop-color="{cor_bulbo_b}" />'
        f'</radialGradient>'
        f'<linearGradient id="grad_glass_{uid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.82" />'
        f'<stop offset="35%" stop-color="#F1F5F9" stop-opacity="0.45" />'
        f'<stop offset="100%" stop-color="#CBD5E1" stop-opacity="0.55" />'
        f'</linearGradient>'
        f'</defs>'
        # Câmara externa arredondada de fundo
        f'<rect x="6" y="4" width="208" height="184" rx="20" ry="20" fill="#F8F5EE" stroke="{cor_principal}" stroke-opacity="0.22" stroke-width="1.2" />'
        # Líquido ondulado de fundo (inspirado na Imagem 2)
        f'<g clip-path="url(#clip_caps_{uid})">'
        f'<path d="M 4 {y_onda:.1f} Q 58 {y_onda_c1:.1f}, 110 {y_onda:.1f} T 216 {y_onda:.1f} L 216 192 L 4 192 Z" fill="url(#grad_wave_{uid})" />'
        f'<path d="M 4 {y_onda:.1f} Q 58 {y_onda_c1:.1f}, 110 {y_onda:.1f} T 216 {y_onda:.1f}" fill="none" stroke="{cor_principal}" stroke-opacity="0.42" stroke-width="1.6" />'
        f'{bolhas_svg}'
        f'</g>'
        # Linha tracejada da Meta (50%, 30%, 20%)
        f'<line x1="14" y1="{y_meta:.1f}" x2="206" y2="{y_meta:.1f}" stroke="{cor_linha_meta}" stroke-width="1.5" stroke-dasharray="4 3" stroke-opacity="0.85" />'
        f'<rect x="14" y="{y_meta_txt - 11:.1f}" width="66" height="15" rx="7" fill="{cor_linha_meta}" />'
        f'<text x="47" y="{y_meta_txt:.1f}" text-anchor="middle" font-size="8.8" font-weight="800" fill="#FFFFFF" font-family="Plus Jakarta Sans, Arial, sans-serif">{meta_rotulo}</text>'
        # Escala graduada à direita do tubo
        f'{marcas_str}'
        # Tubo de vidro do termômetro (haste + bulbo)
        f'<rect x="97" y="12" width="26" height="152" rx="13" fill="url(#grad_glass_{uid})" stroke="{cor_principal}" stroke-width="2" />'
        f'<circle cx="110" cy="164" r="22" fill="#FFFFFF" stroke="{cor_principal}" stroke-width="2.2" />'
        # Coluna interna do termômetro (sobe conforme pct_real!)
        f'<rect x="102" y="{col_y:.1f}" width="16" height="{col_h:.1f}" rx="8" fill="url(#grad_col_{uid})" />'
        # Bulbo luminoso na base com reflexo de vidro
        f'<circle cx="110" cy="164" r="17.5" fill="url(#grad_bulb_{uid})" />'
        f'<ellipse cx="104" cy="157" rx="4.5" ry="3" fill="#FFFFFF" fill-opacity="0.65" transform="rotate(-25 104 157)" />'
        # Reflexo vertical sutil no vidro da haste
        f'<rect x="101" y="18" width="3.5" height="128" rx="2" fill="#FFFFFF" fill-opacity="0.45" />'
        # Indicador de nível exato apontando para a coluna
        f'<circle cx="110" cy="{col_y + 2:.1f}" r="3.2" fill="#FFFFFF" stroke="{cor_col_meio}" stroke-width="1.8" />'
        f'</svg>'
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

        cards_html.append(
            f'<div class="ec-thermo-col" style="position:relative; padding-top:34px; display:flex; flex-direction:column;">'
            # Medalhão circular sobreposto no topo com o percentual da meta (50%, 30%, 20%)
            f'<div style="position:absolute; top:0; left:50%; transform:translateX(-50%); z-index:3; '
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
            f'<div style="flex:1; background:#FFFFFF; border:2px solid {"#DC2626" if cx["alerta"] else cx["cor"]}; border-radius:26px; '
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
            # Termômetro SVG com líquido e bulbo
            f'<div style="margin-top:4px;">{svg_tubo}</div>'
            # Badge de status na base
            f'<div style="background:{st_bg}; color:{st_fg}; border-radius:999px; padding:5px 10px; '
            f'font-size:0.75rem; font-weight:800; letter-spacing:0.1px; {anim_badge}">{st_txt}</div>'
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


def render_termometro_3_caixinhas(
    necessidades: float,
    desejos: float,
    investimentos: float,
    total_despesas: float | None = None,
    periodo_rotulo: str = "",
    logo_b64: str = "",
    renda_referencia: float = 0.0,
    mostrar_cabecalho_marca: bool = True,
):
    """Renderiza o componente visual dos 3 Termômetros da Regra 50/30/20 via st.html."""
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
        )
    )


