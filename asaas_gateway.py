"""
Integração oficial com o Gateway de Pagamentos Asaas (API v3) para o EconomyContY.

Recursos:
- Suporte automático a Sandbox (testes gratuitos) e Produção (dinheiro real)
  com autodetecção pelo prefixo da chave ($aact_hmlg_ vs $aact_prod_).
- Criação/reaproveitamento de clientes (CPF/CNPJ validado).
- Geração de cobranças Pix instantâneas (QR Code Base64 + Copia e Cola).
- Geração de Assinatura Recorrente Mensal e Checkout Seguro Asaas (Cartão/Pix/Boleto).
- Consulta em tempo real do status de pagamento para liberação automática no Neon PostgreSQL.
- Nenhum dado de cartão trafega pelo aplicativo (checkout 100% hospedado no Asaas PCI-DSS).
"""

from datetime import date, timedelta
import os
import re
import requests

ASAAS_SANDBOX_URL = "https://api-sandbox.asaas.com/v3"
ASAAS_PROD_URL = "https://api.asaas.com/v3"

STATUS_PAGO_ASAAS = {"RECEIVED", "CONFIRMED", "RECEIVED_IN_CASH"}
STATUS_CANCELADO_ASAAS = {"REFUNDED", "REFUND_REQUESTED", "CHARGEBACK_REQUESTED", "CHARGEBACK_DISPUTE", "DELETED"}

PLANOS_CATALOGO = {
    "mensal": {
        "codigo": "mensal",
        "nome": "Plano App Mensal",
        "nome_curto": "Mensal",
        "validade_dias": 30,
        "recorrente": True,
        "chave_preco": "preco_mensal",
        "valor_padrao": 24.90,
        "descricao_fatura": "EconomyContY - Assinatura Mensal",
    },
    "anual": {
        "codigo": "anual",
        "nome": "Plano App Anual",
        "nome_curto": "Anual",
        "validade_dias": 365,
        "recorrente": False,
        "chave_preco": "preco_anual_por",
        "valor_padrao": 97.00,
        "descricao_fatura": "EconomyContY - Plano Anual (12 meses)",
    },
    "vip": {
        "codigo": "vip",
        "nome": "Plano VIP + Consultoria & IRPF",
        "nome_curto": "VIP + Consultoria",
        "validade_dias": 365,
        "recorrente": False,
        "chave_preco": "preco_vip_por",
        "valor_padrao": 297.00,
        "descricao_fatura": "EconomyContY - Plano VIP Anual + Consultoria & IRPF",
    },
}


def parse_valor_brl(texto_preco, padrao: float = 0.0) -> float:
    """Converte strings como 'R$ 97,00' ou '1.297,50' para float."""
    if isinstance(texto_preco, (int, float)):
        return round(float(texto_preco), 2)
    bruto = str(texto_preco or "").strip()
    if not bruto:
        return round(float(padrao), 2)
    limpo = re.sub(r"[^0-9,\.]", "", bruto)
    if not limpo:
        return round(float(padrao), 2)
    if "," in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    try:
        val = float(limpo)
        return round(val, 2) if val > 0 else round(float(padrao), 2)
    except ValueError:
        return round(float(padrao), 2)


def apenas_digitos(texto: str) -> str:
    return "".join(ch for ch in str(texto or "") if ch.isdigit())


def validar_cpf_cnpj(valor: str) -> tuple[bool, str]:
    """Valida CPF (11 dígitos) ou CNPJ (14 dígitos) com dígitos verificadores oficiais."""
    dig = apenas_digitos(valor)
    if len(dig) == 11:
        if dig == dig[0] * 11:
            return False, ""
        soma1 = sum(int(dig[i]) * (10 - i) for i in range(9))
        d1 = (soma1 * 10) % 11
        d1 = 0 if d1 == 10 else d1
        soma2 = sum(int(dig[i]) * (11 - i) for i in range(10))
        d2 = (soma2 * 10) % 11
        d2 = 0 if d2 == 10 else d2
        if int(dig[9]) == d1 and int(dig[10]) == d2:
            return True, dig
        return False, ""
    if len(dig) == 14:
        if dig == dig[0] * 14:
            return False, ""
        pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        pesos2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        r1 = sum(int(dig[i]) * pesos1[i] for i in range(12)) % 11
        d1 = 0 if r1 < 2 else 11 - r1
        r2 = sum(int(dig[i]) * pesos2[i] for i in range(13)) % 11
        d2 = 0 if r2 < 2 else 11 - r2
        if int(dig[12]) == d1 and int(dig[13]) == d2:
            return True, dig
        return False, ""
    return False, ""


