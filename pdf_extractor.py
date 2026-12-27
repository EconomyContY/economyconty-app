import io
import json
import os
import re
from datetime import date

import pdfplumber
import requests


MESES_PT_MAP = {
    "JAN": "01", "FEV": "02", "MAR": "03", "ABR": "04",
    "MAI": "05", "JUN": "06", "JUL": "07", "AGO": "08",
    "SET": "09", "OUT": "10", "NOV": "11", "DEZ": "12",
    "FEB": "02", "APR": "04", "MAY": "05", "AUG": "08",
    "SEP": "09", "OCT": "10", "DEC": "12",
}

BANCOS_ASSINATURAS = [
    ("Cartão Nubank", ("nubank", "nu pagamentos", "nu financeira")),
    ("Cartão Santander", ("santander", "way santander", "banco santander")),
    ("Cartão Itaú", ("itaú", "itau", "itaucard", "personnalité", "personnalite", "credicard")),
    ("Cartão Bradesco", ("bradesco", "bradescard", "banco bradesco", "next")),
    ("Cartão Banco do Brasil", ("banco do brasil", "ourocard", "bb cartões", "bb cartoes")),
    ("Cartão Caixa", ("caixa econômica", "caixa economica", "cartões caixa", "cartoes caixa")),
    ("Cartão Inter", ("banco inter", "inter s.a", "inter medium", "fatura inter")),
    ("Cartão C6 Bank", ("c6 bank", "banco c6", "c6bank")),
    ("Cartão BTG Pactual", ("btg pactual", "btg+")),
    ("Cartão XP", ("xp investimentos", "banco xp", "cartão xp", "cartao xp")),
    ("Cartão Mercado Pago", ("mercado pago", "mercadopago")),
    ("Cartão PicPay", ("picpay",)),
    ("Cartão Porto Seguro", ("porto seguro", "porto bank", "portoseg")),
    ("Cartão Sicredi", ("sicredi",)),
    ("Cartão Sicoob", ("sicoob",)),
    ("Cartão Will Bank", ("will bank", "willbank")),
    ("Cartão PagBank", ("pagbank", "pagseguro")),
    ("Cartão Digio", ("digio",)),
    ("Cartão Original", ("banco original",)),
    ("Cartão Neon", ("banco neon", "neon pagamentos")),
]

TERMOS_IGNORAR_FATURA = (
    "PAGAMENTO DE FATURA",
    "PAGAMENTO RECEBIDO",
    "PAGAMENTO EFETUADO",
    "PAGAMENTO VIA CONTA",
    "PAGAMENTO EM CONTA",
    "PAGAMENTO CONTA",
    "PAGAMENTO PIX",
    "PAGAMENTO BOLETO",
    "PAGAMENTO ONLINE",
    "PAGAMENTO ON LINE",
    "PAGAMENTO EM",
    "PAGAMENTO DA FATURA",
    "PGTO FATURA",
    "PAGTO FATURA",
    "PGTO VIA CONTA",
    "PAGTO VIA CONTA",
    "SALDO ANTERIOR",
    "SALDO DESTA FATURA",
    "SALDO FINANCIADO",
    "VALOR TOTAL",
    "TOTAL DA FATURA",
    "TOTAL A PAGAR",
    "TOTAL DE COMPRAS",
    "TOTAL DOS LANÇAMENTOS",
    "TOTAL DOS LANCAMENTOS",
    "TOTAL NACIONAL",
    "TOTAL INTERNACIONAL",
    "TOTAL PARCELADO",
    "TOTAL DO CARTÃO",
    "TOTAL DO CARTAO",
    "SUBTOTAL",
    "LIMITE TOTAL",
    "LIMITE DISPONÍVEL",
    "LIMITE DISPONIVEL",
    "LIMITE DE CRÉDITO",
    "LIMITE DE CREDITO",
    "LIMITE PARA SAQUE",
    "PAGAMENTO MÍNIMO",
    "PAGAMENTO MINIMO",
    "RESUMO DA FATURA",
    "DEMONSTRATIVO DE ENCARGOS",
    "ENCARGOS MÁXIMOS",
    "ENCARGOS MAXIMOS",
    "CET ANUAL",
    "CET MENSAL",
    "JUROS DE MORA",
    "TAXA DE JUROS",
    "ROTATIVO",
    "PARCELAMENTO DE FATURA",
    "CÓDIGO DE BARRAS",
    "CODIGO DE BARRAS",
    "LINHA DIGITÁVEL",
    "LINHA DIGITAVEL",
    "FICHA DE COMPENSAÇÃO",
    "FICHA DE COMPENSACAO",
    "AUTENTICAÇÃO MECÂNICA",
    "AUTENTICACAO MECANICA",
    "FATURA FECHADA",
    "DATA DE VENCIMENTO",
    "DATA DO VENCIMENTO",
    "VENCIMENTO DA FATURA",
    "MELHOR DIA",
    "FECHAMENTO DA FATURA",
    "DÉBITO AUTOMÁTICO",
    "DEBITO AUTOMATICO",
)

