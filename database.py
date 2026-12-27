import os
import time
import pandas as pd
import numpy as np
from datetime import datetime, date
import io
import re
from db_engine import (
    connect as db_connect,
    read_sql_df,
    DBIntegrityError,
    DBOperationalError,
    get_db_target_key,
)

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "financas_comercial.db")
_MAIN_DB_READY_KEY = None
_ANOT_DB_READY_KEY = None
_CFG_COMERCIAL_CACHE = {"key": None, "ts": 0.0, "data": None}

SUBCATEGORIA_SEM_CLASSIFICACAO = "💳 Pagamento de Fatura (Sem Classificação)"
CATEGORIA_SEM_CLASSIFICACAO = "Sem Classificação (Fatura Cartão)"

SUBCATEGORIAS_DESPESAS = [
    "🍽️ Alimentação & Delivery",
    "🛒 Supermercado & Feira",
    "🏠 Moradia & Contas",
    "🚗 Transporte & Combustível",
    "💊 Saúde & Farmácia",
    "🎓 Educação & Cursos",
    "🎉 Lazer & Entretenimento",
    "🛍️ Compras & Vestuário",
    "💅 Beleza & Cuidados Pessoais",
    "📱 Assinaturas & Serviços",
    "✈️ Viagens & Hospedagem",
    "🐾 Pets",
    "🏛️ Impostos & Taxas",
    "📈 Aportes & Patrimônio",
    SUBCATEGORIA_SEM_CLASSIFICACAO,
    "📋 Outros"
]

SUBCATEGORIAS_RECEITAS = [
    "💼 Salário / Pró-Labore",
    "🏛️ Benefício / INSS",
    "📈 Rendimentos & Dividendos",
    "🔄 Resgate de Aplicação",
    "💡 Renda Extra / Freelance",
    "↩️ Estorno / Reembolso",
    "📋 Outras Entradas"
]

TODAS_SUBCATEGORIAS = SUBCATEGORIAS_DESPESAS + [s for s in SUBCATEGORIAS_RECEITAS if s not in SUBCATEGORIAS_DESPESAS]

MAPA_SUBCATEGORIA_503020 = {
    "🍽️ Alimentação & Delivery": "Desejo (30%)",
    "🛒 Supermercado & Feira": "Necessidade (50%)",
    "🏠 Moradia & Contas": "Necessidade (50%)",
    "🚗 Transporte & Combustível": "Necessidade (50%)",
    "💊 Saúde & Farmácia": "Necessidade (50%)",
    "🎓 Educação & Cursos": "Necessidade (50%)",
    "🎉 Lazer & Entretenimento": "Desejo (30%)",
    "🛍️ Compras & Vestuário": "Desejo (30%)",
    "💅 Beleza & Cuidados Pessoais": "Desejo (30%)",
    "📱 Assinaturas & Serviços": "Desejo (30%)",
    "✈️ Viagens & Hospedagem": "Desejo (30%)",
    "🐾 Pets": "Necessidade (50%)",
    "🏛️ Impostos & Taxas": "Necessidade (50%)",
    "📈 Aportes & Patrimônio": "Investimento (20%)",
    SUBCATEGORIA_SEM_CLASSIFICACAO: CATEGORIA_SEM_CLASSIFICACAO,
    "📋 Outros": "Desejo (30%)",
    "💼 Salário / Pró-Labore": "Renda (Não se aplica)",
    "🏛️ Benefício / INSS": "Renda (Não se aplica)",
    "📈 Rendimentos & Dividendos": "Renda (Não se aplica)",
    "🔄 Resgate de Aplicação": "Investimento (20%)",
    "💡 Renda Extra / Freelance": "Renda (Não se aplica)",
    "↩️ Estorno / Reembolso": "Renda (Não se aplica)",
    "📋 Outras Entradas": "Renda (Não se aplica)"
}


def eh_pagamento_fatura_cartao(descricao) -> bool:
    """Identifica lançamentos de pagamento consolidado de fatura de cartão na conta corrente."""
    d = str(descricao or "").upper()
    padroes = [
        "FATURA PAGA",
        "PAGAMENTO DE FATURA",
        "PAGAMENTO FATURA",
        "PGTO FATURA",
        "PAG FATURA",
        "DEBITO AUT FATURA",
        "DÉBITO AUT FATURA",
        "INT PAG TIT BANCO 033",
        "PAG BOLETO SANTANDER",
        "CARTAO SANTANDER",
        "CARTÃO SANTANDER",
        "ITAU BLACK",
        "ITAÚ BLACK",
        "ITAU UNICLAS",
        "ITAÚ UNICLAS",
    ]
    return any(p in d for p in padroes)


def inferir_subcategoria_icone(descricao, tipo="Despesa", categoria_503020=""):
    d = str(descricao or "").upper()
    t = str(tipo or "Despesa")
    c = str(categoria_503020 or "")

    if c == CATEGORIA_SEM_CLASSIFICACAO or (t == "Despesa" and eh_pagamento_fatura_cartao(d)):
        return SUBCATEGORIA_SEM_CLASSIFICACAO

    if t in ["Receita", "Outras Receitas", "Resgate de Investimento", "Informativo"]:
        if t == "Resgate de Investimento" or any(k in d for k in ["RESGATE", "CDB", "TESOURO"]):
            return "🔄 Resgate de Aplicação"
        if any(k in d for k in ["INSS", "BENEFICIO", "BENEFÍCIO", "APOSENTADORIA"]):
            return "🏛️ Benefício / INSS"
        if any(k in d for k in ["SALARIO", "SALÁRIO", "PRO-LABORE", "PRÓ-LABORE", "CAIXA SEGURADORA", "EMANUELA"]):
            return "💼 Salário / Pró-Labore"
        if any(k in d for k in ["ESTORNO", "CANCELAMENTO", "REEMBOLSO"]):
            return "↩️ Estorno / Reembolso"
        if any(k in d for k in ["DIVIDENDO", "RENDIMENTO", "JUROS", "FII"]):
            return "📈 Rendimentos & Dividendos"
        return "💡 Renda Extra / Freelance" if t == "Outras Receitas" else "💼 Salário / Pró-Labore"

    if any(k in d for k in ["SUPERMERCADO", "ATACAD", "MERCADO", "COMPRA CARNE", "ASSAI", "CARREFOUR", "PAO DE ACUCAR", "FEIRA", "HORTIFRUTI"]):
        return "🛒 Supermercado & Feira"
    if any(k in d for k in ["IFOOD", "RESTAURANTE", "PADARIA", "PANIF", "LANCHE", "BURGER", "PIZZA", "CHURR", "SORVE", "BACIO", "CAFE", "CAFÉ", "BAR ", "OUTBACK", "COCO BAMBU", "ALIMENTACAO"]):
        return "🍽️ Alimentação & Delivery"
    if any(k in d for k in ["EQUATORIAL", "ENERGIA", "LUZ", "SANEAGO", "AGUA", "ÁGUA", "GUA", "HABITACAO", "HABITAÇÃO", "CAIXA - HAB", "GCI CAIXA", "CONDOMINIO", "CONDOMÍNIO", "ALUGUEL", "FAXINA", "DANIELA", "INTERNET", "DLS NET", "VERO", "VIVO", "CLARO", "TIM", "MORADIA"]):
        return "🏠 Moradia & Contas"
    if any(k in d for k in ["UBER", "99", "GASOLINA", "ABASTECE", "COMBUSTIVEL", "COMBUSTÍVEL", "POSTO", "ESTACIONAMENTO", "PEDAGIO", "PEDÁGIO", "BANCO GM", "MONTANA", "FINANCIAMENTO", "OFICINA", "PNEU", "YOUSE", "SEGURO AUTO", "TRANSPORTE"]):
        return "🚗 Transporte & Combustível"
    if any(k in d for k in ["PSIQUIATRA", "MEDIC", "MÉDIC", "MDIC", "CONSULTA", "EXAME", "HOSPITAL", "CLINICA", "CLÍNICA", "DROGA", "FARMACIA", "FARMÁCIA", "DROGASIL", "RAIA", "PAGUE MENOS", "UNIMED", "ODONTO", "DENTISTA", "SAUDE", "SAÚDE"]):
        return "💊 Saúde & Farmácia"
    if any(k in d for k in ["ESCOLA", "ALANNA", "FACULDADE", "CURSO", "EBPOS", "POS GRADU", "PÓS GRADU", "EDITORA", "LIVRO", "COLEGIO", "COLÉGIO", "EDUCACAO", "EDUCAÇÃO"]):
        return "🎓 Educação & Cursos"
    if any(k in d for k in ["APLICACAO", "APLICAÇÃO", "CDB", "LOTE", "URBANISMO", "G10", "COFRINHO", "TESOURO", "POUPAN", "INVESTIMENTO"]) or c == "Investimento (20%)":
        return "📈 Aportes & Patrimônio"
    if any(k in d for k in ["IPTU", "IPVA", "DETRAN", "SEFAZ", "DARF", "DAR ", "DAS MEI", "RECEITA FED", "MULTA", "DNIT", "CRC", "CONSELHO", "IMPOSTO", "TAXA"]):
        return "🏛️ Impostos & Taxas"
    if any(k in d for k in ["HOTEL", "VIAGEM", "PASSAGEM", "LATAM", "AZUL", "GOL", "AIRBNB", "BOOKING", "DECOLAR"]):
        return "✈️ Viagens & Hospedagem"
    if any(k in d for k in ["PET", "VET", "RACAO", "RAÇÃO", "COBASI", "PETZ"]):
        return "🐾 Pets"
    if any(k in d for k in ["SALAO", "SALÃO", "BELEZA", "ESTETICA", "ESTÉTICA", "CABELO", "MANICURE", "BARBEARIA", "PERFUME", "BOTICARIO", "NATURA", "SEPHORA"]):
        return "💅 Beleza & Cuidados Pessoais"
    if any(k in d for k in ["NETFLIX", "SPOTIFY", "MICROSOFT", "GOOGLE", "APPLE", "PRIME", "DISNEY", "HBO", "YOUTUBE", "CHATGPT", "OPENAI", "ASSINATURA", "CLOUD"]):
        return "📱 Assinaturas & Serviços"
    if any(k in d for k in ["RENNER", "RIACHUELO", "CEA", "ZARA", "SHOP", "SHPP", "SHOPEE", "AMAZON", "MERCADO LIVRE", "MAGALU", "ALIEXPRESS", "SHEIN", "MODA", "VESTUARIO", "CALCADO", "CALÇADO", "ROUPA", "LOJA"]):
        return "🛍️ Compras & Vestuário"
    if any(k in d for k in ["CINEMA", "PARK", "SHOW", "INGRESSO", "TEATRO", "LAZER", "CLUBE", "FESTA", "JOGO", "STEAM"]):
        return "🎉 Lazer & Entretenimento"

    if c == "Necessidade (50%)":
        return "🏠 Moradia & Contas"
    elif c == "Investimento (20%)":
        return "📈 Aportes & Patrimônio"
    return "📋 Outros"

