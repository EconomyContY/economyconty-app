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
    "PAGAMENTO EM LOTERICA",
    "PAGAMENTO EM LOTÉRICA",
    "PAGAMENTO EM DINHEIRO",
    "PAGAMENTO CONTA",
    "PAGAMENTO PIX",
    "PAGAMENTO BOLETO",
    "PAGAMENTO ONLINE",
    "PAGAMENTO ON LINE",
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
    "TOTAL DESTA FATURA",
    "TOTAL A PAGAR",
    "TOTAL DE COMPRAS",
    "TOTAL DOS LANÇAMENTOS",
    "TOTAL DOS LANCAMENTOS",
    "TOTAL LANÇAMENTOS",
    "TOTAL LANCAMENTOS",
    "TOTAL NACIONAL",
    "TOTAL INTERNACIONAL",
    "TOTAL PARCELADO",
    "TOTAL DO CARTÃO",
    "TOTAL DO CARTAO",
    "LANÇAMENTOS ATUAIS",
    "LANCAMENTOS ATUAIS",
    "PRÓXIMA FATURA",
    "PROXIMA FATURA",
    "PRÓXIMAS FATURAS",
    "PROXIMAS FATURAS",
    "DEMAIS FATURAS",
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
    "PARCELAMENTO DA FATURA",
    "OPÇÕES DE PARCELAMENTO",
    "OPCOES DE PARCELAMENTO",
    "PARCELAS FIXAS",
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


def extrair_total_fatura_texto(texto: str) -> float | None:
    """Extrai o valor total impresso na fatura PDF (para conferência com a soma extraída)."""
    if not texto:
        return None
    t = str(texto)
    padroes = [
        r"(?:Total\s+desta\s+fatura|Total\s+da\s+fatura|Valor\s+total\s+da\s+fatura|Total\s+a\s+pagar|\(\=\)\s*Saldo\s+Desta\s+Fatura)\s*[:\-]?\s*(?:R\$\s*)?(\d{1,3}(?:\.\d{3})*,\d{2}|\d+,\d{2})",
        r"(?:Total\s+desta\s+fatura|Total\s+da\s+fatura|Total\s+a\s+pagar)\s*\n\s*(?:R\$\s*)?(\d{1,3}(?:\.\d{3})*,\d{2}|\d+,\d{2})",
    ]
    for pad in padroes:
        m = re.search(pad, t, flags=re.IGNORECASE)
        if m:
            val = _parse_valor_fatura_brl(m.group(1))
            if val is not None and val > 0:
                return round(val, 2)
    return None


def _extrair_parcela_e_limpar(desc: str) -> tuple[str, str]:
    """Detecta indicação de parcela (02/10, LOJA02/10, Parcela 2 de 10, PARC 2/6) na descrição."""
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
    # Padrão comum em faturas Itaú: parcela colada no final do nome do estabelecimento (ex.: AMAZON BR03/10)
    m3 = re.search(r"([A-Za-zÀ-ÿ\*\.])(\d{2})/(\d{2})\s*$", d)
    if m3:
        a, b = int(m3.group(2)), int(m3.group(3))
        if 1 <= a <= b <= 48 and b > 1:
            d_sep = re.sub(r"([A-Za-zÀ-ÿ\*\.])(\d{2}/\d{2})\s*$", r"\1 \2", d)
            return d_sep.strip(), f"{a}/{b}"
    return d, "-"


def _linha_eh_ruido_fatura(desc_upper: str) -> bool:
    if not desc_upper or len(desc_upper) < 2:
        return True
    if any(termo in desc_upper for termo in TERMOS_IGNORAR_FATURA):
        return True
    # Ignora linhas de simulação de parcelamento de fatura (ex: "3x de R$ 250,00" ou "ENTRADA + 5X")
    if re.search(r"\b\d{1,2}\s*X\s+DE\b|\bENTRADA\s*\+\s*\d{1,2}\s*X\b", desc_upper):
        return True
    # Ignora cabeçalhos de resumo de cartão (ex: "CARTÃO FINAL 1234" sem estabelecimento)
    if re.fullmatch(r"(?:CART[ÃA]O|FINAL|TITULAR|ADICIONAL|VIRTUAL|\d|\s|\*|\-|\.)+", desc_upper):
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