TERMOS_CREDITO_ESTORNO = (
    "ESTORNO",
    "CANCELAMENTO",
    "CASHBACK",
    "CRÉDITO DE",
    "CREDITO DE",
    "DEVOLUÇÃO",
    "DEVOLUCAO",
    "REEMBOLSO",
    "DESCONTO NA FATURA",
    "AJUSTE A CRÉDITO",
    "AJUSTE A CREDITO",
)


def _abrir_pdf_com_senha(arquivo_pdf, senha: str | None = None):
    """
    Abre um arquivo PDF com pdfplumber usando a senha informada pelo usuário
    (ou sem senha / variável de ambiente). Sem nenhum CPF pessoal hardcoded.
    """
    senhas_tentativa: list[str | None] = []
    if senha and str(senha).strip():
        senhas_tentativa.append(str(senha).strip())
    senhas_tentativa.append(None)

    for env_key in ("PDF_PASSWORD", "SANTANDER_PDF_PASSWORD"):
        env_val = os.getenv(env_key)
        if env_val and env_val.strip() not in senhas_tentativa:
            senhas_tentativa.append(env_val.strip())

    ultimo_erro = None
    for pwd in senhas_tentativa:
        try:
            if hasattr(arquivo_pdf, "seek"):
                arquivo_pdf.seek(0)
            return pdfplumber.open(arquivo_pdf, password=pwd)
        except Exception as e:
            ultimo_erro = e
            continue

    nome_err = type(ultimo_erro).__name__ if ultimo_erro else "ErroDesconhecido"
    detalhe = str(ultimo_erro).strip() if ultimo_erro else ""
    if "Password" in nome_err or "Password" in repr(ultimo_erro) or not detalhe:
        raise ValueError(
            "Arquivo PDF protegido por senha. Informe a senha do PDF (ex.: primeiros dígitos do CPF) no campo 'Senha do PDF'."
        ) from ultimo_erro
    raise ultimo_erro


def detectar_banco_fatura_texto(texto: str, nome_arquivo: str = "") -> str:
    """Identifica automaticamente o banco emissor da fatura a partir do texto e nome do arquivo."""
    base = f"{nome_arquivo or ''}\n{(texto or '')[:6000]}".lower()
    for rotulo, keywords in BANCOS_ASSINATURAS:
        if any(k in base for k in keywords):
            return rotulo
    return "Cartão de Crédito (PDF)"