def init_db(force: bool = False):
    global _MAIN_DB_READY_KEY
    target_key = get_db_target_key(DB_NAME)
    if not force and _MAIN_DB_READY_KEY == target_key:
        return

    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    
    # Tabela de Lançamentos Multi-usuário
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lancamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            data_vencimento TEXT NOT NULL,
            categoria TEXT DEFAULT 'Geral',
            subcategoria TEXT DEFAULT '📋 Outros',
            conta TEXT DEFAULT 'Conta Principal',
            status TEXT DEFAULT 'Realizado',
            protocolo TEXT,
            data_pagamento TEXT,
            tributavel INTEGER DEFAULT 0,
            dedutivel INTEGER DEFAULT 0,
            origem TEXT DEFAULT 'Manual'
        )
    ''')
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_lancamentos_user ON lancamentos(user_id, data_vencimento)")
    
    # Adicionar colunas se não existirem (inspeciona schema antes para nunca abortar transação PostgreSQL)
    cursor.execute("PRAGMA table_info(lancamentos)")
    cols_lanc = {col[1] for col in cursor.fetchall()}
    for col, col_def in [
        ('protocolo', 'TEXT'),
        ('data_pagamento', 'TEXT'),
        ('tributavel', 'INTEGER DEFAULT 0'),
        ('dedutivel', 'INTEGER DEFAULT 0'),
        ('origem', "TEXT DEFAULT 'Manual'"),
        ('subcategoria', "TEXT DEFAULT '📋 Outros'")
    ]:
        if col not in cols_lanc:
            cursor.execute(f"ALTER TABLE lancamentos ADD COLUMN {col} {col_def}")

    # Tabela de Metas/Tetos por Categoria por usuário
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metas_categorias (
            user_id INTEGER NOT NULL,
            subcategoria TEXT NOT NULL,
            limite_mensal REAL NOT NULL,
            PRIMARY KEY (user_id, subcategoria)
        )
    ''')
            
    # Tabela de Patrimônio / Ativos por usuário
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patrimonio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ativo TEXT NOT NULL,
            saldo REAL NOT NULL DEFAULT 0.0,
            data_atualizacao TEXT NOT NULL,
            UNIQUE(user_id, ativo)
        )
    ''')
    
    # Tabela de Histórico de Patrimônio por usuário (Evolução no Tempo)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historico_patrimonio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            data_registro TEXT NOT NULL,
            total REAL NOT NULL,
            UNIQUE(user_id, data_registro)
        )
    ''')
    
    # Tabela de Saldo Inicial por Banco/Ano por usuário
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS saldo_inicial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            banco TEXT NOT NULL,
            ano INTEGER NOT NULL,
            valor REAL NOT NULL,
            UNIQUE(user_id, banco, ano)
        )
    ''')

    # Tabela de Sonhos & Caixinhas (Planejamento Futuro vinculado ao Patrimônio por usuário)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sonhos_metas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            titulo TEXT NOT NULL,
            icone TEXT NOT NULL DEFAULT '🎯',
            valor_alvo REAL NOT NULL,
            valor_atual REAL NOT NULL DEFAULT 0.0,
            ativo_vinculado TEXT,
            aporte_mensal_planejado REAL NOT NULL DEFAULT 0.0,
            data_limite TEXT,
            data_criacao TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()
    _MAIN_DB_READY_KEY = target_key

# ----------------- LANÇAMENTOS -----------------

def adicionar_lancamento(user_id, tipo, descricao, valor, data_vencimento, categoria="Geral", conta="Conta Principal", status="Realizado", dedutivel=0, tributavel=0, origem="Manual", protocolo=None, data_pagamento=None, subcategoria=None, **kwargs):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    if 'categoria_503020' in kwargs and (categoria == "Geral" or not categoria):
        categoria = kwargs['categoria_503020']
    if 'banco' in kwargs and (conta == "Conta Principal" or not conta):
        conta = kwargs['banco']
    if tipo == "Despesa" and eh_pagamento_fatura_cartao(descricao):
        categoria = CATEGORIA_SEM_CLASSIFICACAO
        subcategoria = SUBCATEGORIA_SEM_CLASSIFICACAO
    elif not subcategoria:
        subcategoria = inferir_subcategoria_icone(descricao, tipo, categoria)
    cursor.execute('''
        INSERT INTO lancamentos (
            user_id, tipo, descricao, valor, data_vencimento, 
            categoria, subcategoria, conta, status, dedutivel, tributavel, origem, protocolo, data_pagamento
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, tipo, descricao.strip(), abs(float(valor)), str(data_vencimento), categoria, subcategoria, conta, status, dedutivel, tributavel, origem, protocolo, data_pagamento))
    novo_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return novo_id

def inserir_lancamento(user_id, tipo, descricao, valor, data_vencimento, categoria="Geral", conta="Conta Principal", status="Realizado", protocolo=None, data_pagamento=None, tributavel=0, dedutivel=0, subcategoria=None, **kwargs):
    if 'categoria_503020' in kwargs and (categoria == "Geral" or not categoria):
        categoria = kwargs['categoria_503020']
    if 'banco' in kwargs and (conta == "Conta Principal" or not conta):
        conta = kwargs['banco']
    return adicionar_lancamento(user_id, tipo, descricao, valor, data_vencimento, categoria=categoria, conta=conta, status=status, protocolo=protocolo, data_pagamento=data_pagamento, tributavel=tributavel, dedutivel=dedutivel, subcategoria=subcategoria, origem="Manual")

def excluir_lancamento(user_id, lancamento_id):
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM lancamentos WHERE id = ? AND user_id = ?", (lancamento_id, user_id))
    linhas = cursor.rowcount
    conn.commit()
    conn.close()
    return linhas > 0

def excluir_lancamento_protocolo(user_id, protocolo):
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM lancamentos WHERE protocolo = ? AND user_id = ?", (protocolo, user_id))
    linhas = cursor.rowcount
    conn.commit()
    conn.close()
    return linhas > 0

def excluir_lancamentos_multiplos(user_id, lista_ids):
    if not lista_ids:
        return 0
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    placeholders = ','.join(['?'] * len(lista_ids))
    params = [user_id] + list(lista_ids)
    cursor.execute(f"DELETE FROM lancamentos WHERE user_id = ? AND id IN ({placeholders})", params)
    linhas = cursor.rowcount
    conn.commit()
    conn.close()
    return linhas

def atualizar_categoria_lancamento(user_id, id_lancamento, nova_categoria, nova_subcategoria=None, novo_tipo=None, nova_data_pagamento=None):
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    if novo_tipo and nova_subcategoria:
        cursor.execute("UPDATE lancamentos SET tipo = ?, categoria = ?, subcategoria = ? WHERE id = ? AND user_id = ?", (novo_tipo, nova_categoria, nova_subcategoria, id_lancamento, user_id))
    elif nova_subcategoria:
        cursor.execute("UPDATE lancamentos SET categoria = ?, subcategoria = ? WHERE id = ? AND user_id = ?", (nova_categoria, nova_subcategoria, id_lancamento, user_id))
    else:
        cursor.execute("UPDATE lancamentos SET categoria = ? WHERE id = ? AND user_id = ?", (nova_categoria, id_lancamento, user_id))
    if nova_data_pagamento is not None:
        dt_str = nova_data_pagamento.strftime("%Y-%m-%d") if hasattr(nova_data_pagamento, "strftime") else str(nova_data_pagamento)
        cursor.execute("UPDATE lancamentos SET data_pagamento = ? WHERE id = ? AND user_id = ?", (dt_str, id_lancamento, user_id))
    conn.commit()
    conn.close()

def atualizar_data_pagamento_lancamento(user_id, id_lancamento, nova_data_pagamento):
    dt_str = nova_data_pagamento.strftime("%Y-%m-%d") if hasattr(nova_data_pagamento, "strftime") else str(nova_data_pagamento)
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE lancamentos SET data_pagamento = ? WHERE id = ? AND user_id = ?", (dt_str, int(id_lancamento), int(user_id)))
    conn.commit()
    conn.close()

def atualizar_categorias_lote(user_id, lista_alteracoes):
    """lista_alteracoes: tuplas de 6 (tipo, cat, sub, status, data_pagamento, id), 5, 3 ou 2 elementos."""
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    for item in lista_alteracoes:
        if len(item) == 6:
            novo_tp, nova_cat, nova_sub, novo_st, nova_dt_pgto, id_lanc = item
            if nova_dt_pgto:
                cursor.execute(
                    "UPDATE lancamentos SET tipo = ?, categoria = ?, subcategoria = ?, status = ?, data_pagamento = ? WHERE id = ? AND user_id = ?",
                    (novo_tp, nova_cat, nova_sub, novo_st, str(nova_dt_pgto), id_lanc, user_id)
                )
            else:
                cursor.execute(
                    "UPDATE lancamentos SET tipo = ?, categoria = ?, subcategoria = ?, status = ? WHERE id = ? AND user_id = ?",
                    (novo_tp, nova_cat, nova_sub, novo_st, id_lanc, user_id)
                )
        elif len(item) == 5:
            novo_tp, nova_cat, nova_sub, novo_st, id_lanc = item
            cursor.execute("UPDATE lancamentos SET tipo = ?, categoria = ?, subcategoria = ?, status = ? WHERE id = ? AND user_id = ?", (novo_tp, nova_cat, nova_sub, novo_st, id_lanc, user_id))
        elif len(item) == 3:
            nova_cat, nova_sub, id_lanc = item
            cursor.execute("UPDATE lancamentos SET categoria = ?, subcategoria = ? WHERE id = ? AND user_id = ?", (nova_cat, nova_sub, id_lanc, user_id))
        else:
            nova_cat, id_lanc = item
            cursor.execute("UPDATE lancamentos SET categoria = ? WHERE id = ? AND user_id = ?", (nova_cat, id_lanc, user_id))
    conn.commit()
    conn.close()