def _palavras_para_linhas_ordenadas(words: list[dict], tolerancia_y: float = 3.5) -> list[str]:
    """Reconstrói linhas de texto a partir de palavras com coordenadas (top, x0)."""
    if not words:
        return []
    ordenadas = sorted(words, key=lambda w: (round(float(w.get("top", 0.0)), 1), float(w.get("x0", 0.0))))
    linhas_grupos: list[list[dict]] = []
    for w in ordenadas:
        top = float(w.get("top", 0.0))
        if not linhas_grupos:
            linhas_grupos.append([w])
            continue
        top_ref = sum(float(item.get("top", 0.0)) for item in linhas_grupos[-1]) / len(linhas_grupos[-1])
        if abs(top - top_ref) <= tolerancia_y:
            linhas_grupos[-1].append(w)
        else:
            linhas_grupos.append([w])

    linhas_txt: list[str] = []
    for grupo in linhas_grupos:
        grupo_ord = sorted(grupo, key=lambda item: float(item.get("x0", 0.0)))
        partes = [str(item.get("text", "")).strip() for item in grupo_ord if str(item.get("text", "")).strip()]
        if partes:
            linhas_txt.append(" ".join(partes))
    return linhas_txt


def _extrair_texto_pagina_com_colunas(pagina) -> str:
    """
    Detecta automaticamente layouts de 2 colunas lado a lado (muito comuns em faturas PDF
    do Itaú, Bradesco, Banco do Brasil, Caixa e Santander) usando as coordenadas X/Y das
    palavras e reconstrói primeiro a coluna esquerda e depois a coluna direita sem misturar linhas.
    """
    try:
        words = pagina.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=2, y_tolerance=3) or []
    except Exception:
        return pagina.extract_text() or ""

    largura = float(getattr(pagina, "width", 0.0) or 0.0)
    if len(words) < 12 or largura < 250.0:
        return "\n".join(_palavras_para_linhas_ordenadas(words)) if words else (pagina.extract_text() or "")

    # Procura o melhor divisor vertical (gutter) na faixa 32% a 68% da largura da página
    melhor_x = largura * 0.50
    menor_cruz = len(words) + 1
    x_ini = int(largura * 0.32)
    x_fim = int(largura * 0.68)
    for x_cand in range(x_ini, x_fim + 1, 4):
        cruz = sum(1 for w in words if float(w["x0"]) < x_cand < float(w["x1"]))
        # Em empate de cruzamentos, prefere o divisor mais próximo do centro (50%)
        if cruz < menor_cruz or (cruz == menor_cruz and abs(x_cand - largura * 0.50) < abs(melhor_x - largura * 0.50)):
            menor_cruz = cruz
            melhor_x = float(x_cand)

    # Descarta palavras muito largas (faixas de título que cruzam a página toda) na avaliação de colunas
    palavras_normais = [w for w in words if (float(w["x1"]) - float(w["x0"])) < largura * 0.48]
    col_esq = [w for w in palavras_normais if (float(w["x0"]) + float(w["x1"])) / 2.0 < melhor_x]
    col_dir = [w for w in palavras_normais if (float(w["x0"]) + float(w["x1"])) / 2.0 >= melhor_x]

    re_val_rapido = re.compile(r"^\(?[-−–+]?(?:R\$)?\d{1,3}(?:\.\d{3})*,\d{2}[-−–CD]?\)?$")
    vals_esq = sum(1 for w in col_esq if re_val_rapido.match(str(w.get("text", "")).strip()))
    vals_dir = sum(1 for w in col_dir if re_val_rapido.match(str(w.get("text", "")).strip()))

    re_data_rapida = re.compile(r"^\d{2}/\d{2}(?:/\d{2,4})?$")
    datas_esq = sum(1 for w in col_esq if re_data_rapida.match(str(w.get("text", "")).strip()))
    datas_dir = sum(1 for w in col_dir if re_data_rapida.match(str(w.get("text", "")).strip()))

    eh_duas_colunas = (
        len(col_esq) >= 6
        and len(col_dir) >= 6
        and (
            (datas_esq >= 1 and datas_dir >= 1 and vals_esq >= 1 and vals_dir >= 1)
            or (menor_cruz <= max(3, int(len(words) * 0.08)) and (vals_esq >= 1 or vals_dir >= 1))
        )
    )

    if eh_duas_colunas:
        linhas_esq = _palavras_para_linhas_ordenadas(col_esq)
        linhas_dir = _palavras_para_linhas_ordenadas(col_dir)
        return "\n".join(linhas_esq + [""] + linhas_dir)

    return "\n".join(_palavras_para_linhas_ordenadas(words))


