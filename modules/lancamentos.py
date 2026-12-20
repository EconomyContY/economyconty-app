from dateutil.relativedelta import relativedelta
import streamlit as st
import pandas as pd
import uuid
from datetime import datetime, date
import database
from ai_scanner import extrair_dados_recibo_ia
from utils import render_footer_economyconty
import io

def render_lancamentos(user_id, nome_usuario="", manu_face_b64="", aba_foco=None):
    def listar_lancamentos():
        return database.listar_lancamentos(user_id)
    def inserir_lancamento(tipo, descricao, valor, data_vencimento, categoria="Geral", conta="Conta Principal", status="Realizado", protocolo=None, data_pagamento=None, tributavel=0, dedutivel=0, subcategoria=None, **kwargs):
        return database.inserir_lancamento(user_id, tipo, descricao, valor, data_vencimento, categoria=categoria, conta=conta, status=status, protocolo=protocolo, data_pagamento=data_pagamento, tributavel=tributavel, dedutivel=dedutivel, subcategoria=subcategoria, **kwargs)
    def adicionar_lancamento(tipo, descricao, valor, data_vencimento, categoria="Geral", conta="Conta Principal", status="Realizado", dedutivel=0, tributavel=0, origem="Manual", protocolo=None, data_pagamento=None, subcategoria=None, **kwargs):
        return database.adicionar_lancamento(user_id, tipo, descricao, valor, data_vencimento, categoria=categoria, conta=conta, status=status, dedutivel=dedutivel, tributavel=tributavel, origem=origem, protocolo=protocolo, data_pagamento=data_pagamento, subcategoria=subcategoria, **kwargs)
    SUBCATEGORIAS_DESPESAS = database.SUBCATEGORIAS_DESPESAS
    SUBCATEGORIAS_RECEITAS = database.SUBCATEGORIAS_RECEITAS
    MAPA_SUBCATEGORIA_503020 = database.MAPA_SUBCATEGORIA_503020
    inferir_subcategoria_icone = database.inferir_subcategoria_icone

    from ui_components import render_cabecalho_pagina
    if aba_foco == "scanner":
        render_cabecalho_pagina(
            icone="📸",
            titulo="Scanner de Cupom Fiscal com IA",
            subtitulo="Fotografe ou envie um recibo para a <b>Manu</b> ler automaticamente o valor, data, estabelecimento e categoria 50/30/20",
            tag="INTELIGÊNCIA ARTIFICIAL • MANU",
            cor_destaque="#FFD86B",
        )
        if st.button("⬅️ Ir para Lançamentos", key="btn_atalho_voltar_cx_ia"):
            st.session_state["nav_menu_comercial"] = "✍️ Lançamentos"
            st.session_state["cx_modo_formulario"] = False
            st.rerun()
    elif aba_foco == "csv":
        render_cabecalho_pagina(
            icone="📂",
            titulo="Importar Extrato Bancário",
            subtitulo="Carregue extratos bancários em CSV ou Excel (Entradas, Saídas ou Misto) com classificação automática e proteção contra duplicados",
            tag="IMPORTAÇÃO EM LOTE",
            cor_destaque="#38BDF8",
        )
        if st.button("⬅️ Ir para Lançamentos", key="btn_atalho_voltar_cx_csv"):
            st.session_state["nav_menu_comercial"] = "✍️ Lançamentos"
            st.session_state["cx_modo_formulario"] = False
            st.session_state["cx_aba_natureza"] = "RENDA"
            st.rerun()
    else:
        render_cabecalho_pagina(
            icone="✍️",
            titulo="Lançamentos",
            subtitulo="Toque em um ícone para lançar sua renda ou despesa em segundos",
            tag="MÉTODO 50 • 30 • 20",
            cor_destaque="#10B981",
        )

        with st.expander("📖 Como utilizar o App? (Resumo rápido de cada aba — clique para abrir)", expanded=False):
            st.markdown("""
            <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px; font-size: 0.82rem; color: #E2EEF0;">
                <div style="background:rgba(16,185,129,0.12); border-left:4px solid #10B981; padding:10px 12px; border-radius:8px;">
                    <b style="color:#FFFFFF;">1️⃣ ✍️ 3 Caixinhas (Esta Aba):</b> Clique em <b>DESPESAS</b> ou <b>RENDA</b>, escolha o <b>ícone circular colorido</b> dentro da Caixinha (50%, 30% ou 20%), digite o valor e salve!
                </div>
                <div style="background:rgba(212,175,55,0.12); border-left:4px solid #D4AF37; padding:10px 12px; border-radius:8px;">
                    <b style="color:#FFFFFF;">2️⃣ 🪙 Painel & Gráficos:</b> Veja seu saldo, defina o <b>🏦 Saldo Inicial</b> do ano, acompanhe o Termômetro 50/30/20 e clique nas barras dos gráficos para editar itens.
                </div>
                <div style="background:rgba(56,189,248,0.12); border-left:4px solid #38BDF8; padding:10px 12px; border-radius:8px;">
                    <b style="color:#FFFFFF;">3️⃣ 💰 Contas & Extrato:</b> Filtre seus lançamentos por período ou banco e dê 2 cliques na tabela editável para mudar categorias ou dar baixa.
                </div>
                <div style="background:rgba(245,158,11,0.12); border-left:4px solid #F59E0B; padding:10px 12px; border-radius:8px;">
                    <b style="color:#FFFFFF;">4️⃣ 📝 Lembretes & Anotações:</b> Anote contas e o <b>Dia de Vencimento (1 a 31)</b> + use o Caderno Livre para nunca esquecer nenhum pagamento (não altera o saldo).
                </div>
                <div style="background:rgba(236,72,153,0.12); border-left:4px solid #EC4899; padding:10px 12px; border-radius:8px;">
                    <b style="color:#FFFFFF;">5️⃣ 🔄 Faturas de Cartão:</b> Importe faturas em Excel (Itaú/Nubank) ou PDF (Santander) e descubra o melhor dia de compra do seu cartão.
                </div>
                <div style="background:rgba(139,92,246,0.12); border-left:4px solid #8B5CF6; padding:10px 12px; border-radius:8px;">
                    <b style="color:#FFFFFF;">6️⃣ 📊 Patrimônio & 🎯 Sonhos:</b> Registre seus investimentos/saldos bancários e crie Caixinhas de Sonhos para acompanhar quantos % faltam para sua meta!
                </div>
            </div>
            """, unsafe_allow_html=True)

    def _render_tab_ia():
        manu_scanner_face = f'<img src="data:image/png;base64,{manu_face_b64}" style="width: 50px; height: 50px; border-radius: 50%; border: 2px solid #C2A35C; object-fit: cover; box-shadow: 0 0 8px rgba(194,163,92,0.35);" />' if manu_face_b64 else ''
        st.markdown(f'''
            <div style='background: linear-gradient(135deg, rgba(25, 48, 53, 0.85) 0%, rgba(14, 54, 70, 0.9) 100%); border: 1px solid rgba(194, 163, 92, 0.3); border-left: 4px solid #C2A35C; padding: 12px 18px; border-radius: 12px; margin-bottom: 20px; display: flex; align-items: center; gap: 14px;'>
                {manu_scanner_face}
                <div>
                    <div style="font-weight: 700; color: #F9F8F4; font-size: 0.95rem;">📸 Scanner Inteligente da Manu</div>
                    <div style="color: #F9F8F4; font-size: 0.84rem; margin-top: 2px;">
                        Aponte a câmera do seu celular para o cupom ou envie uma foto. A <b>Manu</b> lerá o valor, data, estabelecimento e sugerirá a categoria para você revisar e salvar!
                    </div>
                </div>
            </div>
        ''', unsafe_allow_html=True)
        
        # Configuração da Chave Gemini AI
        chave_gemini = st.session_state.get("gemini_api_key", "")
        if not chave_gemini:
            try:
                if "GEMINI_API_KEY" in st.secrets:
                    chave_gemini = str(st.secrets["GEMINI_API_KEY"]).strip()
            except Exception:
                pass
        if not chave_gemini:
            import os
            chave_gemini = os.environ.get("GEMINI_API_KEY", "")

        with st.expander("🔑 Chave de Inteligência Artificial da Manu (Google Gemini)", expanded=not bool(chave_gemini)):
            st.markdown("""
            Para que a Manu leia **o valor exato, data, local e itens** de qualquer foto de cupom fiscal, utilize a visão computacional do Google Gemini.
            * Obtenha sua chave gratuita em: **[Google AI Studio](https://aistudio.google.com/app/apikey)** *(gratuito e sem cartão)*.
            """)
            nova_key = st.text_input("Cole sua chave Gemini API aqui:", value=chave_gemini, type="password", key="input_gemini_key", placeholder="AIzaSy...")
            if nova_key and nova_key.strip() != chave_gemini:
                st.session_state.gemini_api_key = nova_key.strip()
                chave_gemini = nova_key.strip()
                st.success("Chave de IA ativada com sucesso!")

        origem_foto = st.radio(
            "Como deseja enviar o cupom?", 
            ["📁 Escolher da Galeria ou Câmera (Recomendado)", "📷 Câmera ao Vivo no Navegador (Webcam)"], 
            horizontal=True, 
            key="origem_foto_scanner"
        )
        
        imagem_bytes = None
        if origem_foto == "📷 Câmera ao Vivo no Navegador (Webcam)":
            st.caption("ℹ️ *Se a câmera não abrir, verifique se a permissão foi concedida no navegador ou utilize a opção 'Galeria ou Câmera' que usa a câmera nativa do celular.*")
            foto_camera = st.camera_input("Aponte para o cupom ou nota fiscal", key="cam_cupom_ia")
            if foto_camera is not None:
                imagem_bytes = foto_camera.getvalue()
        else:
            st.caption("💡 *No celular, ao tocar no botão abaixo você pode fotografar diretamente com a câmera do smartphone ou selecionar uma foto já tirada.*")
            upload_foto = st.file_uploader("Selecione ou fotografe o recibo/cupom:", type=["jpg", "jpeg", "png"], key="upl_cupom_ia")
            if upload_foto is not None:
                imagem_bytes = upload_foto.getvalue()
                
        if "dados_ia_scanner" not in st.session_state:
            st.session_state.dados_ia_scanner = None
            
        if imagem_bytes is not None:
            col_preview, col_ia = st.columns([1, 1.4])
            with col_preview:
                st.image(imagem_bytes, caption="Cupom Capturado", use_container_width=True)
                if st.button("🔍 ANALISAR COM IA AGORA", use_container_width=True, key="btn_run_ia_scanner"):
                    with st.spinner("Inteligência Artificial analisando texto, valores e categorias..."):
                        resultado_ia = extrair_dados_recibo_ia(imagem_bytes, api_key=chave_gemini)
                        st.session_state.dados_ia_scanner = resultado_ia
                        if resultado_ia.get("sucesso"):
                            st.success("✅ Leitura concluída com sucesso! Confira e edite os campos ao lado.")
                        else:
                            st.warning(resultado_ia.get("mensagem", "Aviso da IA."))
                        
            with col_ia:
                if st.session_state.dados_ia_scanner:
                    d = st.session_state.dados_ia_scanner
                    badge_color = "#10B981" if d.get("sucesso") else "#F59E0B"
                    st.markdown(f'''
                        <div style='background: rgba(16, 185, 129, 0.1); border: 1px solid {badge_color}; border-radius: 8px; padding: 10px 14px; margin-bottom: 15px; font-size: 0.85rem; color: {badge_color};'>
                            ✨ <b>Identificado pela IA:</b> {d.get('origem_ia', 'Leitor Visual')}
                        </div>
                    ''', unsafe_allow_html=True)
                    
                    st.markdown("#### ✍️ Revise e Ajuste as Informações:")
                    with st.form("form_ia_editavel"):
                        ed_desc = st.text_input("Estabelecimento / Descrição", value=d.get("estabelecimento", ""))
                        col_e1, col_e2 = st.columns(2)
                        with col_e1:
                            ed_valor = st.number_input("Valor Total (R$)", value=float(d.get("valor_total", 0.0)), step=1.0, format="%.2f")
                        with col_e2:
                            data_padrao = date.today()
                            try:
                                data_padrao = datetime.strptime(d.get("data", ""), "%Y-%m-%d").date()
                            except Exception:
                                pass
                            ed_data = st.date_input("Data da Emissão", value=data_padrao)
                            
                        val_ia_est = float(d.get("valor_total", 0.0) or 0.0)
                        regra_ia_ap = database.buscar_regra_aprendida(user_id, d.get("estabelecimento", ""), val_ia_est)
                        if regra_ia_ap and regra_ia_ap.get("subcategoria") in SUBCATEGORIAS_DESPESAS:
                            sub_ia_sug = regra_ia_ap["subcategoria"]
                            st.caption(f"🧠 **Reconhecido pelo seu histórico:** sugerimos **{sub_ia_sug}** ({regra_ia_ap.get('categoria_503020', '')}).")
                        else:
                            sub_ia_sug = inferir_subcategoria_icone(d.get("estabelecimento", "") + " " + d.get("categoria_sugerida", ""), "Despesa")
                        idx_cat = SUBCATEGORIAS_DESPESAS.index(sub_ia_sug) if sub_ia_sug in SUBCATEGORIAS_DESPESAS else 0
                        
                        col_e3, col_e4 = st.columns(2)
                        with col_e3:
                            ed_cat = st.selectbox("Categoria com Ícone (Sugerida pela IA)", SUBCATEGORIAS_DESPESAS, index=idx_cat)
                        with col_e4:
                            ed_conta = st.selectbox("Conta / Meio de Pagamento", ["Cartão de Crédito", "Conta Corrente Principal", "Carteira / Dinheiro Vivo", "Poupança"])
                            
                        ed_itens = st.text_input("Itens Identificados (Opcional)", value=d.get("itens_detectados", ""))
                        
                        salvar_ia = st.form_submit_button("💾 CONFIRMAR E REGISTRAR DESPESA", use_container_width=True)
                        if salvar_ia:
                            if not ed_desc or ed_valor <= 0:
                                st.warning("Informe uma descrição válida e um valor maior que zero.")
                            else:
                                desc_final = f"{ed_desc} ({ed_itens})" if ed_itens else ed_desc
                                cat_503020_ia = (
                                    regra_ia_ap["categoria_503020"]
                                    if (regra_ia_ap and ed_cat == regra_ia_ap.get("subcategoria") and regra_ia_ap.get("categoria_503020"))
                                    else MAPA_SUBCATEGORIA_503020.get(ed_cat, "Desejo (30%)")
                                )
                                ded_ia = 1 if ed_cat in ["💊 Saúde & Farmácia", "🎓 Educação & Cursos"] else 0
                                adicionar_lancamento(
                                    tipo="Despesa",
                                    descricao=desc_final,
                                    valor=ed_valor,
                                    data_vencimento=ed_data.strftime("%Y-%m-%d"),
                                    categoria=cat_503020_ia,
                                    subcategoria=ed_cat,
                                    conta=ed_conta,
                                    dedutivel=ded_ia,
                                    origem="Scanner IA"
                                )
                                if ed_cat != sub_ia_sug:
                                    database.aprender_regra_classificacao(user_id, ed_desc, ed_valor, "Despesa", ed_cat, cat_503020_ia)
                                st.session_state.dados_ia_scanner = None
                                st.success(f"✅ Despesa de R$ {ed_valor:,.2f} em '{ed_desc}' ({ed_cat}) registrada com sucesso!")
                                st.rerun()
                else:
                    st.info("👆 Tire uma foto do seu cupom fiscal ou selecione da galeria e clique em **ANALISAR COM IA AGORA** para preencher automaticamente.")

    def _render_tab_manual():
        import os
        import base64

        @st.cache_data(show_spinner=False)
        def _carregar_b64_asset(nome_arq):
            for pasta_cand in ["assets", os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")]:
                caminho = os.path.join(pasta_cand, nome_arq)
                if os.path.exists(caminho):
                    with open(caminho, "rb") as f_a:
                        return base64.b64encode(f_a.read()).decode("utf-8")
            return ""

        img_capa_b64 = _carregar_b64_asset("regra_3_caixinhas_capa.jpg")
        img_cx1_b64 = _carregar_b64_asset("caixinha_1_50_essencial.jpg")
        img_cx2_b64 = _carregar_b64_asset("caixinha_2_30_estilo.jpg")
        img_cx3_b64 = _carregar_b64_asset("caixinha_3_20_futuro.jpg")

        # Estado da seleção interativa (abre primeiro em RENDA)
        if "cx_aba_natureza" not in st.session_state:
            st.session_state["cx_aba_natureza"] = "RENDA"
        if "cx_selecionada_503020" not in st.session_state:
            st.session_state["cx_selecionada_503020"] = "Renda (Não se aplica)"
        if "cx_subcat_selecionada" not in st.session_state:
            st.session_state["cx_subcat_selecionada"] = "💼 Salário / Pró-Labore"
        if "cx_rotulo_curto" not in st.session_state:
            st.session_state["cx_rotulo_curto"] = "Salário / Pró-Labore"
        if "cx_modo_formulario" not in st.session_state:
            st.session_state["cx_modo_formulario"] = False
        if "cx_caixinha_aberta" not in st.session_state:
            st.session_state["cx_caixinha_aberta"] = None

        if st.session_state.get("cx_msg_salvo"):
            st.success(st.session_state.pop("cx_msg_salvo"))

        # ======================================================================
        # TELA 2 (TELA INTEIRA): FORMULÁRIO DE LANÇAMENTO DO ÍCONE SELECIONADO
        # ======================================================================
        if st.session_state.get("cx_modo_formulario"):
            import streamlit.components.v1 as _comp_sc_form
            _comp_sc_form.html(
                """<script>
                try {
                    var doc = window.parent.document;
                    var mainEl = doc.querySelector('section.main') || doc.querySelector('[data-testid="stAppViewContainer"]');
                    if (mainEl) mainEl.scrollTo({top: 0, behavior: 'instant'});
                    window.parent.scrollTo({top: 0, behavior: 'instant'});
                } catch(e) {}
                </script>""",
                height=0
            )

            col_voltar_top, col_info_top = st.columns([1.15, 2.85], vertical_alignment="center")
            with col_voltar_top:
                if st.button("⬅️ Voltar para as 3 Caixinhas", key="btn_voltar_caixinhas_topo", use_container_width=True, type="secondary"):
                    st.session_state["cx_modo_formulario"] = False
                    st.rerun()

            if st.session_state["cx_aba_natureza"] == "DESPESAS":
                tipo = "Despesa"
                categoria_selecionada_cx = st.session_state.get("cx_selecionada_503020", "Necessidade (50%)")
                subcategoria = st.session_state.get("cx_subcat_selecionada", "🏠 Moradia & Contas")
                if subcategoria not in SUBCATEGORIAS_DESPESAS:
                    subcategoria = SUBCATEGORIAS_DESPESAS[0]
            else:
                tipo = st.session_state.get("cx_tipo_renda", "Receita")
                categoria_selecionada_cx = "Renda (Não se aplica)" if tipo != "Resgate de Investimento" else "Investimento (20%)"
                subcategoria = st.session_state.get("cx_subcat_selecionada", "💼 Salário / Pró-Labore")
                if subcategoria not in SUBCATEGORIAS_RECEITAS:
                    subcategoria = SUBCATEGORIAS_RECEITAS[0]

            rotulo_escolhido = st.session_state.get("cx_rotulo_curto", subcategoria)
            cor_badge_sel = "#10B981" if "50%" in categoria_selecionada_cx else ("#F97316" if "30%" in categoria_selecionada_cx else ("#06B6D4" if "20%" in categoria_selecionada_cx else "#C2A35C"))
            with col_info_top:
                st.markdown(f"""
                <div class="notranslate" translate="no" style="background: rgba(14, 54, 70, 0.78); border: 1.5px solid {cor_badge_sel}; border-left: 6px solid {cor_badge_sel}; border-radius: 12px; padding: 10px 16px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
                    <div>
                        <span style="font-size: 0.74rem; color: #B5D5DC; text-transform: uppercase; font-weight: 700;">✍️ Registrando Lançamento na Caixinha:</span>
                        <div style="font-size: 1.12rem; font-weight: 800; color: #FFFFFF; margin-top: 2px;">
                            {subcategoria} <span style="color: #FFDE7A; font-size: 0.92rem;">({rotulo_escolhido})</span>
                        </div>
                    </div>
                    <div style="background: {cor_badge_sel}; color: #041418; font-weight: 800; padding: 5px 13px; border-radius: 20px; font-size: 0.82rem;">
                        📦 {categoria_selecionada_cx}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

            opcoes_503020 = ["Necessidade (50%)", "Desejo (30%)", "Investimento (20%)", "Renda (Não se aplica)"]
            idx_503020 = opcoes_503020.index(categoria_selecionada_cx) if categoria_selecionada_cx in opcoes_503020 else 0

            sonho_id_form = None
            if tipo == "Despesa" and ("Patrimônio" in subcategoria or categoria_selecionada_cx == "Investimento (20%)"):
                df_sonhos_form = database.listar_sonhos(user_id)
                if not df_sonhos_form.empty:
                    opcoes_sonhos_f = {"Não vincular a nenhuma Caixinha": None}
                    for _, rs in df_sonhos_form.iterrows():
                        pct_f = max(100.0 - (float(rs['valor_atual']) / max(float(rs['valor_alvo']), 0.01) * 100.0), 0.0)
                        opcoes_sonhos_f[f"🎯 {rs['titulo']} (Acumulado: R$ {float(rs['valor_atual']):,.2f} | Falta {pct_f:.1f}%)"] = int(rs['id'])
                    escolha_sonho_f = st.selectbox(
                        "🎯 Aplicar este investimento em qual Caixinha / Sonho Planejado?",
                        list(opcoes_sonhos_f.keys()),
                        key="man_sonho_sel"
                    )
                    sonho_id_form = opcoes_sonhos_f[escolha_sonho_f]

            with st.form(key='form_lancamento'):
                col1, col2 = st.columns(2)
                with col1:
                    descricao = st.text_input("Descrição (Ex: Conta de Luz, Supermercado, Uber)", placeholder=f"Ex: {rotulo_escolhido}...")
                    valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
                    banco = st.text_input("Conta/Banco (Ex: Itaú, Santander)", value="Itaú")
                with col2:
                    data_vencimento = st.date_input("Data (Compra/Ocorrência)")
                    data_pagamento = st.date_input("Data de Pagamento (Orçamento)", value=data_vencimento)
                    categoria = st.selectbox("Regra 50/30/20 (Vinculada automaticamente ao ícone)", opcoes_503020, index=idx_503020)
                    status = st.selectbox("Status", ["Pago", "Pendente"], index=0)
                    
                st.markdown("---")
                tributavel = False
                dedutivel = False
                if tipo in ["Receita", "Outras Receitas", "Resgate de Investimento", "Informativo"]:
                    tributavel = st.checkbox("Rendimento Tributável? (Usado para somar receita na aba de IRPF)")
                elif tipo == "Despesa":
                    ded_padrao = subcategoria in ["💊 Saúde & Farmácia", "🎓 Educação & Cursos"]
                    dedutivel = st.checkbox("Despesa Dedutível? (Saúde, Educação, INSS pago - Usado na aba de IRPF)", value=ded_padrao)
                    
                repetir = st.checkbox("Repetir este lançamento para os próximos meses (Em Lote)")
                meses = 1
                if repetir:
                    meses = st.slider("Total de meses (incluindo o primeiro):", min_value=2, max_value=24, value=12)
                    
                submit = st.form_submit_button(label="💾 Salvar Lançamento(s)", type="primary", use_container_width=True)
                
                if submit:
                    descricao_final = descricao.strip() if descricao.strip() else rotulo_escolhido
                    if valor <= 0:
                        st.warning("⚠️ Informe um valor maior que R$ 0,00 para salvar o lançamento.")
                    else:
                        df_atual = listar_lancamentos()
                        duplicado = False
                        
                        # Verifica se já existe o exato lançamento (mesma desc, valor e vencimento) no mês principal
                        data_verificacao = data_vencimento.strftime("%Y-%m-%d")
                        if not df_atual.empty:
                            ja_existe = df_atual[
                                (df_atual['descricao'] == descricao_final) & 
                                (df_atual['valor'] == valor) & 
                                (df_atual['data_vencimento'] == data_verificacao)
                            ]
                            if not ja_existe.empty:
                                duplicado = True
                                
                        if duplicado:
                            st.error("Lançamento duplicado! Já existe um item com a mesma descrição, valor e data.")
                        else:
                            protocolo = str(uuid.uuid4())[:8].upper()
                            
                            for i in range(meses):
                                nova_data = data_vencimento + relativedelta(months=i)
                                nova_data_pgto = data_pagamento + relativedelta(months=i)
                                data_str = nova_data.strftime("%Y-%m-%d")
                                data_pgto_str = nova_data_pgto.strftime("%Y-%m-%d")
                                status_atual = status if i == 0 else "Pendente"
                                desc_nome = descricao_final if meses == 1 else f"{descricao_final} ({i+1}/{meses})"
                                val_tributavel = 1 if tributavel else 0
                                val_dedutivel = 1 if dedutivel else 0
                                inserir_lancamento(tipo, desc_nome, valor, data_str, categoria, banco, status_atual, protocolo, data_pgto_str, tributavel=val_tributavel, dedutivel=val_dedutivel, subcategoria=subcategoria)
                                
                            if sonho_id_form is not None and valor > 0:
                                info_ap_f = database.aportar_sonho(user_id, sonho_id_form, valor, registrar_lancamento=False, banco=banco, data_aporte=data_vencimento.strftime("%Y-%m-%d"))
                                if info_ap_f:
                                    st.session_state["alerta_aporte_sonho"] = info_ap_f

                            val_fmt_ok = f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                            if repetir:
                                st.session_state["cx_msg_salvo"] = f"✅ {meses} lançamentos de **{descricao_final}** ({val_fmt_ok}) salvos com sucesso em {subcategoria}!"
                            else:
                                st.session_state["cx_msg_salvo"] = f"✅ Lançamento **{descricao_final}** ({val_fmt_ok}) salvo com sucesso em {subcategoria}!"
                            st.session_state["cx_modo_formulario"] = False
                            st.rerun()

            if st.button("⬅️ Voltar para as 3 Caixinhas", key="btn_voltar_caixinhas_rodape", use_container_width=True):
                st.session_state["cx_modo_formulario"] = False
                st.rerun()

        # ======================================================================
        # TELA 1 (PRINCIPAL): AS 3 CAIXINHAS COM ÍCONES CIRCULADOS COLORIDOS
        # ======================================================================
        else:
            # Abas superiores estilo App de Mercado: RENDA (primeiro) | DESPESAS
            col_ab_r, col_ab_d = st.columns(2, vertical_alignment="center")
            with col_ab_r:
                if st.button(
                    "📥 RENDA (Salário, Benefícios & Entradas)",
                    key="btn_tab_cx_renda",
                    use_container_width=True,
                    type="primary" if st.session_state["cx_aba_natureza"] == "RENDA" else "secondary"
                ):
                    st.session_state["cx_aba_natureza"] = "RENDA"
                    st.session_state["cx_caixinha_aberta"] = None
                    if st.session_state["cx_subcat_selecionada"] not in SUBCATEGORIAS_RECEITAS:
                        st.session_state["cx_selecionada_503020"] = "Renda (Não se aplica)"
                        st.session_state["cx_subcat_selecionada"] = "💼 Salário / Pró-Labore"
                        st.session_state["cx_rotulo_curto"] = "Salário / Pró-Labore"
                    st.rerun()
            with col_ab_d:
                if st.button(
                    "📤 DESPESAS (As 3 Caixinhas: 50% • 30% • 20%)",
                    key="btn_tab_cx_despesas",
                    use_container_width=True,
                    type="primary" if st.session_state["cx_aba_natureza"] == "DESPESAS" else "secondary"
                ):
                    st.session_state["cx_aba_natureza"] = "DESPESAS"
                    st.session_state["cx_caixinha_aberta"] = None
                    if st.session_state["cx_subcat_selecionada"] not in SUBCATEGORIAS_DESPESAS:
                        st.session_state["cx_selecionada_503020"] = "Necessidade (50%)"
                        st.session_state["cx_subcat_selecionada"] = "🏠 Moradia & Contas"
                        st.session_state["cx_rotulo_curto"] = "Casa & Luz"
                    st.rerun()

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

            # Definição das 3 Caixinhas com os ícones circulares coloridos inspirados na referência
            CAIXINHA_1_ITENS = [
                {"id": "casa", "nome": "Casa & Luz", "icone": "🏠", "cor": "#F97316", "sub": "🏠 Moradia & Contas", "ex": "Aluguel, Luz, Água, Internet"},
                {"id": "mercado", "nome": "Compras de Mercado", "icone": "🛒", "cor": "#22C55E", "sub": "🛒 Supermercado & Feira", "ex": "Supermercado, Feira, Padaria"},
                {"id": "saude", "nome": "Saúde", "icone": "❤️", "cor": "#EF4444", "sub": "💊 Saúde & Farmácia", "ex": "Farmácia, Consultas, Exames"},
                {"id": "educacao", "nome": "Educação", "icone": "🎓", "cor": "#3B82F6", "sub": "🎓 Educação & Cursos", "ex": "Escola, Faculdade, Cursos"},
                {"id": "transporte", "nome": "Transporte", "icone": "🚌", "cor": "#2563EB", "sub": "🚗 Transporte & Combustível", "ex": "Combustível, Uber, Seguro"},
                {"id": "familia", "nome": "Família & Pets", "icone": "👨‍👩‍👧", "cor": "#F59E0B", "sub": "🐾 Pets", "ex": "Família, Cuidados, Pets"},
                {"id": "impostos", "nome": "Impostos & Contas", "icone": "🏛️", "cor": "#64748B", "sub": "🏛️ Impostos & Taxas", "ex": "IPTU, IPVA, Taxas, DARF"},
            ]

            CAIXINHA_2_ITENS = [
                {"id": "lazer", "nome": "Lazer & Hobbies", "icone": "🎉", "cor": "#14B8A6", "sub": "🎉 Lazer & Entretenimento", "ex": "Passeios, Cinema, Shows, Jogos"},
                {"id": "cafe", "nome": "Café & Delivery", "icone": "🍴", "cor": "#A855F7", "sub": "🍽️ Alimentação & Delivery", "ex": "Restaurantes, iFood, Café"},
                {"id": "presentes", "nome": "Presentes & Compras", "icone": "🎁", "cor": "#EC4899", "sub": "🛍️ Compras & Vestuário", "ex": "Presentes, Roupas, Lojas"},
                {"id": "exercicio", "nome": "Exercício & Beleza", "icone": "💪", "cor": "#EA580C", "sub": "💅 Beleza & Cuidados Pessoais", "ex": "Academia, Salão, Bem-Estar"},
                {"id": "assinaturas", "nome": "Assinaturas", "icone": "📱", "cor": "#6366F1", "sub": "📱 Assinaturas & Serviços", "ex": "Streaming, Apps, Clubes"},
                {"id": "viagens", "nome": "Viagens", "icone": "✈️", "cor": "#0EA5E9", "sub": "✈️ Viagens & Hospedagem", "ex": "Hotéis, Passagens, Férias"},
                {"id": "outros", "nome": "Outros", "icone": "❓", "cor": "#6B7280", "sub": "📋 Outros", "ex": "Gastos diversos do dia a dia"},
            ]

            CAIXINHA_3_ITENS = [
                {"id": "reserva", "nome": "Reserva de Emergência", "icone": "🛡️", "cor": "#10B981", "sub": "📈 Aportes & Patrimônio", "ex": "Reserva segura (Liquidez Diária)"},
                {"id": "invest", "nome": "Investimentos (Futuro)", "icone": "📈", "cor": "#8B5CF6", "sub": "📈 Aportes & Patrimônio", "ex": "CDB, Tesouro, FIIs, Ações"},
                {"id": "sonhos_cx", "nome": "Caixinhas de Sonhos", "icone": "🎯", "cor": "#EAB308", "sub": "📈 Aportes & Patrimônio", "ex": "Casa Própria, Carro, Viagem, TV"},
                {"id": "prev", "nome": "Previdência & Longo Prazo", "icone": "🌱", "cor": "#06B6D4", "sub": "📈 Aportes & Patrimônio", "ex": "Aposentadoria e Patrimônio"},
            ]

            RENDA_ITENS = [
                {"id": "salario", "nome": "Salário / Pró-Labore", "icone": "💼", "cor": "#10B981", "sub": "💼 Salário / Pró-Labore", "tipo_lanc": "Receita"},
                {"id": "inss", "nome": "Benefício / INSS", "icone": "🏛️", "cor": "#3B82F6", "sub": "🏛️ Benefício / INSS", "tipo_lanc": "Receita"},
                {"id": "rendimentos", "nome": "Rendimentos & Dividendos", "icone": "📈", "cor": "#EAB308", "sub": "📈 Rendimentos & Dividendos", "tipo_lanc": "Outras Receitas"},
                {"id": "resgate", "nome": "Resgate de Aplicação", "icone": "🔄", "cor": "#06B6D4", "sub": "🔄 Resgate de Aplicação", "tipo_lanc": "Resgate de Investimento"},
                {"id": "extra", "nome": "Renda Extra / Freelance", "icone": "💡", "cor": "#A855F7", "sub": "💡 Renda Extra / Freelance", "tipo_lanc": "Outras Receitas"},
                {"id": "estorno", "nome": "Estorno / Reembolso", "icone": "↩️", "cor": "#F97316", "sub": "↩️ Estorno / Reembolso", "tipo_lanc": "Outras Receitas"},
                {"id": "outras_ent", "nome": "Outras Entradas", "icone": "📋", "cor": "#64748B", "sub": "📋 Outras Entradas", "tipo_lanc": "Outras Receitas"},
            ]

            def _renderizar_grade_icones_caixinha(lista_itens, cat_503020_alvo, cols_por_linha=2):
                for i_row in range(0, len(lista_itens), cols_por_linha):
                    linha_it = lista_itens[i_row:i_row + cols_por_linha]
                    cols_g = st.columns(cols_por_linha, gap="small")
                    for j_col, it in enumerate(linha_it):
                        with cols_g[j_col]:
                            st.markdown(f"""
                            <div class="notranslate" translate="no" style="display:flex; flex-direction:column; align-items:center; margin-bottom:4px; margin-top:4px;">
                                <div style="width: 54px; height: 54px; border-radius: 50%; background: {it['cor']}; border: 2px solid rgba(255,255,255,0.22); box-shadow: 0 4px 10px rgba(0,0,0,0.35); display: flex; align-items: center; justify-content: center; font-size: 1.55rem;">
                                    {it['icone']}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            if st.button(
                                it["nome"],
                                key=f"btn_pick_cx_{cat_503020_alvo}_{it['id']}",
                                use_container_width=True,
                                type="secondary"
                            ):
                                st.session_state["cx_selecionada_503020"] = cat_503020_alvo
                                st.session_state["cx_subcat_selecionada"] = it["sub"]
                                st.session_state["cx_rotulo_curto"] = it["nome"]
                                if "tipo_lanc" in it:
                                    st.session_state["cx_tipo_renda"] = it["tipo_lanc"]
                                st.session_state["cx_modo_formulario"] = True
                                st.rerun()

            if st.session_state["cx_aba_natureza"] == "DESPESAS":
                # --- CALCULADORA AUTOMÁTICA DE TETO EM R$ DAS 3 CAIXINHAS (50/30/20) ---
                _renda_est = 0.0
                if hasattr(database, "obter_renda_mensal_usuario"):
                    _renda_est = database.obter_renda_mensal_usuario(user_id)

                _hoje_cx = datetime.now()
                if hasattr(database, "obter_gastos_caixinhas_mes"):
                    _gastos_cx = database.obter_gastos_caixinhas_mes(user_id, _hoje_cx.year, _hoje_cx.month)
                    _gasto_50 = _gastos_cx["Necessidade (50%)"]
                    _gasto_30 = _gastos_cx["Desejo (30%)"]
                    _gasto_20 = _gastos_cx["Investimento (20%)"]
                else:
                    _df_mes_cx = database.carregar_lancamentos(user_id, ano=_hoje_cx.year, mes=_hoje_cx.month, tipo="Despesa")
                    _gasto_50 = float(_df_mes_cx[_df_mes_cx["categoria"] == "Necessidade (50%)"]["valor"].sum()) if not _df_mes_cx.empty else 0.0
                    _gasto_30 = float(_df_mes_cx[_df_mes_cx["categoria"] == "Desejo (30%)"]["valor"].sum()) if not _df_mes_cx.empty else 0.0
                    _gasto_20 = float(_df_mes_cx[_df_mes_cx["categoria"] == "Investimento (20%)"]["valor"].sum()) if not _df_mes_cx.empty else 0.0

                def _fmt_brl_cx(v):
                    return f"R$ {float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

                if _renda_est > 0:
                    _teto_50 = _renda_est * 0.50
                    _teto_30 = _renda_est * 0.30
                    _teto_20 = _renda_est * 0.20

                    def _card_teto_cx(titulo_t, cor_t, gasto_t, teto_t, eh_meta_futuro=False):
                        pct_t = min((gasto_t / max(teto_t, 0.01)) * 100.0, 100.0)
                        saldo_t = teto_t - gasto_t
                        if eh_meta_futuro:
                            lbl_st = "🏆 Meta do mês batida!" if saldo_t <= 0 else f"🎯 Falta aplicar: {_fmt_brl_cx(saldo_t)}"
                            cor_st = "#34D399" if saldo_t <= 0 else "#38BDF8"
                        else:
                            lbl_st = f"✅ Disponível: {_fmt_brl_cx(saldo_t)}" if saldo_t >= 0 else f"⚠️ Passou {_fmt_brl_cx(abs(saldo_t))}"
                            cor_st = "#34D399" if saldo_t >= 0 else "#F87171"
                        return (
                            f'<div style="background: rgba(10, 34, 44, 0.72); border: 1px solid rgba(255,255,255,0.12); '
                            f'border-left: 4px solid {cor_t}; border-radius: 12px; padding: 10px 12px;">'
                            f'<div style="display:flex; justify-content:space-between; align-items:center; font-size:0.78rem;">'
                            f'<b style="color:#FFFFFF;">{titulo_t}</b>'
                            f'<span style="color:#FFDE7A; font-weight:800;">Teto: {_fmt_brl_cx(teto_t)}</span>'
                            f'</div>'
                            f'<div style="background: rgba(255,255,255,0.10); border-radius:999px; height:7px; margin:7px 0 6px 0; overflow:hidden;">'
                            f'<div style="width:{pct_t:.1f}%; height:100%; background:{cor_t}; border-radius:999px;"></div>'
                            f'</div>'
                            f'<div style="display:flex; justify-content:space-between; font-size:0.74rem; color:#CBD5E1;">'
                            f'<span>Mês atual: <b>{_fmt_brl_cx(gasto_t)}</b></span>'
                            f'<span style="color:{cor_st}; font-weight:700;">{lbl_st}</span>'
                            f'</div></div>'
                        )

                    st.html(
                        '<div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; margin-bottom: 8px;">'
                        + _card_teto_cx("📦 Essencial (50%)", "#10B981", _gasto_50, _teto_50, False)
                        + _card_teto_cx("🎉 Estilo de Vida (30%)", "#F97316", _gasto_30, _teto_30, False)
                        + _card_teto_cx("🚀 O Futuro (20%)", "#06B6D4", _gasto_20, _teto_20, True)
                        + '</div>'
                    )

                _lbl_exp_renda = (
                    f"🎯 Minha Renda Mensal: {_fmt_brl_cx(_renda_est)} (Clique para alterar os tetos das 3 Caixinhas)"
                    if _renda_est > 0
                    else "🎯 Definir Minha Renda Mensal (Calcular automaticamente o teto em R$ de cada Caixinha 50/30/20)"
                )
                with st.expander(_lbl_exp_renda, expanded=False):
                    c_rm1, c_rm2 = st.columns([2.0, 1.0], vertical_alignment="bottom")
                    with c_rm1:
                        _nova_renda_cx = st.number_input(
                            "Informe sua Renda Mensal Líquida Estimada (R$):",
                            min_value=0.0,
                            value=float(_renda_est),
                            step=200.0,
                            format="%.2f",
                            key="in_renda_mensal_3cx",
                            help="Usado apenas para calcular automaticamente quanto você pode gastar em cada Caixinha (50% • 30% • 20%) no mês atual."
                        )
                    with c_rm2:
                        if st.button("💾 Calcular 3 Caixinhas", key="btn_salvar_renda_3cx", type="primary", use_container_width=True):
                            if hasattr(database, "salvar_renda_mensal_usuario"):
                                database.salvar_renda_mensal_usuario(user_id, _nova_renda_cx)
                                st.success("✅ Tetos das 3 Caixinhas atualizados!")
                                st.rerun()

                CAIXINHAS_META_COM = [
                    {
                        "id": "cx1",
                        "chave": "Necessidade (50%)",
                        "badge": "NECESSIDADE (50%)",
                        "titulo": "Caixinha 1 • 50%: O Essencial",
                        "subtitulo": "Paga as contas básicas (aluguel, mercado, luz, saúde).",
                        "cor_borda": "#10B981",
                        "cor_badge": "#059669",
                        "bg": "linear-gradient(145deg, rgba(16, 185, 129, 0.18) 0%, rgba(10, 42, 38, 0.88) 100%)",
                        "img": img_cx1_b64,
                        "emoji_fb": "📦",
                        "itens": CAIXINHA_1_ITENS,
                    },
                    {
                        "id": "cx2",
                        "chave": "Desejo (30%)",
                        "badge": "DESEJO (30%)",
                        "titulo": "Caixinha 2 • 30%: Estilo de Vida",
                        "subtitulo": "Para viver o hoje! Hobbies, lazer, café. Gaste sem culpa.",
                        "cor_borda": "#F97316",
                        "cor_badge": "#EA580C",
                        "bg": "linear-gradient(145deg, rgba(249, 115, 22, 0.18) 0%, rgba(48, 26, 16, 0.88) 100%)",
                        "img": img_cx2_b64,
                        "emoji_fb": "🎉",
                        "itens": CAIXINHA_2_ITENS,
                    },
                    {
                        "id": "cx3",
                        "chave": "Investimento (20%)",
                        "badge": "INVESTIMENTO (20%)",
                        "titulo": "Caixinha 3 • 20%: O Futuro",
                        "subtitulo": "A sua Reserva de Emergência, sonhos e construção de patrimônio.",
                        "cor_borda": "#8B5CF6",
                        "cor_badge": "#7C3AED",
                        "bg": "linear-gradient(145deg, rgba(139, 92, 246, 0.18) 0%, rgba(24, 22, 52, 0.88) 100%)",
                        "img": img_cx3_b64,
                        "emoji_fb": "🛡️",
                        "itens": CAIXINHA_3_ITENS,
                    },
                ]

                _cx_aberta_id = st.session_state.get("cx_caixinha_aberta")
                _cx_obj = next((c for c in CAIXINHAS_META_COM if c["id"] == _cx_aberta_id), None)

                if _cx_obj is None:
                    # VISÃO DAS 3 CAIXINHAS EMPILHADAS E CLICÁVEIS (EXATAMENTE COMO A IMAGEM 3)
                    st.html("""
                    <style>
                    .st-key-btn_abrir_cx_com_cx1 button,
                    .st-key-btn_abrir_cx_com_cx2 button,
                    .st-key-btn_abrir_cx_com_cx3 button {
                        margin-top: -16px !important;
                        border-top: none !important;
                        border-radius: 0 0 16px 16px !important;
                        min-height: 36px !important;
                        padding: 6px 14px !important;
                        font-size: 0.82rem !important;
                        font-weight: 800 !important;
                        letter-spacing: 0.3px !important;
                    }
                    .st-key-btn_abrir_cx_com_cx1 button { border: 2px solid #10B981 !important; border-top: 1px solid rgba(16,185,129,0.35) !important; background: rgba(16, 185, 129, 0.16) !important; color: #A7F3D0 !important; }
                    .st-key-btn_abrir_cx_com_cx2 button { border: 2px solid #F97316 !important; border-top: 1px solid rgba(249,115,22,0.35) !important; background: rgba(249, 115, 22, 0.16) !important; color: #FED7AA !important; }
                    .st-key-btn_abrir_cx_com_cx3 button { border: 2px solid #8B5CF6 !important; border-top: 1px solid rgba(139,92,246,0.35) !important; background: rgba(139, 92, 246, 0.16) !important; color: #DDD6FE !important; }
                    .ec-cx-click-card { cursor: pointer; transition: transform 0.14s ease, filter 0.14s ease; }
                    .ec-cx-click-card:hover { transform: translateY(-2px); filter: brightness(1.06); }
                    </style>
                    """)
                    st.caption("👇 **Toque em uma das 3 Caixinhas abaixo** para escolher a categoria da sua despesa:")
                    _, col_cx_center, _ = st.columns([0.15, 2.7, 0.15])
                    with col_cx_center:
                        for cx_m in CAIXINHAS_META_COM:
                            thumb_m = (
                                f'<img src="data:image/jpeg;base64,{cx_m["img"]}" style="width: 64px; height: 64px; border-radius: 14px; object-fit: cover; border: 2px solid {cx_m["cor_borda"]}; flex-shrink: 0;" />'
                                if cx_m["img"]
                                else f'<div style="font-size:2.1rem;">{cx_m["emoji_fb"]}</div>'
                            )
                            st.html(
                                f'<div id="ec-card-com-{cx_m["id"]}" class="ec-cx-click-card notranslate" translate="no" '
                                f'style="background: {cx_m["bg"]}; border: 2px solid {cx_m["cor_borda"]}; border-bottom: none; '
                                f'border-radius: 16px 16px 0 0; padding: 16px 18px 14px 18px; margin-top: 8px; '
                                f'box-shadow: 0 8px 22px rgba(0,0,0,0.28);">'
                                f'<div style="display: flex; align-items: center; gap: 14px;">'
                                f'{thumb_m}'
                                f'<div style="flex:1; min-width:0;">'
                                f'<span style="background: {cx_m["cor_badge"]}; color: #FFFFFF; font-weight: 800; font-size: 0.72rem; padding: 3px 10px; border-radius: 999px; letter-spacing: 0.4px;">{cx_m["badge"]}</span>'
                                f'<div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 5px; line-height: 1.2;">{cx_m["titulo"]}</div>'
                                f'<div style="font-size: 0.84rem; color: #E2E8F0; margin-top: 3px; line-height: 1.3;">{cx_m["subtitulo"]}</div>'
                                f'</div>'
                                f'<div style="font-size: 1.35rem; color: {cx_m["cor_borda"]}; font-weight: 800;">›</div>'
                                f'</div></div>'
                            )
                            if st.button(
                                f"👆 Abrir {cx_m['titulo'].split(':')[0]} ({len(cx_m['itens'])} categorias)",
                                key=f"btn_abrir_cx_com_{cx_m['id']}",
                                use_container_width=True,
                            ):
                                st.session_state["cx_caixinha_aberta"] = cx_m["id"]
                                st.rerun()

                    import streamlit.components.v1 as _comp_cx_clk
                    _comp_cx_clk.html("""
                    <script>
                    (function(){
                        function vincular(){
                            var doc = window.parent.document;
                            ["cx1","cx2","cx3"].forEach(function(id){
                                var card = doc.getElementById("ec-card-com-" + id);
                                if(!card || card.dataset.bound === "1") return;
                                card.dataset.bound = "1";
                                card.addEventListener("click", function(){
                                    var btn = doc.querySelector('.st-key-btn_abrir_cx_com_' + id + ' button');
                                    if(btn) btn.click();
                                });
                            });
                        }
                        [0, 120, 350].forEach(function(t){ setTimeout(vincular, t); });
                    })();
                    </script>
                    """, height=0)
                else:
                    # VISÃO INTERNA DA CAIXINHA ESCOLHIDA (SÓ OS ÍCONES DELA + BOTÃO VOLTAR)
                    if st.button("⬅️ Voltar para as 3 Caixinhas", key="btn_voltar_3cx_com", use_container_width=False):
                        st.session_state["cx_caixinha_aberta"] = None
                        st.rerun()

                    thumb_ab = (
                        f'<img src="data:image/jpeg;base64,{_cx_obj["img"]}" style="width: 58px; height: 58px; border-radius: 12px; object-fit: cover; border: 2px solid {_cx_obj["cor_borda"]}; flex-shrink: 0;" />'
                        if _cx_obj["img"]
                        else f'<div style="font-size:2rem;">{_cx_obj["emoji_fb"]}</div>'
                    )
                    st.html(
                        f'<div class="notranslate" translate="no" style="background: {_cx_obj["bg"]}; border: 2px solid {_cx_obj["cor_borda"]}; '
                        f'border-radius: 16px; padding: 14px 16px; margin: 6px 0 14px 0; box-shadow: 0 8px 22px rgba(0,0,0,0.28);">'
                        f'<div style="display: flex; align-items: center; gap: 14px;">'
                        f'{thumb_ab}'
                        f'<div>'
                        f'<span style="background: {_cx_obj["cor_badge"]}; color: #FFFFFF; font-weight: 800; font-size: 0.72rem; padding: 2px 10px; border-radius: 999px;">{_cx_obj["badge"]}</span>'
                        f'<div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 4px;">{_cx_obj["titulo"]}</div>'
                        f'<div style="font-size: 0.82rem; color: #E2E8F0; margin-top: 2px;">{_cx_obj["subtitulo"]}</div>'
                        f'</div></div></div>'
                    )
                    _renderizar_grade_icones_caixinha(_cx_obj["itens"], _cx_obj["chave"], cols_por_linha=2)
            else:
                st.caption("👇 **Toque no ícone da sua fonte de Renda / Entrada** para abrir imediatamente a tela de lançamento:")
                st.markdown("""
                <div class="notranslate" translate="no" style="background: linear-gradient(145deg, rgba(212, 175, 55, 0.18) 0%, rgba(14, 54, 70, 0.85) 100%); border: 2px solid #C2A35C; border-radius: 16px; padding: 14px 18px; margin-bottom: 14px;">
                    <span style="background: #C2A35C; color: #041418; font-weight: 800; font-size: 0.75rem; padding: 2px 10px; border-radius: 12px; text-transform: uppercase;">Fontes de Renda & Entradas</span>
                    <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 4px;">📥 Receitas, Benefícios, Rendimentos & Resgates</div>
                </div>
                """, unsafe_allow_html=True)
                _renderizar_grade_icones_caixinha(RENDA_ITENS, "Renda (Não se aplica)", cols_por_linha=3)

    def _render_tab_csv():
        st.write("#### 📂 Importação em Lote via CSV / Extrato Bancário (Entradas e Saídas)")
        st.caption("Carregue seu extrato do Itaú (Entradas, Saídas ou Misto) ou planilha CSV/Excel. O sistema detecta automaticamente se cada linha é **Receita (Entrada)** ou **Despesa (Saída)** e permite revisar o **Tipo** e o **Ícone** antes de salvar!")
        
        modo_natureza_csv = st.radio(
            "📌 O que você está importando neste arquivo?",
            [
                "🔄 Detectar Automaticamente (Sinal +/- e Palavras-Chave de Renda/Despesa)",
                "📥 Extrato de Entradas / Receitas (Classificar tudo como Receita / Outras Receitas / Resgate)",
                "📤 Extrato de Saídas / Despesas (Classificar tudo como Despesa)"
            ],
            horizontal=False,
            key="modo_natureza_csv_lote"
        )

        cfg_col1, cfg_col2, cfg_col3 = st.columns([1.4, 1.2, 1.4])
        with cfg_col1:
            csv_banco = st.text_input("Banco / Conta:", value="Itaú", key="csv_desp_banco")
        with cfg_col2:
            csv_status = st.selectbox("Status dos Lançamentos:", ["Pago", "Pendente"], index=0, key="csv_desp_status")
        with cfg_col3:
            ignorar_dupl = st.checkbox("Ignorar se já existir no extrato", value=True, help="Evita lançamentos duplicados comparando Data, Descrição e Valor com os já salvos no sistema")

        metodo_entrada = st.radio("Forma de envio:", ["📁 Enviar Arquivo (.csv ou .xlsx)", "📋 Colar Texto do CSV"], horizontal=True, key="metodo_envio_desp")
        
        df_csv_raw = None
        
        if metodo_entrada == "📁 Enviar Arquivo (.csv ou .xlsx)":
            arq_upload = st.file_uploader("Selecione o arquivo CSV ou Excel (Entradas ou Saídas):", type=['csv', 'txt', 'xlsx', 'xls'], key="arq_despesas_csv")
            if arq_upload is not None:
                nome_f = arq_upload.name.lower()
                try:
                    if nome_f.endswith(('.xlsx', '.xls')):
                        df_csv_raw = pd.read_excel(arq_upload)
                    else:
                        conteudo_bytes = arq_upload.getvalue()
                        for enc in ['utf-8-sig', 'latin-1', 'cp1252', 'utf-8', 'iso-8859-1']:
                            for sep in [';', ',', '\t']:
                                for sk in [0, 1, 2]:
                                    try:
                                        t_df = pd.read_csv(io.BytesIO(conteudo_bytes), sep=sep, encoding=enc, skiprows=sk)
                                        if len(t_df.columns) >= 2 and len(t_df) > 0:
                                            cols_str = " ".join([str(c).lower() for c in t_df.columns])
                                            if any(k in cols_str for k in ['data', 'lan', 'desc', 'valor', 'r$']):
                                                df_csv_raw = t_df
                                                break
                                    except Exception:
                                        pass
                                if df_csv_raw is not None:
                                    break
                            if df_csv_raw is not None:
                                break
                        if df_csv_raw is None:
                            df_csv_raw = pd.read_csv(arq_upload, sep=None, engine='python', encoding='latin-1')
                except Exception as e:
                    st.error(f"Erro ao ler arquivo: {e}")
        else:
            texto_colado = st.text_area("Cole as linhas do CSV aqui (incluindo o cabeçalho se houver):", height=180, placeholder="data;lançamento;ag./origem;valor (R$)\n05/01/2026;PIX TRANSF NISAEL 03/01;;-122,58\n08/01/2026;ENERGIA_EQUATORIAL ESPLANADA V;;-300,27")
            if texto_colado.strip():
                try:
                    for sep in [';', ',', '\t']:
                        try:
                            t_df = pd.read_csv(io.StringIO(texto_colado), sep=sep)
                            if len(t_df.columns) >= 2 and len(t_df) > 0:
                                cols_str = " ".join([str(c).lower() for c in t_df.columns])
                                if any(k in cols_str for k in ['data', 'lan', 'desc', 'valor', 'r$']):
                                    df_csv_raw = t_df
                                    break
                        except Exception:
                            pass
                    if df_csv_raw is None:
                        df_csv_raw = pd.read_csv(io.StringIO(texto_colado), sep=';')
                except Exception as e:
                    st.error(f"Erro ao interpretar o texto colado: {e}")

        if df_csv_raw is not None and not df_csv_raw.empty:
            cols_det = database.detectar_colunas_extrato(df_csv_raw)
            col_data = cols_det["col_data"]
            col_desc = cols_det["col_desc"]
            col_valor = cols_det["col_valor"]
            col_credito = cols_det["col_credito"]
            col_debito = cols_det["col_debito"]
            col_natureza = cols_det["col_natureza"]
            tem_duas_colunas_val = (col_credito is not None and col_debito is not None)

            if not col_data or not col_desc or (not col_valor and not tem_duas_colunas_val):
                st.warning("Selecione as colunas correspondentes para prosseguir:")
                sc1, sc2, sc3 = st.columns(3)
                col_data = sc1.selectbox("Coluna da Data:", df_csv_raw.columns, index=0 if col_data is None else df_csv_raw.columns.get_loc(col_data))
                col_desc = sc2.selectbox("Coluna da Descrição:", df_csv_raw.columns, index=min(1, len(df_csv_raw.columns)-1) if col_desc is None else df_csv_raw.columns.get_loc(col_desc))
                col_valor = sc3.selectbox("Coluna do Valor:", df_csv_raw.columns, index=len(df_csv_raw.columns)-1 if col_valor is None else df_csv_raw.columns.get_loc(col_valor))
                tem_duas_colunas_val = False

            if tem_duas_colunas_val:
                st.info(f"📊 Extrato com colunas separadas detectado: **Crédito/Entrada** (`{col_credito}`) e **Débito/Saída** (`{col_debito}`).")
            elif col_natureza is not None:
                st.info(f"📊 Coluna de natureza detectada automaticamente: **`{col_natureza}`** (Crédito/Débito ou Entrada/Saída).")
                
            def categorizar_despesa(desc):
                d = str(desc).upper()
                if database.eh_pagamento_fatura_cartao(d):
                    return database.CATEGORIA_SEM_CLASSIFICACAO, 0
                if any(k in d for k in ["INTERNET", "DLS NET", "VERO", "VIVO", "TELEFON", "CELULAR"]):
                    return "Necessidade (50%)", 0
                if any(k in d for k in ["APLICACAO", "APLICAÇÃO", "CDB", "LOTE", "URBANISMO", "G10", "COFRINHO", "TESOURO", "POUPAN"]):
                    return "Investimento (20%)", 0
                if any(k in d for k in ["ESCOLA", "ALANNA", "FACULDADE", "CURSO", "EBPOS", "POS GRADU", "EDITORA BM"]):
                    return "Necessidade (50%)", 1
                if any(k in d for k in ["PSIQUIATRA", "MEDIC", "MÉDIC", "MDIC", "CONSULTA", "EXAME", "HOSPITAL", "CLINICA", "DROGA", "FARMACIA", "FARMÁCIA", "DROGASIL", "RAIA"]):
                    return "Necessidade (50%)", 1
                if any(k in d for k in [
                    "EQUATORIAL", "ENERGIA", "LUZ", "SANEAGO", "AGUA", "ÁGUA", "GUA", "HABITACAO", "HABITAÇÃO", 
                    "CAIXA - HAB", "GCI CAIXA", "IPTU", "IPVA", "DETRAN", "SEFAZ", "DAR", "DAS MEI", 
                    "RECEITA FED", "MULTA", "DNIT", "BANCO GM", "MONTANA", "FINANCIAMENTO", "CRC", "CONSELHO", 
                    "GASOLINA", "ABASTECE", "COMBUSTIVEL", "FAXINA", "DANIELA", "SUPERMERCADO", "ATACAD", 
                    "MERCADO", "COMPRA CARNE", "PADARIA", "PANIF", "CONDOMINIO", "ALUGUEL"
                ]):
                    return "Necessidade (50%)", 0
                if any(k in d for k in [
                    "RENNER", "SHOP", "SHPP", "SHOPEE", "AMAZON", "MERCADO LIVRE", "APPMAX", "KIWIFY", "HOTMART",
                    "RESTAURANTE", "BACIO", "SORVE", "CHURR", "PIZZA", "IFOOD", "BAR", "CAFE", "CAFÉ", "BELEZA",
                    "MODA", "VESTUARIO", "CALCADO", "PARK", "CINEMA", "VIAGEM", "HOTEL", "UBER", "99"
                ]):
                    return "Desejo (30%)", 0
                return "Necessidade (50%)", 0

            def categorizar_entrada(desc):
                du = str(desc).upper()
                if any(k in du for k in ["COR RESGATE TD.", "DI RESGATE CDB", "RESGATE CDB DI", "RESGATE"]):
                    return "Resgate de Investimento", "Investimento (20%)", 0
                if any(k in du for k in ["PGTO INSS", "TED 104.0630.EMANUELA", "SALARIO", "SALÁRIO", "REMUNERACAO", "REMUNERAÇÃO", "PROVENTO", "PRO-LABORE", "PRÓ-LABORE", "BENEFICIO", "BENEFÍCIO", "APOSENTADORIA"]):
                    return "Receita", "Renda (Não se aplica)", (1 if "INSS" in du else 0)
                return "Outras Receitas", "Renda (Não se aplica)", 0

            sinais_lidos = []
            marcadores_lidos = []
            descricoes_lidas = []
            if not tem_duas_colunas_val:
                for _, r_chk in df_csv_raw.iterrows():
                    vs, mk = database.parse_valor_bancario(r_chk.get(col_valor))
                    if vs is not None and abs(vs) > 0:
                        sinais_lidos.append(vs)
                        if mk:
                            marcadores_lidos.append(mk)
                        descricoes_lidas.append(str(r_chk.get(col_desc, '')).upper())

            tem_negativos = any(v < 0 for v in sinais_lidos)
            tem_positivos = any(v > 0 for v in sinais_lidos)
            tem_sinal_explicito = tem_duas_colunas_val or (col_natureza is not None) or tem_negativos or ('C' in marcadores_lidos)
            qtd_indicios_entrada = sum(1 for d in descricoes_lidas if database.eh_descricao_entrada_extrato(d))
            arquivo_parece_entradas = (not tem_sinal_explicito) and len(descricoes_lidas) > 0 and (qtd_indicios_entrada >= max(1, int(len(descricoes_lidas) * 0.6)))

            df_atual_db = listar_lancamentos()
            linhas_import = []
            qtd_regras_aplicadas_csv = 0
            
            for _, r in df_csv_raw.iterrows():
                desc_raw = str(r[col_desc]).strip()
                if not desc_raw or desc_raw.lower() == 'nan':
                    continue
                if any(k in desc_raw.upper() for k in ["SALDO", "TOTAL DISPONIVEL", "TOTAL DISPONÍVEL", "LANÇAMENTOS FUTUROS", "LANCAMENTOS FUTUROS"]):
                    continue

                eh_entrada_col_sep = None
                marcador_val = None
                if tem_duas_colunas_val:
                    v_cred, _ = database.parse_valor_bancario(r.get(col_credito))
                    v_deb, _ = database.parse_valor_bancario(r.get(col_debito))
                    if v_cred is not None and abs(v_cred) > 0 and (v_deb is None or abs(v_deb) == 0):
                        val_signed = abs(v_cred)
                        eh_entrada_col_sep = True
                    elif v_deb is not None and abs(v_deb) > 0:
                        val_signed = -abs(v_deb)
                        eh_entrada_col_sep = False
                    else:
                        continue
                else:
                    val_signed, marcador_val = database.parse_valor_bancario(r.get(col_valor))
                    if val_signed is None or abs(val_signed) <= 0:
                        continue
                val_num = abs(val_signed)
                    
                dt_raw = str(r[col_data]).split(' ')[0].strip()
                try:
                    if '/' in dt_raw:
                        p = dt_raw.split('/')
                        dt_iso = f"{p[2]}-{p[1].zfill(2)}-{p[0].zfill(2)}" if len(p) == 3 else dt_raw
                    elif '-' in dt_raw:
                        p = dt_raw.split('-')
                        dt_iso = dt_raw if len(p[0]) == 4 else f"{p[2]}-{p[1].zfill(2)}-{p[0].zfill(2)}"
                    else:
                        dt_iso = pd.to_datetime(dt_raw).strftime("%Y-%m-%d")
                except Exception:
                    dt_iso = dt_raw

                eh_palavra_entrada = database.eh_descricao_entrada_extrato(desc_raw)
                nat_col = database.interpretar_natureza_coluna(r.get(col_natureza)) if col_natureza is not None else None

                if "📥 Extrato de Entradas" in modo_natureza_csv:
                    eh_entrada = True
                elif "📤 Extrato de Saídas" in modo_natureza_csv:
                    eh_entrada = False
                else:
                    if eh_entrada_col_sep is not None:
                        eh_entrada = eh_entrada_col_sep
                    elif nat_col is not None:
                        eh_entrada = nat_col
                    elif marcador_val == "C":
                        eh_entrada = True
                    elif marcador_val in ("D", "-") or val_signed < 0:
                        eh_entrada = False
                    elif tem_negativos and val_signed > 0:
                        eh_entrada = True
                    elif eh_palavra_entrada or arquivo_parece_entradas:
                        eh_entrada = True
                    else:
                        eh_entrada = False

                if eh_entrada:
                    tipo_sug, cat_sug, trib_sug = categorizar_entrada(desc_raw)
                    ded_sug = 0
                else:
                    tipo_sug = "Despesa"
                    cat_sug, ded_sug = categorizar_despesa(desc_raw)
                    trib_sug = 0

                sub_sug = inferir_subcategoria_icone(desc_raw, tipo_sug, cat_sug)

                # Aplica regra aprendida automaticamente pelo histórico do usuário (descrição e/ou valor)
                if not database.eh_pagamento_fatura_cartao(desc_raw):
                    regra_ap_csv = database.buscar_regra_aprendida(user_id, desc_raw, val_num)
                    if regra_ap_csv:
                        modo_auto_csv = "🔄 Detectar Automaticamente" in modo_natureza_csv
                        tp_reg = regra_ap_csv.get("tipo") or tipo_sug
                        # Nunca sobrescreve natureza confirmada por sinal explícito do banco (+/- ou Crédito/Débito)
                        sinal_confirmado = (eh_entrada_col_sep is not None) or (nat_col is not None) or (marcador_val in ("C", "D", "-")) or (tem_negativos and val_signed != 0)
                        mesma_nat = (database.eh_natureza_entrada(tp_reg) == database.eh_natureza_entrada(tipo_sug))
                        if mesma_nat or (modo_auto_csv and not sinal_confirmado):
                            tipo_sug = tp_reg
                            sub_sug = regra_ap_csv.get("subcategoria") or sub_sug
                            cat_sug = regra_ap_csv.get("categoria_503020") or cat_sug
                            qtd_regras_aplicadas_csv += 1

                duplicado = False
                acao_item = "🆕 Novo"
                id_existente_corr = 0
                if not df_atual_db.empty:
                    ja_tem = df_atual_db[
                        (df_atual_db['descricao'].astype(str).str.strip() == desc_raw) &
                        (abs(df_atual_db['valor'] - val_num) < 0.01) &
                        (df_atual_db['data_vencimento'].astype(str).str[:10] == dt_iso[:10])
                    ]
                    if not ja_tem.empty:
                        # Verifica se já existe com a MESMA natureza ou com natureza OPOSTA (ex.: salvo como Despesa mas é Receita)
                        eh_ent_agora = database.eh_natureza_entrada(tipo_sug)
                        mesma_nat_db = ja_tem[ja_tem['tipo'].apply(database.eh_natureza_entrada) == eh_ent_agora]
                        if not mesma_nat_db.empty:
                            duplicado = True
                            acao_item = "⏭️ Já existe"
                        else:
                            # Existe no banco com natureza oposta: permite CORRIGIR o tipo sem duplicar!
                            row_oposta = ja_tem.iloc[0]
                            id_existente_corr = int(row_oposta['id'])
                            duplicado = False
                            acao_item = f"🔄 Corrigir ({row_oposta['tipo']} ➔ {tipo_sug})"
                
                linhas_import.append({
                    "Ação": acao_item,
                    "Data": dt_iso,
                    "Tipo": tipo_sug,
                    "Descrição": desc_raw,
                    "Valor (R$)": val_num,
                    "Subcategoria": sub_sug,
                    "Categoria": cat_sug,
                    "Tributável IRPF": bool(trib_sug),
                    "Dedutível IRPF": bool(ded_sug),
                    "Banco": csv_banco,
                    "Duplicado": duplicado,
                    "_id_corrigir": id_existente_corr,
                })
                
            if len(linhas_import) > 0:
                df_imp_final = pd.DataFrame(linhas_import)
                qtd_total = len(df_imp_final)
                qtd_duplicados = int(df_imp_final['Duplicado'].sum())
                
                df_para_salvar = df_imp_final[~df_imp_final['Duplicado']].copy() if ignorar_dupl else df_imp_final.copy()
                df_para_salvar['Data'] = pd.to_datetime(df_para_salvar['Data'], errors='coerce').dt.date.fillna(pd.Timestamp.now().date())
                qtd_novos = int((df_para_salvar['_id_corrigir'] == 0).sum())
                qtd_corrigir = int((df_para_salvar['_id_corrigir'] > 0).sum())
                qtd_processar = len(df_para_salvar)
                total_entradas_csv = df_para_salvar[df_para_salvar['Tipo'] != 'Despesa']['Valor (R$)'].sum()
                total_saidas_csv = df_para_salvar[df_para_salvar['Tipo'] == 'Despesa']['Valor (R$)'].sum()
                
                st.markdown("---")
                if (not tem_sinal_explicito) and ("🔄 Detectar Automaticamente" in modo_natureza_csv):
                    st.warning(
                        "⚠️ **Atenção ao formato deste extrato:** este arquivo não possui sinal negativo (`-`) nas saídas nem colunas separadas de Crédito/Débito. "
                        "Confira a coluna **Tipo ✏️** abaixo ou selecione acima **📥 Extrato de Entradas** / **📤 Extrato de Saídas** se este arquivo for só de um tipo."
                    )
                if qtd_corrigir > 0:
                    st.info(
                        f"🔄 **Correção inteligente ativada:** **{qtd_corrigir}** lançamento(s) já estavam salvos no seu extrato com o tipo inverso (ex.: gravados como *Despesa* quando eram *Receita*). "
                        "Ao clicar em **Confirmar e Salvar**, o sistema vai **corrigir o Tipo** deles automaticamente — sem duplicar!"
                    )

                mc1, mc2, mc3, mc4 = st.columns(4)
                mc1.metric("Lançamentos Encontrados", f"{qtd_total} itens")
                mc2.metric(
                    "Itens a Salvar / Corrigir",
                    f"{qtd_processar} itens",
                    delta=f"🔄 {qtd_corrigir} correção(ões)" if qtd_corrigir > 0 else (f"-{qtd_duplicados} já existentes" if qtd_duplicados > 0 else "0 duplicados"),
                    delta_color="normal" if qtd_corrigir > 0 else ("inverse" if qtd_duplicados > 0 else "normal"),
                )
                mc3.metric("📥 Total de Entradas", f"R$ {total_entradas_csv:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                mc4.metric("📤 Total de Despesas", f"R$ {total_saidas_csv:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                
                st.write("##### 📋 Prévia e Ajuste de Tipo e Categorias:")
                if qtd_regras_aplicadas_csv > 0:
                    st.success(f"🧠 **Memória Inteligente ativa:** **{qtd_regras_aplicadas_csv}** lançamento(s) deste extrato foram reconhecidos e classificados automaticamente pelas suas regras aprendidas!")
                st.caption("Confira abaixo! Você pode alterar o **Tipo (Receita / Outras Receitas / Despesa)**, o **Ícone da Categoria** ou a **Regra 50/30/20** antes de confirmar:")

                import hashlib as _hl_csv
                _sig_csv = _hl_csv.md5(
                    f"{modo_natureza_csv}|{len(df_para_salvar)}|{total_entradas_csv:.2f}|{total_saidas_csv:.2f}|{qtd_corrigir}".encode("utf-8")
                ).hexdigest()[:10]
                
                df_editavel = st.data_editor(
                    df_para_salvar,
                    column_order=["Ação", "Data", "Tipo", "Descrição", "Valor (R$)", "Subcategoria", "Categoria", "Tributável IRPF", "Dedutível IRPF", "Banco", "Duplicado"],
                    column_config={
                        "Ação": st.column_config.TextColumn("Ação", disabled=True),
                        "Data": st.column_config.DateColumn("Data", format="DD/MM/YYYY"),
                        "Tipo": st.column_config.SelectboxColumn("Tipo ✏️", options=["Despesa", "Receita", "Outras Receitas", "Resgate de Investimento"], required=True),
                        "Descrição": st.column_config.TextColumn("Descrição", width="large"),
                        "Valor (R$)": st.column_config.NumberColumn("Valor (R$)", format="%.2f", help="Valor em Reais (R$)"),
                        "Subcategoria": st.column_config.SelectboxColumn("Categoria (Ícone) 🏷️", options=database.TODAS_SUBCATEGORIAS),
                        "Categoria": st.column_config.SelectboxColumn("Regra 50/30/20", options=["Necessidade (50%)", "Desejo (30%)", "Investimento (20%)", "Renda (Não se aplica)"]),
                        "Tributável IRPF": st.column_config.CheckboxColumn("Tributável?"),
                        "Dedutível IRPF": st.column_config.CheckboxColumn("Dedutível IRPF?"),
                        "Banco": st.column_config.TextColumn("Banco"),
                        "Duplicado": st.column_config.CheckboxColumn("Já Existe?", disabled=True)
                    },
                    hide_index=True,
                    use_container_width=True,
                    key=f"editor_csv_lote_{_sig_csv}"
                )
                
                if qtd_processar == 0:
                    st.info("ℹ️ Todos os lançamentos deste arquivo já constam no banco de dados com o mesmo tipo!")
                else:
                    rot_btn_csv = (
                        f"🔄 Corrigir {qtd_corrigir} e Salvar {qtd_novos} Novo(s) Lançamento(s)"
                        if (qtd_corrigir > 0 and qtd_novos > 0)
                        else (f"🔄 Confirmar e Corrigir Tipo de {qtd_corrigir} Lançamento(s)" if qtd_corrigir > 0 else f"💾 Confirmar e Salvar {qtd_novos} Lançamento(s) no Extrato")
                    )
                    if st.button(rot_btn_csv, type="primary", use_container_width=True):
                        pref_prot = "CSV-ENT" if total_entradas_csv > total_saidas_csv else "CSV-LOTE"
                        protocolo_lote = f"{pref_prot}-{str(uuid.uuid4())[:6].upper()}"
                        
                        salvos_cont = 0
                        corrigidos_cont = 0
                        for idx_ci, row_item in df_editavel.iterrows():
                            dt_s = str(row_item['Data'])[:10]
                            tp_item = str(row_item['Tipo']).strip()
                            sub_item = str(row_item.get('Subcategoria') or '📋 Outros').strip()
                            cat_item = str(row_item['Categoria']).strip()
                            if tp_item in ("Receita", "Outras Receitas") and cat_item in ("Necessidade (50%)", "Desejo (30%)"):
                                cat_item = "Renda (Não se aplica)"
                            if tp_item != "Despesa" and sub_item in SUBCATEGORIAS_DESPESAS:
                                sub_item = inferir_subcategoria_icone(str(row_item['Descrição']), tp_item, cat_item)
                            desc_item_c = str(row_item['Descrição']).strip()
                            val_item_c = float(row_item['Valor (R$)'])
                            id_corr = int(df_para_salvar.loc[idx_ci, '_id_corrigir']) if idx_ci in df_para_salvar.index else 0
                            if id_corr > 0:
                                database.atualizar_categoria_lancamento(user_id, id_corr, cat_item, sub_item, novo_tipo=tp_item)
                                corrigidos_cont += 1
                            else:
                                inserir_lancamento(
                                    tipo=tp_item,
                                    descricao=desc_item_c,
                                    valor=val_item_c,
                                    data_vencimento=dt_s,
                                    categoria_503020=cat_item,
                                    banco=str(row_item['Banco']).strip(),
                                    status=csv_status,
                                    protocolo=protocolo_lote,
                                    data_pagamento=dt_s,
                                    tributavel=1 if row_item.get('Tributável IRPF') else 0,
                                    dedutivel=1 if row_item.get('Dedutível IRPF') else 0,
                                    subcategoria=sub_item
                                )
                                salvos_cont += 1
                            # Se o usuário editou a classificação na prévia do CSV, memoriza para os próximos
                            if idx_ci in df_para_salvar.index:
                                orig_ci = df_para_salvar.loc[idx_ci]
                                if (
                                    tp_item != str(orig_ci['Tipo']).strip()
                                    or sub_item != str(orig_ci.get('Subcategoria') or '').strip()
                                    or cat_item != str(orig_ci['Categoria']).strip()
                                ):
                                    database.aprender_regra_classificacao(user_id, desc_item_c, val_item_c, tp_item, sub_item, cat_item)
                            
                        partes_msg = []
                        if salvos_cont > 0:
                            partes_msg.append(f"**{salvos_cont} novo(s) salvo(s)** (Lote `{protocolo_lote}`)")
                        if corrigidos_cont > 0:
                            partes_msg.append(f"**{corrigidos_cont} tipo(s) corrigido(s) sem duplicar**")
                        st.success("🎉 " + " e ".join(partes_msg) + " com sucesso!")
                        st.balloons()
                        st.rerun()
            else:
                st.warning("Nenhum lançamento válido encontrado nos dados enviados.")

    if aba_foco == "scanner":
        _render_tab_ia()
    elif aba_foco == "csv":
        _render_tab_csv()
    else:
        _render_tab_manual()