def converter_lote_natureza(user_id, protocolo, destino="Entradas"):
    if not protocolo:
        return 0
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, descricao FROM lancamentos WHERE user_id = ? AND protocolo = ?", (user_id, protocolo))
    rows = cursor.fetchall()
    for rid, desc in rows:
        du = str(desc).upper()
        if destino == "Entradas":
            if any(k in du for k in ["COR RESGATE TD.", "DI RESGATE CDB", "RESGATE CDB DI", "RESGATE"]):
                novo_tipo = "Resgate de Investimento"
                nova_cat = "Investimento (20%)"
                trib = 0
            elif any(k in du for k in ["PGTO INSS", "TED 104.0630.EMANUELA", "SALARIO", "SALÁRIO"]):
                novo_tipo = "Receita"
                nova_cat = "Renda (Não se aplica)"
                trib = 1 if "INSS" in du else 0
            else:
                novo_tipo = "Outras Receitas"
                nova_cat = "Renda (Não se aplica)"
                trib = 0
            nova_sub = inferir_subcategoria_icone(desc, novo_tipo, nova_cat)
            cursor.execute(
                "UPDATE lancamentos SET tipo = ?, categoria = ?, subcategoria = ?, tributavel = ?, dedutivel = 0 WHERE id = ? AND user_id = ?",
                (novo_tipo, nova_cat, nova_sub, trib, rid, user_id)
            )
        else:
            novo_tipo = "Despesa"
            nova_sub = inferir_subcategoria_icone(desc, "Despesa", "Necessidade (50%)")
            nova_cat = MAPA_SUBCATEGORIA_503020.get(nova_sub, "Necessidade (50%)")
            ded = 1 if nova_sub in ["💊 Saúde & Farmácia", "🎓 Educação & Cursos"] else 0
            cursor.execute(
                "UPDATE lancamentos SET tipo = ?, categoria = ?, subcategoria = ?, tributavel = 0, dedutivel = ? WHERE id = ? AND user_id = ?",
                (novo_tipo, nova_cat, nova_sub, ded, rid, user_id)
            )
    conn.commit()
    conn.close()
    return len(rows)

def atualizar_status_lote(user_id, lista_ids, novo_status="Pago"):
    if not lista_ids:
        return 0
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    placeholders = ','.join(['?'] * len(lista_ids))
    params = [novo_status, user_id] + [int(i) for i in lista_ids]
    cursor.execute(f"UPDATE lancamentos SET status = ? WHERE user_id = ? AND id IN ({placeholders})", params)
    linhas = cursor.rowcount
    conn.commit()
    conn.close()
    return linhas

def sincronizar_subcategorias_existentes():
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, descricao, tipo, categoria, subcategoria FROM lancamentos")
    rows = cursor.fetchall()
    atualizados = 0
    for r_id, desc, tipo, cat, subcat in rows:
        if not subcat or subcat in ['📋 Outros', 'Geral', 'Outros', '']:
            sug = inferir_subcategoria_icone(desc, tipo, cat)
            if sug != subcat:
                cursor.execute("UPDATE lancamentos SET subcategoria = ? WHERE id = ?", (sug, r_id))
                atualizados += 1
    conn.commit()
    conn.close()
    return atualizados

def listar_metas_categorias(user_id):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT subcategoria, limite_mensal FROM metas_categorias WHERE user_id = ?", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return {r[0]: float(r[1]) for r in rows}

def salvar_meta_categoria(user_id, subcategoria, limite_mensal):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    if float(limite_mensal) <= 0:
        cursor.execute("DELETE FROM metas_categorias WHERE user_id = ? AND subcategoria = ?", (user_id, subcategoria))
    else:
        cursor.execute('''
            INSERT INTO metas_categorias (user_id, subcategoria, limite_mensal)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, subcategoria) DO UPDATE SET limite_mensal = excluded.limite_mensal
        ''', (user_id, subcategoria, float(limite_mensal)))
    conn.commit()
    conn.close()

def carregar_lancamentos(user_id, ano=None, mes=None, categoria=None, tipo=None, conta=None):
    init_db()
    conn = db_connect(DB_NAME)
    
    query = "SELECT * FROM lancamentos WHERE user_id = ?"
    params = [user_id]
    
    if ano:
        query += " AND SUBSTR(data_vencimento, 1, 4) = ?"
        params.append(str(ano))
    if mes:
        mes_fmt = f"{int(mes):02d}"
        query += " AND SUBSTR(data_vencimento, 6, 2) = ?"
        params.append(mes_fmt)
    if categoria and categoria != "Todas":
        query += " AND categoria = ?"
        params.append(categoria)
    if tipo and tipo != "Todos":
        query += " AND tipo = ?"
        params.append(tipo)
    if conta and conta != "Todas":
        query += " AND conta = ?"
        params.append(conta)
        
    query += " ORDER BY data_vencimento DESC, id DESC"
    
    df = read_sql_df(query, conn, params=params)
    conn.close()
    if not df.empty:
        if 'categoria_503020' not in df.columns and 'categoria' in df.columns:
            df['categoria_503020'] = df['categoria']
        if 'banco' not in df.columns and 'conta' in df.columns:
            df['banco'] = df['conta']
        if 'subcategoria' not in df.columns:
            df['subcategoria'] = df.apply(lambda r: inferir_subcategoria_icone(r.get('descricao', ''), r.get('tipo', 'Despesa'), r.get('categoria_503020', '')), axis=1)
        else:
            df['subcategoria'] = df.apply(
                lambda r: inferir_subcategoria_icone(r.get('descricao', ''), r.get('tipo', 'Despesa'), r.get('categoria_503020', ''))
                if pd.isna(r.get('subcategoria')) or str(r.get('subcategoria')).strip() in ['', 'None', 'nan']
                else r.get('subcategoria'),
                axis=1
            )
    return df

def listar_lancamentos(user_id=None):
    init_db()
    conn = db_connect(DB_NAME)
    if user_id is not None:
        df = read_sql_df("SELECT * FROM lancamentos WHERE user_id = ? ORDER BY data_vencimento DESC, id DESC", conn, params=[user_id])
    else:
        df = read_sql_df("SELECT * FROM lancamentos ORDER BY data_vencimento DESC, id DESC", conn)
    conn.close()
    if not df.empty:
        if 'categoria_503020' not in df.columns and 'categoria' in df.columns:
            df['categoria_503020'] = df['categoria']
        if 'banco' not in df.columns and 'conta' in df.columns:
            df['banco'] = df['conta']
        if 'subcategoria' not in df.columns:
            df['subcategoria'] = df.apply(lambda r: inferir_subcategoria_icone(r.get('descricao', ''), r.get('tipo', 'Despesa'), r.get('categoria_503020', '')), axis=1)
        else:
            df['subcategoria'] = df.apply(
                lambda r: inferir_subcategoria_icone(r.get('descricao', ''), r.get('tipo', 'Despesa'), r.get('categoria_503020', ''))
                if pd.isna(r.get('subcategoria')) or str(r.get('subcategoria')).strip() in ['', 'None', 'nan']
                else r.get('subcategoria'),
                axis=1
            )
    return df

def obter_resumo_kpis(user_id, ano=None, mes=None):
    df = carregar_lancamentos(user_id, ano=ano, mes=mes)
    if df.empty:
        return {
            "total_receitas": 0.0,
            "total_despesas": 0.0,
            "saldo_liquido": 0.0,
            "taxa_poupanca": 0.0,
            "qtd_lancamentos": 0
        }
        
    receitas = df[df["tipo"] == "Receita"]["valor"].sum()
    despesas = df[df["tipo"] == "Despesa"]["valor"].sum()
    saldo = receitas - despesas
    taxa_poupanca = ((saldo / receitas) * 100) if receitas > 0 else 0.0
    
    return {
        "total_receitas": float(receitas),
        "total_despesas": float(despesas),
        "saldo_liquido": float(saldo),
        "taxa_poupanca": float(taxa_poupanca),
        "qtd_lancamentos": len(df)
    }

# ----------------- PATRIMÔNIO & ATIVOS -----------------

def zerar_patrimonio(user_id):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patrimonio WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM historico_patrimonio WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def listar_patrimonio(user_id):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    
    df = read_sql_df("SELECT * FROM patrimonio WHERE user_id = ? ORDER BY id ASC", conn, params=[user_id])
    conn.close()
    return df