def _limpar_e_montar_item_fatura(data_raw: str, desc_raw: str, val_raw: str) -> dict | None:
    data_curta = _normalizar_data_curta(data_raw)
    if not data_curta:
        return None

    desc_limpa = re.sub(r"\s+", " ", str(desc_raw or "")).strip(" -|•:")
    # Remove valores intermediários de moeda estrangeira / cotação (ex.: "US$ 12,00" ou "10,99 5,80" no final)
    desc_limpa = re.sub(r"\b(?:US\$|USD|EUR|GBP)\s*[\d\.,]+", "", desc_limpa, flags=re.IGNORECASE).strip()
    desc_limpa = re.sub(r"(?:\s+\d{1,3}(?:\.\d{3})*,\d{2,4}){1,2}\s*$", "", desc_limpa).strip()
    desc_limpa = re.sub(r"\s*R\$\s*$", "", desc_limpa, flags=re.IGNORECASE).strip()

    if _linha_eh_ruido_fatura(desc_limpa.upper()):
        return None

    val_num = _parse_valor_fatura_brl(val_raw)
    if val_num is None or abs(val_num) < 0.01 or abs(val_num) > 500000.0:
        return None

    desc_final, parcela_str = _extrair_parcela_e_limpar(desc_limpa)
    eh_credito = (val_num < 0) or any(k in desc_final.upper() for k in TERMOS_CREDITO_ESTORNO)
    tipo_lanc = "Receita" if eh_credito else "Despesa"

    return {
        "Data": data_curta,
        "Descrição": desc_final,
        "Parcela": parcela_str,
        "Valor": round(abs(val_num), 2),
        "Tipo": tipo_lanc,
    }