def extrair_vencimento_fatura_texto(texto: str) -> str | None:
    """
    Extrai a data de vencimento (YYYY-MM-DD) de faturas PDF de qualquer banco brasileiro.
    Suporta DD/MM/AAAA, DD/MM/AA e DD MMM AAAA (ex.: 10 DEZ 2026).
    """
    if not texto:
        return None
    t = str(texto)

    # 1. Padrões explícitos com palavra 'Vencimento' ou Santander
    padroes_num = [
        r"(?:Data\s+de\s+|Data\s+do\s+)?Vencimento(?:\s+da\s+fatura)?\s*[:\-]?\s*(\d{2})/(\d{2})/(\d{4})",
        r"(?:Data\s+de\s+|Data\s+do\s+)?Vencimento(?:\s+da\s+fatura)?\s*[:\-]?\s*(\d{2})/(\d{2})/(\d{2})\b",
        r"Pagável\s+preferencialmente\s+no\s+banco\s+Santander\s+(\d{2})/(\d{2})/(\d{4})",
        r"R\$\s*[\d.,]+\s+(\d{2})/(\d{2})/(\d{4})\s+R\$",
        r"Vencimento\s*\n\s*(\d{2})/(\d{2})/(\d{4})",
    ]
    for pad in padroes_num:
        m = re.search(pad, t, flags=re.IGNORECASE)
        if m:
            dia, mes, ano = m.groups()
            if len(ano) == 2:
                ano = f"20{ano}"
            if 1 <= int(dia) <= 31 and 1 <= int(mes) <= 12:
                return f"{ano}-{mes}-{dia}"

    # 2. Padrão com mês abreviado (Nubank / Inter / C6): "Vencimento: 10 DEZ 2026" ou "10 DEZ"
    m_txt = re.search(
        r"Vencimento(?:\s+em|\s*[:\-])?\s*(\d{1,2})\s+(?:de\s+)?(JAN|FEV|MAR|ABR|MAI|JUN|JUL|AGO|SET|OUT|NOV|DEZ)[A-ZÇ]*\.?(?:\s+(?:de\s+)?(\d{4}))?",
        t,
        flags=re.IGNORECASE,
    )
    if m_txt:
        dia_raw, mes_abrev, ano_raw = m_txt.groups()
        mes_num = MESES_PT_MAP.get(mes_abrev.upper()[:3])
        if mes_num:
            ano_final = ano_raw or str(date.today().year)
            return f"{ano_final}-{mes_num}-{int(dia_raw):02d}"

    return None


def _parse_valor_fatura_brl(val_str: str) -> float | None:
    """Converte string monetária brasileira (com -, −, +, R$, C/D ou parênteses) para float com sinal."""
    if not val_str:
        return None
    s = str(val_str).strip().replace("\xa0", " ")
    s = s.replace("−", "-").replace("–", "-").replace("—", "-")
    negativo = False
    if s.startswith("(") and s.endswith(")"):
        negativo = True
        s = s[1:-1].strip()
    if s.endswith("-"):
        negativo = True
        s = s[:-1].strip()
    if re.search(r"\bC$", s, flags=re.IGNORECASE):
        negativo = True
        s = re.sub(r"\s*C$", "", s, flags=re.IGNORECASE).strip()
    s = re.sub(r"\s*D$", "", s, flags=re.IGNORECASE).strip()
    s = re.sub(r"R\$\s*", "", s, flags=re.IGNORECASE).strip()
    if s.startswith("-"):
        negativo = True
        s = s[1:].strip()
    elif s.startswith("+"):
        s = s[1:].strip()
    s = s.replace(" ", "")
    if not re.match(r"^\d{1,3}(?:\.\d{3})*,\d{2}$|^\d+,\d{2}$", s):
        return None
    try:
        num = float(s.replace(".", "").replace(",", "."))
        return -num if negativo else num
    except ValueError:
        return None


def _extrair_parcela_e_limpar(desc: str) -> tuple[str, str]:
    """Detecta indicação de parcela (02/10, Parcela 2 de 10, PARC 2/6) na descrição."""
    d = str(desc or "").strip()
    m1 = re.search(r"(?:Parcela|Parc\.?)\s*(\d{1,2})\s*(?:de|/)\s*(\d{1,2})", d, flags=re.IGNORECASE)
    if m1:
        a, b = int(m1.group(1)), int(m1.group(2))
        if 1 <= a <= b <= 99:
            return d, f"{a}/{b}"
    m2 = re.search(r"(?:\s|^|\()(\d{1,2})/(\d{1,2})(?:\)|\s|$)", d)
    if m2:
        a, b = int(m2.group(1)), int(m2.group(2))
        if 1 <= a <= b <= 48 and b > 1:
            return d, f"{a}/{b}"
    return d, "-"


def _linha_eh_ruido_fatura(desc_upper: str) -> bool:
    if not desc_upper or len(desc_upper) < 2:
        return True
    if any(termo in desc_upper for termo in TERMOS_IGNORAR_FATURA):
        return True
    if re.fullmatch(r"[\d\s\.,\-\/\*\$R]+", desc_upper):
        return True
    return False