def detectar_ambiente_por_chave(api_key: str, env_fallback: str = "sandbox") -> str:
    """Detecta automaticamente se a chave Asaas é de Sandbox ou Produção."""
    chave = str(api_key or "").strip()
    if "aact_prod_" in chave:
        return "production"
    if "aact_hmlg_" in chave or "aact_YTU5" in chave:
        return "sandbox"
    env_norm = str(env_fallback or "sandbox").strip().lower()
    return "production" if env_norm in ("prod", "production", "producao", "produção") else "sandbox"


def obter_config_asaas(cfg_comercial: dict | None = None) -> dict:
    """
    Obtém configuração ativa do Asaas seguindo a ordem de segurança:
    1. Variável de ambiente (ASAAS_API_KEY / ASAAS_ENV)
    2. Streamlit Secrets (st.secrets["ASAAS_API_KEY"])
    3. Tabela config_comercial no banco (Neon/SQLite)
    """
    api_key = (os.environ.get("ASAAS_API_KEY") or "").strip()
    env_cfg = (os.environ.get("ASAAS_ENV") or "").strip()
    origem = "env" if api_key else ""

    if not api_key:
        try:
            import streamlit as st
            if "ASAAS_API_KEY" in st.secrets:
                api_key = str(st.secrets["ASAAS_API_KEY"]).strip()
                origem = "secrets"
            if not env_cfg and "ASAAS_ENV" in st.secrets:
                env_cfg = str(st.secrets["ASAAS_ENV"]).strip()
        except Exception:
            pass

    if not api_key:
        if cfg_comercial is None:
            try:
                import database as _db_as
                cfg_comercial = _db_as.obter_config_comercial()
            except Exception:
                cfg_comercial = {}
        api_key = str((cfg_comercial or {}).get("asaas_api_key", "")).strip()
        if api_key:
            origem = "banco"
        if not env_cfg:
            env_cfg = str((cfg_comercial or {}).get("asaas_env", "sandbox")).strip()

    env_final = detectar_ambiente_por_chave(api_key, env_cfg or "sandbox")
    base_url = ASAAS_PROD_URL if env_final == "production" else ASAAS_SANDBOX_URL
    return {
        "configurado": bool(api_key),
        "api_key": api_key,
        "env": env_final,
        "base_url": base_url,
        "origem": origem or "nao_configurado",
    }


def asaas_configurado(cfg_comercial: dict | None = None) -> bool:
    return obter_config_asaas(cfg_comercial)["configurado"]


def _extrair_erro_asaas(resp) -> str:
    try:
        data = resp.json()
        if isinstance(data, dict) and data.get("errors"):
            msgs = [e.get("description") or e.get("code") or str(e) for e in data["errors"]]
            return " | ".join(msgs)
        if isinstance(data, dict) and data.get("message"):
            return str(data["message"])
    except Exception:
        pass
    return f"HTTP {getattr(resp, 'status_code', '?')} ao comunicar com o Asaas."


def _request_asaas(
    method: str,
    path: str,
    api_key: str | None = None,
    env: str | None = None,
    json_body: dict | None = None,
    params: dict | None = None,
    timeout: int = 15,
) -> tuple[bool, dict | list | None, str]:
    cfg = obter_config_asaas()
    chave = (api_key or cfg["api_key"]).strip()
    if not chave:
        return False, None, "Chave API do Asaas (ASAAS_API_KEY) não está configurada."
    ambiente = detectar_ambiente_por_chave(chave, env or cfg["env"])
    base_url = ASAAS_PROD_URL if ambiente == "production" else ASAAS_SANDBOX_URL
    url = f"{base_url}/{path.lstrip('/')}"
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "access_token": chave,
        "User-Agent": "EconomyContY-App/1.0",
    }
    try:
        resp = requests.request(
            method=method.upper(),
            url=url,
            headers=headers,
            json=json_body,
            params=params,
            timeout=timeout,
        )
        if 200 <= resp.status_code < 300:
            return True, resp.json() if resp.content else {}, ""
        return False, None, _extrair_erro_asaas(resp)
    except requests.Timeout:
        return False, None, "Tempo limite esgotado ao conectar com o Asaas. Tente novamente em instantes."
    except requests.RequestException as exc:
        return False, None, f"Erro de conexão com o Asaas: {exc}"