def atualizar_patrimonio(user_id, ativo, novo_saldo, data_atualizacao=None):
    init_db()
    if data_atualizacao is None:
        data_atualizacao = datetime.now().strftime("%Y-%m-%d")
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE patrimonio 
        SET saldo = ?, data_atualizacao = ?
        WHERE user_id = ? AND ativo = ?
    ''', (float(novo_saldo), str(data_atualizacao), user_id, ativo))
    # Sincroniza automaticamente qualquer Sonho/Caixinha vinculado a este ativo
    cursor.execute('''
        UPDATE sonhos_metas
        SET valor_atual = ?
        WHERE user_id = ? AND ativo_vinculado = ?
    ''', (float(novo_saldo), user_id, ativo))
    conn.commit()
    conn.close()

def adicionar_ativo(user_id, nome_ativo, saldo=0.0):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    hoje_str = datetime.now().strftime("%Y-%m-%d")
    try:
        cursor.execute('INSERT INTO patrimonio (user_id, ativo, saldo, data_atualizacao) VALUES (?, ?, ?, ?)', (user_id, nome_ativo.strip(), float(saldo), hoje_str))
        conn.commit()
    except DBIntegrityError:
        conn.rollback()
    conn.close()

def excluir_ativo(user_id, nome_ativo):
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM patrimonio WHERE user_id = ? AND ativo = ?', (user_id, nome_ativo))
    conn.commit()
    conn.close()

# ----------------- HISTÓRICO DE PATRIMÔNIO (1º DIA DO MÊS) -----------------

def registrar_historico_patrimonio(user_id, total, data_registro=None):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    
    # Normalizar rigorosamente para o 1º dia do mês (AAAA-MM-01)
    if data_registro is None:
        hoje = datetime.now()
        data_mes = f"{hoje.year:04d}-{hoje.month:02d}-01"
    elif isinstance(data_registro, (date, datetime)):
        data_mes = f"{data_registro.year:04d}-{data_registro.month:02d}-01"
    else:
        try:
            dt = pd.to_datetime(data_registro)
            data_mes = f"{dt.year:04d}-{dt.month:02d}-01"
        except Exception:
            hoje = datetime.now()
            data_mes = f"{hoje.year:04d}-{hoje.month:02d}-01"

    mes_ano = data_mes[:7] # 'AAAA-MM'
    cursor.execute("SELECT id FROM historico_patrimonio WHERE user_id = ? AND (data_registro LIKE ? OR data_registro = ?)", (user_id, f"{mes_ano}%", data_mes))
    rows = cursor.fetchall()
    if rows:
        primeiro_id = rows[0][0]
        cursor.execute("UPDATE historico_patrimonio SET data_registro = ?, total = ? WHERE id = ? AND user_id = ?", (data_mes, float(total), primeiro_id, user_id))
        if len(rows) > 1:
            outros_ids = [r[0] for r in rows[1:]]
            cursor.execute(f"DELETE FROM historico_patrimonio WHERE user_id = ? AND id IN ({','.join(['?']*len(outros_ids))})", [user_id] + outros_ids)
    else:
        cursor.execute("INSERT INTO historico_patrimonio (user_id, data_registro, total) VALUES (?, ?, ?)", (user_id, data_mes, float(total)))
        
    conn.commit()
    conn.close()

def listar_historico_patrimonio(user_id):
    init_db()
    conn = db_connect(DB_NAME)
    df = read_sql_df("SELECT * FROM historico_patrimonio WHERE user_id = ? ORDER BY data_registro ASC", conn, params=[user_id])
    conn.close()
    if not df.empty:
        df['competencia_mes'] = pd.to_datetime(df['data_registro']).dt.strftime('%Y-%m-01')
        df = df.groupby('competencia_mes', as_index=False).agg({'id': 'last', 'total': 'last'})
        df['data_registro'] = df['competencia_mes']
        df = df.sort_values('data_registro').reset_index(drop=True)
    return df

def excluir_historico_patrimonio(user_id, id_hist):
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM historico_patrimonio WHERE id = ? AND user_id = ?", (id_hist, user_id))
    conn.commit()
    conn.close()

# ----------------- SONHOS & CAIXINHAS (PLANEJAMENTO FUTURO) -----------------

ICONES_SONHOS = [
    "🏠 Casa Própria / Imóvel",
    "🚗 Carro / Moto Nova",
    "📺 TV Nova / Eletrônicos",
    "✈️ Viagem dos Sonhos",
    "🛡️ Reserva de Emergência",
    "🎓 Pós-Graduação / Estudos",
    "💍 Casamento / Festa",
    "💻 Notebook / Setup Trabalho",
    "🛋️ Reforma / Móveis Planejados",
    "🎯 Outro Sonho / Meta"
]

def listar_sonhos(user_id):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    # Sincronizar valor_atual com o saldo do ativo_vinculado no patrimônio (se existir)
    cursor.execute('''
        UPDATE sonhos_metas
        SET valor_atual = (
            SELECT p.saldo FROM patrimonio p WHERE p.user_id = sonhos_metas.user_id AND p.ativo = sonhos_metas.ativo_vinculado
        )
        WHERE user_id = ? AND ativo_vinculado IS NOT NULL AND ativo_vinculado != ''
          AND EXISTS (SELECT 1 FROM patrimonio p WHERE p.user_id = sonhos_metas.user_id AND p.ativo = sonhos_metas.ativo_vinculado)
    ''', (user_id,))
    conn.commit()
    df = read_sql_df("SELECT * FROM sonhos_metas WHERE user_id = ? ORDER BY id ASC", conn, params=[user_id])
    conn.close()
    return df

def criar_sonho(user_id, titulo, icone, valor_alvo, valor_inicial=0.0, ativo_vinculado="", aporte_mensal_planejado=0.0, data_limite="", criar_caixinha_patrimonio=True):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    hoje_str = datetime.now().strftime("%Y-%m-%d")
    titulo_limpo = titulo.strip()

    if criar_caixinha_patrimonio and (not ativo_vinculado or ativo_vinculado == "✨ Criar Nova Caixinha no Patrimônio"):
        nome_caixinha = f"Caixinha: {titulo_limpo}"
        ativo_vinculado = nome_caixinha
        cursor.execute('SELECT saldo FROM patrimonio WHERE user_id = ? AND ativo = ?', (user_id, nome_caixinha))
        row_pat = cursor.fetchone()
        if row_pat is None:
            cursor.execute(
                'INSERT INTO patrimonio (user_id, ativo, saldo, data_atualizacao) VALUES (?, ?, ?, ?)',
                (user_id, nome_caixinha, float(valor_inicial), hoje_str)
            )
        else:
            if float(valor_inicial) > 0:
                cursor.execute(
                    'UPDATE patrimonio SET saldo = ?, data_atualizacao = ? WHERE user_id = ? AND ativo = ?',
                    (float(valor_inicial), hoje_str, user_id, nome_caixinha)
                )
    elif ativo_vinculado and ativo_vinculado != "Não vincular":
        cursor.execute('SELECT saldo FROM patrimonio WHERE user_id = ? AND ativo = ?', (user_id, ativo_vinculado))
        row_pat = cursor.fetchone()
        if row_pat is not None and float(valor_inicial) == 0.0:
            valor_inicial = float(row_pat[0])
    else:
        ativo_vinculado = ""

    cursor.execute('''
        INSERT INTO sonhos_metas (
            user_id, titulo, icone, valor_alvo, valor_atual, ativo_vinculado,
            aporte_mensal_planejado, data_limite, data_criacao
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        user_id, titulo_limpo, icone, float(valor_alvo), float(valor_inicial),
        ativo_vinculado, float(aporte_mensal_planejado), str(data_limite or ""), hoje_str
    ))

    cursor.execute("SELECT SUM(saldo) FROM patrimonio WHERE user_id = ?", (user_id,))
    tot_pat = cursor.fetchone()[0] or 0.0
    conn.commit()
    conn.close()
    if tot_pat > 0:
        registrar_historico_patrimonio(user_id, tot_pat, hoje_str)

def aportar_sonho(user_id, id_sonho, valor_aporte, registrar_lancamento=True, banco="Itaú", data_aporte=None):
    """Realiza um aporte na Caixinha do Sonho, atualiza o ativo no Patrimônio e retorna os indicadores de progresso e % que falta."""
    init_db()
    if data_aporte is None:
        data_aporte = datetime.now().strftime("%Y-%m-%d")
    elif isinstance(data_aporte, (date, datetime)):
        data_aporte = data_aporte.strftime("%Y-%m-%d")

    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT titulo, icone, valor_alvo, valor_atual, ativo_vinculado FROM sonhos_metas WHERE id = ? AND user_id = ?",
        (int(id_sonho), user_id)
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None

    titulo, icone, valor_alvo, valor_atual, ativo_vinculado = row
    novo_valor = float(valor_atual) + float(valor_aporte)

    cursor.execute("UPDATE sonhos_metas SET valor_atual = ? WHERE id = ? AND user_id = ?", (novo_valor, int(id_sonho), user_id))

    if ativo_vinculado:
        cursor.execute("SELECT saldo FROM patrimonio WHERE user_id = ? AND ativo = ?", (user_id, ativo_vinculado))
        r_pat = cursor.fetchone()
        if r_pat is not None:
            novo_saldo_pat = float(r_pat[0]) + float(valor_aporte)
            cursor.execute(
                "UPDATE patrimonio SET saldo = ?, data_atualizacao = ? WHERE user_id = ? AND ativo = ?",
                (novo_saldo_pat, str(data_aporte), user_id, ativo_vinculado)
            )
            cursor.execute(
                "UPDATE sonhos_metas SET valor_atual = ? WHERE user_id = ? AND ativo_vinculado = ?",
                (novo_saldo_pat, user_id, ativo_vinculado)
            )
            novo_valor = novo_saldo_pat
        else:
            cursor.execute(
                "INSERT INTO patrimonio (user_id, ativo, saldo, data_atualizacao) VALUES (?, ?, ?, ?)",
                (user_id, ativo_vinculado, novo_valor, str(data_aporte))
            )

    cursor.execute("SELECT SUM(saldo) FROM patrimonio WHERE user_id = ?", (user_id,))
    tot_pat = cursor.fetchone()[0] or 0.0
    conn.commit()
    conn.close()

    if tot_pat > 0:
        registrar_historico_patrimonio(user_id, tot_pat, str(data_aporte))

    if registrar_lancamento and float(valor_aporte) > 0:
        import uuid
        adicionar_lancamento(
            user_id=user_id,
            tipo="Despesa",
            descricao=f"Aporte Caixinha: {titulo}",
            valor=float(valor_aporte),
            data_vencimento=str(data_aporte),
            categoria="Investimento (20%)",
            subcategoria="📈 Aportes & Patrimônio",
            conta=banco or "Itaú",
            status="Pago",
            protocolo=f"SONHO-{str(uuid.uuid4())[:6].upper()}",
            data_pagamento=str(data_aporte),
            tributavel=0,
            dedutivel=0,
            origem="Caixinha Sonho"
        )

    valor_alvo_f = max(float(valor_alvo), 0.01)
    pct_atingido = min((novo_valor / valor_alvo_f) * 100.0, 100.0)
    pct_falta = max(100.0 - pct_atingido, 0.0)
    valor_falta = max(valor_alvo_f - novo_valor, 0.0)

    return {
        "titulo": titulo,
        "icone": icone,
        "valor_aporte": float(valor_aporte),
        "novo_valor": novo_valor,
        "valor_alvo": float(valor_alvo),
        "pct_atingido": pct_atingido,
        "pct_falta": pct_falta,
        "valor_falta": valor_falta,
        "ativo_vinculado": ativo_vinculado
    }

def excluir_sonho(user_id, id_sonho):
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sonhos_metas WHERE id = ? AND user_id = ?", (int(id_sonho), user_id))
    conn.commit()
    conn.close()

# ----------------- SALDO INICIAL -----------------

def obter_saldo_inicial(user_id, banco="Itaú", ano=2026):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM saldo_inicial WHERE user_id = ? AND banco = ? AND ano = ?", (user_id, banco, ano))
    row = cursor.fetchone()
    conn.close()
    return float(row[0]) if row and row[0] is not None else 0.0

def salvar_saldo_inicial(user_id, banco, ano, valor):
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM saldo_inicial WHERE user_id = ? AND banco = ? AND ano = ?", (user_id, banco, ano))
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE saldo_inicial SET valor = ? WHERE id = ?", (float(valor), row[0]))
    else:
        cursor.execute("INSERT INTO saldo_inicial (user_id, banco, ano, valor) VALUES (?, ?, ?, ?)", (user_id, banco, ano, float(valor)))
    conn.commit()
    conn.close()

# ----------------- IMPORTADOR CSV -----------------

