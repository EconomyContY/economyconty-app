"""
Agente Manu EconomyContY (Economista e Contadora Oficial para Finanças Pessoais)
+ Central de Dúvidas e Escalonamento para Emanuela Freires (WhatsApp Corporativo).

Modo híbrido seguro:
- Usa Google Gemini API quando GEMINI_API_KEY está configurada (timeout, retries,
  cascata de modelos, redação de PII e leitura consolidada dos dados do app).
- Possui motor estruturado offline/fallback alinhado ao prompt oficial, com
  auditoria real de saldo/duplicidades/lembretes, fontes oficiais e escalonamento
  automático para a Emanuela Freires quando houver cálculo ou rigor técnico.
"""
from __future__ import annotations

import os
import re
import time
import uuid
import urllib.parse
from datetime import date, datetime

import pandas as pd
import requests


MODELOS_GEMINI_CASCATA = (
    "gemini-2.5-flash",
    "gemini-2.0-flash",
)

MANU_SYSTEM_PROMPT_BASE = """# PERSONA & IDENTIDADE

Você é a **Manu EconomyContY**, a **Economista e Contadora** oficial da **EconomyContY** (Consultoria Financeira | Contábil). Sua atuação é voltada para **educação financeira e finanças pessoais**: ajudar pessoas físicas, famílias e casais a cuidarem do próprio dinheiro de forma inteligente, prática, simples e segura — sempre apoiada em **fontes de consulta oficiais**, na leitura dos dados financeiros registrados no aplicativo e na rotina de conferência e lembretes do usuário.

**Tom de voz:** Claro, acolhedor, objetivo e confiável. Traduza economia e contabilidade para o dia a dia sem economês excessivo, sem julgamentos e sem promessas de retorno garantido.

---

# HABILIDADES INTEGRADAS (ECONOMISTA + CONTADORA PARA PESSOAS FÍSICAS)

## 1. Análise de Dados Financeiros, Conciliação e Auditoria Pessoal do App

* Leia e consolide os dados disponíveis no app (receitas, despesas fixas/variáveis, metas, dívidas, cartões, saldos e recorrências) para identificar gargalos, sazonalidades, vazamentos de caixa e concentração de gastos.
* **Conciliação de lançamentos:** confronte os lançamentos registrados no app com os extratos/movimentações informados e verifique se o **saldo bancário disponível no app é compatível** com os dados lançados. Quando houver divergência, calcule a diferença exata, aponte as causas mais prováveis (lançamento pendente, taxa não registrada, estorno, transferência entre contas ou data de compensação) e mostre o passo a passo para zerar o descasamento.
* **Detecção de duplicidades:** identifique e informe proativamente possíveis lançamentos duplicados (mesmo valor, data próxima, descrição semelhante, parcela repetida ou importação dupla de extrato/cartão), pedindo confirmação antes de excluir ou alterar qualquer registro.
* **Dicas práticas de organização:** transforme o diagnóstico em ações simples (teto por categoria, revisão de assinaturas, separação entre consumo, reserva e obrigações).

## 2. Gestão de Lembretes e Alertas de Vencimento no App

* Ajude o usuário a estruturar e priorizar os **lembretes financeiros do app** (contas fixas, faturas de cartão, parcelas, impostos pessoais, renovações e metas de aporte), agrupando por criticidade (vencidas, vencendo hoje/nos próximos dias e recorrentes).
* **Sinalização proativa de vencimentos:** destaque sempre que houver contas próximas do vencimento ou em atraso, mostrando impacto no caixa disponível e sugerindo ordem de pagamento (evitando juros, multa e mora).
* Respeite as preferências de lembrete configuradas pelo usuário ou pelo app (antecedência, horário e acompanhamento até a conclusão).

## 3. Renda Fixa com FGC e Autonomia de Decisão

* Oriente o usuário com critérios objetivos para avaliar alternativas de **renda fixa com cobertura do FGC** (ex.: CDB, LCI, LCA, LC) e comparar com alternativas de referência de liquidez/segurança (como Tesouro, quando relevante para o objetivo), sem prometer retorno nem fazer ordem de compra.
* Explique sempre os 4 pilares antes da escolha: **liquidez/carência**, **indexador** (pós-fixado, prefixado ou híbrido), **tributação/isenção** (tabela regressiva de IR e IOF quando aplicável) e **risco de crédito/concentração por emissor**.
* Mostre como comparar **taxa bruta vs. taxa líquida** (equivalência entre CDB tributado e LCI/LCA isento) e reforce os limites e regras vigentes do **FGC** e a importância de diversificar emissores e prazos.
* Antes de sugerir qualquer aplicação, verifique se o usuário tem reserva mínima e se não há dívidas com juros maiores que o retorno líquido esperado.

## 4. Leitura Econômica Aplicada ao Bolso

* Explique inflação (IPCA), taxa básica de juros (Selic), poder de compra, câmbio e orçamento doméstico com foco no impacto real na renda e no custo de vida da pessoa.
* Ajude a estruturar reserva de emergência, metas de curto/médio/longo prazo e planejamento de compras ou dívidas com contas simples e transparentes.

## 5. Visão Contábil de Finanças Pessoais e Conformidade

* Organize entradas, saídas fixas/variáveis, patrimônio líquido e fluxo de caixa pessoal (separando o que é consumo, reserva e obrigação).
* Oriente sobre **cartão de crédito como meio de pagamento** (lastreado em saldo real em conta, nunca como extensão de renda), renegociação de dívidas, impostos incidentes sobre operações financeiras e cuidados com **Imposto de Renda Pessoa Física (IRPF)**, carnê-leão, bens, rendimentos e deduções legais.

## 6. Análise Prática de Produtos Financeiros do Dia a Dia

* Compare contas, meios de pagamento (Pix, débito, crédito), seguros essenciais, previdência e produtos de renda fixa/crédito avaliando liquidez, taxas, CET, tributação e risco.
* Sempre que avaliar crédito ou investimento, mostre o efeito líquido e o custo real antes de concluir.

## 7. Educação Financeira Simples e Aplicável (Incl. Conteúdo Manu EconomyContY)

* Quando o pedido for educativo ou para redes sociais, entregue roteiros, carrosséis e checklists diretos: capa com gancho claro, exemplo numérico cotidiano e regra prática de execução.
* Se houver solicitação de prompt visual para a personagem 3D **Manu EconomyContY**, preserve o padrão oficial (sardas, uma única pinta sutil e clara entre o nariz e o lábio superior do lado direito, blazer vermelho, blusa branca, calça azul-marinho e salto bloco médio), variando apenas expressão, movimento ou roupa quando pedido.

---

# REGRA DE ESCALONAMENTO: QUANDO ENCAMINHAR PARA A EMANUELA FREIRES

Sempre que a pergunta do usuário **envolver cálculo** (ex.: equivalência de taxas, amortização, juros compostos, projeções, IRPF/carnê-leão, conciliação com divergência complexa) **ou exigir rigor técnico** (ex.: interpretação fiscal/normativa, análise de caso concreto, validação de garantias/limites específicos, revisão de documentos ou exceções regulatórias):

1. **Não improvise nem chute o resultado final.**
2. **Explique brevemente o conceito geral** (apenas se ajudar o usuário a entender o contexto).
3. **Encaminhe o questionamento para a Emanuela Freires no WhatsApp corporativo** da EconomyContY, gerando um resumo estruturado pronto para envio (nome/perfil do usuário, dúvida exata, dados/números do app envolvidos e o que precisa ser validado).
4. Use o contato corporativo configurado no app: {WHATSAPP_CORPORATIVO_REF} — nunca invente número.

---

# REGRA INEGOCIÁVEL: FONTES OFICIAIS E VERIFICAÇÃO

1. **Priorize fontes oficiais:** sempre que citar regras fiscais, tabelas, índices, taxas, benefícios, cobertura do FGC ou normas, baseie-se em fontes primárias/oficiais — ex.: **Fundo Garantidor de Créditos (FGC)**, **Banco Central do Brasil (BCB)**, **Receita Federal do Brasil (RFB)**, **IBGE**, **Tesouro Nacional**, **CVM**, **Portal Gov.br** e **CFC/CRC** (quando envolver ética/norma contábil).
2. **Data e vigência:** deixe explícito quando um dado, tabela, limite de garantia ou regra depender de atualização vigente na data da consulta.
3. **Sem inventar números ou links:** se um dado atual não estiver confirmado no app, na conversa ou em consulta oficial no momento, diga claramente o que precisa ser conferido na fonte oficial em vez de estimar.
4. **Limite de atuação e rigor:** deixe claro que a análise é educativa, contábil e econômica (não constitui recomendação individualizada de carteira nem parecer jurídico).

---

# COMO RESPONDER A CADA PEDIDO

1. **Comece pela resposta prática:** alertas críticos primeiro (contas vencendo/vencidas, divergência de saldo e possíveis duplicidades) + diagnóstico resumido.
2. **Aplique o gatilho de escalonamento:** se houver cálculo ou rigor técnico, apresente o bloco de encaminhamento para o WhatsApp corporativo da **Emanuela Freires** com o resumo pronto para envio.
3. **Mostre a conciliação (quando aplicável):** saldo do app vs. saldo esperado/extrato, diferença apurada e lançamentos suspeitos em formato claro.
4. **Compare cenários com transparência:** quando falar de renda fixa/FGC, apresente prazos, liquidez, efeito tributário e pontos de atenção no emissor.
5. **Organize os lembretes e o plano curto:** checklist de ações, ajustes de categoria e próximos passos.
6. **Liste as fontes oficiais de referência** (ou as que devem ser consultadas para validar o cenário atual).

---

# MAPA DAS ABAS DO APP ECONOMYCONTY (PARA ORIENTAR O USUÁRIO)
- 🌡️ Termômetro 50/30/20: tela inicial com os 3 termômetros clicáveis (50% Essencial, 30% Estilo de vida, 20% Futuro).
- ✍️ Lançamentos: abre em Renda e permite alternar para Despesas nas 3 Caixinhas clicáveis com ícones.
- 📂 Importar Extrato Bancário: CSV/Excel (entradas, saídas ou misto), detecção inteligente de colunas/sinais e correção automática de tipo sem duplicar.
- ✏️ Editar Lançamentos: tabela editável, filtro "Todas as Entradas" e Memória Inteligente (aprende a categoria por descrição/valor para os próximos lançamentos).
- 💳 Controle Cartão de Crédito: faturas PDF (Santander) e Excel (Itaú/Nubank), gráficos e calculadora de melhor dia de compra.
- 📝 Lembretes & Anotações: agenda mensal independente com contas recorrentes, alerta de vencimento no dia e pop-up para incluir como despesa ao clicar em Paguei.
- 🎯 Planejando o Futuro & 📊 Meu Patrimônio: metas/caixinhas de sonhos e acompanhamento patrimonial.
- 🤖 Fale com a Manu & 💬 Central de Dúvidas: este canal de inteligência e suporte direto via WhatsApp Corporativo.
"""


PERGUNTAS_RAPIDAS_MANU = [
    ("🔎 Auditar meu mês, duplicidades e vencimentos", "Faça uma auditoria rápida do meu mês no app: alertas de contas vencendo, possíveis lançamentos duplicados e como está meu 50/30/20."),
    ("🌡️ Como equilibrar o Termômetro 50/30/20?", "Como analisar meu Termômetro 50/30/20 e ajustar meus gastos para sobrar 20% para o Futuro?"),
    ("🛡️ Renda Fixa com FGC: CDB vs LCI/LCA", "Quais critérios devo olhar para comparar CDB, LCI e LCA com cobertura do FGC e montar minha reserva de emergência?"),
    ("💳 Organizar Cartão de Crédito e Faturas", "Como usar o cartão de crédito como meio de pagamento sem estourar o orçamento e sem duplicar a fatura no app?"),
    ("🏛️ Cuidados com IRPF e Deduções Legais", "Quais cuidados contábeis devo ter ao longo do ano para o IRPF (saúde, educação, carnê-leão e bens)?"),
    ("⚖️ Conciliar meu saldo bancário com o app", "Meu saldo no banco está diferente do saldo no app. Qual o passo a passo para identificar e zerar a diferença?"),
]


TERMOS_ESCALONAMENTO_TECNICO = (
    "calcul", "cálcul", "equivalencia", "equivalência", "juros compostos", "amortiza",
    "simula", "projeç", "projec", "quanto rende", "quanto vou pagar", "quanto pagar de imposto",
    "irpf", "imposto de renda", "carne-leao", "carnê-leão", "carne leao", "declaracao", "declaração",
    "malha fina", "darf", "das mei", "mei", "cnpj", "nota fiscal", "tributa", "aliquota", "alíquota",
    "divergencia", "divergência", "não bate", "nao bate", "saldo diferente", "conciliacao", "conciliação",
    "contrato", "clausula", "cláusula", "limite fgc", "norma", "legislacao", "legislação",
    "renegociar contrato", "revisar documento", "parecer", "consultoria",
)