def _normalizar_data_curta(data_raw: str) -> str | None:
    """Normaliza DD/MM/AAAA, DD/MM/AA, DD/MM ou DD MMM para 'DD/MM'."""
    s = str(data_raw or "").strip().upper()
    m_num = re.match(r"^(\d{1,2})/(\d{1,2})(?:/\d{2,4})?$", s)
    if m_num:
        d, m = int(m_num.group(1)), int(m_num.group(2))
        if 1 <= d <= 31 and 1 <= m <= 12:
            return f"{d:02d}/{m:02d}"
        return None
    m_txt = re.match(r"^(\d{1,2})\s+(JAN|FEV|MAR|ABR|MAI|JUN|JUL|AGO|SET|OUT|NOV|DEZ|FEB|APR|MAY|AUG|SEP|OCT|DEC)[A-Z]*\.?(?:\s+\d{2,4})?$", s)
    if m_txt:
        d = int(m_txt.group(1))
        mes_num = MESES_PT_MAP.get(m_txt.group(2)[:3])
        if mes_num and 1 <= d <= 31:
            return f"{d:02d}/{mes_num}"
    return None


def extrair_lancamentos_texto_fatura_universal(texto: str) -> list[dict]:
    """
    Parser universal determinístico para faturas de cartão em PDF de qualquer banco brasileiro
    (Nubank, Itaú, Santander, Bradesco, Banco do Brasil, Caixa, Inter, C6, BTG, XP, Sicredi, etc.).
    """
    if not texto:
        return []

    resultados: list[dict] = []

    # Regex captura segmentos: DATA + DESCRIÇÃO + [PARCELA opcional] + VALOR BRL
    # Suporta: DD/MM, DD/MM/AA, DD/MM/AAAA e DD MMM (Nubank/Inter/C6)
    regex_data = r"(?:\d{2}/\d{2}(?:/\d{2,4})?|\d{1,2}\s+(?:JAN|FEV|MAR|ABR|MAI|JUN|JUL|AGO|SET|OUT|NOV|DEZ)(?:\s+\d{2,4})?)"
    regex_valor = r"(?:\(?[-−–+]?\s*(?:R\$\s*)?\d{1,3}(?:\.\d{3})*,\d{2}\s*(?:[-−–]|[CD])?\)?|\(?[-−–+]?\s*(?:R\$\s*)?\d+,\d{2}\s*(?:[-−–]|[CD])?\)?)"
    padrao_item = re.compile(
        rf"({regex_data})\s+(.+?)\s+({regex_valor})(?=\s+(?:{regex_data})\s|\s*$)",
        flags=re.IGNORECASE,
    )

    for linha_raw in str(texto).split("\n"):
        linha = re.sub(r"\s+", " ", linha_raw.replace("\xa0", " ")).strip()
        if len(linha) < 8:
            continue

        # Remove cabeçalhos colados na mesma linha
        for lixo in (
            "DATA DESCRIÇÃO VALOR",
            "DATA DESCRICAO VALOR",
            "DATA ESTABELECIMENTO VALOR",
            "DATA LANÇAMENTO VALOR",
            "DATA LANCAMENTO VALOR",
            "LANÇAMENTOS: COMPRAS E PARCELAMENTOS",
            "LANCAMENTOS: COMPRAS E PARCELAMENTOS",
        ):
            if lixo in linha.upper():
                linha = re.sub(re.escape(lixo), "", linha, flags=re.IGNORECASE).strip()

        matches = list(padrao_item.finditer(linha))
        for m in matches:
            data_raw, desc_raw, val_raw = m.groups()
            data_curta = _normalizar_data_curta(data_raw)
            if not data_curta:
                continue

            desc_limpa = re.sub(r"\s+", " ", desc_raw).strip(" -|•:")
            # Remove moeda USD intermediária caso venha "US$ 12,00" antes do BRL
            desc_limpa = re.sub(r"\bUS\$\s*[\d\.,]+", "", desc_limpa, flags=re.IGNORECASE).strip()
            # Remove marcador "R$" sobrando no final da descrição
            desc_limpa = re.sub(r"\s*R\$\s*$", "", desc_limpa, flags=re.IGNORECASE).strip()

            if _linha_eh_ruido_fatura(desc_limpa.upper()):
                continue

            val_num = _parse_valor_fatura_brl(val_raw)
            if val_num is None or abs(val_num) < 0.01 or abs(val_num) > 500000.0:
                continue

            desc_final, parcela_str = _extrair_parcela_e_limpar(desc_limpa)
            eh_credito = (val_num < 0) or any(k in desc_final.upper() for k in TERMOS_CREDITO_ESTORNO)
            tipo_lanc = "Receita" if eh_credito else "Despesa"

            resultados.append({
                "Data": data_curta,
                "Descrição": desc_final,
                "Parcela": parcela_str,
                "Valor": round(abs(val_num), 2),
                "Tipo": tipo_lanc,
            })

    return resultados