def processar_e_importar_csv(user_id, arquivo_upload, conta_padrao="Conta Principal"):
    init_db()
    try:
        content = arquivo_upload.getvalue().decode('utf-8', errors='replace')
        df = pd.read_csv(io.StringIO(content), sep=None, engine='python')
    except Exception as e:
        return False, f"Erro ao ler o arquivo CSV: {str(e)}", 0

    col_map = {c.lower().strip(): c for c in df.columns}
    
    col_data = None
    for cand in ['data', 'date', 'data lancamento', 'data_lancamento', 'dt', 'data vencimento']:
        if cand in col_map:
            col_data = col_map[cand]
            break
            
    col_desc = None
    for cand in ['descricao', 'historico', 'description', 'titulo', 'lancamento', 'detalhes', 'memo']:
        if cand in col_map:
            col_desc = col_map[cand]
            break

    col_valor = None
    for cand in ['valor', 'amount', 'montante', 'valor (r$)', 'valor r$', 'quantia']:
        if cand in col_map:
            col_valor = col_map[cand]
            break

    col_cat = None
    for cand in ['categoria', 'category', 'classificacao', 'tag']:
        if cand in col_map:
            col_cat = col_map[cand]
            break

    if not col_data or not col_desc or not col_valor:
        cols_encontradas = list(df.columns)
        return False, f"Não foi possível identificar colunas de Data, Descrição e Valor. Colunas encontradas: {cols_encontradas}", 0

    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    importados = 0

    for _, row in df.iterrows():
        try:
            val_raw = str(row[col_valor]).strip()
            if not val_raw or val_raw.lower() == 'nan':
                continue
                
            val_clean = val_raw.replace("R$", "").replace(" ", "")
            if "," in val_clean and "." in val_clean:
                val_clean = val_clean.replace(".", "").replace(",", ".")
            elif "," in val_clean:
                val_clean = val_clean.replace(",", ".")
                
            valor_float = float(val_clean)
            tipo = "Receita" if valor_float > 0 else "Despesa"
            valor_abs = abs(valor_float)
            
            data_raw = str(row[col_data]).strip()
            data_formatada = datetime.now().strftime("%Y-%m-%d")
            
            for fmt in ['%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y', '%d/%m/%y', '%Y/%m/%d']:
                try:
                    dt_obj = datetime.strptime(data_raw.split(" ")[0], fmt)
                    data_formatada = dt_obj.strftime("%Y-%m-%d")
                    break
                except Exception:
                    pass

            desc = str(row[col_desc]).strip()
            categoria = "Outros"
            if col_cat and pd.notna(row[col_cat]):
                categoria = str(row[col_cat]).strip()
            else:
                desc_lower = desc.lower()
                if any(k in desc_lower for k in ['ifood', 'restaurante', 'padaria', 'supermercado', 'mercado', 'alimentacao']):
                    categoria = "Alimentação"
                elif any(k in desc_lower for k in ['uber', '99', 'posto', 'combustivel', 'gasolina', 'estacionamento']):
                    categoria = "Transporte"
                elif any(k in desc_lower for k in ['farmacia', 'drogaria', 'medico', 'consulta', 'hospital']):
                    categoria = "Saúde"
                elif any(k in desc_lower for k in ['aluguel', 'condominio', 'luz', 'energia', 'agua', 'internet', 'claro', 'vivo']):
                    categoria = "Moradia"
                elif any(k in desc_lower for k in ['netflix', 'spotify', 'cinema', 'show', 'lazer', 'steam']):
                    categoria = "Lazer"
                elif any(k in desc_lower for k in ['salario', 'ted recebida', 'pix recebido', 'rendimento', 'pro-labore']):
                    categoria = "Receita Principal"

            subcat_auto = inferir_subcategoria_icone(desc, tipo, categoria)
            cursor.execute('''
                INSERT INTO lancamentos (
                    user_id, tipo, descricao, valor, data_vencimento,
                    categoria, subcategoria, conta, status, origem
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, tipo, desc, valor_abs, data_formatada, categoria, subcat_auto, conta_padrao, "Realizado", "CSV"))
            importados += 1
            
        except Exception:
            continue

    conn.commit()
    conn.close()
    
    if importados == 0:
        return False, "Nenhum registro válido pôde ser importado do arquivo.", 0
        
    return True, f"Sucesso! {importados} transações foram importadas com sucesso.", importados


# ----------------- BLOCO DE ANOTAÇÕES & LEMBRETES DE VENCIMENTOS (INDEPENDENTE DO EXTRATO) -----------------

def init_anotacoes_db(force: bool = False):
    global _ANOT_DB_READY_KEY
    target_key = get_db_target_key(DB_NAME)
    if not force and _ANOT_DB_READY_KEY == target_key:
        return

    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS anotacoes_vencimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL DEFAULT 1,
            descricao TEXT NOT NULL,
            data_vencimento TEXT NOT NULL,
            valor_estimado REAL DEFAULT 0.0,
            observacao TEXT DEFAULT '',
            status_lembrete TEXT DEFAULT 'Pendente',
            recorrente_mensal INTEGER DEFAULT 0,
            criado_em TEXT,
            mes_ref TEXT DEFAULT ''
        )
    ''')
    try:
        cursor.execute("PRAGMA table_info(anotacoes_vencimentos)")
        cols_anot = [r[1] for r in cursor.fetchall()]
        if "mes_ref" not in cols_anot:
            cursor.execute("ALTER TABLE anotacoes_vencimentos ADD COLUMN mes_ref TEXT DEFAULT ''")
    except Exception:
        pass
    try:
        mes_atual_mig = datetime.now().strftime("%Y-%m")
        cursor.execute(
            "UPDATE anotacoes_vencimentos SET mes_ref = CASE WHEN LENGTH(data_vencimento) >= 7 AND SUBSTR(data_vencimento, 5, 1) = '-' THEN SUBSTR(data_vencimento, 1, 7) ELSE ? END WHERE mes_ref IS NULL OR TRIM(mes_ref) = ''",
            (mes_atual_mig,),
        )
    except Exception:
        pass
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bloco_notas_livre (
            user_id INTEGER PRIMARY KEY,
            conteudo TEXT DEFAULT '',
            atualizado_em TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS config_comercial (
            chave TEXT PRIMARY KEY,
            valor TEXT DEFAULT ''
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS preferencias_usuario (
            user_id INTEGER PRIMARY KEY,
            renda_mensal REAL NOT NULL DEFAULT 0.0,
            atualizado_em TEXT DEFAULT ''
        )
    ''')
    conn.commit()
    conn.close()
    _ANOT_DB_READY_KEY = target_key


CONFIG_COMERCIAL_PADRAO = {
    "preco_mensal": "R$ 24,90",
    "preco_anual_de": "R$ 197,00",
    "preco_anual_por": "R$ 97,00",
    "parcela_anual": "12x de R$ 9,74",
    "preco_vip_de": "R$ 497,00",
    "preco_vip_por": "R$ 297,00",
    "parcela_vip": "12x de R$ 29,82",
    "whatsapp_comercial": "5561996104437",
    "email_contato": "fbconsulte@economyconty.com.br",
    "site_oficial": "https://economyconty-emanuela-freires.emanuela-freimed.chatgpt.site/",
    "link_checkout_mensal": "",
    "link_checkout_anual": "",
    "link_checkout_vip": "",
    "email_destino_termos": "emanuela.freimed@gmail.com",
    "smtp_remetente": "emanuela.freimed@gmail.com",
    "smtp_senha_app": "",
    "smtp_servidor": "smtp.gmail.com",
    "smtp_porta": "587",
    "asaas_env": "sandbox",
    "asaas_api_key": "",
    "avatar_video_provedor": "loop_gratis",
    "avatar_video_api_key": "",
    "avatar_video_face_id": "",
    "avatar_video_source_url": "",
    "avatar_video_apenas_vip": "1",
}


def obter_config_comercial(force_refresh: bool = False) -> dict:
    init_anotacoes_db()
    target_key = get_db_target_key(DB_NAME)
    agora_m = time.monotonic()
    if (
        not force_refresh
        and _CFG_COMERCIAL_CACHE["data"] is not None
        and _CFG_COMERCIAL_CACHE["key"] == target_key
        and (agora_m - _CFG_COMERCIAL_CACHE["ts"]) < 60.0
    ):
        return dict(_CFG_COMERCIAL_CACHE["data"])

    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT chave, valor FROM config_comercial")
    salvos = dict(cursor.fetchall())
    conn.close()
    cfg = dict(CONFIG_COMERCIAL_PADRAO)
    for k, v in salvos.items():
        if v is not None and str(v).strip() != "":
            cfg[k] = str(v).strip()
    _CFG_COMERCIAL_CACHE["key"] = target_key
    _CFG_COMERCIAL_CACHE["ts"] = agora_m
    _CFG_COMERCIAL_CACHE["data"] = dict(cfg)
    return cfg


def salvar_config_comercial(novos_dados: dict):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    for k, v in novos_dados.items():
        cursor.execute(
            "INSERT INTO config_comercial (chave, valor) VALUES (?, ?) ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
            (str(k), str(v or "").strip())
        )
    conn.commit()
    conn.close()
    _CFG_COMERCIAL_CACHE["data"] = None
    _CFG_COMERCIAL_CACHE["ts"] = 0.0


def _extrair_dia_anotacao_db(val_raw, padrao=10) -> int:
    try:
        s = str(val_raw or "").strip()
        if s.isdigit():
            return max(1, min(31, int(s)))
        if "-" in s or "/" in s:
            return max(1, min(31, int(pd.to_datetime(s).day)))
        return max(1, min(31, int(float(s))))
    except Exception:
        return padrao


def listar_anotacoes_vencimentos(user_id=1, mes_ref=None):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    if mes_ref:
        df = read_sql_df(
            "SELECT * FROM anotacoes_vencimentos WHERE user_id = ? AND mes_ref = ? ORDER BY CASE WHEN status_lembrete = 'Pendente' THEN 0 ELSE 1 END, data_vencimento ASC, id DESC",
            conn,
            params=[int(user_id), str(mes_ref).strip()]
        )
    else:
        df = read_sql_df(
            "SELECT * FROM anotacoes_vencimentos WHERE user_id = ? ORDER BY CASE WHEN status_lembrete = 'Pendente' THEN 0 ELSE 1 END, data_vencimento ASC, id DESC",
            conn,
            params=[int(user_id)]
        )
    conn.close()
    return df


def adicionar_anotacao_vencimento(user_id, descricao, data_vencimento, valor_estimado=0.0, observacao="", recorrente_mensal=0, mes_ref=None):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    agora_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    mes_final = str(mes_ref).strip() if mes_ref else datetime.now().strftime("%Y-%m")
    cursor.execute('''
        INSERT INTO anotacoes_vencimentos (
            user_id, descricao, data_vencimento, valor_estimado, observacao, status_lembrete, recorrente_mensal, criado_em, mes_ref
        ) VALUES (?, ?, ?, ?, ?, 'Pendente', ?, ?, ?)
    ''', (int(user_id), str(descricao).strip(), str(data_vencimento), float(valor_estimado or 0.0), str(observacao or "").strip(), int(recorrente_mensal), agora_str, mes_final))
    conn.commit()
    conn.close()


def atualizar_status_anotacao(user_id, id_anotacao, novo_status="Pago"):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE anotacoes_vencimentos SET status_lembrete = ? WHERE id = ? AND user_id = ?", (novo_status, int(id_anotacao), int(user_id)))
    conn.commit()
    conn.close()


def atualizar_anotacao_completa(user_id, id_anotacao, descricao, data_vencimento, valor_estimado, observacao, status_lembrete, recorrente_mensal=0):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE anotacoes_vencimentos
        SET descricao = ?, data_vencimento = ?, valor_estimado = ?, observacao = ?, status_lembrete = ?, recorrente_mensal = ?
        WHERE id = ? AND user_id = ?
    ''', (str(descricao).strip(), str(data_vencimento), float(valor_estimado or 0.0), str(observacao or "").strip(), str(status_lembrete), int(recorrente_mensal), int(id_anotacao), int(user_id)))
    conn.commit()
    conn.close()


def excluir_anotacao_vencimento(user_id, id_anotacao):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM anotacoes_vencimentos WHERE id = ? AND user_id = ?", (int(id_anotacao), int(user_id)))
    conn.commit()
    conn.close()


def excluir_anotacoes_lote(user_id, lista_ids):
    if not lista_ids:
        return 0
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    removidos = 0
    for id_a in lista_ids:
        cursor.execute("DELETE FROM anotacoes_vencimentos WHERE id = ? AND user_id = ?", (int(id_a), int(user_id)))
        removidos += 1
    conn.commit()
    conn.close()
    return removidos


def copiar_recorrentes_para_mes(user_id, mes_ref_alvo: str, apenas_se_vazio: bool = False) -> int:
    """
    Replica as contas marcadas como Mensal (recorrente_mensal=1) do último mês anterior
    para o mes_ref_alvo como 'Pendente', preservando 100% do histórico do mês anterior.
    """
    init_anotacoes_db()
    mes_alvo = str(mes_ref_alvo).strip()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT LOWER(TRIM(descricao)), TRIM(data_vencimento) FROM anotacoes_vencimentos WHERE user_id = ? AND mes_ref = ?",
        (int(user_id), mes_alvo),
    )
    existentes = cursor.fetchall()
    if apenas_se_vazio and len(existentes) > 0:
        conn.close()
        return 0

    chaves_existentes = {(str(r[0]), str(r[1])) for r in existentes}
    cursor.execute(
        "SELECT MAX(mes_ref) FROM anotacoes_vencimentos WHERE user_id = ? AND mes_ref < ? AND recorrente_mensal = 1",
        (int(user_id), mes_alvo),
    )
    row_ult = cursor.fetchone()
    mes_origem = row_ult[0] if row_ult and row_ult[0] else None
    if not mes_origem:
        conn.close()
        return 0

    cursor.execute(
        '''
        SELECT descricao, data_vencimento, valor_estimado, observacao
        FROM anotacoes_vencimentos
        WHERE user_id = ? AND mes_ref = ? AND recorrente_mensal = 1
        ''',
        (int(user_id), mes_origem),
    )
    origens = cursor.fetchall()
    agora_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    copiados = 0
    for desc, dt_v, val_e, obs in origens:
        chave = (str(desc or "").strip().lower(), str(dt_v or "").strip())
        if chave in chaves_existentes:
            continue
        cursor.execute(
            '''
            INSERT INTO anotacoes_vencimentos (
                user_id, descricao, data_vencimento, valor_estimado, observacao, status_lembrete, recorrente_mensal, criado_em, mes_ref
            ) VALUES (?, ?, ?, ?, ?, 'Pendente', 1, ?, ?)
            ''',
            (int(user_id), str(desc).strip(), str(dt_v).strip(), float(val_e or 0.0), str(obs or "").strip(), agora_str, mes_alvo),
        )
        chaves_existentes.add(chave)
        copiados += 1
    conn.commit()
    conn.close()
    return copiados