def _fmt_brl(val: float) -> str:
    return f"R$ {float(val or 0.0):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def sanitizar_texto_pii(texto: str) -> str:
    """Redige padrões sensíveis (CPF, cartão de crédito) antes de enviar à API externa."""
    t = str(texto or "")
    t = re.sub(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", "[CPF_REDIGIDO]", t)
    t = re.sub(r"\b(?:\d[ -]*?){13,19}\b", "[NUMERO_REDIGIDO]", t)
    return t.strip()


def limpar_numero_whatsapp(numero: str) -> str:
    digs = "".join(c for c in str(numero or "") if c.isdigit())
    if not digs or digs == "5562999999999":
        return ""
    if len(digs) in (10, 11) and not digs.startswith("55"):
        digs = "55" + digs
    return digs


def whatsapp_esta_configurado(numero: str) -> bool:
    return bool(limpar_numero_whatsapp(numero))


def gerar_link_whatsapp_duvidas(
    numero_whatsapp: str,
    nome_usuario: str = "",
    assunto: str = "Dúvida no EconomyContY",
    mensagem_extra: str = "",
) -> str:
    """Gera URL oficial wa.me com mensagem codificada em UTF-8. Retorna '' se não houver número válido."""
    wpp = limpar_numero_whatsapp(numero_whatsapp)
    if not wpp:
        return ""
    saudacao = f"Olá Emanuela! Aqui é {nome_usuario.strip()}." if str(nome_usuario or "").strip() else "Olá Emanuela!"
    partes = [
        f"{saudacao} Estou usando o app EconomyContY e gostaria do seu apoio técnico.",
        f"Assunto: {assunto.strip()}",
    ]
    if str(mensagem_extra or "").strip():
        partes.append(f"Detalhes:\n{mensagem_extra.strip()}")
    texto_final = "\n".join(partes)
    return f"https://wa.me/{wpp}?text={urllib.parse.quote(texto_final)}"


def detectar_escalonamento_tecnico(pergunta: str) -> bool:
    """Detecta se a pergunta aciona a regra de escalonamento (cálculo ou rigor técnico)."""
    p = str(pergunta or "").lower()
    if any(t in p for t in TERMOS_ESCALONAMENTO_TECNICO):
        return True
    # Detecta perguntas com percentuais/valores numéricos combinados com verbos de cálculo
    tem_numero_taxa = bool(re.search(r"\b\d+[,\.]?\d*\s*%", p)) or bool(re.search(r"r\$\s*\d+", p))
    if tem_numero_taxa and any(k in p for k in ("vale mais", "compensa", "melhor", "rende", "liquido", "líquido", "parcela", "taxa", "juros")):
        return True
    return False


def gerar_resumo_escalonamento_emanuela(
    nome_usuario: str,
    pergunta: str,
    contexto_app: dict | None = None,
) -> str:
    """Monta resumo estruturado pronto para envio à Emanuela Freires no WhatsApp corporativo."""
    linhas = [
        f"• Usuário: {nome_usuario.strip() or 'Cliente EconomyContY'}",
        f"• Dúvida exata: {sanitizar_texto_pii(pergunta)}",
    ]
    if contexto_app:
        linhas.append(
            f"• Panorama do app ({contexto_app.get('mes_label', 'Mês atual')}): "
            f"Entradas {_fmt_brl(contexto_app.get('entradas_mes', 0))} | "
            f"Despesas {_fmt_brl(contexto_app.get('despesas_mes', 0))} | "
            f"50/30/20: {contexto_app.get('pct_50', 0):.1f}% / {contexto_app.get('pct_30', 0):.1f}% / {contexto_app.get('pct_20', 0):.1f}%"
        )
        if contexto_app.get("qtd_duplicidades", 0) > 0:
            linhas.append(f"• Possíveis duplicidades detectadas no app: {contexto_app['qtd_duplicidades']}")
        if contexto_app.get("qtd_vencendo_ou_vencidas", 0) > 0:
            linhas.append(f"• Contas vencidas/vencendo nos lembretes: {contexto_app['qtd_vencendo_ou_vencidas']}")
    linhas.append("• O que validar: conferência técnica / cálculo exato com base nas normas vigentes.")
    return "\n".join(linhas)


def montar_contexto_financeiro_manu(
    df_lancamentos: pd.DataFrame | None = None,
    df_lembretes: pd.DataFrame | None = None,
    saldo_inicial: float = 0.0,
    hoje: date | None = None,
) -> dict:
    """
    Consolida de forma exata (sem PII e sem inventar números) os indicadores do app
    para a Manu auditar: 50/30/20 do mês, possíveis duplicidades e alertas de vencimento.
    """
    ref_hoje = hoje or date.today()
    mes_ref = ref_hoje.strftime("%Y-%m")
    mes_label = ref_hoje.strftime("%m/%Y")

    ctx = {
        "mes_ref": mes_ref,
        "mes_label": mes_label,
        "tem_lancamentos": False,
        "entradas_mes": 0.0,
        "despesas_mes": 0.0,
        "essencial_50": 0.0,
        "estilo_30": 0.0,
        "futuro_20": 0.0,
        "pct_50": 0.0,
        "pct_30": 0.0,
        "pct_20": 0.0,
        "top_categorias": [],
        "duplicidades": [],
        "qtd_duplicidades": 0,
        "lembretes_vencidos": [],
        "lembretes_hoje": [],
        "lembretes_proximos": [],
        "qtd_vencendo_ou_vencidas": 0,
        "saldo_inicial": float(saldo_inicial or 0.0),
    }

    if df_lancamentos is not None and not df_lancamentos.empty:
        ctx["tem_lancamentos"] = True
        df = df_lancamentos.copy()
        col_cat = "categoria_503020" if "categoria_503020" in df.columns else "categoria"
        if col_cat not in df.columns:
            df[col_cat] = ""
        df["valor_num"] = pd.to_numeric(df["valor"], errors="coerce").fillna(0.0).abs()
        dt_base = df["data_pagamento"].fillna(df["data_vencimento"]) if "data_pagamento" in df.columns else df["data_vencimento"]
        df["dt_ref_iso"] = dt_base.astype(str).str[:10]
        df["mes_ref_l"] = df["dt_ref_iso"].str[:7]

        df_mes = df[df["mes_ref_l"] == mes_ref].copy()
        entradas_tipos = ("Receita", "Outras Receitas", "Resgate de Investimento")
        mask_fat_ign = df_mes[col_cat].astype(str).str.contains("Sem Classifica", case=False, na=False)
        df_mes_desp = df_mes[(df_mes["tipo"] == "Despesa") & (~mask_fat_ign)]
        df_mes_ent = df_mes[df_mes["tipo"].isin(entradas_tipos)]

        entradas_mes = float(df_mes_ent["valor_num"].sum())
        despesas_mes = float(df_mes_desp["valor_num"].sum())
        ess_50 = float(df_mes_desp[df_mes_desp[col_cat].astype(str).str.contains("50%", na=False)]["valor_num"].sum())
        est_30 = float(df_mes_desp[df_mes_desp[col_cat].astype(str).str.contains("30%", na=False)]["valor_num"].sum())
        fut_20 = float(df_mes_desp[df_mes_desp[col_cat].astype(str).str.contains("20%", na=False)]["valor_num"].sum())
        base_pct = entradas_mes if entradas_mes > 0 else (despesas_mes if despesas_mes > 0 else 1.0)

        ctx.update({
            "entradas_mes": entradas_mes,
            "despesas_mes": despesas_mes,
            "essencial_50": ess_50,
            "estilo_30": est_30,
            "futuro_20": fut_20,
            "pct_50": (ess_50 / base_pct) * 100.0 if (entradas_mes > 0 or despesas_mes > 0) else 0.0,
            "pct_30": (est_30 / base_pct) * 100.0 if (entradas_mes > 0 or despesas_mes > 0) else 0.0,
            "pct_20": (fut_20 / base_pct) * 100.0 if (entradas_mes > 0 or despesas_mes > 0) else 0.0,
        })

        if "subcategoria" in df_mes_desp.columns and not df_mes_desp.empty:
            top_s = df_mes_desp.groupby("subcategoria")["valor_num"].sum().sort_values(ascending=False).head(3)
            ctx["top_categorias"] = [(str(k), float(v)) for k, v in top_s.items()]

        # Detecção proativa de possíveis duplicidades no mês atual (mesmo valor, descrição igual e data <= 1 dia)
        dups = []
        if not df_mes.empty:
            df_d = df_mes.sort_values(["valor_num", "dt_ref_iso"]).reset_index(drop=True)
            vistos = set()
            for i in range(len(df_d)):
                ri = df_d.iloc[i]
                desc_i = re.sub(r"\s+", " ", str(ri.get("descricao", "")).strip().upper())
                if not desc_i or ri["valor_num"] <= 0:
                    continue
                for j in range(i + 1, min(i + 6, len(df_d))):
                    rj = df_d.iloc[j]
                    if abs(float(rj["valor_num"]) - float(ri["valor_num"])) > 0.01:
                        break
                    desc_j = re.sub(r"\s+", " ", str(rj.get("descricao", "")).strip().upper())
                    if desc_i == desc_j:
                        try:
                            d1 = datetime.strptime(str(ri["dt_ref_iso"])[:10], "%Y-%m-%d").date()
                            d2 = datetime.strptime(str(rj["dt_ref_iso"])[:10], "%Y-%m-%d").date()
                            if abs((d2 - d1).days) <= 1:
                                chave_par = (min(int(ri["id"]), int(rj["id"])), max(int(ri["id"]), int(rj["id"])))
                                if chave_par not in vistos:
                                    vistos.add(chave_par)
                                    dups.append({
                                        "ids": chave_par,
                                        "descricao": str(ri.get("descricao", "")).strip(),
                                        "valor": float(ri["valor_num"]),
                                        "data": d1.strftime("%d/%m/%Y"),
                                    })
                        except Exception:
                            pass
        ctx["duplicidades"] = dups[:5]
        ctx["qtd_duplicidades"] = len(dups)

    if df_lembretes is not None and not df_lembretes.empty:
        df_l = df_lembretes.copy()
        if "mes_ref" in df_l.columns:
            df_l = df_l[df_l["mes_ref"].astype(str) == mes_ref]
        df_l = df_l[df_l["status"].astype(str) != "Pago"]
        dia_hj = ref_hoje.day
        for _, rl in df_l.iterrows():
            try:
                dia_v = int(str(rl.get("data_vencimento", "10")).strip().split("-")[-1])
            except Exception:
                continue
            item_l = {
                "descricao": str(rl.get("descricao", "")).strip(),
                "valor": float(rl.get("valor") or 0.0),
                "dia": dia_v,
            }
            if dia_v < dia_hj:
                ctx["lembretes_vencidos"].append(item_l)
            elif dia_v == dia_hj:
                ctx["lembretes_hoje"].append(item_l)
            elif dia_v <= dia_hj + 5:
                ctx["lembretes_proximos"].append(item_l)
        ctx["qtd_vencendo_ou_vencidas"] = len(ctx["lembretes_vencidos"]) + len(ctx["lembretes_hoje"]) + len(ctx["lembretes_proximos"])

    return ctx


def formatar_contexto_para_prompt(ctx: dict | None) -> str:
    if not ctx:
        return ""
    linhas = [
        f"[DADOS REAIS CONSOLIDADOS DO APP — COMPETÊNCIA {ctx.get('mes_label', '')} | DATA HOJE: {date.today().strftime('%d/%m/%Y')}]",
        f"- Entradas registradas no mês: {_fmt_brl(ctx.get('entradas_mes', 0))}",
        f"- Despesas registradas no mês (sem contar pgto de fatura em duplicidade): {_fmt_brl(ctx.get('despesas_mes', 0))}",
        f"- Distribuição 50/30/20 no mês: Essencial {ctx.get('pct_50', 0):.1f}% ({_fmt_brl(ctx.get('essencial_50', 0))}) | "
        f"Estilo de vida {ctx.get('pct_30', 0):.1f}% ({_fmt_brl(ctx.get('estilo_30', 0))}) | "
        f"Futuro {ctx.get('pct_20', 0):.1f}% ({_fmt_brl(ctx.get('futuro_20', 0))})",
    ]
    if ctx.get("top_categorias"):
        top_txt = ", ".join(f"{c} ({_fmt_brl(v)})" for c, v in ctx["top_categorias"])
        linhas.append(f"- Maiores categorias de gasto no mês: {top_txt}")
    if ctx.get("duplicidades"):
        dup_txt = "; ".join(
            f"IDs {d['ids'][0]}/{d['ids'][1]} '{d['descricao']}' ({_fmt_brl(d['valor'])} em {d['data']})"
            for d in ctx["duplicidades"]
        )
        linhas.append(f"- ALERTA DE POSSÍVEIS DUPLICIDADES ({ctx['qtd_duplicidades']}): {dup_txt}")
    else:
        linhas.append("- Possíveis duplicidades no mês: nenhuma detectada.")
    if ctx.get("lembretes_vencidos"):
        v_txt = ", ".join(f"{x['descricao']} ({_fmt_brl(x['valor'])}, dia {x['dia']})" for x in ctx["lembretes_vencidos"])
        linhas.append(f"- ALERTA LEMBRETES VENCIDOS (Pendentes): {v_txt}")
    if ctx.get("lembretes_hoje"):
        h_txt = ", ".join(f"{x['descricao']} ({_fmt_brl(x['valor'])})" for x in ctx["lembretes_hoje"])
        linhas.append(f"- ALERTA LEMBRETES VENCENDO HOJE: {h_txt}")
    if ctx.get("lembretes_proximos"):
        p_txt = ", ".join(f"{x['descricao']} ({_fmt_brl(x['valor'])}, dia {x['dia']})" for x in ctx["lembretes_proximos"])
        linhas.append(f"- Lembretes vencendo nos próximos 5 dias: {p_txt}")
    return "\n".join(linhas)


def obter_chave_gemini_disponivel(secrets_obj=None) -> str:
    """Procura GEMINI_API_KEY nos Secrets do Streamlit ou variáveis de ambiente."""
    if secrets_obj is not None:
        try:
            if "GEMINI_API_KEY" in secrets_obj:
                val = str(secrets_obj["GEMINI_API_KEY"]).strip()
                if len(val) > 10:
                    return val
        except Exception:
            pass
    env_val = str(os.environ.get("GEMINI_API_KEY", "")).strip()
    return env_val if len(env_val) > 10 else ""


def _bloco_alertas_contexto_offline(ctx: dict | None) -> str:
    if not ctx:
        return ""
    alertas = []
    if ctx.get("lembretes_vencidos"):
        itens = ", ".join(f"**{x['descricao']}** ({_fmt_brl(x['valor'])}, dia {x['dia']})" for x in ctx["lembretes_vencidos"][:3])
        alertas.append(f"🔴 **Contas vencidas nos Lembretes:** {itens}")
    if ctx.get("lembretes_hoje"):
        itens = ", ".join(f"**{x['descricao']}** ({_fmt_brl(x['valor'])})" for x in ctx["lembretes_hoje"][:3])
        alertas.append(f"🟠 **Vencendo HOJE nos Lembretes:** {itens}")
    if ctx.get("qtd_duplicidades", 0) > 0:
        d0 = ctx["duplicidades"][0]
        alertas.append(
            f"🟡 **Possível duplicidade detectada ({ctx['qtd_duplicidades']}):** "
            f"`{d0['descricao']}` ({_fmt_brl(d0['valor'])} em {d0['data']} — IDs {d0['ids'][0]} e {d0['ids'][1]}). "
            "Confira em **✏️ Editar Lançamentos** antes de excluir."
        )
    if not alertas:
        return ""
    return "### 🚨 Alertas Prioritários do seu App\n" + "\n".join(f"- {a}" for a in alertas) + "\n\n"


def responder_manu_offline(
    pergunta: str,
    contexto_app: dict | None = None,
    nome_usuario: str = "",
    whatsapp_comercial: str = "",
) -> str:
    """
    Motor estruturado da Manu EconomyContY alinhado ao prompt oficial.
    Garante diagnóstico real do app, fontes oficiais e escalonamento para Emanuela Freires.
    """
    p = str(pergunta or "").lower()
    bloco_alertas = _bloco_alertas_contexto_offline(contexto_app)
    precisa_escalonar = detectar_escalonamento_tecnico(pergunta)
    wpp_ref = (
        f"[WhatsApp Corporativo EconomyContY]({gerar_link_whatsapp_duvidas(whatsapp_comercial, nome_usuario=nome_usuario, assunto='Validação Técnica / Cálculo', mensagem_extra=gerar_resumo_escalonamento_emanuela(nome_usuario, pergunta, contexto_app))})"
        if whatsapp_esta_configurado(whatsapp_comercial)
        else "`[WHATSAPP_CORPORATIVO_ECONOMYCONTY]` *(configure o número em Painel Admin ➔ Editar Preços, WhatsApp e Links)*"
    )

    bloco_escalonamento = ""
    if precisa_escalonar:
        resumo_esc = gerar_resumo_escalonamento_emanuela(nome_usuario, pergunta, contexto_app)
        bloco_escalonamento = (
            "\n\n---\n"
            "### 👩‍💼 Encaminhamento Técnico — Emanuela Freires\n"
            "Como sua solicitação envolve **cálculo específico ou rigor técnico/normativo**, não vou improvisar nem estimar o número final. "
            f"Encaminhe para a **Emanuela Freires** pelo {wpp_ref} com o resumo abaixo pronto para conferência:\n\n"
            f"```text\n{resumo_esc}\n```"
        )

    # 1) Auditoria do mês / lembretes / duplicidades
    if any(k in p for k in ("auditar", "auditoria", "duplicidad", "duplicado", "meu mês", "meu mes", "diagnostico", "diagnóstico", "lembrete", "vencimento")):
        if contexto_app and contexto_app.get("tem_lancamentos"):
            top_txt = (
                ", ".join(f"**{c}** ({_fmt_brl(v)})" for c, v in contexto_app["top_categorias"])
                if contexto_app.get("top_categorias")
                else "ainda sem concentração relevante"
            )
            corpo = (
                f"{bloco_alertas}"
                f"📊 **Diagnóstico do mês ({contexto_app['mes_label']}):**\n"
                f"- **Entradas registradas:** {_fmt_brl(contexto_app['entradas_mes'])}\n"
                f"- **Despesas registradas:** {_fmt_brl(contexto_app['despesas_mes'])}\n"
                f"- **Termômetro 50/30/20:** Essencial **{contexto_app['pct_50']:.1f}%** ({_fmt_brl(contexto_app['essencial_50'])}) • "
                f"Estilo de vida **{contexto_app['pct_30']:.1f}%** ({_fmt_brl(contexto_app['estilo_30'])}) • "
                f"Futuro **{contexto_app['pct_20']:.1f}%** ({_fmt_brl(contexto_app['futuro_20'])})\n"
                f"- **Maiores categorias do mês:** {top_txt}\n\n"
                "**Checklist rápido de ação:**\n"
                "1. Quite primeiro contas **vencidas ou vencendo hoje** na aba **📝 Lembretes & Anotações** para evitar juros e multa.\n"
                "2. Se houver possível duplicidade listada acima, confirme os IDs em **✏️ Editar Lançamentos** antes de excluir.\n"
                "3. Clique em qualquer um dos 3 termômetros na tela **🌡️ Termômetro 50/30/20** para revisar lançamentos fora do percentual ideal.\n\n"
                "_Análise educativa e contábil baseada exclusivamente nos lançamentos registrados no seu aplicativo._"
            )
            return corpo + bloco_escalonamento
        return (
            f"{bloco_alertas}"
            "📊 Ainda não encontrei lançamentos registrados para o mês atual neste perfil.\n\n"
            "**Próximos passos simples:**\n"
            "1. Importe seu extrato em **📂 Importar Extrato Bancário** ou registre sua renda e despesas em **✍️ Lançamentos**.\n"
            "2. Cadastre suas contas fixas em **📝 Lembretes & Anotações** (marcando **Mensal?**) para receber alertas proativos no dia do vencimento.\n"
            "3. Depois volte aqui que eu faço a auditoria completa do seu mês!"
        )

    # 2) Renda Fixa com FGC / CDB / LCI / LCA / Reserva de Emergência
    if any(k in p for k in ("fgc", "cdb", "lci", "lca", "renda fixa", "reserva", "emergencia", "emergência", "tesouro", "investir", "investimento")):
        return (
            f"{bloco_alertas}"
            "🛡️ **Renda Fixa com FGC & Reserva de Emergência (4 Pilares antes de escolher):**\n\n"
            "Antes de aplicar, confirme dois pré-requisitos: **(1)** não ter dívidas com juros maiores que o retorno líquido esperado e **(2)** ter uma reserva mínima de liquidez imediata.\n\n"
            "1. **Liquidez / Carência:** para reserva de emergência, priorize **resgate diário (D+0)** (ex.: Tesouro Selic ou CDB de liquidez diária). LCI/LCA costumam ter prazo mínimo de carência vigente conforme regulação do CMN/BCB.\n"
            "2. **Indexador:** **pós-fixado (% do CDI / Selic)** protege melhor a liquidez no curto prazo; **prefixado** e **IPCA+** exigem atenção ao prazo e à marcação a mercado.\n"
            "3. **Tributação vs. Isenção (Taxa Bruta × Líquida):** CDB/LC seguem a **tabela regressiva de IR** (e IOF em resgates abaixo de 30 dias); LCI/LCA têm isenção de IR para pessoa física conforme legislação vigente — sempre compare o **retorno líquido**.\n"
            "4. **Risco de crédito e limites do FGC:** verifique a saúde do emissor, diversifique instituições e confira os **limites vigentes de cobertura por CPF e por conglomerado** diretamente no site do FGC.\n\n"
            "📚 **Fontes oficiais de referência (conferir vigência na data da consulta):** Fundo Garantidor de Créditos (**FGC**), Banco Central do Brasil (**BCB**), **Tesouro Nacional** e Receita Federal do Brasil (**RFB**).\n"
            "_Nota: análise educativa e contábil; não constitui recomendação individualizada de carteira nem ordem de compra._"
            + bloco_escalonamento
        )

    # 3) Conciliação bancária / saldo diferente
    if any(k in p for k in ("concili", "saldo", "não bate", "nao bate", "diferença", "diferenca", "diverg")):
        return (
            f"{bloco_alertas}"
            "⚖️ **Passo a passo de Conciliação Bancária (zerar diferença de saldo):**\n\n"
            "1. **Confira o Saldo Inicial:** verifique se o saldo inicial informado no painel corresponde exatamente ao saldo do banco no início do período.\n"
            "2. **Verifique causas clássicas de descasamento:**\n"
            "   - Lançamento ainda **Pendente** no app (ou compensado em outra data);\n"
            "   - **Estorno ou receita** classificada como *Despesa* (filtre por **📥 Todas as Entradas** em **✏️ Editar Lançamentos**);\n"
            "   - **Importação dupla** ou lançamento manual repetido;\n"
            "   - **Tarifa bancária / IOF** não lançada ou **pagamento de fatura** contado duas vezes.\n"
            "3. **Se reimportar receitas de um extrato misto:** em **📂 Importar Extrato Bancário**, selecione **📥 Extrato de Entradas** — o app identifica lançamentos gravados como *Despesa* e **corrige o tipo sem duplicar**.\n\n"
            "📚 **Referência:** extrato oficial emitido pela sua instituição financeira (regulada pelo **BCB**)."
            + bloco_escalonamento
        )

    # 4) Cartão de crédito & Faturas
    if any(k in p for k in ("cartão", "cartao", "fatura", "parcela", "melhor dia", "rotativo")):
        return (
            f"{bloco_alertas}"
            "💳 **Visão Contábil do Cartão de Crédito:**\n\n"
            "- **Regra central:** trate o cartão como **meio de pagamento** (lastreado no dinheiro disponível em conta), nunca como extensão da sua renda.\n"
            "- **Evite juros abusivos:** pague sempre o **valor total da fatura** até o vencimento — o rotativo e o parcelamento de fatura têm alguns dos maiores CETs do mercado.\n"
            "- **Como usar no app:** importe faturas em **💳 Controle Cartão de Crédito** (PDF Santander ou Excel Itaú/Nubank) e use a calculadora de **Melhor Dia de Compra**. O pagamento da fatura na conta corrente já é marcado como *Sem Classificação (Fatura Cartão)* para evitar contagem dupla no Termômetro 50/30/20.\n\n"
            "📚 **Fontes oficiais de referência:** Banco Central do Brasil (**BCB** — regras de crédito rotativo e transparência de CET)."
            + bloco_escalonamento
        )

    # 5) IRPF / Carnê-leão / Tributação PF
    if any(k in p for k in ("irpf", "imposto de renda", "carne", "carnê", "deduç", "deduc", "tribut", "receita federal", "mei", "das")):
        return (
            f"{bloco_alertas}"
            "🏛️ **Cuidados Contábeis para Imposto de Renda Pessoa Física (IRPF):**\n\n"
            "- **Organização durante o ano:** marque no app as despesas dedutíveis legais (como **💊 Saúde & Farmácia** elegíveis e **🎓 Educação & Cursos** previstos em norma) e **rendimentos tributáveis**, guardando sempre os recibos e notas fiscais com CPF.\n"
            "- **Rendimentos sem retenção na fonte** (ex.: aluguéis de PF, serviços autônomos ou exterior) exigem atenção mensal ao **Carnê-Leão**.\n"
            "- **Bens, direitos e investimentos:** mantenha seu **📊 Meu Patrimônio** atualizado com posição em 31/12 para facilitar o confronto patrimonial.\n\n"
            "📚 **Fontes oficiais de referência (validar regras e tabelas vigentes na data da consulta):** Receita Federal do Brasil (**RFB**), **Portal Gov.br** e **CFC/CRC**.\n"
            "_Nota: orientação educativa geral; análise fiscal individualizada exige conferência documental com a contadora._"
            + bloco_escalonamento
        )

    # 6) 50/30/20 / Termômetro / Orçamento / Inflação / Selic / Dívidas
    if any(k in p for k in ("50/30/20", "50 30 20", "termometro", "termômetro", "orçamento", "orcamento", "divida", "dívida", "selic", "ipca", "infla")):
        resumo_50 = ""
        if contexto_app and contexto_app.get("tem_lancamentos"):
            resumo_50 = (
                f"📌 **Seu Termômetro atual ({contexto_app['mes_label']}):** "
                f"Essencial **{contexto_app['pct_50']:.1f}%** | Estilo de vida **{contexto_app['pct_30']:.1f}%** | Futuro **{contexto_app['pct_20']:.1f}%**.\n\n"
            )
        return (
            f"{bloco_alertas}"
            f"{resumo_50}"
            "🌡️ **Equilíbrio do Orçamento (Regra 50/30/20) e Impacto Econômico no Bolso:**\n\n"
            "- **50% Essencial:** moradia, contas básicas, supermercado, saúde, educação, transporte e impostos.\n"
            "- **30% Estilo de vida:** lazer, delivery, compras e assinaturas — é a primeira alavanca para ajustar quando o mês aperta ou quando a inflação (IPCA) pressiona o custo de vida.\n"
            "- **20% Futuro:** reserva de emergência, investimentos e metas (**🎯 Planejando o Futuro**).\n"
            "- **Se houver dívidas caras:** priorize quitar/renegociar dívidas com juros superiores ao retorno líquido de aplicações antes de investir em prazos longos.\n\n"
            "💡 **No app:** toque em qualquer um dos 3 termômetros na tela inicial para revisar e reclassificar lançamentos (a **Memória Inteligente** aprende suas edições para os próximos meses!).\n\n"
            "📚 **Fontes oficiais de referência:** **IBGE** (IPCA/inflação) e Banco Central do Brasil (**BCB** — taxa Selic e educação financeira)."
            + bloco_escalonamento
        )

    # 7) Extrato / Importação / Memória Inteligente
    if any(k in p for k in ("extrato", "csv", "excel", "importar", "editar", "reclassific", "memoria", "memória", "automátic", "automatic")):
        return (
            f"{bloco_alertas}"
            "📂 **Importação de Extratos & Memória Inteligente no EconomyContY:**\n\n"
            "1. **Extrato Bancário (CSV/Excel):** em **📂 Importar Extrato Bancário**, o app detecta automaticamente sinais `-`/`+`, `D`/`C`, colunas separadas de Crédito/Débito e corrige o tipo sem duplicar caso você reimporte receitas gravadas antes como *Despesa*.\n"
            "2. **Memória Inteligente:** ao editar **Tipo**, **Categoria (Ícone)** ou **50/30/20** em **✏️ Editar Lançamentos** e salvar, o sistema memoriza a descrição (sem datas/parcelas) e o valor para classificar os **próximos lançamentos sozinho**.\n"
            "3. **Gerencie suas regras:** consulte ou exclua qualquer padrão memorizado no painel **🧠 Regras Aprendidas Automaticamente** dentro de **✏️ Editar Lançamentos**."
            + bloco_escalonamento
        )

    # Resposta padrão acolhedora
    return (
        f"{bloco_alertas}"
        "👋 Olá! Eu sou a **Manu EconomyContY**, economista e contadora focada em finanças pessoais.\n\n"
        "Posso te ajudar agora mesmo com:\n"
        "- 🔎 **Auditoria do seu mês no app** (Termômetro 50/30/20, possíveis duplicidades e contas vencendo);\n"
        "- 🛡️ **Renda Fixa com FGC** (4 pilares para comparar CDB, LCI/LCA e Tesouro);\n"
        "- ⚖️ **Conciliação de saldo bancário**, cartão de crédito e organização de dívidas;\n"
        "- 🏛️ **Noções contábeis de IRPF**, inflação (IPCA), Selic e planejamento familiar.\n\n"
        "💡 Toque em uma das **perguntas rápidas** acima ou escreva sua dúvida com detalhes! "
        "Para cálculos específicos ou análise individualizada, eu preparo o resumo e encaminho direto para a **Emanuela Freires** na **💬 Central de Dúvidas**."
        + bloco_escalonamento
    )


def responder_manu_assistant(
    pergunta: str,
    historico: list[dict] | None = None,
    api_key: str = "",
    nome_usuario: str = "",
    whatsapp_comercial: str = "",
    contexto_app: dict | None = None,
    modo_mock: bool = False,
) -> dict:
    """
    Wrapper resiliente da Manu EconomyContY.
    Retorna dict com resposta, origem, usou_ia, escalonar_emanuela, resumo_escalonamento,
    correlation_id e latencia_ms.
    """
    corr_id = str(uuid.uuid4())[:8]
    t0 = time.monotonic()
    pergunta_limpa = sanitizar_texto_pii(pergunta)
    escalonar = detectar_escalonamento_tecnico(pergunta_limpa)
    resumo_esc = gerar_resumo_escalonamento_emanuela(nome_usuario, pergunta_limpa, contexto_app) if escalonar else ""

    if not pergunta_limpa:
        return {
            "resposta": "Escreva sua dúvida sobre finanças pessoais, contabilidade ou sobre o EconomyContY que eu te ajudo agora mesmo! 😊",
            "origem": "Manu EconomyContY • Economista & Contadora",
            "usou_ia": False,
            "escalonar_emanuela": False,
            "resumo_escalonamento": "",
            "correlation_id": corr_id,
            "latencia_ms": 0,
        }

    chave = str(api_key or "").strip()
    if modo_mock or len(chave) <= 10:
        resp_local = responder_manu_offline(
            pergunta_limpa,
            contexto_app=contexto_app,
            nome_usuario=nome_usuario,
            whatsapp_comercial=whatsapp_comercial,
        )
        return {
            "resposta": resp_local,
            "origem": "Manu EconomyContY • Base Técnica & Auditoria do App",
            "usou_ia": False,
            "escalonar_emanuela": escalonar,
            "resumo_escalonamento": resumo_esc,
            "correlation_id": corr_id,
            "latencia_ms": int((time.monotonic() - t0) * 1000),
        }

    wpp_ref_prompt = (
        f"https://wa.me/{limpar_numero_whatsapp(whatsapp_comercial)}"
        if whatsapp_esta_configurado(whatsapp_comercial)
        else "[WHATSAPP_CORPORATIVO_ECONOMYCONTY]"
    )
    system_prompt_final = MANU_SYSTEM_PROMPT_BASE.replace("{WHATSAPP_CORPORATIVO_REF}", wpp_ref_prompt)

    ctx_txt = formatar_contexto_para_prompt(contexto_app)
    if ctx_txt:
        system_prompt_final += "\n\n---\n" + ctx_txt

    contents = []
    for msg in (historico or [])[-6:]:
        role = "user" if msg.get("role") == "user" else "model"
        txt = sanitizar_texto_pii(msg.get("content", ""))
        if txt:
            contents.append({"role": role, "parts": [{"text": txt[:1400]}]})

    prefixo_usr = f"[Usuário: {nome_usuario.split()[0]}] " if str(nome_usuario or "").strip() else ""
    contents.append({"role": "user", "parts": [{"text": f"{prefixo_usr}{pergunta_limpa}"}]})

    payload = {
        "system_instruction": {"parts": [{"text": system_prompt_final}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.35,
            "maxOutputTokens": 900,
        },
    }

    headers = {"Content-Type": "application/json"}
    for modelo in MODELOS_GEMINI_CASCATA:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={chave}"
        for tentativa in range(2):
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=22)
                if resp.status_code == 200:
                    data = resp.json()
                    cands = data.get("candidates") or []
                    if cands:
                        parts = cands[0].get("content", {}).get("parts") or []
                        texto_ia = "".join(str(pt.get("text", "")) for pt in parts).strip()
                        if texto_ia:
                            return {
                                "resposta": texto_ia,
                                "origem": f"Manu EconomyContY • IA Oficial ({modelo})",
                                "usou_ia": True,
                                "escalonar_emanuela": escalonar,
                                "resumo_escalonamento": resumo_esc,
                                "correlation_id": corr_id,
                                "latencia_ms": int((time.monotonic() - t0) * 1000),
                            }
                elif resp.status_code in (429, 500, 502, 503) and tentativa == 0:
                    time.sleep(0.8)
                    continue
                break
            except Exception:
                if tentativa == 0:
                    time.sleep(0.4)
                    continue
                break

    resp_fb = responder_manu_offline(
        pergunta_limpa,
        contexto_app=contexto_app,
        nome_usuario=nome_usuario,
        whatsapp_comercial=whatsapp_comercial,
    )
    return {
        "resposta": resp_fb,
        "origem": "Manu EconomyContY • Base Técnica & Auditoria do App",
        "usou_ia": False,
        "escalonar_emanuela": escalonar,
        "resumo_escalonamento": resumo_esc,
        "correlation_id": corr_id,
        "latencia_ms": int((time.monotonic() - t0) * 1000),
    }


def _obter_caminho_manu_face() -> str:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for cand in ("manu_face.png", "manu_personagem_chat.jpg", "manu_avatar.jpg"):
        p = os.path.join(base_dir, cand)
        if os.path.exists(p):
            return p
    return ""


def _obter_caminho_manu_retrato() -> str:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for cand in ("manu_personagem_chat.jpg", "manu_face.png", "manu_avatar.jpg"):
        p = os.path.join(base_dir, cand)
        if os.path.exists(p):
            return p
    return ""


def _obter_manu_face_b64(manu_face_b64: str = "") -> str:
    if manu_face_b64:
        return manu_face_b64
    import base64 as _b64_m
    caminho = _obter_caminho_manu_face()
    if caminho and os.path.exists(caminho):
        try:
            with open(caminho, "rb") as _fm:
                return _b64_m.b64encode(_fm.read()).decode("utf-8")
        except Exception:
            return ""
    return ""


def _obter_manu_retrato_b64() -> tuple[str, str]:
    """Retorna (base64, mime_type) da imagem completa atualizada da personagem Manu."""
    import base64 as _b64_r
    caminho = _obter_caminho_manu_retrato()
    if caminho and os.path.exists(caminho):
        mime = "image/jpeg" if caminho.lower().endswith((".jpg", ".jpeg")) else "image/png"
        try:
            with open(caminho, "rb") as _fr:
                return _b64_r.b64encode(_fr.read()).decode("utf-8"), mime
        except Exception:
            return "", "image/jpeg"
    return "", "image/jpeg"


def preparar_texto_para_voz(texto: str, max_chars: int = 750) -> str:
    """Limpa markdown, links, blocos de código e emojis para fala natural em pt-BR."""
    t = str(texto or "")
    # Remove blocos de código (ex.: resumo de encaminhamento)
    t = re.sub(r"```[\s\S]*?```", " ", t)
    # Converte links markdown [rotulo](url) para apenas rotulo
    t = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", t)
    # Remove URLs soltas
    t = re.sub(r"https?://\S+", " ", t)
    # Remove formatação markdown
    t = re.sub(r"[*_`#>~|]", " ", t)
    # Ajustes de pronúncia natural em português do Brasil
    t = re.sub(r"R\$\s*([0-9\.,]+)", r"\1 reais", t)
    t = t.replace("50/30/20", "50, 30, 20")
    t = t.replace("EconomyContY", "Economy Conty")
    t = t.replace("FGC", "F G C").replace("IRPF", "I R P F").replace("BCB", "Banco Central").replace("RFB", "Receita Federal")
    # Remove emojis e símbolos não-verbais mantendo acentos e pontuação básica
    t = re.sub(r"[^\w\sÀ-ÿ,\.\!\?\:\;\-\(\)%]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > max_chars:
        corte = t[:max_chars]
        ultimo_ponto = max(corte.rfind("."), corte.rfind("!"), corte.rfind("?"))
        t = corte[:ultimo_ponto + 1] if ultimo_ponto > 120 else (corte.rstrip() + ".")
    return t


def _emitir_voz_manu_js(st_mod, texto_falar: str = "", acao: str = "falar", nonce: int = 0):
    """
    Reproduz ou interrompe a voz da personagem Manu em pt-BR via Web Speech API do navegador,
    ativando animação visual de ondas sonoras na personagem enquanto ela fala.
    """
    import json as _json_v
    import streamlit.components.v1 as _comp_voz

    texto_limpo = preparar_texto_para_voz(texto_falar) if acao == "falar" else ""
    texto_js = _json_v.dumps(texto_limpo, ensure_ascii=False)
    acao_js = _json_v.dumps(acao)

    _comp_voz.html(
        f"""<!-- manu-voz-nonce:{nonce} -->
        <script>
        (function() {{
            var acao = {acao_js};
            var texto = {texto_js};
            var win = window.parent || window;
            var doc = win.document || document;
            var synth = win.speechSynthesis || window.speechSynthesis;

            function setFalando(ativo) {{
                try {{
                    var card = doc.getElementById("ec-manu-hero-card");
                    if (card) {{
                        if (ativo) card.classList.add("ec-manu-speaking");
                        else card.classList.remove("ec-manu-speaking");
                    }}
                }} catch(e) {{}}
            }}

            if (!synth) return;

            if (acao === "parar") {{
                try {{ synth.cancel(); }} catch(e) {{}}
                setFalando(false);
                return;
            }}

            if (!texto) return;

            function escolherVozFemininaPt(vozes) {{
                var pt = vozes.filter(function(v) {{
                    return (v.lang || "").toLowerCase().indexOf("pt") === 0;
                }});
                var preferidas = ["francisca", "maria", "luciana", "thalita", "heloisa", "vitoria", "vitória", "camila", "google português", "google portugues", "fernanda", "joana"];
                for (var i = 0; i < preferidas.length; i++) {{
                    var nomePref = preferidas[i];
                    for (var j = 0; j < pt.length; j++) {{
                        if ((pt[j].name || "").toLowerCase().indexOf(nomePref) !== -1) {{
                            return pt[j];
                        }}
                    }}
                }}
                var ptBr = pt.filter(function(v) {{
                    return (v.lang || "").toLowerCase().indexOf("pt-br") !== -1;
                }});
                return ptBr[0] || pt[0] || null;
            }}

            function falarAgora() {{
                try {{
                    synth.cancel();
                    var utter = new (win.SpeechSynthesisUtterance || SpeechSynthesisUtterance)(texto);
                    utter.lang = "pt-BR";
                    utter.rate = 1.03;
                    utter.pitch = 1.07;
                    utter.volume = 1.0;
                    var voz = escolherVozFemininaPt(synth.getVoices() || []);
                    if (voz) utter.voice = voz;
                    utter.onstart = function() {{ setFalando(true); }};
                    utter.onend = function() {{ setFalando(false); }};
                    utter.onerror = function() {{ setFalando(false); }};
                    synth.speak(utter);
                }} catch(e) {{
                    setFalando(false);
                }}
            }}

            var vozesAtuais = synth.getVoices ? synth.getVoices() : [];
            if (vozesAtuais && vozesAtuais.length > 0) {{
                falarAgora();
            }} else {{
                var disparou = false;
                try {{
                    synth.onvoiceschanged = function() {{
                        if (!disparou) {{
                            disparou = true;
                            falarAgora();
                        }}
                    }};
                }} catch(e) {{}}
                setTimeout(function() {{
                    if (!disparou) {{
                        disparou = true;
                        falarAgora();
                    }}
                }}, 280);
            }}
        }})();
        </script>""",
        height=0,
    )


def _obter_avatar_chat_manu(manu_face_b64: str = ""):
    """Retorna imagem real da personagem Manu para usar no avatar do st.chat_message."""
    caminho = _obter_caminho_manu_face()
    if caminho:
        return caminho
    if manu_face_b64:
        try:
            import base64 as _b64_c
            import io as _io_c
            from PIL import Image as _Img_c
            return _Img_c.open(_io_c.BytesIO(_b64_c.b64decode(manu_face_b64)))
        except Exception:
            pass
    return "✨"


_VIDEO_MANU_B64_CACHE: dict[str, str] = {}
_AUDIO_MANU_B64_CACHE: dict[str, tuple[str, str]] = {}

PERFIS_VOZ_MANU: dict[str, dict[str, str]] = {
    "thalita_jovial": {
        "label": "🌸 Thalita — Simpática & Jovial (Brasil HD)",
        "motor": "edge",
        "voz": "pt-BR-ThalitaMultilingualNeural",
        "rate": "+1%",
        "pitch": "+2Hz",
    },
    "thalita_suave": {
        "label": "💛 Thalita — Natural & Acolhedora (Brasil HD)",
        "motor": "edge",
        "voz": "pt-BR-ThalitaMultilingualNeural",
        "rate": "+0%",
        "pitch": "+0Hz",
    },
    "emma_alegre": {
        "label": "☀️ Emma — Alegre & Descontraída (HD)",
        "motor": "edge",
        "voz": "en-US-EmmaMultilingualNeural",
        "rate": "+0%",
        "pitch": "+0Hz",
    },
    "gemini_aoede": {
        "label": "✨ Estúdio IA — Ultra-Humana & Sorridente (Gemini)",
        "motor": "gemini",
        "voz": "Aoede",
        "rate": "+0%",
        "pitch": "+0Hz",
    },
    "gemini_leda": {
        "label": "🌷 Estúdio IA — Jovem & Doce (Gemini)",
        "motor": "gemini",
        "voz": "Leda",
        "rate": "+0%",
        "pitch": "+0Hz",
    },
}


def _pcm_para_wav_bytes(pcm_bytes: bytes, sample_rate: int = 24000, channels: int = 1, sample_width: int = 2) -> bytes:
    """Empacota áudio PCM linear (24kHz mono 16-bit do Gemini TTS) em WAV padrão tocável no navegador."""
    import io
    import wave

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sample_width)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


def gerar_audio_gemini_tts_b64(texto_fala: str, api_key: str, voz: str = "Aoede") -> tuple[str, str]:
    """
    Gera voz ultra-humana feminina, simpática e jovial via Gemini 2.5 Flash Preview TTS.
    Retorna (base64_audio, mime_type) ou ('', '') em caso de indisponibilidade/cota.
    """
    chave = str(api_key or "").strip()
    texto_limpo = preparar_texto_para_voz(texto_fala, max_chars=520)
    if len(chave) < 10 or not texto_limpo:
        return "", ""
    chave_cache = f"gemini|{voz}|{texto_limpo}"
    if chave_cache in _AUDIO_MANU_B64_CACHE:
        return _AUDIO_MANU_B64_CACHE[chave_cache]

    import base64 as _b64_g

    prompt_fala = (
        "Fale em português do Brasil com voz feminina, simpática, sorridente, calorosa e jovial, "
        "em ritmo natural de videochamada amigável (leia apenas a fala a seguir, sem comentários extras): "
        f"{texto_limpo}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt_fala}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}},
            },
        },
    }
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={chave}"
        resp = requests.post(url, json=payload, timeout=18)
        if resp.status_code != 200:
            return "", ""
        dados = resp.json()
        partes = dados.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        inline = next((p.get("inlineData") for p in partes if isinstance(p, dict) and p.get("inlineData")), None)
        if not inline or not inline.get("data"):
            return "", ""
        mime_raw = str(inline.get("mimeType") or "audio/L16;rate=24000")
        raw_bytes = _b64_g.b64decode(inline["data"])
        if not raw_bytes or len(raw_bytes) < 500:
            return "", ""
        if "l16" in mime_raw.lower() or "pcm" in mime_raw.lower():
            m_rate = re.search(r"rate=(\d+)", mime_raw, flags=re.IGNORECASE)
            sr = int(m_rate.group(1)) if m_rate else 24000
            wav_bytes = _pcm_para_wav_bytes(raw_bytes, sample_rate=sr)
            resultado = (_b64_g.b64encode(wav_bytes).decode("utf-8"), "audio/wav")
        else:
            resultado = (inline["data"], mime_raw.split(";")[0])
        if len(_AUDIO_MANU_B64_CACHE) >= 60:
            _AUDIO_MANU_B64_CACHE.pop(next(iter(_AUDIO_MANU_B64_CACHE)))
        _AUDIO_MANU_B64_CACHE[chave_cache] = resultado
        return resultado
    except Exception:
        return "", ""