def _extrair_fatura_fallback_gemini(texto_pdf: str, api_key: str) -> list[dict]:
    """
    Fallback opcional via Google Gemini 2.5 Flash caso o PDF tenha layout atípico
    não capturado pelos parsers determinísticos. Redige CPF antes de enviar.
    """
    chave = str(api_key or "").strip()
    if len(chave) < 10 or not texto_pdf or len(texto_pdf.strip()) < 25:
        return []
    texto_redigido = re.sub(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "[CPF_REDIGIDO]", texto_pdf)[:18000]
    prompt = (
        "Extraia os lançamentos de compras/estornos desta fatura de cartão de crédito brasileira.\n"
        "Ignore linhas de pagamento da fatura anterior, saldo anterior, totais e limites.\n"
        "Retorne APENAS um JSON válido com a lista 'itens', cada item contendo:\n"
        '{"Data": "DD/MM", "Descrição": "Nome do estabelecimento", "Parcela": "2/10 ou -", "Valor": 99.90, "Tipo": "Despesa ou Receita"}\n\n'
        f"TEXTO DA FATURA:\n{texto_redigido}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.1, "response_mime_type": "application/json"},
    }
    for modelo in ("gemini-2.5-flash", "gemini-2.0-flash"):
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={chave}"
            r = requests.post(url, json=payload, timeout=25)
            if r.status_code != 200:
                continue
            raw = r.json()["candidates"][0]["content"]["parts"][0]["text"]
            raw = re.sub(r"^```json\s*|\s*```$", "", raw.strip())
            parsed = json.loads(raw)
            itens_raw = parsed.get("itens", parsed) if isinstance(parsed, dict) else parsed
            saida = []
            for it in (itens_raw or []):
                if not isinstance(it, dict):
                    continue
                dt = _normalizar_data_curta(it.get("Data", ""))
                desc = str(it.get("Descrição") or it.get("Descricao") or "").strip()
                try:
                    val = abs(float(str(it.get("Valor", 0)).replace(",", ".")))
                except Exception:
                    continue
                if not dt or not desc or val <= 0 or _linha_eh_ruido_fatura(desc.upper()):
                    continue
                tipo = "Receita" if str(it.get("Tipo", "")).lower().startswith("rec") else "Despesa"
                saida.append({
                    "Data": dt,
                    "Descrição": desc,
                    "Parcela": str(it.get("Parcela") or "-").strip() or "-",
                    "Valor": round(val, 2),
                    "Tipo": tipo,
                })
            if saida:
                return saida
        except Exception:
            continue
    return []