def obter_contas_vencendo_hoje(user_id, data_ref=None) -> dict:
    """
    Retorna contas pendentes do mês atual que vencem HOJE (e atrasadas),
    replicando automaticamente contas fixas mensais quando o mês virar.
    """
    import calendar as _cal_anot
    hoje = data_ref or date.today()
    mes_ref_hoje = hoje.strftime("%Y-%m")
    copiar_recorrentes_para_mes(user_id, mes_ref_hoje, apenas_se_vazio=True)

    df_hoje = listar_anotacoes_vencimentos(user_id, mes_ref=mes_ref_hoje)
    ult_dia_mes = _cal_anot.monthrange(hoje.year, hoje.month)[1]
    vence_hoje = []
    atrasadas = []
    if not df_hoje.empty:
        for _, r in df_hoje.iterrows():
            if str(r.get("status_lembrete", "Pendente")) != "Pendente":
                continue
            dia_v = _extrair_dia_anotacao_db(r.get("data_vencimento"), hoje.day)
            dia_efetivo = min(dia_v, ult_dia_mes)
            item = {
                "id": int(r["id"]),
                "descricao": str(r["descricao"]),
                "dia": dia_v,
                "valor": float(r.get("valor_estimado") or 0.0),
                "observacao": str(r.get("observacao") or ""),
            }
            if dia_efetivo == hoje.day:
                vence_hoje.append(item)
            elif dia_efetivo < hoje.day:
                atrasadas.append(item)
    return {
        "vence_hoje": vence_hoje,
        "atrasadas": atrasadas,
        "mes_ref": mes_ref_hoje,
        "data_br": hoje.strftime("%d/%m/%Y"),
    }


def obter_bloco_notas_livre(user_id=1):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT conteudo, atualizado_em FROM bloco_notas_livre WHERE user_id = ?", (int(user_id),))
    row = cursor.fetchone()
    conn.close()
    if row:
        return row[0] or "", row[1] or ""
    return "", ""


def salvar_bloco_notas_livre(user_id, conteudo):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    agora_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    cursor.execute('''
        INSERT INTO bloco_notas_livre (user_id, conteudo, atualizado_em)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET conteudo = excluded.conteudo, atualizado_em = excluded.atualizado_em
    ''', (int(user_id), str(conteudo or ""), agora_str))
    conn.commit()
    conn.close()


def obter_renda_mensal_usuario(user_id: int) -> float:
    """Retorna a renda mensal estimada salva pelo usuário para a calculadora das 3 Caixinhas (50/30/20)."""
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT renda_mensal FROM preferencias_usuario WHERE user_id = ?", (int(user_id),))
    row = cursor.fetchone()
    conn.close()
    return float(row[0]) if row and row[0] is not None else 0.0


def salvar_renda_mensal_usuario(user_id: int, renda_mensal: float):
    init_anotacoes_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    agora_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    cursor.execute('''
        INSERT INTO preferencias_usuario (user_id, renda_mensal, atualizado_em)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET renda_mensal = excluded.renda_mensal, atualizado_em = excluded.atualizado_em
    ''', (int(user_id), max(float(renda_mensal or 0.0), 0.0), agora_str))
    conn.commit()
    conn.close()


def obter_saldo_rapido_sidebar(user_id: int, ano: int = 2026) -> float:
    """Calcula Saldo Inicial + Entradas - Saídas do ano em 1 única consulta agregada ultrarrápida."""
    init_db()
    ano_str = str(ano)
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COALESCE(valor, 0.0) FROM saldo_inicial WHERE user_id = ? AND banco = ? AND ano = ?",
        (int(user_id), "Itaú", int(ano)),
    )
    row_si = cursor.fetchone()
    saldo_inicial = float(row_si[0]) if row_si and row_si[0] is not None else 0.0

    cursor.execute('''
        SELECT
            COALESCE(SUM(CASE
                WHEN tipo IN ('Receita', 'Outras Receitas', 'Resgate de Investimento')
                     AND LOWER(COALESCE(conta, '')) NOT LIKE '%cartão%'
                     AND LOWER(COALESCE(conta, '')) NOT LIKE '%cartao%'
                THEN valor ELSE 0 END), 0.0),
            COALESCE(SUM(CASE
                WHEN tipo IN ('Receita', 'Outras Receitas')
                     AND (LOWER(COALESCE(conta, '')) LIKE '%cartão%' OR LOWER(COALESCE(conta, '')) LIKE '%cartao%')
                THEN valor ELSE 0 END), 0.0),
            COALESCE(SUM(CASE
                WHEN tipo = 'Despesa'
                     AND COALESCE(categoria, '') != ?
                THEN valor ELSE 0 END), 0.0)
        FROM lancamentos
        WHERE user_id = ? AND SUBSTR(COALESCE(data_pagamento, data_vencimento, ''), 1, 4) = ?
    ''', (CATEGORIA_SEM_CLASSIFICACAO, int(user_id), ano_str))
    row_tot = cursor.fetchone()
    conn.close()
    entradas = float(row_tot[0] or 0.0) if row_tot else 0.0
    estornos_cartao = float(row_tot[1] or 0.0) if row_tot else 0.0
    despesas = float(row_tot[2] or 0.0) if row_tot else 0.0
    return saldo_inicial + entradas - (despesas - estornos_cartao)