def extrair_lancamentos_texto_fatura_universal(texto: str) -> list[dict]:
    """
    Parser universal determinístico para faturas de cartão em PDF de qualquer banco brasileiro
    (Nubank, Itaú, Santander, Bradesco, Banco do Brasil, Caixa, Inter, C6, BTG, XP, Sicredi, etc.).
    Suporta layout de 1 ou 2 colunas, múltiplos lançamentos por linha, lançamentos quebrados
    em 2 linhas, parcelas coladas no nome, compras internacionais e valores com sinal separado.
    """
    if not texto:
        return []

    resultados: list[dict] = []

    regex_data = r"(?:\d{2}/\d{2}(?:/\d{2,4})?|\d{1,2}\s+(?:JAN|FEV|MAR|ABR|MAI|JUN|JUL|AGO|SET|OUT|NOV|DEZ)(?:\s+\d{2,4})?)"
    regex_valor = r"(?:\(?[-−–+]?\s*(?:R\$\s*)?[-−–+]?\s*\d{1,3}(?:\.\d{3})*,\d{2}\s*(?:[-−–]|[CD])?\)?|\(?[-−–+]?\s*(?:R\$\s*)?[-−–+]?\s*\d+,\d{2}\s*(?:[-−–]|[CD])?\)?)"

    re_so_data = re.compile(rf"^\s*({regex_data})\s*$", flags=re.IGNORECASE)
    re_so_valor = re.compile(rf"^\s*({regex_valor})\s*$", flags=re.IGNORECASE)
    re_data_e_desc_sem_val = re.compile(rf"^\s*({regex_data})\s+([A-Za-zÀ-ÿ0-9\*].{{2,}})$", flags=re.IGNORECASE)
    re_linha_completa = re.compile(rf"^\s*({regex_data})\s+(.+?)\s+({regex_valor})\s*$", flags=re.IGNORECASE)
    # Captura 1 ou mais blocos DATA + DESCRIÇÃO + VALOR mesmo quando há texto solto de outra coluna depois
    re_multi_item = re.compile(
        rf"(?:^|(?<=\s))({regex_data})\s+(.+?)\s+({regex_valor})(?=\s|$)",
        flags=re.IGNORECASE,
    )
    re_tem_valor = re.compile(regex_valor, flags=re.IGNORECASE)

    linhas_limpas: list[str] = []
    for linha_raw in str(texto).split("\n"):
        linha = re.sub(r"\s+", " ", linha_raw.replace("\xa0", " ")).strip()
        if not linha:
            continue
        for lixo in (
            "DATA DESCRIÇÃO VALOR",
            "DATA DESCRICAO VALOR",
            "DATA ESTABELECIMENTO VALOR EM R$",
            "DATA ESTABELECIMENTO VALOR",
            "DATA LANÇAMENTO VALOR",
            "DATA LANCAMENTO VALOR",
            "LANÇAMENTOS: COMPRAS E PARCELAMENTOS",
            "LANCAMENTOS: COMPRAS E PARCELAMENTOS",
            "LANÇAMENTOS: PRODUTOS E SERVIÇOS",
            "LANCAMENTOS: PRODUTOS E SERVICOS",
        ):
            if lixo in linha.upper():
                linha = re.sub(re.escape(lixo), "", linha, flags=re.IGNORECASE).strip()
        if linha:
            linhas_limpas.append(linha)

    # Pré-combinar lançamentos quebrados em 2 linhas (comum em faturas Itaú/Inter/C6/XP)
    linhas_combinadas: list[str] = []
    i = 0
    while i < len(linhas_limpas):
        atual = linhas_limpas[i]
        if i + 1 < len(linhas_limpas):
            prox = linhas_limpas[i + 1]
            # Caso 1: linha só com DATA e próxima linha com DESCRIÇÃO + VALOR
            if re_so_data.match(atual) and not re_so_data.match(prox) and re_tem_valor.search(prox):
                linhas_combinadas.append(f"{atual} {prox}")
                i += 2
                continue
            # Caso 2: linha com DATA + DESCRIÇÃO (sem valor) e próxima linha só com VALOR
            if re_data_e_desc_sem_val.match(atual) and not re_tem_valor.search(atual) and re_so_valor.match(prox):
                linhas_combinadas.append(f"{atual} {prox}")
                i += 2
                continue
        linhas_combinadas.append(atual)
        i += 1

    for linha in linhas_combinadas:
        if len(linha) < 8:
            continue

        # 1. Verifica primeiro se há múltiplos lançamentos na mesma linha (2 datas com valores independentes)
        matches_multi = list(re_multi_item.finditer(linha))
        if len(matches_multi) >= 2:
            # Só usa multi-match se realmente extrair >= 2 itens válidos (evita quebrar compra internacional)
            candidatos_multi = []
            for m in matches_multi:
                it = _limpar_e_montar_item_fatura(*m.groups())
                if it:
                    candidatos_multi.append(it)
            if len(candidatos_multi) >= 2:
                resultados.extend(candidatos_multi)
                continue

        # 2. Linha inteira limpa: DATA + DESCRIÇÃO (com eventual parcela 02/06 ou USD) + VALOR no final
        m_full = re_linha_completa.match(linha)
        if m_full:
            it_full = _limpar_e_montar_item_fatura(*m_full.groups())
            if it_full:
                resultados.append(it_full)
                continue

        # 3. Fallback na linha quando há texto solto/categoria da outra coluna após o valor
        for m in matches_multi:
            it = _limpar_e_montar_item_fatura(*m.groups())
            if it:
                resultados.append(it)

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
    texto_colunas_paginas: list[str] = []
    texto_tabelas: list[str] = []
    with _abrir_pdf_com_senha(io.BytesIO(raw_bytes), senha=senha) as pdf:
        for pagina in pdf.pages:
            t_pag = pagina.extract_text() or ""
            if t_pag:
                texto_paginas.append(t_pag)
            t_col = _extrair_texto_pagina_com_colunas(pagina)
            if t_col:
                texto_colunas_paginas.append(t_col)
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
    texto_colunas = "\n".join(texto_colunas_paginas)
    banco = detectar_banco_fatura_texto(texto_completo or texto_colunas, nome_arquivo=nome_arquivo)
    vencimento = extrair_vencimento_fatura_texto(texto_completo) or extrair_vencimento_fatura_texto(texto_colunas)
    total_fatura_detectado = extrair_total_fatura_texto(texto_completo) or extrair_total_fatura_texto(texto_colunas)

    # 1. Se for Santander, prioriza o parser Santander já homologado (com ajuste de encargos/IOF)
    if banco == "Cartão Santander":
        itens_sant = extrair_dados_santander(io.BytesIO(raw_bytes), senha=senha)
        if itens_sant:
            venc_sant = extrair_vencimento_santander(io.BytesIO(raw_bytes), senha=senha) or vencimento
            return {
                "banco_detectado": banco,
                "vencimento": venc_sant,
                "total_fatura_detectado": total_fatura_detectado,
                "lancamentos": itens_sant,
                "metodo": "santander_dedicado",
            }

    # 2. Compara as 3 extrações determinísticas (colunas geométricas, texto corrido e tabelas)
    # e escolhe automaticamente a mais completa (crucial para PDFs de 2 colunas como Itaú/Bradesco/BB)
    candidatos = [
        ("universal_colunas", extrair_lancamentos_texto_fatura_universal(texto_colunas)),
        ("universal_texto", extrair_lancamentos_texto_fatura_universal(texto_completo)),
        ("universal_tabelas", extrair_lancamentos_texto_fatura_universal("\n".join(texto_tabelas)) if texto_tabelas else []),
    ]
    melhor_metodo, melhores_itens = max(candidatos, key=lambda par: len(par[1]))

    if melhores_itens:
        return {
            "banco_detectado": banco,
            "vencimento": vencimento,
            "total_fatura_detectado": total_fatura_detectado,
            "lancamentos": melhores_itens,
            "metodo": melhor_metodo,
        }

    # 3. Fallback opcional por IA (Gemini 2.5 Flash) se configurado e parsers determinísticos retornarem vazio
    base_ia = texto_colunas or texto_completo
    if api_key_gemini and base_ia.strip():
        itens_ia = _extrair_fatura_fallback_gemini(base_ia, api_key=api_key_gemini)
        if itens_ia:
            return {
                "banco_detectado": banco,
                "vencimento": vencimento,
                "total_fatura_detectado": total_fatura_detectado,
                "lancamentos": itens_ia,
                "metodo": "gemini_ia",
            }

    return {
        "banco_detectado": banco,
        "vencimento": vencimento,
        "total_fatura_detectado": total_fatura_detectado,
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