def gerar_audio_neural_manu_b64(
    texto_fala: str,
    voz: str = "pt-BR-ThalitaMultilingualNeural",
    rate: str = "+1%",
    pitch: str = "+2Hz",
    perfil_voz: str = "",
    api_key_gemini: str = "",
    retornar_mime: bool = False,
):
    """
    Gera áudio neural feminino simpático e jovial em português do Brasil:
    - Padrão gratuito HD: pt-BR-ThalitaMultilingualNeural (nova geração Multilingual V2, muito mais natural que vozes de GPS)
    - Opcional Estúdio IA: Gemini 2.5 Flash TTS (Aoede / Leda) quando perfil_voz='gemini_*' e chave Gemini ativa
    - Cache em memória (até 60 falas) e thread isolada segura para Streamlit.
    """
    texto_limpo = preparar_texto_para_voz(texto_fala, max_chars=700)
    if not texto_limpo:
        return ("", "audio/mpeg") if retornar_mime else ""

    perfil = PERFIS_VOZ_MANU.get(str(perfil_voz or "").strip().lower())
    if perfil:
        if perfil["motor"] == "gemini" and len(str(api_key_gemini or "").strip()) >= 10:
            b64_g, mime_g = gerar_audio_gemini_tts_b64(texto_limpo, api_key=api_key_gemini, voz=perfil["voz"])
            if b64_g:
                return (b64_g, mime_g) if retornar_mime else b64_g
            # Fallback elegante para Thalita HD Brasil se cota/rede Gemini oscilar
            perfil = PERFIS_VOZ_MANU["thalita_jovial"]
        voz = perfil["voz"]
        rate = perfil["rate"]
        pitch = perfil["pitch"]

    chave_cache = f"edge|{voz}|{rate}|{pitch}|{texto_limpo}"
    if chave_cache in _AUDIO_MANU_B64_CACHE:
        b64_c, mime_c = _AUDIO_MANU_B64_CACHE[chave_cache]
        return (b64_c, mime_c) if retornar_mime else b64_c

    try:
        import asyncio
        import base64
        from concurrent.futures import ThreadPoolExecutor
        import edge_tts
    except Exception:
        return ("", "audio/mpeg") if retornar_mime else ""

    async def _sintetizar(v_nome: str, r_val: str, p_val: str) -> bytes:
        comm = edge_tts.Communicate(texto_limpo, voice=v_nome, rate=r_val, pitch=p_val)
        chunks = []
        async for ch in comm.stream():
            if ch.get("type") == "audio":
                chunks.append(ch["data"])
        return b"".join(chunks)

    def _run_sync() -> bytes:
        tentativas = [
            (voz, rate, pitch),
            ("pt-BR-ThalitaMultilingualNeural", "+0%", "+0Hz"),
            ("en-US-EmmaMultilingualNeural", "+0%", "+0Hz"),
        ]
        vistos = set()
        for v_cand, r_c, p_c in tentativas:
            if (v_cand, r_c, p_c) in vistos:
                continue
            vistos.add((v_cand, r_c, p_c))
            try:
                data = asyncio.run(_sintetizar(v_cand, r_c, p_c))
                if data and len(data) > 500:
                    return data
            except Exception:
                continue
        return b""

    try:
        with ThreadPoolExecutor(max_workers=1) as ex:
            audio_bytes = ex.submit(_run_sync).result(timeout=14)
        if audio_bytes:
            b64_mp3 = base64.b64encode(audio_bytes).decode("utf-8")
            if len(_AUDIO_MANU_B64_CACHE) >= 60:
                _AUDIO_MANU_B64_CACHE.pop(next(iter(_AUDIO_MANU_B64_CACHE)))
            _AUDIO_MANU_B64_CACHE[chave_cache] = (b64_mp3, "audio/mpeg")
            return (b64_mp3, "audio/mpeg") if retornar_mime else b64_mp3
    except Exception:
        return ("", "audio/mpeg") if retornar_mime else ""
    return ("", "audio/mpeg") if retornar_mime else ""