def extrair_fatura_pdf_universal(
    arquivo_pdf,
    senha: str | None = None,
    nome_arquivo: str = "",
    api_key_gemini: str = "",
) -> dict:
    """
    Leitor Universal de Faturas de Cartão em PDF (todos os bancos do Brasil).
    Retorna dict estruturado:
      - banco_detectado: str (ex.: 'Cartão Nubank', 'Cartão Itaú', 'Cartão Santander', ...)
      - vencimento: str | None ('YYYY-MM-DD')
      - lancamentos: list[dict] (Data, Descrição, Parcela, Valor, Tipo)
      - metodo: str ('santander_dedicado' | 'universal_texto' | 'universal_tabelas' | 'gemini_ia' | 'vazio')
    """
    if hasattr(arquivo_pdf, "seek"):
        arquivo_pdf.seek(0)
    raw_bytes = arquivo_pdf.read() if hasattr(arquivo_pdf, "read") else bytes(arquivo_pdf)
    if hasattr(arquivo_pdf, "seek"):
        arquivo_pdf.seek(0)

    texto_paginas: list[str] = []
    texto_tabelas: list[str] = []
    with _abrir_pdf_com_senha(io.BytesIO(raw_bytes), senha=senha) as pdf:
        for pagina in pdf.pages:
            t_pag = pagina.extract_text() or ""
            if t_pag:
                texto_paginas.append(t_pag)
            try:
                for tab in (pagina.extract_tables() or []):
                    for row in (tab or []):
                        if row:
                            celulas = [str(c or "").replace("\n", " ").strip() for c in row if c]
                            if len(celulas) >= 2:
                                texto_tabelas.append(" ".join(celulas))
            except Exception:
                pass

    texto_completo = "\n".join(texto_paginas)
    banco = detectar_banco_fatura_texto(texto_completo, nome_arquivo=nome_arquivo)
    vencimento = extrair_vencimento_fatura_texto(texto_completo)

    # 1. Se for Santander, prioriza o parser Santander já homologado (com ajuste de encargos/IOF)
    if banco == "Cartão Santander":
        itens_sant = extrair_dados_santander(io.BytesIO(raw_bytes), senha=senha)
        if itens_sant:
            venc_sant = extrair_vencimento_santander(io.BytesIO(raw_bytes), senha=senha) or vencimento
            return {
                "banco_detectado": banco,
                "vencimento": venc_sant,
                "lancamentos": itens_sant,
                "metodo": "santander_dedicado",
            }

    # 2. Parser universal de texto (Nubank, Itaú, Bradesco, BB, Caixa, Inter, C6, BTG, XP, etc.)
    itens = extrair_lancamentos_texto_fatura_universal(texto_completo)
    if itens:
        return {
            "banco_detectado": banco,
            "vencimento": vencimento,
            "lancamentos": itens,
            "metodo": "universal_texto",
        }

    # 3. Parser universal sobre linhas de tabelas extraídas pelo pdfplumber
    if texto_tabelas:
        itens_tab = extrair_lancamentos_texto_fatura_universal("\n".join(texto_tabelas))
        if itens_tab:
            return {
                "banco_detectado": banco,
                "vencimento": vencimento,
                "lancamentos": itens_tab,
                "metodo": "universal_tabelas",
            }

    # 4. Fallback opcional por IA (Gemini 2.5 Flash) se configurado
    if api_key_gemini and texto_completo.strip():
        itens_ia = _extrair_fatura_fallback_gemini(texto_completo, api_key=api_key_gemini)
        if itens_ia:
            return {
                "banco_detectado": banco,
                "vencimento": vencimento,
                "lancamentos": itens_ia,
                "metodo": "gemini_ia",
            }

    return {
        "banco_detectado": banco,
        "vencimento": vencimento,
        "lancamentos": [],
        "metodo": "vazio",
    }


