import re
import uuid
from dateutil.relativedelta import relativedelta
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date, timedelta
import database
import pdf_extractor
from pdf_extractor import (
    extrair_fatura_pdf_universal,
    extrair_dados_santander,
    extrair_vencimento_santander,
)
from utils import render_footer_economyconty, obter_cor_banco

def render_faturas(user_id, nome_usuario="", manu_face_b64=""):
    def listar_lancamentos():
        return database.listar_lancamentos(user_id)
    def inserir_lancamento(tipo, descricao, valor, data_vencimento, categoria="Geral", conta="Conta Principal", status="Realizado", protocolo=None, data_pagamento=None, tributavel=0, dedutivel=0, subcategoria=None, **kwargs):
        return database.inserir_lancamento(user_id, tipo, descricao, valor, data_vencimento, categoria=categoria, conta=conta, status=status, protocolo=protocolo, data_pagamento=data_pagamento, tributavel=tributavel, dedutivel=dedutivel, subcategoria=subcategoria, **kwargs)
    TODAS_SUBCATEGORIAS = database.TODAS_SUBCATEGORIAS
    inferir_subcategoria_icone = database.inferir_subcategoria_icone

    def _render_form_inserir_faltante(
        cache_key_alvo: str,
        editor_key_alvo: str,
        df_base_atual: pd.DataFrame,
        data_padrao_ddmm: str,
        diff_sugerida: float | None = None,
        sufixo_key: str = "pdf",
    ):
        _val_ini_sug = round(float(diff_sugerida), 2) if (diff_sugerida is not None and float(diff_sugerida) >= 0.01) else 0.01
        _titulo_exp = "➕ Inserir Lançamento Faltante na Fatura (ex.: IOF Internacional, Anuidade ou item não reconhecido)"
        if diff_sugerida is not None and float(diff_sugerida) > 0.05:
            _dfmt = f"R$ {float(diff_sugerida):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            _titulo_exp = f"➕ Inserir Lançamento Faltante (diferença detectada: {_dfmt})"

        with st.expander(_titulo_exp, expanded=False):
            st.caption("Faltou algum item da fatura (como **IOF de compra internacional**, anuidade, tarifa ou compra não lida)? Cadastre abaixo para somar na prévia antes de salvar.")
            with st.form(f"form_add_faltante_{sufixo_key}", clear_on_submit=True):
                cf1, cf2, cf3 = st.columns([0.85, 2.2, 1.0])
                with cf1:
                    f_data = st.text_input("Data (DD/MM)", value=data_padrao_ddmm, placeholder="Ex: 15/12")
                with cf2:
                    f_desc = st.text_input("Descrição *", placeholder="Ex: IOF Compra Internacional, Anuidade, Juros...")
                with cf3:
                    f_valor = st.number_input("Valor (R$) *", min_value=0.01, value=_val_ini_sug, step=0.01, format="%.2f")

                cf4, cf5, cf6, cf7 = st.columns([0.9, 1.35, 1.45, 0.75])
                with cf4:
                    f_tipo = st.selectbox("Tipo", ["Despesa", "Receita"], index=0)
                with cf5:
                    f_cat = st.selectbox(
                        "Regra 50/30/20",
                        ["Necessidade (50%)", "Desejo (30%)", "Investimento (20%)", "Renda (Não se aplica)"],
                        index=0,
                    )
                with cf6:
                    _idx_imp = TODAS_SUBCATEGORIAS.index("🏛️ Impostos & Taxas") if "🏛️ Impostos & Taxas" in TODAS_SUBCATEGORIAS else 0
                    f_sub = st.selectbox("Categoria (Ícone) 🏷️", options=TODAS_SUBCATEGORIAS, index=_idx_imp)
                with cf7:
                    f_parc = st.text_input("Parcela", value="-", placeholder="Ex: 1/3")

                if st.form_submit_button("➕ Adicionar à Prévia da Fatura", use_container_width=True):
                    if not str(f_desc or "").strip():
                        st.warning("⚠️ Informe a descrição do lançamento faltante (ex.: IOF Compra Internacional).")
                    else:
                        _cat_final = "Renda (Não se aplica)" if f_tipo == "Receita" else f_cat
                        _nova_linha = pd.DataFrame([{
                            "Excluir": False,
                            "Data": str(f_data or data_padrao_ddmm).strip() or data_padrao_ddmm,
                            "Descrição": str(f_desc).strip(),
                            "Parcela": str(f_parc or "-").strip() or "-",
                            "Valor": round(float(f_valor), 2),
                            "Tipo": f_tipo,
                            "Categoria": _cat_final,
                            "Subcategoria": f_sub or inferir_subcategoria_icone(f_desc, f_tipo, _cat_final),
                        }])
                        _df_novo = pd.concat([df_base_atual.reset_index(drop=True), _nova_linha], ignore_index=True)
                        st.session_state[cache_key_alvo] = _df_novo
                        st.session_state.pop(editor_key_alvo, None)
                        st.toast(f"✅ '{str(f_desc).strip()}' adicionado à prévia da fatura!")
                        st.rerun()

    from ui_components import render_cabecalho_pagina
    render_cabecalho_pagina(
        icone="💳",
        titulo="Controle Cartão de Crédito",
        subtitulo="Leitura universal de faturas em PDF (todos os bancos), Excel e CSV, melhor dia de compra e projeção de parcelas",
        tag="CARTÕES & PARCELAMENTOS",
        cor_destaque="#38BDF8",
    )
    
    # --- PAINEL ANALÍTICO: EVOLUÇÃO DAS FATURAS ---
    st.write("### 📊 Evolução Mensal dos Gastos com Cartão")
    df_todos_lanc = listar_lancamentos()
    df_cartao_evol = pd.DataFrame()
    
    if not df_todos_lanc.empty:
        df_cartao_evol = df_todos_lanc[df_todos_lanc['banco'].str.contains('Cartão|Cartao', case=False, na=False)].copy()
        
    if not df_cartao_evol.empty:
        df_cartao_evol['valor'] = pd.to_numeric(df_cartao_evol['valor'], errors='coerce').fillna(0.0)
        df_cartao_evol['data_ref'] = pd.to_datetime(df_cartao_evol['data_pagamento'])
        df_cartao_evol['ano_mes'] = df_cartao_evol['data_ref'].dt.strftime('%Y-%m')
        df_cartao_evol['mes_ano'] = df_cartao_evol['data_ref'].dt.strftime('%m/%Y')
        df_cartao_evol = df_cartao_evol.sort_values('ano_mes')
        
        # Totais consolidados por mês
        totais_por_mes = df_cartao_evol.groupby(['ano_mes', 'mes_ano'])['valor'].sum().reset_index()
        total_acumulado = df_cartao_evol['valor'].sum()
        media_mensal = totais_por_mes['valor'].mean() if not totais_por_mes.empty else 0.0
        maior_fatura_row = totais_por_mes.loc[totais_por_mes['valor'].idxmax()] if not totais_por_mes.empty else None
        fatura_recente_row = totais_por_mes.iloc[-1] if not totais_por_mes.empty else None
        
        # Métricas de resumo
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        if fatura_recente_row is not None:
            val_rec_fmt = f"R$ {fatura_recente_row['valor']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            m_col1.metric("Última Fatura", val_rec_fmt, delta=f"Ref: {fatura_recente_row['mes_ano']}", delta_color="off")
        m_col2.metric("Média Mensal", f"R$ {media_mensal:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        if maior_fatura_row is not None:
            val_max_fmt = f"R$ {maior_fatura_row['valor']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            m_col3.metric("Maior Fatura", val_max_fmt, delta=f"Pico: {maior_fatura_row['mes_ano']}", delta_color="off")
        m_col4.metric("Total Acumulado", f"R$ {total_acumulado:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        
        st.write("")
        
        # --- DOIS GRÁFICOS DE EVOLUÇÃO (UM ABAIXO DO OUTRO EM LARGURA TOTAL) ---
        with st.container():
            tab_bar, tab_lin = st.tabs(["💳 Por Cartão (Comparativo)", "📈 Linha de Tendência Total"])
            
            with tab_bar:
                df_mes_cartao = df_cartao_evol.groupby(['ano_mes', 'mes_ano', 'banco'])['valor'].sum().reset_index()
                mapa_cores_cartao = {b: obter_cor_banco(b) for b in df_mes_cartao['banco'].unique()}
                fig1 = px.bar(
                    df_mes_cartao,
                    x='mes_ano',
                    y='valor',
                    color='banco',
                    barmode='group',
                    title='Total de Gastos por Cartão / Mês',
                    color_discrete_map=mapa_cores_cartao
                )
                fig1.update_traces(texttemplate='R$ %{y:,.2f}', textposition='outside', cliponaxis=False, opacity=0.88, marker=dict(line=dict(width=1, color='rgba(255,255,255,0.08)')))
                fig1.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Plus Jakarta Sans', color='#F9FAFB'),
                    xaxis=dict(title='Mês da Fatura', showgrid=False),
                    yaxis=dict(title='Valor Total (R$)', gridcolor='rgba(212, 175, 55, 0.1)'),
                    legend=dict(orientation='h', yanchor='top', y=-0.22, xanchor='center', x=0.5, title_text=''),
                    margin=dict(t=55, b=85, l=20, r=20),
                )
                st.plotly_chart(fig1, use_container_width=True)
                
            with tab_lin:
                fig_linha = px.line(
                    totais_por_mes,
                    x='mes_ano',
                    y='valor',
                    markers=True,
                    title='Evolução Histórica do Total das Faturas',
                    color_discrete_sequence=['#C5A556']
                )
                fig_linha.update_traces(
                    line=dict(width=2.5, color='#C5A556'), 
                    marker=dict(size=8, color='#D97736', line=dict(width=1.5, color='#E2D3A8')), 
                    texttemplate='R$ %{y:,.2f}', 
                    textposition='top center'
                )
                fig_linha.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Plus Jakarta Sans', color='#F9FAFB'),
                    xaxis=dict(title='Mês da Fatura', showgrid=False),
                    yaxis=dict(title='Valor Total (R$)', gridcolor='rgba(212, 175, 55, 0.1)'),
                    margin=dict(t=55, b=50, l=20, r=20),
                )
                st.plotly_chart(fig_linha, use_container_width=True)

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

        with st.container():
            tab_sub_f, tab_cat, tab_pct = st.tabs(["🏷️ Por Ícone", "🎯 Por Categoria (50/30/20)", "📊 Distribuição Percentual"])
            
            with tab_sub_f:
                if 'subcategoria' in df_cartao_evol.columns:
                    df_sub_card = df_cartao_evol[df_cartao_evol['tipo'] == 'Despesa'].groupby('subcategoria', as_index=False)['valor'].sum().sort_values('valor', ascending=True)
                    _max_sub_c = float(df_sub_card['valor'].max()) if not df_sub_card.empty else 1.0
                    fig_sub_c = px.bar(
                        df_sub_card,
                        x='valor',
                        y='subcategoria',
                        orientation='h',
                        title='Gastos Acumulados nos Cartões por Categoria (Ícone)',
                        color='valor',
                        color_continuous_scale=['#4E89AE', '#C2A35C', '#D97736']
                    )
                    fig_sub_c.update_traces(texttemplate='R$ %{x:,.2f}', textposition='outside', cliponaxis=False)
                    fig_sub_c.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(family='Plus Jakarta Sans', color='#F9FAFB'),
                        xaxis=dict(title='Valor (R$)', gridcolor='rgba(212, 175, 55, 0.1)', range=[0, _max_sub_c * 1.24]),
                        yaxis=dict(title='', showgrid=False),
                        coloraxis_showscale=False,
                        margin=dict(l=10, r=110, t=48, b=20)
                    )
                    st.plotly_chart(fig_sub_c, use_container_width=True)
                else:
                    st.info("Sem subcategorias registradas.")
            
            cores_cat = {
                'Necessidade (50%)': '#4E89AE',   # Azul Ardósia Suave
                'Desejo (30%)': '#D97736',        # Âmbar / Terracota Suave
                'Investimento (20%)': '#42986E',   # Verde Sálvia / Esmeralda Suave
                'Renda (Não se aplica)': '#8E9AA8' # Cinza Neutro Suave
            }
            df_mes_cat = df_cartao_evol.groupby(['ano_mes', 'mes_ano', 'categoria_503020'])['valor'].sum().reset_index()
            
            with tab_cat:
                fig2 = px.bar(
                    df_mes_cat,
                    x='mes_ano',
                    y='valor',
                    color='categoria_503020',
                    barmode='stack',
                    title='Composição das Faturas por Categoria',
                    color_discrete_map=cores_cat
                )
                fig2.update_traces(texttemplate='R$ %{y:,.2f}', textposition='inside', opacity=0.88, marker=dict(line=dict(width=1, color='rgba(255,255,255,0.08)')))
                fig2.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Plus Jakarta Sans', color='#F9FAFB'),
                    xaxis=dict(title='Mês da Fatura', showgrid=False),
                    yaxis=dict(title='Valor (R$)', gridcolor='rgba(212, 175, 55, 0.1)'),
                    legend=dict(orientation='h', yanchor='bottom', y=-0.35, xanchor='center', x=0.5)
                )
                st.plotly_chart(fig2, use_container_width=True)
                
            with tab_pct:
                fig_pct = px.bar(
                    df_mes_cat,
                    x='mes_ano',
                    y='valor',
                    color='categoria_503020',
                    barmode='relative',
                    title='Percentual de Necessidades vs Desejos',
                    color_discrete_map=cores_cat
                )
                fig_pct.update_traces(opacity=0.88, marker=dict(line=dict(width=1, color='rgba(255,255,255,0.08)')))
                fig_pct.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Plus Jakarta Sans', color='#F9FAFB'),
                    xaxis=dict(title='Mês da Fatura', showgrid=False),
                    yaxis=dict(title='Proporção', gridcolor='rgba(212, 175, 55, 0.1)'),
                    legend=dict(orientation='h', yanchor='bottom', y=-0.35, xanchor='center', x=0.5)
                )
                st.plotly_chart(fig_pct, use_container_width=True)
                
        st.markdown("---")
    else:
        st.info("💡 Nenhuma fatura de cartão de crédito registrada ainda. Faça o upload abaixo para gerar a análise gráfica automaticamente!")
        st.markdown("---")
        
    # 1. Calculadora de Melhor Dia de Compra
    with st.expander("📅 Descobrir Melhor Dia para Comprar", expanded=False):
        st.write("Digite o dia de vencimento da sua fatura para saber quando é o melhor dia para comprar (quando a fatura fecha e você ganha mais de 30 dias para pagar).")
        dia_vencimento = st.number_input("Dia do Vencimento do Cartão", min_value=1, max_value=31, value=10)
        
        # Geralmente a fatura fecha 7 a 9 dias antes do vencimento. Usaremos 8 dias como média de mercado.
        dia_fechamento = dia_vencimento - 8
        if dia_fechamento <= 0:
            dia_fechamento += 30 # Ajuste para o mês anterior
            
        st.success(f"**O seu Melhor Dia de Compra é dia {dia_fechamento}!** Comprando neste dia, a cobrança só virá na fatura do mês seguinte.")

    st.markdown("---")
    if st.session_state.get("msg_fatura_salva_com"):
        st.success(st.session_state.pop("msg_fatura_salva_com"))

    st.write("Faça o upload das suas faturas! Aceitamos **PDF de todos os bancos** (Nubank, Itaú, Santander, Bradesco, Banco do Brasil, Caixa, Inter, C6, BTG, XP e outros), além de **Excel (.xlsx/.xls)** e **CSV**.")
    col_up_fat, col_pwd_fat = st.columns([2.2, 1.0])
    with col_up_fat:
        arquivos_fatura = st.file_uploader("Arraste os arquivos da fatura aqui", type=["pdf", "xlsx", "xls", "csv"], accept_multiple_files=True)
    with col_pwd_fat:
        senha_pdf_input = st.text_input(
            "🔒 Senha do PDF (Opcional)",
            type="password",
            placeholder="Ex: CPF (se o PDF tiver senha)",
            help="Caso sua fatura em PDF seja protegida por senha (ex: primeiros dígitos do CPF), informe aqui para desbloqueio automático."
        )
    
    if arquivos_fatura:
        for arquivo in arquivos_fatura:
            try:
                # Leitor Universal de Faturas em PDF (TODOS os bancos brasileiros)
                if arquivo.name.lower().endswith(".pdf"):
                    cache_key_pdf = f"df_pdf_univ_{arquivo.name}_{arquivo.size}_{senha_pdf_input}"
                    cache_key_meta = f"meta_pdf_univ_{arquivo.name}_{arquivo.size}_{senha_pdf_input}"
                    if cache_key_pdf not in st.session_state:
                        if hasattr(arquivo, 'seek'):
                            arquivo.seek(0)
                        _chave_gem_f = st.session_state.get("gemini_api_key", "")
                        if not _chave_gem_f:
                            try:
                                from manu_assistant import obter_chave_gemini_disponivel
                                _chave_gem_f = obter_chave_gemini_disponivel(st.secrets)
                            except Exception:
                                _chave_gem_f = ""

                        res_pdf = extrair_fatura_pdf_universal(
                            arquivo,
                            senha=senha_pdf_input or None,
                            nome_arquivo=arquivo.name,
                            api_key_gemini=_chave_gem_f,
                        )
                        dados_pdf = res_pdf.get("lancamentos", [])
                        if not dados_pdf:
                            st.warning(
                                f"Não conseguimos identificar lançamentos no PDF **{arquivo.name}**. "
                                "Se o PDF for protegido por senha, informe-a no campo ao lado; se for um PDF escaneado (foto), "
                                "configure a chave Gemini ou importe via Excel/CSV."
                            )
                            continue

                        qtd_rec_pdf = 0
                        for d in dados_pdf:
                            tp_d = d.get('Tipo', 'Despesa')
                            d['Categoria'] = "Renda (Não se aplica)" if tp_d == "Receita" else "Desejo (30%)"
                            if tp_d == "Despesa" and any(k in d['Descrição'].lower() for k in ("microsoft", "youse", "energia", "agua", "farmacia", "supermercado", "mercado")):
                                d['Categoria'] = "Necessidade (50%)"
                            d['Subcategoria'] = inferir_subcategoria_icone(d['Descrição'], tp_d, d['Categoria'])
                            regra_fp = database.buscar_regra_aprendida(user_id, d['Descrição'], float(d.get('Valor', 0) or 0))
                            if regra_fp:
                                if tp_d == 'Despesa' or regra_fp.get('tipo') == tp_d:
                                    d['Subcategoria'] = regra_fp.get('subcategoria') or d['Subcategoria']
                                    d['Categoria'] = regra_fp.get('categoria_503020') or d['Categoria']
                                    qtd_rec_pdf += 1

                        st.session_state[cache_key_pdf] = pd.DataFrame(dados_pdf)
                        st.session_state[cache_key_meta] = {
                            "banco": res_pdf.get("banco_detectado", "Cartão de Crédito (PDF)"),
                            "vencimento": res_pdf.get("vencimento"),
                            "total_fatura_detectado": res_pdf.get("total_fatura_detectado"),
                            "metodo": res_pdf.get("metodo", "universal_texto"),
                            "qtd_rec": qtd_rec_pdf,
                        }

                    df_editor = st.session_state[cache_key_pdf]
                    meta_pdf = st.session_state.get(cache_key_meta, {})
                    banco_det = meta_pdf.get("banco", "Cartão de Crédito (PDF)")
                    venc_salvo = meta_pdf.get("vencimento")
                    total_fat_det = meta_pdf.get("total_fatura_detectado")
                    qtd_rec_pdf_s = meta_pdf.get("qtd_rec", 0)

                    st.write(f"### 🧾 Fatura: {arquivo.name}")
                    if 'Subcategoria' not in df_editor.columns:
                        df_editor['Subcategoria'] = df_editor.apply(lambda r: inferir_subcategoria_icone(r['Descrição'], r.get('Tipo', 'Despesa'), r.get('Categoria', '')), axis=1)
                    if 'Excluir' not in df_editor.columns:
                        df_editor.insert(0, 'Excluir', False)
                    if qtd_rec_pdf_s > 0:
                        st.success(f"🧠 **{qtd_rec_pdf_s}** item(ns) desta fatura foram classificados automaticamente pelas suas regras aprendidas!")

                    st.caption("💡 Marque a caixa **🗑️ Excluir** em qualquer linha que não deva entrar na fatura (ex.: pagamento da fatura anterior) antes de salvar.")
                    config_colunas = {
                        "Excluir": st.column_config.CheckboxColumn("🗑️ Excluir", default=False, help="Marque para excluir este lançamento antes de salvar a fatura."),
                        "Subcategoria": st.column_config.SelectboxColumn("Categoria (Ícone) 🏷️", options=TODAS_SUBCATEGORIAS, required=True),
                        "Categoria": st.column_config.SelectboxColumn("Regra 50/30/20", options=["Necessidade (50%)", "Desejo (30%)", "Investimento (20%)", "Renda (Não se aplica)"], required=True),
                        "Tipo": st.column_config.SelectboxColumn("Tipo", options=["Despesa", "Receita"], required=True),
                        "Valor": st.column_config.NumberColumn("Valor (R$)", format="R$ %.2f", disabled=True),
                        "Data": st.column_config.TextColumn("Data", disabled=True),
                        "Parcela": st.column_config.TextColumn("Parcela", disabled=True),
                        "Descrição": st.column_config.TextColumn("Descrição (Editável)")
                    }

                    df_final = st.data_editor(df_editor, column_config=config_colunas, width="stretch", hide_index=True, key=f"editor_pdf_{arquivo.name}")
                    mask_exc_pdf = df_final["Excluir"].fillna(False).astype(bool) if "Excluir" in df_final.columns else pd.Series(False, index=df_final.index)
                    df_validos_pdf = df_final[~mask_exc_pdf].copy()
                    qtd_marc_exc_pdf = int(mask_exc_pdf.sum())

                    soma_total = df_validos_pdf[df_validos_pdf['Tipo'] == 'Despesa']['Valor'].sum() - df_validos_pdf[df_validos_pdf['Tipo'] == 'Receita']['Valor'].sum() if ('Tipo' in df_validos_pdf.columns and not df_validos_pdf.empty) else (df_validos_pdf['Valor'].sum() if not df_validos_pdf.empty else 0.0)
                    col_tot_p, col_rm_p = st.columns([2.0, 1.2], vertical_alignment="center")
                    with col_tot_p:
                        _lbl_tot_p = f"**Total a Salvar:** `R$ {soma_total:,.2f}` ({len(df_validos_pdf)} lançamentos)".replace(",", "X").replace(".", ",").replace("X", ".")
                        if total_fat_det:
                            _diff_f = round(float(total_fat_det) - float(soma_total), 2)
                            _tot_pdf_fmt = f"R$ {float(total_fat_det):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                            if abs(_diff_f) <= 0.05:
                                _lbl_tot_p += f" • ✅ Bate 100% com o total da fatura ({_tot_pdf_fmt})"
                            else:
                                _diff_fmt = f"R$ {abs(_diff_f):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                                _lbl_tot_p += f" • ⚠️ Total impresso na fatura: `{_tot_pdf_fmt}` (diferença: `{_diff_fmt}`)"
                        st.markdown(_lbl_tot_p)
                    with col_rm_p:
                        if st.button(
                            f"🗑️ Excluir Marcados ({qtd_marc_exc_pdf})",
                            disabled=(qtd_marc_exc_pdf == 0),
                            use_container_width=True,
                            key=f"btn_rm_marc_pdf_{arquivo.name}",
                        ):
                            st.session_state[cache_key_pdf] = df_validos_pdf.reset_index(drop=True)
                            st.session_state.pop(f"editor_pdf_{arquivo.name}", None)
                            st.rerun()

                    _dt_ref_falt_pdf = (
                        pd.to_datetime(venc_salvo).strftime("%d/%m")
                        if venc_salvo else date.today().strftime("%d/%m")
                    )
                    _diff_sug_pdf = round(float(total_fat_det) - float(soma_total), 2) if total_fat_det else None
                    _render_form_inserir_faltante(
                        cache_key_alvo=cache_key_pdf,
                        editor_key_alvo=f"editor_pdf_{arquivo.name}",
                        df_base_atual=df_final,
                        data_padrao_ddmm=_dt_ref_falt_pdf,
                        diff_sugerida=_diff_sug_pdf,
                        sufixo_key=f"pdf_{arquivo.name}",
                    )

                    c_pdf_b1, c_pdf_b2 = st.columns([1.3, 1.0])
                    with c_pdf_b1:
                        banco_cartao = st.text_input(
                            "💳 Nome do Cartão / Banco:",
                            value=banco_det,
                            key=f"banco_pdf_{arquivo.name}",
                            help="Detectado automaticamente! Você pode renomear (ex.: Cartão Nubank Black).",
                        ).strip() or banco_det
                    with c_pdf_b2:
                        data_padrao_pgto = pd.to_datetime(venc_salvo).date() if venc_salvo else date.today()
                        data_pagamento_fatura = st.date_input("📅 Vencimento / Pagamento da Fatura:", value=data_padrao_pgto, key=f"data_pgto_pdf_{arquivo.name}")

                    projetar_parcelas = st.checkbox("Projetar parcelas futuras automaticamente? (Cuidado com faturas antigas repetidas)", value=False, key=f"chk_proj_pdf_{arquivo.name}")

                    if st.button("💳 Salvar Fatura", type="primary", key=f"btn_salvar_pdf_{arquivo.name}"):
                        if df_validos_pdf.empty:
                            st.warning("⚠️ Todos os lançamentos foram marcados para exclusão. Desmarque ao menos um item para salvar.")
                        else:
                            protocolo = str(uuid.uuid4())[:8].upper()
                            ano_fatura = data_pagamento_fatura.year
                            mes_fatura = data_pagamento_fatura.month
                            for idx, row_f in df_validos_pdf.iterrows():
                                tipo = row_f['Tipo']
                                desc = row_f['Descrição']
                                cat = row_f['Categoria']
                                subcat = row_f.get('Subcategoria', inferir_subcategoria_icone(desc, tipo, cat))
                                valor = float(row_f['Valor'])
                                data_str_curta = str(row_f['Data']).strip()
                                parcela_txt = str(row_f['Parcela']).strip()

                                if "/" in data_str_curta and len(data_str_curta) <= 5:
                                    dia_s, mes_s = data_str_curta.split('/')
                                    ano_compra = ano_fatura - 1 if (int(mes_s) == 12 and mes_fatura == 1) else ano_fatura
                                    data_venc_str = f"{ano_compra}-{int(mes_s):02d}-{int(dia_s):02d}"
                                else:
                                    data_venc_str = str(data_pagamento_fatura)

                                inserir_lancamento(tipo, desc, valor, data_venc_str, cat, banco_cartao, "Pago", protocolo, str(data_pagamento_fatura), subcategoria=subcat)
                                if idx in df_editor.index:
                                    orig_fp = df_editor.loc[idx]
                                    if str(cat) != str(orig_fp.get('Categoria', '')) or str(subcat) != str(orig_fp.get('Subcategoria', '')) or str(tipo) != str(orig_fp.get('Tipo', '')):
                                        database.aprender_regra_classificacao(user_id, desc, valor, tipo, subcat, cat)

                                if projetar_parcelas and parcela_txt != "-":
                                    try:
                                        atual, total = map(int, parcela_txt.split('/'))
                                        if atual < total:
                                            data_obj = pd.to_datetime(data_venc_str)
                                            for p in range(atual + 1, total + 1):
                                                data_futura = data_obj + relativedelta(months=p - atual)
                                                desc_futura = f"{desc} (Parcela {p}/{total})"
                                                inserir_lancamento(tipo, desc_futura, valor, data_futura.strftime('%Y-%m-%d'), cat, banco_cartao, "A Pagar", protocolo, data_futura.strftime('%Y-%m-%d'), subcategoria=subcat)
                                    except Exception as e:
                                        st.error(f"Erro ao projetar parcela de {desc}: {e}")

                            st.session_state["msg_fatura_salva_com"] = (
                                f"✅ Fatura '{arquivo.name}' ({len(df_validos_pdf)} lançamentos • R$ {soma_total:,.2f}) importada e gravada com sucesso!"
                            )
                            if cache_key_pdf in st.session_state:
                                del st.session_state[cache_key_pdf]
                            st.rerun()
                    st.markdown("---")
                    continue
                    
                # Lógica para Excel (.xlsx/.xls) e CSV (Itaú, Nubank, Inter, C6, etc.)
                cache_key_excel = f"df_excel_{arquivo.name}_{arquivo.size}"
                if cache_key_excel not in st.session_state:
                    if hasattr(arquivo, 'seek'):
                        arquivo.seek(0)
                    if arquivo.name.lower().endswith(".csv"):
                        raw_csv = arquivo.read()
                        texto_csv = raw_csv.decode("utf-8", errors="ignore")
                        sep_csv = ";" if texto_csv.count(";") > texto_csv.count(",") else ","
                        import io as _io_csv
                        df_raw = pd.read_csv(_io_csv.StringIO(texto_csv), sep=sep_csv, header=None)
                    else:
                        df_raw = pd.read_excel(arquivo, header=None)
                    
                    # Procura qual linha tem a palavra 'Data' e 'Valor' juntas
                    linha_cabecalho = None
                    for idx, row in df_raw.iterrows():
                        row_str = row.astype(str).str.lower()
                        if row_str.str.contains('data').any() and row_str.str.contains('valor').any():
                            linha_cabecalho = idx
                            break
                            
                    if linha_cabecalho is None:
                        st.warning(f"Não encontramos a coluna de 'Data' e 'Valor' no arquivo {arquivo.name}. O formato pode ser diferente.")
                        continue
                        
                    # Recorta o dataframe da linha seguinte ao cabeçalho em diante
                    df_fatura = df_raw.iloc[linha_cabecalho + 1:].copy()
                    
                    # Nomeia as colunas de acordo com o cabeçalho encontrado
                    df_fatura.columns = df_raw.iloc[linha_cabecalho].values
                    
                    # Identifica as colunas usando os nomes reais do arquivo
                    cols_data = [c for c in df_fatura.columns if 'data' in str(c).lower()]
                    cols_desc = [c for c in df_fatura.columns if 'lançamento' in str(c).lower() or 'descri' in str(c).lower()]
                    cols_valor = [c for c in df_fatura.columns if 'valor' in str(c).lower()]
                    
                    if not cols_data or not cols_desc or not cols_valor:
                        st.warning(f"Não conseguimos mapear as colunas de Data/Descrição/Valor na fatura {arquivo.name}.")
                        continue
                        
                    col_data = cols_data[0]
                    col_desc = cols_desc[0]
                    col_valor = cols_valor[0]
                    
                    # Filtra apenas o que é gasto válido
                    df_fatura = df_fatura[df_fatura[col_valor].notna()]
                    df_fatura = df_fatura[df_fatura[col_valor] != 'Valor']
                    df_fatura = df_fatura[~df_fatura[col_desc].astype(str).str.contains(
                        r"Pagamento\s+(?:de\s+fatura|da\s+fatura|efetuado|recebido|via\s+conta|em\s+conta|pix|boleto|online)",
                        case=False,
                        na=False,
                        regex=True,
                    )]
                    
                    despesas_fatura = []
                    qtd_rec_excel = 0
                    for index, row in df_fatura.iterrows():
                        # Corrige a leitura do valor mantendo as casas decimais se for float
                        val_raw = row[col_valor]
                        if pd.isna(val_raw):
                            continue
                            
                        if isinstance(val_raw, (int, float)):
                            val_num = float(val_raw)
                        else:
                            val_txt = str(val_raw).replace("R$", "").replace("\xa0", "").strip()
                            if "," in val_txt:
                                val_txt = val_txt.replace(".", "").replace(",", ".")
                            val_num = pd.to_numeric(val_txt, errors='coerce')
                            
                        if pd.isna(val_num) or val_num == 0:
                            continue
                            
                        # Tenta achar info de parcela na linha toda
                        row_str = str(row.tolist())
                        match_parcela = re.search(r'Parcela\s+(\d+)\s+de\s+(\d+)', row_str, re.IGNORECASE)
                        info_parcela = f"{match_parcela.group(1)}/{match_parcela.group(2)}" if match_parcela else "-"
                        
                        data_str = str(row[col_data]).split(' ')[0]
                        tipo_sugerido = "Despesa" if val_num > 0 else "Receita"
                        
                        desc_str = str(row[col_desc])
                        cat_sugerida = "Desejo (30%)"
                        
                        # Regras de auto-categorização personalizadas
                        if "microsoft" in desc_str.lower() or "youse" in desc_str.lower():
                            cat_sugerida = "Necessidade (50%)"
                        elif tipo_sugerido == "Receita" or "cancelamento" in desc_str.lower() or "estorno" in desc_str.lower():
                            cat_sugerida = "Renda (Não se aplica)"
                        sub_sugerida = inferir_subcategoria_icone(desc_str, tipo_sugerido, cat_sugerida)
                        regra_fe = database.buscar_regra_aprendida(user_id, desc_str, abs(val_num))
                        if regra_fe:
                            if tipo_sugerido == "Despesa" or regra_fe.get("tipo") == tipo_sugerido:
                                sub_sugerida = regra_fe.get("subcategoria") or sub_sugerida
                                cat_sugerida = regra_fe.get("categoria_503020") or cat_sugerida
                                qtd_rec_excel += 1
                        
                        despesas_fatura.append({
                            "Data": data_str,
                            "Descrição": desc_str,
                            "Parcela": info_parcela,
                            "Valor": abs(val_num),
                            "Subcategoria": sub_sugerida,
                            "Categoria": cat_sugerida,
                            "Tipo": tipo_sugerido
                        })
                    
                    if len(despesas_fatura) > 0:
                        st.session_state[cache_key_excel] = pd.DataFrame(despesas_fatura)
                        st.session_state[f"qtd_rec_{cache_key_excel}"] = qtd_rec_excel
                    else:
                        st.session_state[cache_key_excel] = pd.DataFrame()
                        st.session_state[f"qtd_rec_{cache_key_excel}"] = 0

                df_editor = st.session_state.get(cache_key_excel)
                if df_editor is not None and len(df_editor) > 0:
                    if 'Subcategoria' not in df_editor.columns:
                        df_editor['Subcategoria'] = df_editor.apply(lambda r: inferir_subcategoria_icone(r['Descrição'], r.get('Tipo', 'Despesa'), r.get('Categoria', '')), axis=1)
                    if 'Excluir' not in df_editor.columns:
                        df_editor.insert(0, 'Excluir', False)
                    st.write(f"### 🧾 Fatura: {arquivo.name}")
                    qtd_rec_excel_s = st.session_state.get(f"qtd_rec_{cache_key_excel}", 0)
                    if qtd_rec_excel_s > 0:
                        st.success(f"🧠 **{qtd_rec_excel_s}** item(ns) desta fatura foram classificados automaticamente pelas suas regras aprendidas!")

                    st.caption("💡 Marque a caixa **🗑️ Excluir** em qualquer linha que não deva entrar na fatura (ex.: pagamento da fatura anterior) antes de salvar.")
                    # Cria a visualização estilo fatura interativa
                    config_colunas = {
                        "Excluir": st.column_config.CheckboxColumn("🗑️ Excluir", default=False, help="Marque para excluir este lançamento antes de salvar a fatura."),
                        "Subcategoria": st.column_config.SelectboxColumn("Categoria (Ícone) 🏷️", options=TODAS_SUBCATEGORIAS, required=True),
                        "Categoria": st.column_config.SelectboxColumn("Regra 50/30/20", options=["Necessidade (50%)", "Desejo (30%)", "Investimento (20%)", "Renda (Não se aplica)"], required=True),
                        "Tipo": st.column_config.SelectboxColumn("Tipo", options=["Despesa", "Receita"], required=True),
                        "Valor": st.column_config.NumberColumn("Valor (R$)", format="R$ %.2f", disabled=True),
                        "Data": st.column_config.TextColumn("Data", disabled=True),
                        "Parcela": st.column_config.TextColumn("Parcela", disabled=True),
                        "Descrição": st.column_config.TextColumn("Descrição (Editável)")
                    }

                    df_final = st.data_editor(df_editor, column_config=config_colunas, width="stretch", hide_index=True, key=f"editor_{arquivo.name}")
                    mask_exc_ex = df_final["Excluir"].fillna(False).astype(bool) if "Excluir" in df_final.columns else pd.Series(False, index=df_final.index)
                    df_validos_ex = df_final[~mask_exc_ex].copy()
                    qtd_marc_exc_ex = int(mask_exc_ex.sum())
                    soma_total = df_validos_ex[df_validos_ex['Tipo'] == 'Despesa']['Valor'].sum() - df_validos_ex[df_validos_ex['Tipo'] == 'Receita']['Valor'].sum() if ('Tipo' in df_validos_ex.columns and not df_validos_ex.empty) else (df_validos_ex['Valor'].sum() if not df_validos_ex.empty else 0.0)

                    col_tot_e, col_rm_e = st.columns([2.0, 1.2], vertical_alignment="center")
                    with col_tot_e:
                        st.markdown(f"**Total a Salvar:** `R$ {soma_total:,.2f}` ({len(df_validos_ex)} lançamentos)".replace(",", "X").replace(".", ",").replace("X", "."))
                    with col_rm_e:
                        if st.button(
                            f"🗑️ Excluir Marcados ({qtd_marc_exc_ex})",
                            disabled=(qtd_marc_exc_ex == 0),
                            use_container_width=True,
                            key=f"btn_rm_marc_ex_{arquivo.name}",
                        ):
                            st.session_state[cache_key_excel] = df_validos_ex.reset_index(drop=True)
                            st.session_state.pop(f"editor_{arquivo.name}", None)
                            st.rerun()

                    _render_form_inserir_faltante(
                        cache_key_alvo=cache_key_excel,
                        editor_key_alvo=f"editor_{arquivo.name}",
                        df_base_atual=df_final,
                        data_padrao_ddmm=date.today().strftime("%d/%m"),
                        diff_sugerida=None,
                        sufixo_key=f"ex_{arquivo.name}",
                    )

                    projetar_parcelas = st.checkbox("Projetar parcelas futuras automaticamente? (Cuidado com faturas antigas repetidas)", value=False, key=f"chk_proj_{arquivo.name}")
                    data_pagamento_fatura = st.date_input("Qual é a data real de pagamento/vencimento desta fatura?", key=f"data_pgto_{arquivo.name}")

                    if st.button("💳 Salvar Fatura", type="primary", key=f"btn_salvar_{arquivo.name}"):
                        if df_validos_ex.empty:
                            st.warning("⚠️ Todos os lançamentos foram marcados para exclusão. Desmarque ao menos um item para salvar.")
                        else:
                            protocolo = str(uuid.uuid4())[:8].upper()
                            banco_cartao = "Cartão Itaú"
                            for idx, row_f in df_validos_ex.iterrows():
                                tipo = row_f['Tipo']
                                desc = row_f['Descrição']
                                cat = row_f['Categoria']
                                subcat = row_f.get('Subcategoria', inferir_subcategoria_icone(desc, tipo, cat))
                                valor = float(row_f['Valor'])
                                data_venc_str = row_f['Data']
                                parcela_txt = row_f['Parcela']

                                inserir_lancamento(tipo, desc, valor, data_venc_str, cat, banco_cartao, "Pago", protocolo, str(data_pagamento_fatura), subcategoria=subcat)
                                if idx in df_editor.index:
                                    orig_fe = df_editor.loc[idx]
                                    if str(cat) != str(orig_fe.get('Categoria', '')) or str(subcat) != str(orig_fe.get('Subcategoria', '')) or str(tipo) != str(orig_fe.get('Tipo', '')):
                                        database.aprender_regra_classificacao(user_id, desc, valor, tipo, subcat, cat)

                                if projetar_parcelas and parcela_txt != "-":
                                    try:
                                        atual, total = map(int, parcela_txt.split('/'))
                                        if atual < total:
                                            data_obj = pd.to_datetime(data_venc_str)
                                            for p in range(atual + 1, total + 1):
                                                data_futura = data_obj + relativedelta(months=p - atual)
                                                desc_futura = f"{desc} (Parcela {p}/{total})"
                                                inserir_lancamento(tipo, desc_futura, valor, data_futura.strftime('%Y-%m-%d'), cat, banco_cartao, "A Pagar", protocolo, data_futura.strftime('%Y-%m-%d'), subcategoria=subcat)
                                    except Exception as e:
                                        st.error(f"Erro ao projetar parcela de {desc}: {e}")

                            st.session_state["msg_fatura_salva_com"] = (
                                f"✅ Fatura '{arquivo.name}' ({len(df_validos_ex)} lançamentos • R$ {soma_total:,.2f}) importada e gravada com sucesso!"
                            )
                            if cache_key_excel in st.session_state:
                                del st.session_state[cache_key_excel]
                            st.rerun()
                else:
                    st.info("Nenhuma despesa válida encontrada.")
                
                st.markdown("---")
            
            except Exception as e:
                st.error(f"Erro ao ler a fatura {arquivo.name}: {e}")