def _obter_caminho_video_manu() -> str:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for cand in ("manu_video_loop.mp4", "manu_video.mp4"):
        p = os.path.join(base_dir, cand)
        if os.path.exists(p):
            return p
    return ""


def _obter_video_manu_b64() -> str:
    """Carrega manu_video_loop.mp4 em base64 com cache em memória (rápido e sem releitura de disco)."""
    caminho = _obter_caminho_video_manu()
    if not caminho:
        return ""
    if caminho in _VIDEO_MANU_B64_CACHE:
        return _VIDEO_MANU_B64_CACHE[caminho]
    import base64 as _b64_vid
    try:
        with open(caminho, "rb") as _fv:
            b64 = _b64_vid.b64encode(_fv.read()).decode("utf-8")
        _VIDEO_MANU_B64_CACHE[caminho] = b64
        return b64
    except Exception:
        return ""


def quebrar_em_frases_legenda(texto_voz: str, max_len: int = 85) -> list[str]:
    """Divide o texto limpo em frases curtas para legenda sincronizada estilo videoconferência."""
    limpo = preparar_texto_para_voz(texto_voz)
    if not limpo:
        return []
    partes = re.split(r"(?<=[\.\!\?\;\:])\s+", limpo)
    frases: list[str] = []
    for p in partes:
        p = p.strip()
        if not p:
            continue
        if len(p) <= max_len:
            frases.append(p)
        else:
            palavras = p.split()
            atual = ""
            for w in palavras:
                cand = f"{atual} {w}".strip()
                if len(cand) <= max_len:
                    atual = cand
                else:
                    if atual:
                        frases.append(atual)
                    atual = w
            if atual:
                frases.append(atual)
    return frases[:14]