def extrair_dados_contracheque(arquivo_pdf, senha: str | None = None):
    if hasattr(arquivo_pdf, 'seek'):
        arquivo_pdf.seek(0)
    resultados = []
    
    with _abrir_pdf_com_senha(arquivo_pdf, senha=senha) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
            if not texto:
                continue
                
            # Busca Referência nesta página (Ex: 09/2026)
            match_ref = re.search(r'(\d{2}/\d{4})\s*$', texto, re.MULTILINE)
            if not match_ref:
                continue
                
            dados = {
                "Mes_Referencia": match_ref.group(1),
                "Salario_Bruto": 0.0,
                "Total_Descontos": 0.0,
                "Salario_Liquido": 0.0,
                "INSS": 0.0,
                "IRRF": 0.0
            }
            
            match_proventos = re.search(r'Total de proventos:\s*([\d.]*,\d{2})', texto)
            if match_proventos:
                dados["Salario_Bruto"] = float(match_proventos.group(1).replace('.', '').replace(',', '.'))
                
            match_liquido = re.search(r'Total líquido:\s*([\d.]*,\d{2})', texto)
            if match_liquido:
                dados["Salario_Liquido"] = float(match_liquido.group(1).replace('.', '').replace(',', '.'))
                
            match_inss = re.search(r'INSS MES\s*([\d.]*,\d{2})', texto)
            if match_inss:
                dados["INSS"] = float(match_inss.group(1).replace('.', '').replace(',', '.'))
                
            match_irrf = re.search(r'IRRF MES\s*([\d.]*,\d{2})', texto)
            if match_irrf:
                dados["IRRF"] = float(match_irrf.group(1).replace('.', '').replace(',', '.'))
                
            match_desc = re.search(r'Total de descontos:\s*([\d.]*,\d{2})', texto)
            if match_desc:
                dados["Total_Descontos"] = float(match_desc.group(1).replace('.', '').replace(',', '.'))
                
            dados["Adiantamento"] = 0.0
            
            # Tratamento especial: Pegar o Adiantamento Quinzenal (código 07220)
            linha_adiantamento = re.search(r'07220.*', texto)
            if linha_adiantamento:
                valores = re.findall(r'[\d.]*,\d{2}', linha_adiantamento.group(0))
                if valores:
                    dados["Adiantamento"] = float(valores[-1].replace('.', '').replace(',', '.'))
                
            resultados.append(dados)
            
    # Filtra duplicatas e permite apenas o ano de 2026
    unicos = {}
    for r in resultados:
        if r["Mes_Referencia"].endswith("/2026"):
            if r["Mes_Referencia"] not in unicos:
                unicos[r["Mes_Referencia"]] = r
            
    return list(unicos.values())


def extrair_dados_inss(arquivo_pdf, senha: str | None = None):
    texto = ""
    with _abrir_pdf_com_senha(arquivo_pdf, senha=senha) as pdf:
        for pagina in pdf.pages:
            extraido = pagina.extract_text()
            if extraido:
                texto += extraido + "\n"

    padrao = r'(\d{2}/\d{4})\s+\d{2}/\d{2}/\d{4}\s+R\$\s*([\d.]*,\d{2})'
    encontrados = re.findall(padrao, texto)
    
    resultados = []
    vistos = {}
    
    for comp, valor in encontrados:
        if comp not in vistos:
            vistos[comp] = float(valor.replace('.', '').replace(',', '.'))
            
    for comp, valor in vistos.items():
        if comp.endswith("/2026"):
            resultados.append({
                "Mes_Referencia": comp,
                "Salario_Liquido": valor,
                "Descricao": f"Benefício INSS ({comp})"
            })
        
    return resultados


def extrair_dados_extrato_itau(arquivo_pdf, senha: str | None = None):
    if hasattr(arquivo_pdf, 'seek'):
        arquivo_pdf.seek(0)
    texto = ""
    with _abrir_pdf_com_senha(arquivo_pdf, senha=senha) as pdf:
        for pagina in pdf.pages:
            extraido = pagina.extract_text()
            if extraido:
                texto += extraido + "\n"
                
    padrao = r'(\d{2}/\d{2}/\d{4})\s+([A-Za-z0-9\.\-\/\s\*\#\_\+]+?)\s+([\d\.]*,\d{2})(?:\s|$)'
    resultados = []
    for linha in texto.split('\n'):
        linha = linha.strip()
        m = re.search(padrao, linha)
        if m:
            data_str, desc, valor_str = m.groups()
            desc_clean = desc.strip()
            if any(termo in desc_clean.upper() for termo in ["SALDO", "DISPONÍVEL", "DISPONIVEL", "TOTAL", "LANÇAMENTO", "LANCAMENTO"]):
                continue
            if '-' in valor_str or '(D)' in linha.upper() or 'DÉBITO' in linha.upper():
                continue
            try:
                dia, mes, ano = data_str.split('/')
                data_iso = f"{ano}-{mes}-{dia}"
                valor = float(valor_str.replace('.', '').replace(',', '.'))
                if valor > 0:
                    resultados.append({
                        "Data": data_iso,
                        "Descricao": desc_clean,
                        "Valor": valor
                    })
            except Exception:
                pass
                
    return resultados