def obter_gastos_caixinhas_mes(user_id: int, ano: int, mes: int) -> dict:
    """Retorna os totais gastos no mês por Caixinha (50/30/20) em 1 única query SQL leve."""
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT categoria, COALESCE(SUM(valor), 0.0)
        FROM lancamentos
        WHERE user_id = ?
          AND tipo = 'Despesa'
          AND SUBSTR(data_vencimento, 1, 4) = ?
          AND SUBSTR(data_vencimento, 6, 2) = ?
        GROUP BY categoria
    ''', (int(user_id), str(ano), f"{int(mes):02d}"))
    rows = cursor.fetchall()
    conn.close()
    totais = {str(r[0]): float(r[1] or 0.0) for r in rows}
    return {
        "Necessidade (50%)": totais.get("Necessidade (50%)", 0.0),
        "Desejo (30%)": totais.get("Desejo (30%)", 0.0),
        "Investimento (20%)": totais.get("Investimento (20%)", 0.0),
    }


def obter_resumo_termometro_503020(user_id: int, ano: int, mes: int | None = None) -> dict:
    """
    Calcula os totais reais do Termômetro 50/30/20 em 1 única consulta SQL leve,
    seguindo a mesma regra contábil do Painel Executivo (data_pagamento com fallback
    para data_vencimento, sem dupla contagem de fatura de cartão e descontando estornos).
    """
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    filtro_mes_sql = ""
    params = [
        CATEGORIA_SEM_CLASSIFICACAO,
        CATEGORIA_SEM_CLASSIFICACAO,
        int(user_id),
        str(ano),
    ]
    if mes is not None:
        filtro_mes_sql = " AND SUBSTR(COALESCE(data_pagamento, data_vencimento, ''), 6, 2) = ?"
        params.append(f"{int(mes):02d}")

    cursor.execute(f'''
        SELECT
            COALESCE(SUM(CASE WHEN tipo = 'Despesa' AND categoria = 'Necessidade (50%)' THEN valor ELSE 0 END), 0.0),
            COALESCE(SUM(CASE WHEN tipo = 'Despesa' AND categoria = 'Desejo (30%)' THEN valor ELSE 0 END), 0.0),
            COALESCE(SUM(CASE WHEN tipo = 'Despesa' AND categoria = 'Investimento (20%)' THEN valor ELSE 0 END), 0.0),
            COALESCE(SUM(CASE WHEN tipo = 'Despesa' AND COALESCE(categoria, '') != ? THEN valor ELSE 0 END), 0.0),
            COALESCE(SUM(CASE
                WHEN tipo IN ('Receita', 'Outras Receitas')
                     AND (LOWER(COALESCE(conta, '')) LIKE '%cartão%' OR LOWER(COALESCE(conta, '')) LIKE '%cartao%')
                THEN valor ELSE 0 END), 0.0),
            COALESCE(SUM(CASE
                WHEN tipo IN ('Receita', 'Outras Receitas', 'Resgate de Investimento')
                     AND LOWER(COALESCE(conta, '')) NOT LIKE '%cartão%'
                     AND LOWER(COALESCE(conta, '')) NOT LIKE '%cartao%'
                THEN valor ELSE 0 END), 0.0),
            COUNT(CASE WHEN tipo = 'Despesa' AND COALESCE(categoria, '') != ? THEN 1 END)
        FROM lancamentos
        WHERE user_id = ?
          AND SUBSTR(COALESCE(data_pagamento, data_vencimento, ''), 1, 4) = ?
          {filtro_mes_sql}
    ''', tuple(params))
    row = cursor.fetchone()
    conn.close()

    nec = float(row[0] or 0.0) if row else 0.0
    des = float(row[1] or 0.0) if row else 0.0
    inv = float(row[2] or 0.0) if row else 0.0
    desp_brutas = float(row[3] or 0.0) if row else 0.0
    estornos = float(row[4] or 0.0) if row else 0.0
    entradas = float(row[5] or 0.0) if row else 0.0
    qtd_desp = int(row[6] or 0) if row else 0
    total_despesas = max(desp_brutas - estornos, 0.0)

    return {
        "necessidades": nec,
        "desejos": des,
        "investimentos": inv,
        "total_despesas": total_despesas,
        "total_entradas": entradas,
        "qtd_despesas": qtd_desp,
    }


# ==============================================================================
# MOTOR DE APRENDIZADO AUTOMÁTICO DE CLASSIFICAÇÃO (REGRAS INTELIGENTES)
# ==============================================================================
_REGRAS_DB_READY_KEY = None
_REGRAS_CACHE_COM = {}  # user_id -> {"ts": float, "rows": list[dict]}


def normalizar_padrao_descricao(descricao: str) -> str:
    """
    Normaliza descrições de extratos bancários e cartões para reconhecer lançamentos
    futuros do mesmo estabelecimento/pessoa mesmo quando muda a data ou parcela:
    Ex.: 'RSCSS LILIAN MARCA1812' -> 'RSCSS LILIAN MARCA'
         'PIX TRANSF NISAEL 19/12' -> 'PIX TRANSF NISAEL'
         'PAY DROGA 15/12' -> 'PAY DROGA'
    """
    import unicodedata as _ud_r
    txt = str(descricao or "").strip()
    if not txt:
        return ""
    txt_norm = _ud_r.normalize("NFKD", txt)
    txt_norm = "".join(c for c in txt_norm if not _ud_r.combining(c)).upper()
    # Remove datas DD/MM/AAAA, DD/MM, DD-MM-AAAA, DD-MM
    txt_norm = re.sub(r"\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b", " ", txt_norm)
    # Remove indicadores de parcela (PARC 02/10, PARC=112, 02/12)
    txt_norm = re.sub(r"\bPARC[=\s]*\d+(?:[/-]\d+)?\b", " ", txt_norm)
    # Remove códigos longos (ex.: N. 301808736 ou 6+ dígitos)
    txt_norm = re.sub(r"\bN\.?\s*\d{4,}\b", " ", txt_norm)
    txt_norm = re.sub(r"\b\d{5,}\b", " ", txt_norm)
    # Remove DDMM colado ao final da palavra em extratos Itaú (ex.: MARCA1812, OUTL2911)
    def _strip_ddmm_final(m):
        prefixo = m.group(1)
        digs = m.group(2)
        dia, mes = int(digs[:2]), int(digs[2:])
        if 1 <= dia <= 31 and 1 <= mes <= 12:
            return prefixo
        return m.group(0)
    txt_norm = re.sub(r"([A-Z]{2,})(\d{4})\b", _strip_ddmm_final, txt_norm)
    # Remove DDMM isolado no final (ex.: 'LOJA 1812')
    def _strip_ddmm_fim_str(m):
        digs = m.group(1)
        dia, mes = int(digs[:2]), int(digs[2:])
        if 1 <= dia <= 31 and 1 <= mes <= 12:
            return ""
        return m.group(0)
    txt_norm = re.sub(r"\s+(\d{4})\s*$", _strip_ddmm_fim_str, txt_norm)
    txt_norm = re.sub(r"[^A-Z0-9\s\*\-\.]", " ", txt_norm)
    txt_norm = re.sub(r"\s+", " ", txt_norm).strip(" -.*")
    if len(txt_norm) < 3:
        fallback = re.sub(r"\s+", " ", txt.upper()).strip()
        return fallback
    return txt_norm


def init_regras_classificacao_db(force: bool = False):
    global _REGRAS_DB_READY_KEY
    target_key = get_db_target_key(DB_NAME)
    if not force and _REGRAS_DB_READY_KEY == target_key:
        return
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS regras_classificacao (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL DEFAULT 1,
            padrao_descricao TEXT NOT NULL,
            valor_chave REAL NOT NULL DEFAULT -1.0,
            tipo TEXT NOT NULL,
            subcategoria TEXT NOT NULL,
            categoria_503020 TEXT NOT NULL,
            atualizado_em TEXT DEFAULT '',
            vezes_aplicada INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()
    _REGRAS_DB_READY_KEY = target_key


def _invalidar_cache_regras_com(user_id=None):
    if user_id is None:
        _REGRAS_CACHE_COM.clear()
    else:
        _REGRAS_CACHE_COM.pop(int(user_id), None)


def aprender_regra_classificacao(
    user_id: int,
    descricao: str,
    valor: float | None,
    tipo: str,
    subcategoria: str,
    categoria_503020: str,
) -> str:
    """
    Grava o aprendizado do usuário para o padrão normalizado da descrição (e também
    para a combinação padrão + valor exato), garantindo que próximos lançamentos
    semelhantes sejam classificados automaticamente.
    """
    padrao = normalizar_padrao_descricao(descricao)
    if not padrao or len(padrao) < 3 or padrao in {"OUTROS", "DESPESA", "RECEITA", "PIX"}:
        return ""
    init_regras_classificacao_db()
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    uid = int(user_id)
    val_num = round(abs(float(valor)), 2) if (valor is not None and float(valor or 0.0) > 0) else -1.0
    chaves_salvar = [-1.0]
    if val_num > 0:
        chaves_salvar.append(val_num)

    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    for vk in chaves_salvar:
        cursor.execute(
            "SELECT id FROM regras_classificacao WHERE user_id = ? AND padrao_descricao = ? AND valor_chave = ?",
            (uid, padrao, float(vk)),
        )
        row = cursor.fetchone()
        if row:
            cursor.execute(
                '''
                UPDATE regras_classificacao
                SET tipo = ?, subcategoria = ?, categoria_503020 = ?, atualizado_em = ?
                WHERE id = ? AND user_id = ?
                ''',
                (str(tipo), str(subcategoria), str(categoria_503020), agora, int(row[0]), uid),
            )
        else:
            cursor.execute(
                '''
                INSERT INTO regras_classificacao (
                    user_id, padrao_descricao, valor_chave, tipo, subcategoria, categoria_503020, atualizado_em, vezes_aplicada
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 0)
                ''',
                (uid, padrao, float(vk), str(tipo), str(subcategoria), str(categoria_503020), agora),
            )
    conn.commit()
    conn.close()
    _invalidar_cache_regras_com(uid)
    return padrao


def listar_regras_aprendidas(user_id: int) -> pd.DataFrame:
    init_regras_classificacao_db()
    conn = db_connect(DB_NAME)
    df = read_sql_df(
        "SELECT * FROM regras_classificacao WHERE user_id = ? ORDER BY atualizado_em DESC, id DESC",
        conn,
        params=[int(user_id)],
    )
    conn.close()
    return df


def excluir_regra_aprendida(user_id: int, id_regra: int):
    init_regras_classificacao_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM regras_classificacao WHERE id = ? AND user_id = ?", (int(id_regra), int(user_id)))
    conn.commit()
    conn.close()
    _invalidar_cache_regras_com(user_id)


def _carregar_regras_cache_com(user_id: int) -> list:
    uid = int(user_id)
    agora_m = time.monotonic()
    hit = _REGRAS_CACHE_COM.get(uid)
    if hit and (agora_m - hit["ts"]) < 30.0:
        return hit["rows"]
    init_regras_classificacao_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, padrao_descricao, valor_chave, tipo, subcategoria, categoria_503020 FROM regras_classificacao WHERE user_id = ?",
        (uid,),
    )
    rows = [
        {
            "id": int(r[0]),
            "padrao": str(r[1]),
            "valor_chave": float(r[2]),
            "tipo": str(r[3]),
            "subcategoria": str(r[4]),
            "categoria_503020": str(r[5]),
        }
        for r in cursor.fetchall()
    ]
    conn.close()
    _REGRAS_CACHE_COM[uid] = {"ts": agora_m, "rows": rows}
    return rows


def buscar_regra_aprendida(user_id: int, descricao: str, valor: float | None = None) -> dict | None:
    """
    Procura uma regra aprendida para a descrição/valor informados:
    1º) Padrão normalizado exato + mesmo valor (tolerância R$ 0,05)
    2º) Padrão normalizado exato (qualquer valor)
    3º) Padrão contido (>= 6 caracteres) na descrição normalizada
    """
    padrao = normalizar_padrao_descricao(descricao)
    if not padrao:
        return None
    regras = _carregar_regras_cache_com(user_id)
    if not regras:
        return None
    val_num = round(abs(float(valor)), 2) if (valor is not None and float(valor or 0.0) > 0) else None

    # 1º) Match exato de descrição normalizada + valor
    if val_num is not None:
        for r in regras:
            if r["padrao"] == padrao and r["valor_chave"] > 0 and abs(r["valor_chave"] - val_num) <= 0.05:
                return dict(r, match_tipo="descricao_e_valor")

    # 2º) Match exato de descrição normalizada (regra geral)
    for r in regras:
        if r["padrao"] == padrao and r["valor_chave"] < 0:
            return dict(r, match_tipo="descricao")
    for r in regras:
        if r["padrao"] == padrao:
            return dict(r, match_tipo="descricao")

    # 3º) Match parcial forte (padrão >= 6 chars contido ou contendo)
    candidatos = [
        r for r in regras
        if len(r["padrao"]) >= 6 and (r["padrao"] in padrao or padrao in r["padrao"])
    ]
    if candidatos:
        # Prioriza o padrão mais longo (mais específico) e, em empate, o que bate com valor
        candidatos.sort(
            key=lambda x: (
                1 if (val_num is not None and x["valor_chave"] > 0 and abs(x["valor_chave"] - val_num) <= 0.05) else 0,
                len(x["padrao"]),
                1 if x["valor_chave"] < 0 else 0,
            ),
            reverse=True,
        )
        return dict(candidatos[0], match_tipo="descricao_parcial")

    return None


def reclassificar_semelhantes_por_regra(
    user_id: int,
    descricao: str,
    novo_tipo: str,
    nova_subcategoria: str,
    nova_categoria_503020: str,
    excluir_id: int | None = None,
) -> int:
    """Reclassifica automaticamente outros lançamentos já existentes com o mesmo padrão normalizado."""
    padrao_alvo = normalizar_padrao_descricao(descricao)
    if not padrao_alvo or len(padrao_alvo) < 4:
        return 0
    init_db()
    conn = db_connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, descricao, tipo, subcategoria, categoria FROM lancamentos WHERE user_id = ?", (int(user_id),))
    rows = cursor.fetchall()
    ids_atualizar = []
    for r_id, r_desc, r_tp, r_sub, r_cat in rows:
        if excluir_id is not None and int(r_id) == int(excluir_id):
            continue
        if normalizar_padrao_descricao(r_desc) == padrao_alvo:
            if str(r_tp) != str(novo_tipo) or str(r_sub or "") != str(nova_subcategoria) or str(r_cat or "") != str(nova_categoria_503020):
                ids_atualizar.append(int(r_id))
    for id_u in ids_atualizar:
        cursor.execute(
            "UPDATE lancamentos SET tipo = ?, subcategoria = ?, categoria = ? WHERE id = ? AND user_id = ?",
            (str(novo_tipo), str(nova_subcategoria), str(nova_categoria_503020), id_u, int(user_id)),
        )
    conn.commit()
    conn.close()
    return len(ids_atualizar)


# ==============================================================================
# UTILITÁRIOS DE PARSING E CLASSIFICAÇÃO INTELIGENTE DE EXTRATOS BANCÁRIOS
# ==============================================================================
PALAVRAS_ENTRADA_EXTRATO = (
    "REND PAGO APLIC", "RENDIMENTO", "DIVIDENDO", "JUROS S/ CAPITAL", "JCP",
    "PGTO INSS", "INSS BENEF", "BENEFICIO", "BENEFÍCIO", "APOSENTADORIA",
    "TED 104.0630.EMANUELA", "SALARIO", "SALÁRIO", "PRO-LABORE", "PRÓ-LABORE",
    "REMUNERACAO", "REMUNERAÇÃO", "PROVENTO", "FERIAS", "FÉRIAS", "13 SALARIO",
    "COR RESGATE", "DI RESGATE CDB", "RESGATE CDB", "RESGATE TD", "RESGATE APLIC", "RESGATE",
    "PIX RECEB", "PIX CRED", "PIX CRÉD", "RECEBIMENTO PIX", "TRANSF RECEB", "TRANSFERENCIA RECEB",
    "TRANSFERÊNCIA RECEB", "TED RECEB", "DOC RECEB", "PAGAMENTO RECEB", "VALOR RECEB",
    "DEPOSITO", "DEPÓSITO", "CREDITO EM CONTA", "CRÉDITO EM CONTA", "CRED TED", "CRED PIX",
    "ESTORNO", "REEMBOLSO", "DEVOLUCAO", "DEVOLUÇÃO", "CASHBACK",
)


def eh_natureza_entrada(tipo_str: str) -> bool:
    return str(tipo_str or "").strip() in ("Receita", "Outras Receitas", "Resgate de Investimento")


def parse_moeda_brl(val_raw) -> float | None:
    """Converte string monetária BR ('R$ 1.234,56') ou número para float positivo/com sinal."""
    val_s, _ = parse_valor_bancario(val_raw)
    return val_s


def parse_valor_bancario(val_raw):
    """
    Interpreta valores de extratos bancários brasileiros (CSV/Excel/texto):
    - Suporta hífen ASCII '-', Unicode minus '−' (\\u2212), en-dash '–', em-dash '—'
    - Suporta parênteses contábeis '(120,50)'
    - Suporta sufixo 'D'/'DB'/'DEB' (débito) e 'C'/'CR'/'CRED' (crédito)
    - Remove espaços normais e non-breaking spaces (\\xa0)
    Retorna (valor_com_sinal: float | None, marcador: str | None)
    """
    if val_raw is None or (isinstance(val_raw, float) and pd.isna(val_raw)):
        return None, None
    try:
        if pd.isna(val_raw):
            return None, None
    except Exception:
        pass
    if isinstance(val_raw, (int, float, np.number)):
        val_f = float(val_raw)
        if np.isnan(val_f):
            return None, None
        marc = "-" if val_f < 0 else None
        return val_f, marc

    v_str = str(val_raw).replace("\xa0", " ").replace("\u200b", "").strip()
    if not v_str or v_str.lower() in ("nan", "none", "-", "—", "–"):
        return None, None
    # Normaliza todos os sinais unicode de subtração para '-'
    for dash in ("\u2212", "\u2013", "\u2014", "\u2012", "\u2010", "\u2011"):
        v_str = v_str.replace(dash, "-")
    v_up = v_str.upper().replace("R$", "").strip()

    marcador = None
    negativo = False
    if re.search(r"(\bDEB\.?|\bDB|\sD|\dD)$", v_up):
        negativo = True
        marcador = "D"
    elif re.search(r"(\bCRED\.?|\bCR|\sC|\dC)$", v_up):
        negativo = False
        marcador = "C"
    elif "-" in v_up or ("(" in v_up and ")" in v_up):
        negativo = True
        marcador = "-"
    elif "+" in v_up:
        negativo = False
        marcador = "+"

    v_clean = re.sub(r"[^0-9,\.]", "", v_up)
    if not v_clean:
        return None, None
    if "," in v_clean and "." in v_clean:
        if v_clean.rfind(",") > v_clean.rfind("."):
            v_clean = v_clean.replace(".", "").replace(",", ".")
        else:
            v_clean = v_clean.replace(",", "")
    elif "," in v_clean:
        v_clean = v_clean.replace(",", ".")
    elif v_clean.count(".") > 1:
        v_clean = v_clean.replace(".", "")

    try:
        val_f = abs(float(v_clean))
        return (-val_f if negativo else val_f), marcador
    except Exception:
        return None, None


def detectar_colunas_extrato(df_raw: pd.DataFrame) -> dict:
    """
    Detecta automaticamente colunas de Data, Descrição, Valor único,
    colunas separadas de Crédito/Entrada e Débito/Saída, e coluna auxiliar de Natureza (C/D).
    """
    col_data = None
    col_desc = None
    col_valor = None
    col_credito = None
    col_debito = None
    col_natureza = None

    for col in df_raw.columns:
        c = str(col).strip().lower()
        c_sem_ac = (
            c.replace("á", "a").replace("à", "a").replace("ã", "a").replace("â", "a")
             .replace("é", "e").replace("ê", "e").replace("í", "i")
             .replace("ó", "o").replace("ô", "o").replace("õ", "o")
             .replace("ú", "u").replace("ç", "c")
        )
        if col_data is None and any(k in c_sem_ac for k in ("data", "dt")):
            col_data = col
            continue
        if col_desc is None and any(k in c_sem_ac for k in ("lancamento", "lan", "descri", "hist", "origem/destino", "estabelecimento", "memorando", "detalhe")):
            col_desc = col
            continue
        if col_credito is None and any(k in c_sem_ac for k in ("credito", "entrada", "receita")) and not any(k in c_sem_ac for k in ("debito", "saida", "despesa")):
            col_credito = col
            continue
        if col_debito is None and any(k in c_sem_ac for k in ("debito", "saida", "despesa")) and not any(k in c_sem_ac for k in ("credito", "entrada", "receita")):
            col_debito = col
            continue
        if col_natureza is None and any(k in c_sem_ac for k in ("tipo", "natureza", "d/c", "c/d", "dc", "operacao", "movimentacao", "sinal")):
            # Só considera coluna de natureza se ela NÃO for majoritariamente numérica
            amostra = df_raw[col].dropna().astype(str).head(15).tolist()
            if amostra and any(any(ch.isalpha() for ch in s) for s in amostra):
                col_natureza = col
                continue
        if col_valor is None and any(k in c_sem_ac for k in ("valor", "val", "r$", "quantia", "montante", "amount")):
            col_valor = col

    # Se encontrou só col_credito ou só col_debito e nenhuma col_valor, usa a existente como col_valor
    if col_valor is None and not (col_credito is not None and col_debito is not None):
        col_valor = col_credito or col_debito
        col_credito = None
        col_debito = None

    return {
        "col_data": col_data,
        "col_desc": col_desc,
        "col_valor": col_valor,
        "col_credito": col_credito,
        "col_debito": col_debito,
        "col_natureza": col_natureza,
    }


def interpretar_natureza_coluna(val_nat) -> bool | None:
    """Interpreta valor de uma coluna auxiliar Tipo/Natureza/D-C. True=Entrada, False=Saída, None=Indefinido."""
    if val_nat is None:
        return None
    s = str(val_nat).strip().upper()
    if not s or s == "NAN":
        return None
    s_clean = (
        s.replace("Á", "A").replace("Ã", "A").replace("É", "E")
         .replace("Í", "I").replace("Ó", "O").replace("Ú", "U").replace("Ç", "C")
    )
    if s_clean in ("C", "CR", "+", "CRED", "CREDITO", "ENTRADA", "RECEITA", "E", "IN"):
        return True
    if s_clean in ("D", "DB", "-", "DEB", "DEBITO", "SAIDA", "DESPESA", "S", "OUT"):
        return False
    if any(k in s_clean for k in ("CREDITO", "ENTRADA", "RECEITA", "RECEB")):
        return True
    if any(k in s_clean for k in ("DEBITO", "SAIDA", "DESPESA", "PAGAMENTO ENVIADO")):
        return False
    return None


def eh_descricao_entrada_extrato(desc: str) -> bool:
    du = str(desc or "").upper()
    return any(k in du for k in PALAVRAS_ENTRADA_EXTRATO)