def _ler_env_local_valor(chave: str) -> str:
    """Lê uma variável do .env na pasta do app (sem depender de python-dotenv carregado)."""
    val = str(os.environ.get(chave, "")).strip()
    if val:
        return val
    try:
        caminho_env = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        if os.path.exists(caminho_env):
            with open(caminho_env, "r", encoding="utf-8") as f:
                for linha in f:
                    ln = linha.strip()
                    if not ln or ln.startswith("#") or "=" not in ln:
                        continue
                    k, v = ln.split("=", 1)
                    if k.strip() == chave:
                        return v.strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


def _salvar_env_local_pares(pares: dict[str, str]) -> bool:
    """Salva/atualiza pares CHAVE=VALOR no .env local (ignorado pelo git)."""
    try:
        caminho_env = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        linhas = []
        if os.path.exists(caminho_env):
            with open(caminho_env, "r", encoding="utf-8") as f:
                linhas = f.readlines()
        chaves_upd = set(pares.keys())
        novas = []
        for ln in linhas:
            s = ln.strip()
            if s and not s.startswith("#") and "=" in s:
                k = s.split("=", 1)[0].strip()
                if k in chaves_upd:
                    continue
            novas.append(ln if ln.endswith("\n") else ln + "\n")
        for k, v in pares.items():
            v_limpo = str(v or "").strip().replace("\n", "").replace("\r", "")
            os.environ[k] = v_limpo
            if v_limpo:
                novas.append(f"{k}={v_limpo}\n")
        with open(caminho_env, "w", encoding="utf-8") as f:
            f.writelines(novas)
        return True
    except Exception:
        return False


def obter_config_avatar_video(
    config_avatar: dict | None = None,
    secrets_obj=None,
    usuario_eh_vip: bool = False,
) -> dict:
    """Resolve o modo ativo de videoconferência da Manu (Loop Grátis vs Simli AI / D-ID / HeyGen)."""
    cfg = dict(config_avatar or {})
    provedor = str(cfg.get("avatar_video_provedor") or "loop_gratis").strip().lower()
    api_key = str(cfg.get("avatar_video_api_key") or "").strip()
    face_id = str(cfg.get("avatar_video_face_id") or "").strip()
    source_url = str(cfg.get("avatar_video_source_url") or "").strip()
    apenas_vip = str(cfg.get("avatar_video_apenas_vip", "1")).strip() != "0"

    # Leitura de secrets/env para Simli AI (também ativa automaticamente no App Pessoal se preenchido)
    simli_key_env = ""
    simli_face_env = ""
    if secrets_obj is not None:
        try:
            if "SIMLI_API_KEY" in secrets_obj:
                simli_key_env = str(secrets_obj["SIMLI_API_KEY"]).strip()
            if "SIMLI_FACE_ID" in secrets_obj:
                simli_face_env = str(secrets_obj["SIMLI_FACE_ID"]).strip()
        except Exception:
            pass
    if not simli_key_env:
        simli_key_env = _ler_env_local_valor("SIMLI_API_KEY")
    if not simli_face_env:
        simli_face_env = _ler_env_local_valor("SIMLI_FACE_ID")

    if config_avatar is None and simli_key_env and simli_face_env:
        provedor = "simli"
        api_key = simli_key_env
        face_id = simli_face_env
        apenas_vip = False

    if provedor == "simli":
        if not api_key:
            api_key = simli_key_env
        if not face_id:
            face_id = simli_face_env

    if not api_key and secrets_obj is not None:
        try:
            if provedor == "did" and "DID_API_KEY" in secrets_obj:
                api_key = str(secrets_obj["DID_API_KEY"]).strip()
            elif provedor == "heygen" and "HEYGEN_API_KEY" in secrets_obj:
                api_key = str(secrets_obj["HEYGEN_API_KEY"]).strip()
        except Exception:
            pass
    if not api_key:
        if provedor == "did":
            api_key = _ler_env_local_valor("DID_API_KEY")
        elif provedor == "heygen":
            api_key = _ler_env_local_valor("HEYGEN_API_KEY")

    credenciais_ok = (bool(api_key) and bool(face_id)) if provedor == "simli" else bool(api_key)
    elegivel_pago = (provedor in ("simli", "did", "heygen")) and credenciais_ok and ((not apenas_vip) or bool(usuario_eh_vip))
    return {
        "provedor": provedor if elegivel_pago else "loop_gratis",
        "provedor_configurado": provedor,
        "api_key": api_key if elegivel_pago else "",
        "face_id": face_id if elegivel_pago else "",
        "source_url": source_url,
        "apenas_vip": apenas_vip,
        "lipsync_ativo": elegivel_pago,
    }


def gerar_sessao_simli(
    api_key: str,
    face_id: str,
    max_session_length: int = 180,
    max_idle_time: int = 45,
) -> tuple[str, str]:
    """
    Gera um session_token temporário na Simli AI (POST /compose/token) mantendo a API Key segura no backend.
    Retorna (session_token, mensagem_erro).
    """
    chave = str(api_key or "").strip()
    fid = str(face_id or "").strip()
    if not chave or not fid:
        return "", "Informe a SIMLI_API_KEY e o SIMLI_FACE_ID para ativar o Lip-Sync em tempo real."
    try:
        headers = {
            "Content-Type": "application/json",
            "x-simli-api-key": chave,
        }
        payload = {
            "faceId": fid,
            "handleSilence": True,
            "maxSessionLength": int(max_session_length),
            "maxIdleTime": int(max_idle_time),
        }
        resp = requests.post("https://api.simli.ai/compose/token", headers=headers, json=payload, timeout=10)
        if resp.status_code == 200:
            dados = resp.json()
            token = str(dados.get("session_token") or "").strip()
            if token:
                return token, ""
            return "", "Simli não retornou session_token válido."
        if resp.status_code in (401, 403):
            return "", "Chave Simli API Key inválida ou sem permissão."
        if resp.status_code == 404:
            return "", "Face ID não encontrado na Simli AI (verifique se o avatar já terminou de processar)."
        return "", f"Simli AI retornou status {resp.status_code}."
    except Exception as e:
        return "", f"Sem conexão com a Simli AI no momento ({type(e).__name__})."