def extrair_vencimento_santander(arquivo_pdf, senha: str | None = None) -> str | None:
    """Extrai a data de vencimento (YYYY-MM-DD) de uma fatura em PDF do Santander."""
    try:
        with _abrir_pdf_com_senha(arquivo_pdf, senha=senha) as pdf:
            texto_completo = "\n".join((p.extract_text() or "") for p in pdf.pages)
        v_match = re.search(r"Pagável preferencialmente no banco Santander\s+(\d{2})/(\d{2})/(\d{4})", texto_completo)
        if not v_match:
            v_match = re.search(r"R\$\s*[\d.,]+\s+(\d{2})/(\d{2})/(\d{4})\s+R\$", texto_completo)
        if v_match:
            dia, mes, ano = v_match.groups()
            return f"{ano}-{mes}-{dia}"
    except Exception:
        pass
    return None


def extrair_dados_santander(arquivo_pdf, senha: str | None = None):
    if hasattr(arquivo_pdf, 'seek'):
        arquivo_pdf.seek(0)
    resultados = []
    texto_completo = ""
    
    with _abrir_pdf_com_senha(arquivo_pdf, senha=senha) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
            if not texto:
                continue
                
            texto_completo += texto + "\n"
            
            for linha in texto.split('\n'):
                for termo_dir in [" (-) Total", " (+) Total", " (=) Saldo", " Saldo Anterior", " Resumo da Fatura", " Descrição R$ US$", " Descrio R$ US$", " crédito e tarifas", " crdito e tarifas"]:
                    if termo_dir in linha:
                        linha = linha.split(termo_dir)[0]
                
                for termo_esq in ["Parcelamentos", "Compra Data Descrição Parcela R$ US$", "Compra Data Descrio Parcela R$ US$"]:
                    linha = linha.replace(termo_esq, '')
                    
                linha = linha.strip()
                
                for m in re.finditer(r'(\d{2}/\d{2})\s+((?:(?!\d{2}/\d{2}).)+?)\s+(?:(\d{2}/\d{2})\s+)?([-]?[\d.]*,\d{2})(?:\s|$)', linha):
                    data, desc, parcela, valor_str = m.groups()
                    desc = desc.strip()
                    
                    desc_upper = desc.upper()
                    if any(
                        termo_ign in desc_upper
                        for termo_ign in (
                            "PAGAMENTO DE FATURA",
                            "PAGAMENTO VIA CONTA",
                            "PAGAMENTO EM CONTA",
                            "PAGAMENTO CONTA",
                            "PAGAMENTO RECEBIDO",
                            "PAGAMENTO EFETUADO",
                            "PAGAMENTO DA FATURA",
                            "PAGAMENTO PIX",
                            "PAGAMENTO BOLETO",
                            "PAGAMENTO ONLINE",
                            "PAGAMENTO ON LINE",
                            "SALDO ANTERIOR",
                            "VALOR TOTAL",
                        )
                    ):
                        continue
                        
                    try:
                        valor_num = float(valor_str.replace('.', '').replace(',', '.'))
                    except ValueError:
                        continue
                        
                    if valor_num == 0:
                        continue
                        
                    parcela_str = parcela if parcela else "-"
                    
                    resultados.append({
                        "Data": data,
                        "Descrição": desc,
                        "Parcela": parcela_str,
                        "Valor": valor_num,
                        "Tipo": "Despesa"
                    })
                
    s_match = re.search(r'\(\=\) Saldo Desta Fatura\s+([\d,.]+)', texto_completo)
    v_match = re.search(r'Pagável preferencialmente no banco Santander\s+(\d{2})/(\d{2})/(\d{4})', texto_completo)
    if not v_match:
        v_match = re.search(r'R\$\s*[\d.,]+\s+(\d{2})/(\d{2})/(\d{4})\s+R\$', texto_completo)
    
    if s_match and v_match:
        saldo_real = float(s_match.group(1).replace('.', '').replace(',', '.'))
        venc_str = f"{v_match.group(1)}/{v_match.group(2)}"
        total_extraido = sum(l['Valor'] for l in resultados)
        
        diferenca = saldo_real - total_extraido
        
        if round(diferenca, 2) > 0.01:
            resultados.append({
                "Data": venc_str,
                "Descrição": "Ajuste de Fatura (Encargos, Juros ou IOF)",
                "Parcela": "-",
                "Valor": round(diferenca, 2),
                "Tipo": "Despesa"
            })

    return resultados