def testar_conexao_asaas(api_key: str | None = None, env: str | None = None) -> tuple[bool, str, dict]:
    """Valida a chave API no Asaas consultando os dados comerciais e saldo da conta."""
    ok, dados, erro = _request_asaas("GET", "/myAccount/commercialInfo", api_key=api_key, env=env, timeout=12)
    if not ok:
        # Fallback para /finance/balance caso o perfil de chave não tenha permissão em commercialInfo
        ok_b, dados_b, erro_b = _request_asaas("GET", "/finance/balance", api_key=api_key, env=env, timeout=12)
        if not ok_b:
            return False, f"Falha ao autenticar no Asaas: {erro or erro_b}", {}
        cfg_eff = obter_config_asaas()
        amb_eff = detectar_ambiente_por_chave(api_key or cfg_eff["api_key"], env or cfg_eff["env"])
        return True, f"Conexão confirmada com o Asaas ({amb_eff.upper()})!", dados_b or {}

    cfg_eff = obter_config_asaas()
    amb_eff = detectar_ambiente_por_chave(api_key or cfg_eff["api_key"], env or cfg_eff["env"])
    nome_conta = (dados or {}).get("tradingName") or (dados or {}).get("name") or (dados or {}).get("companyName") or "Conta Asaas"
    return True, f"Conectado com sucesso à conta '{nome_conta}' no Asaas ({amb_eff.upper()})!", dados or {}


def garantir_cliente_asaas(
    nome: str,
    cpf_cnpj: str,
    email: str = "",
    telefone: str = "",
    external_reference: str = "",
) -> tuple[bool, str, str]:
    """Busca cliente existente por CPF/CNPJ no Asaas ou cria um novo. Retorna (ok, customer_id, erro)."""
    valido, doc_limpo = validar_cpf_cnpj(cpf_cnpj)
    if not valido:
        return False, "", "CPF ou CNPJ inválido. Confira os números digitados."

    ok_q, res_q, erro_q = _request_asaas("GET", "/customers", params={"cpfCnpj": doc_limpo, "limit": 1})
    if ok_q and isinstance(res_q, dict):
        lista = res_q.get("data") or []
        if lista and lista[0].get("id"):
            return True, str(lista[0]["id"]), ""

    payload = {
        "name": str(nome or "Cliente EconomyContY").strip(),
        "cpfCnpj": doc_limpo,
        "notificationDisabled": False,
    }
    if email and "@" in email:
        payload["email"] = email.strip().lower()
    tel_limpo = apenas_digitos(telefone)
    if len(tel_limpo) >= 10:
        payload["mobilePhone"] = tel_limpo
    if external_reference:
        payload["externalReference"] = str(external_reference)

    ok_c, res_c, erro_c = _request_asaas("POST", "/customers", json_body=payload)
    if not ok_c or not isinstance(res_c, dict) or not res_c.get("id"):
        return False, "", erro_c or erro_q or "Não foi possível cadastrar o cliente no Asaas."
    return True, str(res_c["id"]), ""