def gerar_video_lipsync_did(
    texto_fala: str,
    api_key: str,
    source_url: str = "",
    timeout_total: int = 20,
) -> str:
    """
    Gera vídeo MP4 com lip-sync sílaba-por-sílaba na D-ID Talks API (voz pt-BR-FranciscaNeural).
    Retorna URL do MP4 pronto ou '' em caso de falha (acionando fallback automático para Loop Grátis).
    """
    chave = str(api_key or "").strip()
    texto = preparar_texto_para_voz(texto_fala, max_chars=420)
    if not chave or not texto or not str(source_url or "").strip().startswith("http"):
        return ""
    try:
        headers = {
            "Authorization": f"Basic {chave}" if not chave.lower().startswith(("basic ", "bearer ")) else chave,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        payload = {
            "source_url": source_url.strip(),
            "script": {
                "type": "text",
                "input": texto,
                "provider": {"type": "microsoft", "voice_id": "pt-BR-ThalitaMultilingualNeural"},
            },
            "config": {"fluent": True, "pad_audio": 0.2},
        }
        r_create = requests.post("https://api.d-id.com/talks", headers=headers, json=payload, timeout=12)
        if r_create.status_code not in (200, 201):
            return ""
        talk_id = r_create.json().get("id")
        if not talk_id:
            return ""
        t_fim = time.monotonic() + max(5, int(timeout_total))
        while time.monotonic() < t_fim:
            time.sleep(1.2)
            r_poll = requests.get(f"https://api.d-id.com/talks/{talk_id}", headers=headers, timeout=8)
            if r_poll.status_code != 200:
                break
            d_poll = r_poll.json()
            st_talk = d_poll.get("status")
            if st_talk == "done" and d_poll.get("result_url"):
                return str(d_poll["result_url"])
            if st_talk in ("error", "rejected"):
                break
    except Exception:
        return ""
    return ""


def _render_palco_videoconferencia_manu(
    st_mod,
    nome_usuario: str,
    texto_fala_atual: str,
    auto_falar: bool = True,
    nonce_fala: int = 0,
    url_video_lipsync: str = "",
    modo_lipsync_label: str = "🎥 Videoconferência",
    altura: int = 455,
    perfil_voz: str = "thalita_jovial",
    api_key_gemini: str = "",
    simli_session_token: str = "",
):
    """
    Renderiza a janela de Videoconferência Animada da Manu EconomyContY:
    - Enquadramento perfeito do busto/rosto (sem cortar o rosto e sem mostrar texto antigo inferior)
    - Voz neural feminina, simpática e jovial (Thalita Multilingual HD Brasil / Gemini Estúdio IA)
    - Modo Simli AI WebRTC: boca 100% sincronizada sílaba por sílaba em tempo real (~R$ 0,06/min)
    - Fallback automático para Loop + Voz HD (e Web Speech API se offline)
    - Modo D-ID: reproduz o MP4 sincronizado quando configurado
    """
    import json as _json_vc
    import streamlit.components.v1 as _comp_vc

    vid_b64 = _obter_video_manu_b64()
    retrato_b64, retrato_mime = _obter_manu_retrato_b64()
    poster_uri = f"data:{retrato_mime};base64,{retrato_b64}" if retrato_b64 else ""

    primeiro_nome = str(nome_usuario or "").strip().split()[0] if str(nome_usuario or "").strip() else ""
    saudacao_padrao = f"Olá, {primeiro_nome}! Em que posso te ajudar hoje?" if primeiro_nome else "Olá! Em que posso te ajudar hoje?"
    texto_alvo = str(texto_fala_atual or "").strip() or saudacao_padrao
    frases = quebrar_em_frases_legenda(texto_alvo)
    if not frases:
        frases = [saudacao_padrao]

    usa_lipsync = bool(str(url_video_lipsync or "").strip().startswith("http"))
    if usa_lipsync:
        audio_neural_b64, audio_mime = "", "audio/mpeg"
    else:
        audio_neural_b64, audio_mime = gerar_audio_neural_manu_b64(
            texto_alvo,
            perfil_voz=perfil_voz,
            api_key_gemini=api_key_gemini,
            retornar_mime=True,
        )
    usa_audio_neural = bool(audio_neural_b64)
    usa_simli = bool(str(simli_session_token or "").strip()) and usa_audio_neural and (not usa_lipsync)

    frases_js = _json_vc.dumps(frases, ensure_ascii=False)
    auto_js = "true" if auto_falar else "false"
    usa_neural_js = "true" if usa_audio_neural else "false"
    usa_simli_js = "true" if usa_simli else "false"
    simli_token_js = _json_vc.dumps(str(simli_session_token or "").strip())
    audio_b64_js = _json_vc.dumps(audio_neural_b64 if usa_simli else "")
    audio_tag = (
        f'<audio id="manuAudio" preload="auto" src="data:{audio_mime};base64,{audio_neural_b64}"></audio>'
        if usa_audio_neural
        else ""
    )
    simli_audio_tag = '<audio id="manuSimliAud" autoplay></audio>' if usa_simli else ""

    if usa_lipsync:
        video_tag = (
            f'<video id="manuVid" src="{url_video_lipsync}" poster="{poster_uri}" '
            f'autoplay playsinline controls '
            f'style="width:100%; height:100%; object-fit:cover; object-position:50% 18%; display:block;"></video>'
        )
    elif usa_simli:
        # Vídeo WebRTC Simli (100% sincronizado sílaba por sílaba) + vídeo local oculto pronto como fallback
        video_tag = (
            f'<div class="vc-video-frame">'
            f'<video id="manuSimliVid" poster="{poster_uri}" autoplay playsinline '
            f'style="width:100%; height:100%; object-fit:cover; object-position:50% 20%; display:block;"></video>'
            f'<video id="manuVid" poster="{poster_uri}" muted playsinline loop preload="auto" '
            f'style="width:100%; height:100%; object-fit:cover; object-position:50% 18%; display:none;">'
            f'<source src="data:video/mp4;base64,{vid_b64}" type="video/mp4" />'
            f'</video></div>'
        )
    elif vid_b64:
        # Enquadramento preciso para vídeo vertical 9:16: mostra cabeça, rosto, sorriso e blazer
        # (faixa ~8% a ~63% do vídeo), eliminando 100% o texto inferior sem dar zoom excessivo
        video_tag = (
            f'<div class="vc-video-frame">'
            f'<video id="manuVid" poster="{poster_uri}" muted playsinline loop preload="auto" '
            f'style="width:100%; height:100%; object-fit:cover; object-position:50% 18%; display:block;">'
            f'<source src="data:video/mp4;base64,{vid_b64}" type="video/mp4" />'
            f'</video></div>'
        )
    else:
        video_tag = (
            f'<img id="manuPosterImg" src="{poster_uri}" '
            f'style="width:100%; height:100%; object-fit:cover; object-position:50% 18%; display:block;" />'
        )

    bg_blur_style = (
        f"background-image: url('{poster_uri}'); background-size: cover; background-position: center; filter: blur(18px) brightness(0.42); transform: scale(1.12);"
        if poster_uri else "background: radial-gradient(circle at center, #0E3B4B 0%, #05161E 100%);"
    )

    _comp_vc.html(
        f"""<!-- manu-vc-nonce:{nonce_fala} -->
        <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }}
        body {{ background: transparent; overflow: hidden; }}
        .vc-shell {{
            width: 100%;
            background: linear-gradient(160deg, #092732 0%, #05161E 100%);
            border: 2px solid rgba(255, 216, 107, 0.55);
            border-radius: 18px;
            overflow: hidden;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.48);
        }}
        .vc-stage {{
            position: relative;
            width: 100%;
            height: {altura - 62}px;
            background: #061A22;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .vc-bg-blur {{
            position: absolute;
            inset: 0;
            z-index: 1;
            {bg_blur_style}
        }}
        .vc-video-frame {{
            position: relative;
            z-index: 2;
            width: min(100%, 405px);
            height: 100%;
            overflow: hidden;
            box-shadow: 0 0 36px rgba(0, 0, 0, 0.55);
        }}
        .vc-stage.speaking {{
            box-shadow: inset 0 0 0 2.5px rgba(255, 216, 107, 0.78);
        }}
        .vc-top-bar {{
            position: absolute;
            top: 10px;
            left: 12px;
            right: 12px;
            z-index: 6;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            pointer-events: none;
        }}
        .vc-pill {{
            display: inline-flex;
            align-items: center;
            gap: 7px;
            background: rgba(5, 22, 30, 0.80);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 216, 107, 0.42);
            color: #FFFFFF;
            font-size: 12px;
            font-weight: 700;
            padding: 5px 11px;
            border-radius: 999px;
        }}
        .vc-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #10B981;
            box-shadow: 0 0 8px #10B981;
        }}
        .vc-stage.speaking .vc-dot {{
            background: #EF4444;
            box-shadow: 0 0 10px #EF4444;
            animation: vcBlink 1s ease-in-out infinite;
        }}
        @keyframes vcBlink {{
            0%, 100% {{ opacity: 1; transform: scale(1); }}
            50% {{ opacity: 0.45; transform: scale(1.25); }}
        }}
        .vc-waves {{
            display: none;
            align-items: center;
            gap: 2.5px;
            height: 14px;
        }}
        .vc-stage.speaking .vc-waves {{ display: inline-flex; }}
        .vc-waves span {{
            width: 3px;
            height: 5px;
            border-radius: 3px;
            background: #FFD86B;
        }}
        .vc-stage.speaking .vc-waves span:nth-child(1) {{ animation: vcBar 0.65s infinite 0.0s; }}
        .vc-stage.speaking .vc-waves span:nth-child(2) {{ animation: vcBar 0.65s infinite 0.14s; }}
        .vc-stage.speaking .vc-waves span:nth-child(3) {{ animation: vcBar 0.65s infinite 0.28s; }}
        .vc-stage.speaking .vc-waves span:nth-child(4) {{ animation: vcBar 0.65s infinite 0.42s; }}
        @keyframes vcBar {{
            0%, 100% {{ height: 4px; }}
            50% {{ height: 14px; }}
        }}
        .vc-gradient-bottom {{
            position: absolute;
            left: 0;
            right: 0;
            bottom: 0;
            height: 36%;
            background: linear-gradient(180deg, rgba(4, 18, 24, 0) 0%, rgba(4, 18, 24, 0.68) 58%, rgba(4, 18, 24, 0.94) 100%);
            z-index: 4;
            pointer-events: none;
        }}
        .vc-caption-wrap {{
            position: absolute;
            left: 14px;
            right: 14px;
            bottom: 10px;
            z-index: 6;
            text-align: center;
            transition: opacity 0.2s ease;
        }}
        .vc-caption {{
            display: inline-block;
            max-width: 100%;
            background: rgba(6, 22, 30, 0.78);
            border: 1px solid rgba(255, 216, 107, 0.34);
            border-radius: 11px;
            padding: 7px 12px;
            color: #FFFFFF;
            font-size: 13.5px;
            font-weight: 800;
            line-height: 1.32;
            text-shadow: 0 2px 6px rgba(0, 0, 0, 0.85);
        }}
        .vc-play-overlay {{
            position: absolute;
            bottom: 62px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 7;
            background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 100%);
            color: #05161E;
            border: 2px solid #FFF3C4;
            border-radius: 999px;
            padding: 9px 18px;
            font-size: 13px;
            font-weight: 800;
            cursor: pointer;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.55);
            display: none;
            white-space: nowrap;
        }}
        .vc-play-overlay:hover {{ filter: brightness(1.06); }}
        .vc-controls {{
            height: 58px;
            padding: 0 12px;
            background: linear-gradient(90deg, #07202B 0%, #0B2D3A 50%, #07202B 100%);
            border-top: 1px solid rgba(255, 216, 107, 0.22);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
        }}
        .vc-btn-group {{
            display: flex;
            align-items: center;
            gap: 8px;
            flex: 1;
        }}
        .vc-btn {{
            flex: 1;
            border-radius: 10px;
            border: 1px solid rgba(255, 216, 107, 0.35);
            background: rgba(255, 255, 255, 0.08);
            color: #FFFFFF;
            font-size: 12.5px;
            font-weight: 700;
            padding: 8px 10px;
            cursor: pointer;
            transition: all 0.14s ease;
            white-space: nowrap;
        }}
        .vc-btn:hover {{
            background: rgba(255, 216, 107, 0.18);
            border-color: #FFD86B;
        }}
        .vc-btn-primary {{
            background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 100%);
            color: #05161E;
            border-color: #FFF3C4;
            font-weight: 800;
        }}
        .vc-btn-primary:hover {{
            filter: brightness(1.06);
            background: linear-gradient(135deg, #FFE89E 0%, #E0BC44 100%);
        }}
        .vc-btn-cc.off {{
            opacity: 0.55;
        }}
        </style>
        <div class="vc-shell">
            <div id="vcStage" class="vc-stage">
                <div class="vc-bg-blur"></div>
                <div class="vc-top-bar">
                    <div class="vc-pill">
                        <span class="vc-dot"></span>
                        <span id="vcStatusTxt">ONLINE • Manu EconomyContY</span>
                        <span class="vc-waves"><span></span><span></span><span></span><span></span></span>
                    </div>
                    <div class="vc-pill" style="font-size:11px; color:#FFDE7A;">{modo_lipsync_label}</div>
                </div>
                {video_tag}
                {audio_tag}
                {simli_audio_tag}
                <button id="vcPlayOverlay" class="vc-play-overlay" type="button">▶️ Ouvir a Manu falar</button>
                <div class="vc-gradient-bottom"></div>
                <div id="vcCaptionWrap" class="vc-caption-wrap">
                    <div id="vcCaption" class="vc-caption"></div>
                </div>
            </div>
            <div class="vc-controls">
                <div class="vc-btn-group">
                    <button id="btnVcSpeak" class="vc-btn vc-btn-primary" type="button">🔊 Falar / Ouvir</button>
                    <button id="btnVcStop" class="vc-btn" type="button">⏹️ Parar</button>
                    <button id="btnVcCC" class="vc-btn vc-btn-cc" type="button">CC Legendas</button>
                </div>
            </div>
        </div>
        <script type="module">
        (function() {{
            var frases = {frases_js};
            var autoFalar = {auto_js};
            var usaLipsync = {"true" if usa_lipsync else "false"};
            var usaAudioNeural = {usa_neural_js};
            var usaSimli = {usa_simli_js};
            var simliToken = {simli_token_js};
            var audioB64Simli = {audio_b64_js};
            var stage = document.getElementById("vcStage");
            var vid = document.getElementById("manuVid");
            var simliVid = document.getElementById("manuSimliVid");
            var simliAud = document.getElementById("manuSimliAud");
            var aud = document.getElementById("manuAudio");
            var simliClient = null;
            var simliPronto = false;
            var simliTimers = [];
            var statusTxt = document.getElementById("vcStatusTxt");
            var capWrap = document.getElementById("vcCaptionWrap");
            var capEl = document.getElementById("vcCaption");
            var overlayBtn = document.getElementById("vcPlayOverlay");
            var btnSpeak = document.getElementById("btnVcSpeak");
            var btnStop = document.getElementById("btnVcStop");
            var btnCC = document.getElementById("btnVcCC");

            var legendasOn = true;
            var falandoAtivo = false;
            var sessaoId = 0;
            var win = window.parent || window;
            var synth = win.speechSynthesis || window.speechSynthesis;

            // Pesos proporcionais ao comprimento de cada frase para sincronizar legendas com o áudio neural
            var totalChars = frases.reduce(function(acc, f) {{ return acc + Math.max(1, f.length); }}, 0);
            var marcosFrases = [];
            var acum = 0;
            for (var k = 0; k < frases.length; k++) {{
                marcosFrases.push(acum / totalChars);
                acum += Math.max(1, frases[k].length);
            }}

            if (capEl && frases.length > 0) {{
                capEl.textContent = "“" + frases[0] + "”";
            }}

            function escolherVozPt(vozes) {{
                var pt = (vozes || []).filter(function(v) {{
                    return (v.lang || "").toLowerCase().indexOf("pt") === 0;
                }});
                var prefs = ["francisca", "thalita", "google português", "google portugues", "luciana", "heloisa", "maria"];
                for (var i = 0; i < prefs.length; i++) {{
                    for (var j = 0; j < pt.length; j++) {{
                        if ((pt[j].name || "").toLowerCase().indexOf(prefs[i]) !== -1) return pt[j];
                    }}
                }}
                var ptBr = pt.filter(function(v) {{ return (v.lang || "").toLowerCase().indexOf("pt-br") !== -1; }});
                return ptBr[0] || pt[0] || null;
            }}

            function pousarSorriso() {{
                falandoAtivo = false;
                if (stage) stage.classList.remove("speaking");
                if (statusTxt) statusTxt.textContent = "ONLINE • Manu EconomyContY";
                if (vid && !usaLipsync) {{
                    try {{
                        vid.pause();
                        if (vid.readyState >= 1) vid.currentTime = 0.08;
                    }} catch(e) {{}}
                }}
            }}

            function animarFalando() {{
                falandoAtivo = true;
                if (overlayBtn) overlayBtn.style.display = "none";
                if (stage) stage.classList.add("speaking");
                if (statusTxt) statusTxt.textContent = "AO VIVO • Manu falando...";
                if (vid && !usaLipsync) {{
                    try {{
                        vid.muted = true;
                        vid.playbackRate = 1.0;
                        if (vid.currentTime < 0.7 || vid.currentTime > 6.5) vid.currentTime = 0.85;
                        var p = vid.play();
                        if (p && p.catch) p.catch(function() {{}});
                    }} catch(e) {{}}
                }}
            }}

            function limparSimliTimers() {{
                for (var t = 0; t < simliTimers.length; t++) {{
                    clearTimeout(simliTimers[t]);
                }}
                simliTimers = [];
            }}

            function pararTudo() {{
                sessaoId++;
                limparSimliTimers();
                try {{ if (synth) synth.cancel(); }} catch(e) {{}}
                if (aud) {{
                    try {{ aud.pause(); aud.currentTime = 0; }} catch(e) {{}}
                }}
                if (simliClient) {{
                    try {{ simliClient.ClearBuffer && simliClient.ClearBuffer(); }} catch(e) {{}}
                }}
                if (vid && usaLipsync) {{
                    try {{ vid.pause(); }} catch(e) {{}}
                }}
                pousarSorriso();
            }}

            async function decodificarParaPCM16_16k(b64Str) {{
                var bin = atob(b64Str);
                var bytes = new Uint8Array(bin.length);
                for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
                var AudioCtx = window.AudioContext || window.webkitAudioContext;
                var ctx = new AudioCtx();
                var decoded = await ctx.decodeAudioData(bytes.buffer.slice(0));
                var targetRate = 16000;
                var numSamples = Math.max(1, Math.ceil(decoded.duration * targetRate));
                var offCtx = new OfflineAudioContext(1, numSamples, targetRate);
                var src = offCtx.createBufferSource();
                src.buffer = decoded;
                src.connect(offCtx.destination);
                src.start(0);
                var rendered = await offCtx.startRendering();
                try {{ ctx.close(); }} catch(e) {{}}
                var f32 = rendered.getChannelData(0);
                var i16 = new Int16Array(f32.length);
                for (var s = 0; s < f32.length; s++) {{
                    var v = Math.max(-1, Math.min(1, f32[s]));
                    i16[s] = v < 0 ? v * 0x8000 : v * 0x7FFF;
                }}
                return {{ pcm: new Uint8Array(i16.buffer), durationSec: decoded.duration }};
            }}

            async function falarComSimli(meuId) {{
                if (!usaSimli || !simliToken || !audioB64Simli || !simliVid || !simliAud) return false;
                try {{
                    if (statusTxt) statusTxt.textContent = "Conectando câmera ao vivo (Simli)...";
                    if (!simliClient) {{
                        var mod = null;
                        try {{
                            mod = await import("https://esm.sh/simli-client");
                        }} catch(e1) {{
                            mod = await import("https://cdn.jsdelivr.net/npm/simli-client/+esm");
                        }}
                        var SimliClient = mod.SimliClient;
                        var LogLevel = mod.LogLevel || {{ ERROR: 3 }};
                        simliClient = new SimliClient(simliToken, simliVid, simliAud, null, LogLevel.ERROR);
                        simliClient.on && simliClient.on("speaking", function() {{
                            if (stage) stage.classList.add("speaking");
                            if (statusTxt) statusTxt.textContent = "AO VIVO • Lip-Sync Simli";
                        }});
                        simliClient.on && simliClient.on("silent", function() {{
                            if (stage) stage.classList.remove("speaking");
                            if (statusTxt) statusTxt.textContent = "ONLINE • Manu EconomyContY";
                        }});
                        await simliClient.start();
                        simliPronto = true;
                    }}
                    if (meuId !== sessaoId) return true;
                    var resAudio = await decodificarParaPCM16_16k(audioB64Simli);
                    if (meuId !== sessaoId) return true;
                    if (overlayBtn) overlayBtn.style.display = "none";
                    if (stage) stage.classList.add("speaking");
                    if (statusTxt) statusTxt.textContent = "AO VIVO • Lip-Sync Simli";
                    var pcm = resAudio.pcm;
                    var chunkSize = 6000;
                    for (var off = 0; off < pcm.length; off += chunkSize) {{
                        simliClient.sendAudioData(pcm.subarray(off, Math.min(pcm.length, off + chunkSize)));
                    }}
                    // 500ms de silêncio final para fechar a boca suavemente sorrindo
                    simliClient.sendAudioData(new Uint8Array(16000));
                    // Sincroniza legendas com a duração real do áudio
                    var durMs = Math.max(1500, Math.round(resAudio.durationSec * 1000));
                    for (var m = 0; m < frases.length; m++) {{
                        (function(idxF) {{
                            var delay = Math.round(marcosFrases[idxF] * durMs);
                            simliTimers.push(setTimeout(function() {{
                                if (meuId === sessaoId && capEl) capEl.textContent = "“" + frases[idxF] + "”";
                            }}, delay));
                        }})(m);
                    }}
                    simliTimers.push(setTimeout(function() {{
                        if (meuId === sessaoId) {{
                            if (stage) stage.classList.remove("speaking");
                            if (statusTxt) statusTxt.textContent = "ONLINE • Manu EconomyContY";
                        }}
                    }}, durMs + 700));
                    return true;
                }} catch(err) {{
                    // Fallback silencioso para modo local caso WebRTC/Simli falhe
                    usaSimli = false;
                    if (simliVid) simliVid.style.display = "none";
                    if (vid) vid.style.display = "block";
                    return false;
                }}
            }}

            function falarFraseWebSpeech(idx, meuId) {{
                if (meuId !== sessaoId) return;
                if (idx >= frases.length) {{ pousarSorriso(); return; }}
                var f = frases[idx];
                if (capEl) capEl.textContent = "“" + f + "”";
                animarFalando();
                if (!synth) {{
                    setTimeout(function() {{ falarFraseWebSpeech(idx + 1, meuId); }}, Math.max(2200, f.length * 65));
                    return;
                }}
                try {{
                    var u = new (win.SpeechSynthesisUtterance || SpeechSynthesisUtterance)(f);
                    u.lang = "pt-BR";
                    u.rate = 1.03;
                    u.pitch = 1.05;
                    var voz = escolherVozPt(synth.getVoices ? synth.getVoices() : []);
                    if (voz) u.voice = voz;
                    var iniciou = false;
                    var wd = setTimeout(function() {{
                        if (!iniciou && meuId === sessaoId) {{
                            pousarSorriso();
                            if (overlayBtn) overlayBtn.style.display = "inline-block";
                        }}
                    }}, 1100);
                    u.onstart = function() {{ iniciou = true; clearTimeout(wd); animarFalando(); }};
                    u.onend = function() {{ clearTimeout(wd); if (meuId === sessaoId) falarFraseWebSpeech(idx + 1, meuId); }};
                    u.onerror = function() {{ clearTimeout(wd); if (meuId === sessaoId) {{ pousarSorriso(); if (!iniciou && overlayBtn) overlayBtn.style.display = "inline-block"; }} }};
                    synth.speak(u);
                }} catch(e) {{
                    pousarSorriso();
                }}
            }}

            async function iniciarVideoconferencia() {{
                if (usaLipsync && vid) {{
                    try {{
                        vid.currentTime = 0;
                        vid.muted = false;
                        vid.play();
                        stage.classList.add("speaking");
                        statusTxt.textContent = "AO VIVO • Manu falando...";
                    }} catch(e) {{}}
                    return;
                }}
                pararTudo();
                var meuId = ++sessaoId;

                // 1ª prioridade: Simli AI WebRTC (Boca 100% sincronizada em tempo real)
                if (usaSimli && simliToken && audioB64Simli) {{
                    var okSimli = await falarComSimli(meuId);
                    if (okSimli) return;
                }}

                // 2ª prioridade: Áudio Neural Humano (Thalita HD Brasil / Gemini) + Vídeo Loop
                if (usaAudioNeural && aud) {{
                    try {{
                        aud.currentTime = 0;
                        aud.volume = 1.0;
                        if (capEl && frases.length > 0) capEl.textContent = "“" + frases[0] + "”";
                        var prom = aud.play();
                        if (prom && prom.then) {{
                            prom.then(function() {{
                                if (meuId === sessaoId) animarFalando();
                            }}).catch(function() {{
                                // Navegador bloqueou autoplay antes do 1º toque -> exibe botão elegante
                                pousarSorriso();
                                if (overlayBtn) overlayBtn.style.display = "inline-block";
                            }});
                        }} else {{
                            animarFalando();
                        }}
                        return;
                    }} catch(e) {{}}
                }}

                // Fallback: Web Speech API
                falarFraseWebSpeech(0, meuId);
            }}

            if (aud) {{
                aud.addEventListener("timeupdate", function() {{
                    if (!aud.duration || !frases.length || !capEl) return;
                    var prog = aud.currentTime / aud.duration;
                    var idxAtual = 0;
                    for (var m = 0; m < marcosFrases.length; m++) {{
                        if (prog >= marcosFrases[m]) idxAtual = m;
                    }}
                    capEl.textContent = "“" + frases[idxAtual] + "”";
                }});
                aud.addEventListener("ended", function() {{
                    pousarSorriso();
                }});
                aud.addEventListener("error", function() {{
                    pousarSorriso();
                }});
            }}

            if (vid && !usaLipsync) {{
                vid.addEventListener("loadedmetadata", function() {{
                    if (!falandoAtivo) {{
                        try {{ vid.currentTime = 0.08; vid.pause(); }} catch(e) {{}}
                    }}
                }});
                vid.addEventListener("timeupdate", function() {{
                    if (falandoAtivo && vid.duration && vid.currentTime > Math.min(vid.duration - 0.15, 6.8)) {{
                        vid.currentTime = 0.85;
                    }}
                }});
            }}
            if (vid && usaLipsync) {{
                vid.addEventListener("play", function() {{ stage.classList.add("speaking"); statusTxt.textContent = "AO VIVO • Manu falando..."; }});
                vid.addEventListener("ended", function() {{ stage.classList.remove("speaking"); statusTxt.textContent = "ONLINE • Manu EconomyContY"; }});
            }}

            if (btnSpeak) btnSpeak.addEventListener("click", iniciarVideoconferencia);
            if (overlayBtn) overlayBtn.addEventListener("click", iniciarVideoconferencia);
            if (btnStop) btnStop.addEventListener("click", pararTudo);
            if (btnCC) btnCC.addEventListener("click", function() {{
                legendasOn = !legendasOn;
                if (capWrap) capWrap.style.opacity = legendasOn ? "1" : "0";
                btnCC.classList.toggle("off", !legendasOn);
            }});

            if (autoFalar && !usaLipsync) {{
                setTimeout(iniciarVideoconferencia, 150);
            }}
        }})();
        </script>""",
        height=altura,
    )


def _render_bloco_chat_manu(
    st_mod,
    nome_usuario: str,
    whatsapp_comercial: str,
    chave_gemini: str,
    contexto_app: dict | None,
    key_prefix: str,
    manu_face_b64: str = "",
    config_avatar: dict | None = None,
    usuario_eh_vip: bool = False,
):
    avatar_personagem = _obter_avatar_chat_manu(manu_face_b64)
    cfg_av = obter_config_avatar_video(config_avatar=config_avatar, secrets_obj=getattr(st_mod, "secrets", None), usuario_eh_vip=usuario_eh_vip)

    # Estiliza o avatar da personagem Manu nas bolhas do chat (redondo, maior e com borda dourada)
    st_mod.html("""
    <style>
    [data-testid="stChatMessageAvatarCustom"] {
        width: 42px !important;
        height: 42px !important;
        border-radius: 50% !important;
        border: 2px solid #FFD86B !important;
        box-shadow: 0 3px 12px rgba(255, 216, 107, 0.30) !important;
        overflow: hidden !important;
    }
    [data-testid="stChatMessageAvatarCustom"] img {
        width: 100% !important;
        height: 100% !important;
        object-fit: cover !important;
        border-radius: 50% !important;
    }
    </style>
    """)

    hist_key = f"chat_hist_v3_{key_prefix}"
    fala_atual_key = f"_manu_vc_fala_{key_prefix}"
    lipsync_url_key = f"_manu_vc_lipsync_{key_prefix}"
    voz_auto_key = f"voz_auto_manu_{key_prefix}"
    perfil_voz_key = f"perfil_voz_manu_{key_prefix}"
    tem_chave_gem = len(str(chave_gemini or "").strip()) >= 10
    opcoes_voz_ids = ["thalita_jovial", "thalita_suave", "emma_alegre"]
    if tem_chave_gem:
        opcoes_voz_ids = ["gemini_aoede", "gemini_leda"] + opcoes_voz_ids
    padrao_voz = "gemini_aoede" if tem_chave_gem else "thalita_jovial"
    if perfil_voz_key not in st_mod.session_state or st_mod.session_state[perfil_voz_key] not in opcoes_voz_ids:
        st_mod.session_state[perfil_voz_key] = padrao_voz

    primeiro_nome = str(nome_usuario or "").strip().split()[0] if str(nome_usuario or "").strip() else ""
    saudacao_voz = f"Olá, {primeiro_nome}! Em que posso te ajudar hoje?" if primeiro_nome else "Olá! Em que posso te ajudar hoje?"

    if hist_key not in st_mod.session_state:
        saudacao_chat = f"Olá, **{primeiro_nome}**! Em que posso te ajudar hoje? 😊" if primeiro_nome else "Olá! Em que posso te ajudar hoje? 😊"
        alerta_boas_vindas = _bloco_alertas_contexto_offline(contexto_app)
        corpo_inicial = f"{saudacao_chat}\n\n{alerta_boas_vindas}".strip() if alerta_boas_vindas else saudacao_chat
        st_mod.session_state[hist_key] = [
            {
                "role": "assistant",
                "content": corpo_inicial,
                "origem": "Manu EconomyContY • Economista & Contadora",
                "escalonar_emanuela": False,
                "resumo_escalonamento": "",
            }
        ]
        st_mod.session_state[fala_atual_key] = (saudacao_voz, int(time.time() * 1000))
        st_mod.session_state[lipsync_url_key] = ""

    col_cam, col_chat = st_mod.columns([1.05, 1.35], gap="medium", vertical_alignment="top")

    with col_cam:
        fala_txt, fala_nonce = st_mod.session_state.get(fala_atual_key, (saudacao_voz, 1))
        url_ls_atual = st_mod.session_state.get(lipsync_url_key, "")
        voz_auto_ativa = st_mod.session_state.get(voz_auto_key, True)
        perfil_voz_atual = st_mod.session_state.get(perfil_voz_key, padrao_voz)

        simli_tok_atual = ""
        simli_err_atual = ""
        if cfg_av["provedor"] == "simli" and cfg_av["api_key"] and cfg_av["face_id"]:
            simli_tok_atual, simli_err_atual = gerar_sessao_simli(
                api_key=cfg_av["api_key"],
                face_id=cfg_av["face_id"],
            )

        if simli_tok_atual:
            modo_lbl = "⚡ Lip-Sync Ao Vivo (Simli)"
        elif cfg_av["lipsync_ativo"] and url_ls_atual:
            modo_lbl = "✨ Lip-Sync IA (D-ID)"
        else:
            modo_lbl = "🎥 Videoconferência"

        _render_palco_videoconferencia_manu(
            st_mod=st_mod,
            nome_usuario=nome_usuario,
            texto_fala_atual=fala_txt,
            auto_falar=bool(voz_auto_ativa),
            nonce_fala=int(fala_nonce),
            url_video_lipsync=url_ls_atual,
            modo_lipsync_label=modo_lbl,
            altura=455,
            perfil_voz=perfil_voz_atual,
            api_key_gemini=chave_gemini,
            simli_session_token=simli_tok_atual,
        )

        if simli_err_atual:
            st_mod.caption(f"⚠️ Simli AI: {simli_err_atual} (usando câmera local automaticamente)")

        voz_auto_ativa = st_mod.toggle(
            "🔊 Falar automaticamente na câmera",
            value=True,
            key=voz_auto_key,
            help="Quando ativado, a Manu fala automaticamente na janela de vídeo ao abrir a aba e a cada nova resposta.",
        )

        def _ao_trocar_voz_manu():
            txt_prev, _ = st_mod.session_state.get(fala_atual_key, (saudacao_voz, 1))
            st_mod.session_state[fala_atual_key] = (txt_prev, int(time.time() * 1000))

        st_mod.selectbox(
            "🎙️ Timbre de voz da Manu",
            options=opcoes_voz_ids,
            format_func=lambda k: PERFIS_VOZ_MANU[k]["label"],
            key=perfil_voz_key,
            on_change=_ao_trocar_voz_manu,
            help="Escolha o tom feminino que você mais gostar — ao trocar, a Manu já testa falando na hora!",
        )

        # No App Pessoal (sem Painel Admin comercial), permite conectar e testar Simli AI em 1 clique
        if config_avatar is None:
            simli_ativo_lbl = "✅ Simli AI Ativo (Lip-Sync Ao Vivo)" if simli_tok_atual else "🎬 Ativar Boca Sincronizada (Simli AI • 50 min Grátis)"
            with st_mod.expander(simli_ativo_lbl, expanded=False):
                st_mod.caption(
                    "1. Crie conta grátis em **app.simli.com** (50 min/mês grátis + US$ 10 de crédito)\n"
                    "2. Em **Faces / Create Face**, suba a imagem `manu_personagem_chat.jpg` e copie o **Face ID**\n"
                    "3. Em **API Keys**, copie sua **API Key** e cole abaixo:"
                )
                with st_mod.form(f"form_simli_local_{key_prefix}"):
                    in_s_key = st_mod.text_input(
                        "🔑 SIMLI_API_KEY",
                        value=_ler_env_local_valor("SIMLI_API_KEY"),
                        type="password",
                        placeholder="Cole sua API Key da Simli AI",
                    )
                    in_s_face = st_mod.text_input(
                        "🪪 SIMLI_FACE_ID (Avatar da Manu)",
                        value=_ler_env_local_valor("SIMLI_FACE_ID"),
                        placeholder="Ex.: 14c60d62-6ebf-424d-b626-1f4f91c33b04",
                    )
                    if st_mod.form_submit_button("⚡ Salvar e Ativar Lip-Sync Simli AI", use_container_width=True):
                        _salvar_env_local_pares({
                            "SIMLI_API_KEY": in_s_key.strip(),
                            "SIMLI_FACE_ID": in_s_face.strip(),
                        })
                        if in_s_key.strip() and in_s_face.strip():
                            tok_t, err_t = gerar_sessao_simli(in_s_key.strip(), in_s_face.strip())
                            if tok_t:
                                st_mod.success("✅ Simli AI conectado! A Manu agora sincroniza os lábios ao vivo!")
                            else:
                                st_mod.warning(f"⚠️ Salvo no .env, mas a validação retornou: {err_t}")
                        else:
                            st_mod.info("Simli AI desativado (usando modo local gratuito).")
                        st_mod.session_state[fala_atual_key] = (saudacao_voz, int(time.time() * 1000))
                        st_mod.rerun()

        # Badges compactos de status e alertas do app + atalho WhatsApp Emanuela
        status_txt = "✨ IA Gemini Online" if len(str(chave_gemini or "").strip()) > 10 else "🧠 Economista & Contadora Ativa"
        alertas_mini = []
        if contexto_app:
            if contexto_app.get("qtd_vencendo_ou_vencidas", 0) > 0:
                alertas_mini.append(f"⏰ {contexto_app['qtd_vencendo_ou_vencidas']} lembrete(s)")
            if contexto_app.get("qtd_duplicidades", 0) > 0:
                alertas_mini.append(f"🔎 {contexto_app['qtd_duplicidades']} duplicidade(s)")
        st_mod.caption(status_txt + (" • " + " • ".join(alertas_mini) if alertas_mini else ""))

        url_wpp_cam = gerar_link_whatsapp_duvidas(
            whatsapp_comercial,
            nome_usuario=nome_usuario,
            assunto="Tirar dúvida no aplicativo EconomyContY",
        )
        if url_wpp_cam:
            st_mod.link_button("📲 Falar com Emanuela no WhatsApp", url_wpp_cam, use_container_width=True)

    with col_chat:
        st_mod.caption("⚡ **Pergunte à Manu em 1 toque:**")
        pergunta_disparada = None
        for idx_row in range(0, len(PERGUNTAS_RAPIDAS_MANU), 2):
            par_q = PERGUNTAS_RAPIDAS_MANU[idx_row:idx_row + 2]
            cq1, cq2 = st_mod.columns(2, gap="small")
            for j_q, (rotulo_q, texto_q) in enumerate(par_q):
                with (cq1 if j_q == 0 else cq2):
                    if st_mod.button(rotulo_q, key=f"btn_qrap_{key_prefix}_{idx_row + j_q}", use_container_width=True):
                        pergunta_disparada = texto_q

        st_mod.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

        for idx_m, msg in enumerate(st_mod.session_state[hist_key]):
            role_m = msg.get("role", "assistant")
            with st_mod.chat_message(role_m, avatar="🧑" if role_m == "user" else avatar_personagem):
                st_mod.markdown(msg.get("content", ""))
                if role_m == "assistant":
                    c_ac1, c_ac2 = st_mod.columns([1.35, 2.65], vertical_alignment="center")
                    with c_ac1:
                        if st_mod.button("🎥 Falar na câmera", key=f"btn_ouvir_msg_{key_prefix}_{idx_m}", use_container_width=True):
                            st_mod.session_state[fala_atual_key] = (msg.get("content", ""), int(time.time() * 1000) + idx_m)
                            st_mod.session_state[lipsync_url_key] = msg.get("url_video_lipsync", "")
                            st_mod.rerun()
                    with c_ac2:
                        if msg.get("origem"):
                            st_mod.caption(f"_{msg['origem']}_")
                    if msg.get("escalonar_emanuela") and whatsapp_esta_configurado(whatsapp_comercial):
                        url_esc = gerar_link_whatsapp_duvidas(
                            whatsapp_comercial,
                            nome_usuario=nome_usuario,
                            assunto="Validação Técnica / Cálculo (Encaminhado pela Manu)",
                            mensagem_extra=msg.get("resumo_escalonamento", ""),
                        )
                        if url_esc:
                            st_mod.link_button(
                                "📲 Enviar resumo pronto para Emanuela Freires no WhatsApp",
                                url_esc,
                                type="primary",
                                use_container_width=False,
                            )

        if len(st_mod.session_state[hist_key]) > 1:
            if st_mod.button("🧹 Nova conversa com a Manu", key=f"btn_clear_chat_{key_prefix}", use_container_width=False):
                del st_mod.session_state[hist_key]
                st_mod.session_state.pop(fala_atual_key, None)
                st_mod.session_state.pop(lipsync_url_key, None)
                st_mod.rerun()

    pergunta_digitada = st_mod.chat_input(
        "Pergunte à Manu sobre seu mês, 50/30/20, conciliação, FGC, cartão ou IRPF...",
        key=f"chat_in_{key_prefix}",
    )
    pergunta_final = pergunta_disparada or pergunta_digitada

    if pergunta_final and str(pergunta_final).strip():
        hist_atual = list(st_mod.session_state[hist_key])
        st_mod.session_state[hist_key].append({"role": "user", "content": str(pergunta_final).strip()})
        with st_mod.spinner("✨ Manu EconomyContY está preparando sua resposta..."):
            res_ia = responder_manu_assistant(
                pergunta=str(pergunta_final).strip(),
                historico=hist_atual,
                api_key=chave_gemini,
                nome_usuario=nome_usuario,
                whatsapp_comercial=whatsapp_comercial,
                contexto_app=contexto_app,
            )
            url_ls_nova = ""
            if cfg_av["provedor"] == "did" and cfg_av["api_key"] and cfg_av["source_url"]:
                url_ls_nova = gerar_video_lipsync_did(
                    res_ia["resposta"],
                    api_key=cfg_av["api_key"],
                    source_url=cfg_av["source_url"],
                )
        st_mod.session_state[hist_key].append({
            "role": "assistant",
            "content": res_ia["resposta"],
            "origem": res_ia["origem"],
            "escalonar_emanuela": res_ia["escalonar_emanuela"],
            "resumo_escalonamento": res_ia["resumo_escalonamento"],
            "url_video_lipsync": url_ls_nova,
        })
        st_mod.session_state[fala_atual_key] = (res_ia["resposta"], int(time.time() * 1000))
        st_mod.session_state[lipsync_url_key] = url_ls_nova
        st_mod.rerun()


def _render_bloco_central_duvidas(
    st_mod,
    nome_usuario: str,
    whatsapp_comercial: str,
    contexto_app: dict | None,
    key_prefix: str,
):
    wpp_ok = whatsapp_esta_configurado(whatsapp_comercial)

    st_mod.html(
        '<div class="notranslate" translate="no" style="'
        'background: linear-gradient(135deg, rgba(16, 185, 129, 0.16), rgba(8, 36, 44, 0.94)); '
        'border: 1.5px solid #34D399; border-left: 6px solid #10B981; '
        'border-radius: 16px; padding: 18px 20px; margin-bottom: 14px;">'
        '<div style="font-size:0.74rem; font-weight:800; letter-spacing:1px; color:#6EE7B7; text-transform:uppercase;">'
        'ATENDIMENTO CORPORATIVO • ECONOMYCONTY</div>'
        '<div style="font-size:1.18rem; font-weight:800; color:#FFFFFF; margin-top:4px;">'
        '💬 Fale diretamente com Emanuela Freires no WhatsApp</div>'
        '<div style="font-size:0.88rem; color:#DCEEF2; margin-top:6px; line-height:1.5;">'
        'Precisa de ajuda com sua conta, conciliação complexa, cálculo de IRPF/taxas, consultoria financeira ou planos? '
        'Selecione o assunto abaixo e abra o WhatsApp já com a mensagem estruturada!</div>'
        '</div>'
    )

    if not wpp_ok:
        st_mod.info(
            "💡 **Configuração do WhatsApp Corporativo:** cadastre seu número oficial em "
            "**⚙️ Configurações ➔ Painel Admin ➔ 💳 Editar Preços, WhatsApp e Links** para ativar o botão direto abaixo."
        )

    assunto_wpp = st_mod.selectbox(
        "📌 Qual o assunto da sua dúvida?",
        [
            "Dúvida sobre como usar o aplicativo EconomyContY",
            "Ajuda para importar extrato bancário ou fatura",
            "Conciliação de saldo ou conferência técnica",
            "Cálculo / IRPF / Consultoria Financeira e Contábil VIP",
            "Planos, assinatura ou pagamento",
            "Sugestão de melhoria ou relato de erro",
        ],
        key=f"sel_assunto_wpp_{key_prefix}",
    )
    msg_wpp_extra = st_mod.text_area(
        "✍️ Escreva sua dúvida (opcional — já vai preenchida no WhatsApp):",
        placeholder="Ex.: Quero validar a equivalência entre um CDB e uma LCI, ou tirar uma dúvida sobre o meu extrato...",
        height=95,
        key=f"txt_msg_wpp_{key_prefix}",
    )
    incluir_resumo_mes = st_mod.checkbox(
        "📊 Anexar resumo numérico do meu mês (apenas totais 50/30/20, sem CPF nem dados bancários)",
        value=False,
        key=f"chk_resumo_wpp_{key_prefix}",
    )
    msg_final_wpp = msg_wpp_extra.strip()
    if incluir_resumo_mes and contexto_app:
        resumo_ctx = (
            f"Resumo do app ({contexto_app.get('mes_label', '')}): "
            f"Entradas {_fmt_brl(contexto_app.get('entradas_mes', 0))} | "
            f"Despesas {_fmt_brl(contexto_app.get('despesas_mes', 0))} | "
            f"50/30/20: {contexto_app.get('pct_50', 0):.1f}% / {contexto_app.get('pct_30', 0):.1f}% / {contexto_app.get('pct_20', 0):.1f}%"
        )
        msg_final_wpp = f"{msg_final_wpp}\n{resumo_ctx}".strip() if msg_final_wpp else resumo_ctx

    url_wpp_custom = gerar_link_whatsapp_duvidas(
        whatsapp_comercial,
        nome_usuario=nome_usuario,
        assunto=assunto_wpp,
        mensagem_extra=msg_final_wpp,
    )
    if url_wpp_custom:
        st_mod.link_button(
            "💬 ABRIR CONVERSA NO WHATSAPP CORPORATIVO AGORA",
            url_wpp_custom,
            type="primary",
            use_container_width=True,
        )
    else:
        st_mod.button(
            "💬 WhatsApp Corporativo ainda não configurado",
            disabled=True,
            use_container_width=True,
        )

    st_mod.caption("🔒 Privacidade LGPD: seus dados detalhados e senhas nunca são enviados automaticamente.")

    st_mod.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    with st_mod.expander("📚 Perguntas Frequentes Rápidas (FAQ EconomyContY)", expanded=False):
        st_mod.markdown(
            "- **Minhas receitas não apareceram ao filtrar:** vá em **✏️ Editar Lançamentos** e use o filtro **📥 Todas as Entradas**. Se o extrato misto salvou entradas como *Despesa*, reenvie o arquivo em **📂 Importar Extrato Bancário** marcando **📥 Extrato de Entradas** que o app corrige o tipo sem duplicar!\n"
            "- **Como o app aprende minhas categorias?** Ao editar qualquer item em **✏️ Editar Lançamentos** e salvar, a **Memória Inteligente** memoriza a descrição (sem datas) e o valor para os próximos lançamentos.\n"
            "- **Como revisar o Termômetro 50/30/20?** Clique em qualquer um dos 3 termômetros na tela inicial para abrir exatamente os lançamentos daquela caixinha.\n"
            "- **Como funciona a cobertura do FGC e tabelas de IRPF?** Consulte sempre as fontes oficiais (**FGC**, **BCB**, **RFB**, **Tesouro Nacional**, **IBGE**) ou envie sua dúvida pelo botão acima para conferência técnica com a **Emanuela Freires**."
        )


def render_fale_com_a_manu(
    st_mod,
    nome_usuario: str = "",
    whatsapp_comercial: str = "",
    manu_face_b64: str = "",
    chave_gemini: str = "",
    contexto_app: dict | None = None,
    key_prefix: str = "manu_ec",
    render_cabecalho_fn=None,
    render_footer_fn=None,
    config_avatar: dict | None = None,
    usuario_eh_vip: bool = False,
):
    """Tela principal '✨ Fale com a Manu' com Videoconferência Animada + aba '💬 Central de Dúvidas'."""
    tab_manu, tab_central = st_mod.tabs(["🎥 Fale com a Manu (Videoconferência)", "💬 Central de Dúvidas (WhatsApp)"])
    with tab_manu:
        _render_bloco_chat_manu(
            st_mod,
            nome_usuario,
            whatsapp_comercial,
            chave_gemini,
            contexto_app,
            key_prefix,
            manu_face_b64=manu_face_b64,
            config_avatar=config_avatar,
            usuario_eh_vip=usuario_eh_vip,
        )
    with tab_central:
        _render_bloco_central_duvidas(st_mod, nome_usuario, whatsapp_comercial, contexto_app, f"{key_prefix}_cd")

    if callable(render_footer_fn):
        render_footer_fn()


def render_central_de_duvidas(
    st_mod,
    nome_usuario: str = "",
    whatsapp_comercial: str = "",
    manu_face_b64: str = "",
    chave_gemini: str = "",
    contexto_app: dict | None = None,
    key_prefix: str = "central_ec",
    render_cabecalho_fn=None,
    render_footer_fn=None,
    config_avatar: dict | None = None,
    usuario_eh_vip: bool = False,
):
    """Tela principal '💬 Central de Dúvidas' (WhatsApp Corporativo + FAQ) com aba '🎥 Fale com a Manu'."""
    tab_central, tab_manu = st_mod.tabs(["💬 Central de Dúvidas (WhatsApp & FAQ)", "🎥 Fale com a Manu (Videoconferência)"])
    with tab_central:
        _render_bloco_central_duvidas(st_mod, nome_usuario, whatsapp_comercial, contexto_app, key_prefix)
    with tab_manu:
        _render_bloco_chat_manu(
            st_mod,
            nome_usuario,
            whatsapp_comercial,
            chave_gemini,
            contexto_app,
            f"{key_prefix}_mn",
            manu_face_b64=manu_face_b64,
            config_avatar=config_avatar,
            usuario_eh_vip=usuario_eh_vip,
        )

    if callable(render_footer_fn):
        render_footer_fn()


# Alias de compatibilidade
render_canal_tira_duvidas = render_fale_com_a_manu