def criar_cobranca_plano_asaas(
    customer_id: str,
    plano_codigo: str,
    valor: float,
    billing_type: str = "PIX",
    external_reference: str = "",
    parcelas_cartao: int = 1,
) -> tuple[bool, dict, str]:
    """
    Cria cobrança Pix (com QR Code), Checkout Seguro (Cartão/Pix) ou Assinatura Mensal no Asaas.
    `billing_type`: 'PIX', 'UNDEFINED' (Cartão/Pix no checkout Asaas) ou 'SUBSCRIPTION' (Recorrente Mensal).
    """
    plano_info = PLANOS_CATALOGO.get(plano_codigo)
    if not plano_info:
        return False, {}, f"Plano desconhecido: {plano_codigo}"

    valor_f = round(float(valor), 2)
    if valor_f < 5.0:
        return False, {}, "O valor mínimo permitido pelo Asaas é R$ 5,00."

    hoje = date.today()
    venc_str = (hoje + timedelta(days=2)).strftime("%Y-%m-%d")
    ext_ref = str(external_reference or f"economyconty:{plano_codigo}")

    # 1. Assinatura Recorrente Mensal
    if billing_type == "SUBSCRIPTION" or (plano_codigo == "mensal" and billing_type == "CREDIT_CARD"):
        payload_sub = {
            "customer": customer_id,
            "billingType": "UNDEFINED",
            "value": valor_f,
            "nextDueDate": hoje.strftime("%Y-%m-%d"),
            "cycle": "MONTHLY",
            "description": plano_info["descricao_fatura"],
            "externalReference": ext_ref,
        }
        ok_s, res_s, err_s = _request_asaas("POST", "/subscriptions", json_body=payload_sub)
        if not ok_s or not isinstance(res_s, dict) or not res_s.get("id"):
            return False, {}, err_s or "Erro ao criar assinatura mensal no Asaas."

        sub_id = str(res_s["id"])
        # Busca a primeira cobrança da assinatura para obter payment_id e invoiceUrl
        ok_p, res_p, err_p = _request_asaas("GET", f"/subscriptions/{sub_id}/payments", params={"limit": 1})
        if not ok_p or not isinstance(res_p, dict) or not (res_p.get("data") or []):
            return False, {}, err_p or "Assinatura criada, mas a primeira cobrança ainda não foi gerada."

        prim = res_p["data"][0]
        pay_id = str(prim["id"])
        return True, {
            "payment_id": pay_id,
            "subscription_id": sub_id,
            "status": str(prim.get("status", "PENDING")).upper(),
            "invoice_url": str(prim.get("invoiceUrl") or ""),
            "pix_payload": "",
            "pix_encoded_image": "",
            "pix_expiration": "",
            "due_date": str(prim.get("dueDate") or hoje.strftime("%Y-%m-%d")),
            "billing_type": "SUBSCRIPTION",
            "valor": valor_f,
        }, ""

    # 2. Cobrança Avulsa / Parcelada (PIX ou Checkout UNDEFINED)
    bt_asaas = "PIX" if billing_type == "PIX" else "UNDEFINED"
    payload_pay = {
        "customer": customer_id,
        "billingType": bt_asaas,
        "value": valor_f,
        "dueDate": venc_str,
        "description": plano_info["descricao_fatura"],
        "externalReference": ext_ref,
    }
    if bt_asaas == "UNDEFINED" and int(parcelas_cartao or 1) > 1:
        qtd_p = min(max(int(parcelas_cartao), 2), 12)
        payload_pay["installmentCount"] = qtd_p
        payload_pay["totalValue"] = valor_f

    ok_pay, res_pay, err_pay = _request_asaas("POST", "/payments", json_body=payload_pay)
    if not ok_pay or not isinstance(res_pay, dict) or not res_pay.get("id"):
        return False, {}, err_pay or "Erro ao criar cobrança no Asaas."

    pay_id = str(res_pay["id"])
    pix_payload = ""
    pix_img = ""
    pix_exp = ""
    if bt_asaas == "PIX":
        ok_qr, res_qr, _ = _request_asaas("GET", f"/payments/{pay_id}/pixQrCode")
        if ok_qr and isinstance(res_qr, dict):
            pix_payload = str(res_qr.get("payload") or "")
            pix_img = str(res_qr.get("encodedImage") or "")
            pix_exp = str(res_qr.get("expirationDate") or "")

    return True, {
        "payment_id": pay_id,
        "subscription_id": "",
        "status": str(res_pay.get("status", "PENDING")).upper(),
        "invoice_url": str(res_pay.get("invoiceUrl") or ""),
        "pix_payload": pix_payload,
        "pix_encoded_image": pix_img,
        "pix_expiration": pix_exp,
        "due_date": str(res_pay.get("dueDate") or venc_str),
        "billing_type": bt_asaas,
        "valor": valor_f,
    }, ""


def consultar_status_pagamento_asaas(payment_id: str, timeout: int = 10) -> tuple[bool, dict, str]:
    """Consulta status atualizado de uma cobrança no Asaas."""
    if not payment_id:
        return False, {}, "ID da cobrança ausente."
    ok, res, err = _request_asaas("GET", f"/payments/{str(payment_id).strip()}", timeout=timeout)
    if not ok or not isinstance(res, dict):
        return False, {}, err or "Não foi possível consultar o pagamento no Asaas."
    status = str(res.get("status") or "PENDING").upper()
    pago_em = str(res.get("paymentDate") or res.get("confirmedDate") or res.get("clientPaymentDate") or "")
    return True, {
        "payment_id": str(res.get("id") or payment_id),
        "status": status,
        "aprovado": status in STATUS_PAGO_ASAAS,
        "cancelado": status in STATUS_CANCELADO_ASAAS,
        "pago_em": pago_em,
        "invoice_url": str(res.get("invoiceUrl") or ""),
        "valor": float(res.get("value") or 0.0),
    }, ""


def consultar_pagamentos_assinatura_asaas(subscription_id: str, timeout: int = 8) -> tuple[bool, list, str]:
    """Lista as cobranças mais recentes de uma assinatura mensal no Asaas (para renovação automática)."""
    if not subscription_id:
        return False, [], "ID da assinatura ausente."
    ok, res, err = _request_asaas(
        "GET",
        f"/subscriptions/{str(subscription_id).strip()}/payments",
        params={"limit": 5},
        timeout=timeout,
    )
    if not ok or not isinstance(res, dict):
        return False, [], err or "Não foi possível consultar a assinatura no Asaas."
    return True, list(res.get("data") or []), ""
