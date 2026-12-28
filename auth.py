import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from db_engine import (
    connect as db_connect,
    DBIntegrityError,
    to_binary,
    get_db_target_key,
)

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "financas_comercial.db")
_AUTH_DB_READY_KEY = None
_ARGON2_HASHER = PasswordHasher()

TERMO_LGPD_VERSAO = "3.1 (2026-12-27)"

TERMO_ACEITE_LGPD_TEXTO = """
#### 📜 TERMOS DE USO, POLÍTICA DE PRIVACIDADE (LGPD), CANCELAMENTO E REEMBOLSO (CDC) — ECONOMYCONTY
**Versão:** 3.1 • **Vigência:** 27/12/2026  
**Aplicativo:** EconomyContY • Inteligência Financeira & Patrimonial

**Controlador e Canal de Privacidade / Encarregado (DPO — Art. 9º e Art. 41 da LGPD):**  
* **Razão Social:** E K F BASTOS FB CONSULTE ECONOMYCONTY FINANCE & CONSULTING (Nome Fantasia: **EconomyContY**)  
* **CNPJ:** 69.914.088/0001-53  
* **Sede:** Q 15, Nº 7, Sala 01, Jardim Luxemburgo, CEP 72.873-444 — Valparaíso de Goiás/GO  
* **E-mail Oficial de Privacidade / Encarregado (DPO):** fbconsulte@economyconty.com.br  
* **WhatsApp Comercial / Suporte:** (61) 99610-4437  

*O cadastro e o uso da plataforma dependem do seu **aceite livre, informado e expresso**, mediante marcação voluntária das caixas inicialmente desmarcadas na tela de criação de conta (com registro de data, hora e versão).*

---

**1. Contratação, Elegibilidade (18+) e Vigência**  
O EconomyContY é uma plataforma de gestão financeira pessoal disponível mediante **contratação de plano pago** (Mensal, Anual ou VIP + Consultoria), ressalvados eventuais acessos promocionais, cortesias ou convites de teste piloto expressamente liberados pela Controladora. O uso é destinado **exclusivamente a pessoas físicas maiores de 18 (dezoito) anos** (ou legalmente emancipadas). Não coletamos intencionalmente dados de menores de 18 anos. O aplicativo pode passar por manutenções ou indisponibilidades temporárias; **mantenha cópia própria dos seus arquivos e comprovantes originais**.

**2. Natureza do Serviço e Limitação de Responsabilidade**  
Os indicadores, projeções de CDI/Selic, classificações automáticas e respostas da **Manu** (assistente virtual) têm caráter exclusivamente **educativo e organizacional**, **podem conter erros** e **não constituem recomendação de investimento (CVM), consultoria financeira/contábil/tributária individualizada nem declaração oficial de Imposto de Renda (RFB)**. Decisões financeiras, fiscais ou patrimoniais tomadas com base nos dados inseridos são de responsabilidade do usuário, que deve conferir valores e prazos em fontes oficiais.

**3. Dados Pessoais Tratados**  
Tratamos apenas os dados fornecidos ou gerados pelo uso da plataforma:
* **Cadastro e autenticação:** nome completo, nome de usuário, e-mail, senha protegida em hash irreversível, declaração de maioridade (18+) e data/hora/versão do aceite dos termos;
* **Dados financeiros inseridos por você:** lançamentos, categorias, faturas de cartão, metas (*Planejando o Futuro*), patrimônio, lembretes, anotações, regras de classificação e saldos;
* **Arquivos enviados para importação:** extratos (CSV/Excel), faturas (PDF) e fotos de cupons fiscais;
* **Pagamentos (apenas ao contratar plano pago):** nome, e-mail e CPF/CNPJ para emissão de cobrança/recibo via Asaas;
* **Registros de acesso e sessão:** data, hora, conta/identificador, tipo de evento de autenticação e token criptografado de sessão.

**4. Finalidades e Bases Legais (Art. 7º da Lei nº 13.709/2018)**  
* **Prestar, operar, personalizar e testar o aplicativo** — execução deste termo/contrato (Art. 7º, V);
* **Segurança da conta, prevenção a fraudes e correção de falhas** — legítimo interesse do Controlador (Art. 7º, IX);
* **Guarda de registros de acesso e comprovantes fiscais** — cumprimento de obrigação legal/regulatória (Art. 7º, II);
* **Comunicações opcionais ou autorizações específicas** — consentimento do titular (Art. 7º, I), revogável a qualquer momento.

**5. Arquivos (Cupons Fiscais e Extratos)**  
Cupons e extratos são utilizados exclusivamente para extrair textos e valores de lançamentos:
* **Extratos CSV/Excel e faturas PDF:** processados na infraestrutura de execução do aplicativo (**Streamlit Community Cloud — Estados Unidos**); o arquivo original **não é gravado em disco**, sendo descartado da memória imediatamente após a leitura (permanecem salvos no banco de dados apenas os lançamentos confirmados por você).
* **Fotos de cupons (Scanner IA) e chat inteligente:** transmitidos via conexão criptografada (HTTPS) ao serviço de IA/OCR **Google Gemini API (Google LLC — Estados Unidos)** apenas para leitura/resposta; a imagem **não é armazenada pelo EconomyContY**, sendo descartada imediatamente após a extração (sujeita às políticas da API do fornecedor).
* **Atenção:** cupons e extratos podem conter dados pessoais sensíveis ou de terceiros (como **CPF na nota** ou dados bancários); **envie apenas o necessário** e, se preferir, oculte dados sensíveis antes de fotografar.

**6. Compartilhamento e Transferência Internacional (Art. 33 da LGPD)**  
**Não vendemos nem comercializamos dados pessoais.** Compartilhamos apenas o estritamente necessário com operadores técnicos essenciais ao funcionamento do app e com **autoridades públicas ou judiciais quando exigido por lei**:
* **Hospedagem da interface:** Streamlit Community Cloud (**Estados Unidos**);
* **Banco de dados em nuvem:** Neon PostgreSQL (**Estados Unidos**);
* **OCR e Inteligência Artificial:** Google LLC — Gemini API (**Estados Unidos**);
* **Síntese de voz (quando áudio da Manu está ligado):** Microsoft Edge TTS (**Estados Unidos**);
* **Pagamentos (planos pagos):** Asaas Gestão Financeira S.A. (**Brasil**);
* **Envio de e-mails (recuperação de senha/notificações):** provedor SMTP configurado;
* **Serviços opcionais acionados pelo usuário:** abertura de conversa no **WhatsApp (Meta)** quando você clica nos botões de suporte, carregamento visual de tipografia (**Google Fonts**) e provedor de vídeo/avatar (**Simli AI / D-ID — Estados Unidos**) caso a videoconferência com lip-sync esteja habilitada.

**7. Cookies Estritamente Necessários**  
Utilizamos **exclusivamente cookie técnico de autenticação** (`ec_com_session`) quando você opta por manter a sessão conectada no login (validade de até 30 dias, com atributos `SameSite=Lax` e `Secure` em HTTPS). **Não utilizamos cookies de publicidade nem rastreadores comerciais de terceiros.** Você pode encerrar e apagar o cookie imediatamente clicando em **🚪 Sair da Conta** ou desmarcando a opção em dispositivos compartilhados.

**8. Segurança da Informação e Incidentes (Art. 48 da LGPD)**  
As senhas são armazenadas com **hash criptográfico Argon2id com salt único por usuário** (com migração automática das contas anteriores no próximo login), o tráfego ocorre sob **HTTPS/TLS** e cada conta acessa exclusivamente os próprios registros (`user_id`). **Adotamos medidas técnicas e administrativas de proteção, mas nenhum sistema é 100% isento de riscos.** **Não solicitamos senhas bancárias, tokens de banco, CVV ou número completo de cartão de crédito.** Em caso de incidente de segurança que possa acarretar risco ou dano relevante aos titulares, comunicaremos a **ANPD** e os titulares afetados em prazo razoável (Art. 48 da LGPD).

**9. Planos Pagos, Política de Cancelamento e Reembolso (Art. 49 do CDC)**  
* **Transparência e Liberação do Acesso:** os valores, prazos, periodicidade e benefícios de cada plano (Mensal, Anual ou VIP + Consultoria) são exibidos claramente antes da contratação. O acesso completo é liberado automaticamente após a confirmação do pagamento via **Asaas** (Pix ou Cartão na versão Web) ou **Google Play Billing** (no aplicativo Android).
* **Garantia Incondicional / Direito de Arrependimento (7 dias corridos — Art. 49 do CDC):** você pode cancelar sua contratação e receber **reembolso integral (100% do valor pago)**, sem burocracia e sem necessidade de justificativa, se solicitar em até **7 (sete) dias corridos** contados da data da compra:
  * **Compras na Web (Asaas):** solicite pelo e-mail **fbconsulte@economyconty.com.br** ou WhatsApp **(61) 99610-4437**, informando seu nome de usuário/e-mail cadastrado.
  * **Compras no Android (Google Play):** solicite diretamente pela sua conta Google Play ou pelos nossos canais oficiais acima.
* **Prazo de Estorno:** pagamentos via **Pix** são devolvidos em até **5 (cinco) dias úteis** para a conta de origem; pagamentos via **Cartão de Crédito** têm o estorno solicitado imediatamente junto ao gateway (**Asaas** ou **Google Play**) e creditado na fatura conforme o ciclo da administradora do cartão.
* **Cancelamento Após 7 Dias (Sem Fidelidade e Sem Multa):** você pode cancelar a renovação do seu plano a qualquer momento, sem multa ou fidelidade, mantendo o acesso completo até o final do período já pago (sem cobrança no ciclo seguinte e sem estorno proporcional de ciclo já iniciado após o 7º dia, salvo disposição legal aplicável). No Android, o cancelamento da renovação é feito em **Google Play ➔ Foto do Perfil ➔ Pagamentos e assinaturas ➔ Assinaturas ➔ EconomyContY**.
* **Regra Específica do Plano VIP + Consultoria Individual:** caso o cliente solicite o reembolso dentro dos 7 dias corridos **após** a sessão de consultoria individual já ter sido agendada e efetivamente prestada, o estorno observará a proporcionalidade dos serviços ainda não usufruídos, com total transparência prévia.

**10. Prazo de Guarda, Portabilidade e Exclusão da Conta Inteira**  
* **Dados da conta e registros financeiros:** mantidos enquanto a conta estiver ativa ou durante o período de avaliação, sendo eliminados do banco ativo imediatamente quando você solicitar a exclusão e removidos de eventuais backups/resíduos em **até 30 (trinta) dias** após o encerramento ou a exclusão da conta.
* **Portabilidade e Exclusão pelo próprio app:** em **⚙️ Configurações ➔ Segurança & Privacidade (LGPD)** você pode **baixar cópia completa dos seus dados (JSON)** e **excluir definitivamente sua conta inteira** a qualquer momento, ou solicitar pelo e-mail **fbconsulte@economyconty.com.br**.
* **Registros de acesso:** mantidos pelo prazo legal de **6 (seis) meses** (Art. 15 da Lei nº 12.965/2014 — Marco Civil da Internet), com eliminação automática após 180 dias.
* **Registros fiscais de pagamento (se houver plano pago):** mantidos de forma restrita/anonimizada pelo prazo legal tributário (até 5 anos — CTN).

**11. Seus Direitos como Titular (Art. 18 e Art. 20 da LGPD)**  
Você pode exercer gratuitamente pelo e-mail **fbconsulte@economyconty.com.br** ou WhatsApp **(61) 99610-4437** (prazo de resposta de até 15 dias):
* **Confirmação** da existência de tratamento e **acesso** aos seus dados;
* **Correção** de dados incompletos, inexatos ou desatualizados;
* **Anonimização, bloqueio ou eliminação** de dados desnecessários, excessivos ou tratados em desconformidade;
* **Portabilidade** dos dados (exportação JSON/CSV/Excel no próprio app);
* **Eliminação** dos dados tratados com consentimento (incluindo exclusão definitiva da conta inteira);
* **Informação** sobre as entidades públicas e privadas com as quais houve compartilhamento e sobre a possibilidade/consequências de não fornecer consentimento;
* **Oposição** ao tratamento (quando aplicável), **revogação do consentimento** a qualquer momento e **revisão de decisões automatizadas** (Art. 20 da LGPD);
* Direito de **reclamar/peticionar diretamente à Autoridade Nacional de Proteção de Dados (ANPD)**.

**12. Regras de Uso, Propriedade Intelectual, Alterações e Foro**  
* **Conduta:** você se compromete a **não compartilhar seu acesso ou senha**, **não inserir senhas bancárias nem dados pessoais de terceiros sem autorização**, não tentar burlar o isolamento de contas e, se possível, relatar falhas encontradas. **Sugestões e melhorias** enviadas voluntariamente poderão ser utilizadas para aprimorar o aplicativo, sem obrigação de remuneração.
* **Propriedade Intelectual:** a marca **EconomyContY**, a identidade visual, a personagem **Manu**, o código-fonte e os materiais da plataforma são protegidos pelas Leis nº 9.609/1998 e nº 9.610/1998, sendo concedida apenas licença pessoal, limitada e não exclusiva de uso.
* **Alterações deste Termo:** este documento poderá ser atualizado para refletir melhorias ou exigências legais; alterações relevantes serão comunicadas no aplicativo ou por e-mail com indicação de nova versão e vigência. Caso discorde, você poderá encerrar e excluir sua conta sem ônus.
* **Foro:** fica eleito o foro da Comarca de **Valparaíso de Goiás/GO**, resguardado o foro do domicílio do usuário consumidor quando aplicável (CDC — Lei nº 8.078/1990).
"""


def _gerar_hash(senha, salt=None):
    """
    Gera hash seguro de senha usando Argon2id (padrão-ouro OWASP).
    Quando `salt` explícito é informado (exclusivamente para verificação de contas legadas SHA-256),
    calcula o digest legado para permitir migração transparente no login.
    """
    if salt is not None and str(salt).strip() != "":
        hash_obj = hashlib.sha256((str(senha) + str(salt)).encode("utf-8"))
        return hash_obj.hexdigest(), str(salt)
    return _ARGON2_HASHER.hash(str(senha)), ""


def _eh_hash_argon2(senha_hash: str) -> bool:
    return str(senha_hash or "").startswith("$argon2")


def _verificar_senha(senha: str, senha_hash_salva: str, salt: str = "") -> tuple[bool, bool]:
    """
    Valida a senha contra Argon2id ou legado SHA-256+salt.
    Retorna `(valida, precisa_rehash_argon2)`.
    """
    h_salva = str(senha_hash_salva or "")
    s_txt = str(senha or "")
    if not h_salva:
        return False, False

    if _eh_hash_argon2(h_salva):
        try:
            _ARGON2_HASHER.verify(h_salva, s_txt)
            return True, _ARGON2_HASHER.check_needs_rehash(h_salva)
        except (VerifyMismatchError, VerificationError, InvalidHashError):
            return False, False

    # Compatibilidade com contas legadas SHA-256 + salt -> força migração automática para Argon2id
    calc_legado = hashlib.sha256((s_txt + str(salt or "")).encode("utf-8")).hexdigest()
    if hmac.compare_digest(calc_legado, h_salva):
        return True, True
    return False, False

def init_auth_db(force: bool = False):
    global _AUTH_DB_READY_KEY
    target_key = get_db_target_key(DB_NAME)
    if not force and _AUTH_DB_READY_KEY == target_key:
        return

    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            nome TEXT NOT NULL,
            senha_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            plano TEXT DEFAULT 'Gratuito',
            criado_em TEXT,
            aceite_termos_em TEXT
        )
    ''')
    c.execute("PRAGMA table_info(usuarios)")
    cols_usr = [col[1] for col in c.fetchall()]
    if "aceite_termos_em" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN aceite_termos_em TEXT")
    if "exige_termo_piloto" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN exige_termo_piloto INTEGER DEFAULT 1")
    if "termo_piloto_assinado" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN termo_piloto_assinado INTEGER DEFAULT 0")
    if "plano_expira_em" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN plano_expira_em TEXT DEFAULT ''")
    if "asaas_customer_id" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN asaas_customer_id TEXT DEFAULT ''")
    if "asaas_subscription_id" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN asaas_subscription_id TEXT DEFAULT ''")
    if "maior_18_em" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN maior_18_em TEXT DEFAULT ''")
    if "termo_versao" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN termo_versao TEXT DEFAULT ''")

    c.execute('''
        CREATE TABLE IF NOT EXISTS assinaturas_termo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            usuario TEXT NOT NULL,
            nome_assinante TEXT NOT NULL,
            cpf TEXT DEFAULT '',
            email_participante TEXT DEFAULT '',
            autoriza_gravacao INTEGER DEFAULT 1,
            protocolo TEXT UNIQUE NOT NULL,
            hash_sha256 TEXT NOT NULL,
            assinado_em TEXT NOT NULL,
            pdf_blob BLOB NOT NULL,
            email_enviado INTEGER DEFAULT 0,
            email_status TEXT DEFAULT ''
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS codigos_recuperacao (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            codigo_hash TEXT NOT NULL,
            expira_em TEXT NOT NULL,
            usado INTEGER DEFAULT 0,
            criado_em TEXT NOT NULL
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS pagamentos_asaas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            usuario TEXT NOT NULL,
            plano_codigo TEXT NOT NULL,
            plano_nome TEXT NOT NULL,
            valor REAL NOT NULL,
            validade_dias INTEGER NOT NULL DEFAULT 30,
            billing_type TEXT NOT NULL DEFAULT 'PIX',
            asaas_customer_id TEXT DEFAULT '',
            asaas_payment_id TEXT UNIQUE NOT NULL,
            asaas_subscription_id TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'PENDING',
            plano_ativado INTEGER NOT NULL DEFAULT 0,
            invoice_url TEXT DEFAULT '',
            pix_payload TEXT DEFAULT '',
            pix_encoded_image TEXT DEFAULT '',
            criado_em TEXT NOT NULL,
            pago_em TEXT DEFAULT '',
            atualizado_em TEXT NOT NULL
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS sessoes_ativas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_hash TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            criado_em TEXT NOT NULL,
            ultimo_acesso TEXT NOT NULL,
            expira_em TEXT NOT NULL,
            revogado INTEGER NOT NULL DEFAULT 0
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS registros_acesso (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER DEFAULT 0,
            identificador TEXT DEFAULT '',
            evento TEXT NOT NULL,
            detalhe TEXT DEFAULT '',
            registrado_em TEXT NOT NULL
        )
    ''')
    
    # Conta administradora inicial: só é criada no 1º boot se ADMIN_INITIAL_PASSWORD estiver configurada (zero senha hardcoded!)
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("SELECT id FROM usuarios WHERE usuario = ?", ("demo",))
    if c.fetchone() is None:
        senha_hash, salt = _gerar_hash("123456")
        c.execute('''
            INSERT INTO usuarios (usuario, email, nome, senha_hash, salt, plano, criado_em, aceite_termos_em, exige_termo_piloto, termo_piloto_assinado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 1)
        ''', ("demo", "demo@economyconty.com", "Usuário Demonstração", senha_hash, salt, "Premium", agora, agora))

    c.execute("SELECT id FROM usuarios WHERE usuario = ?", ("emanuela",))
    if c.fetchone() is None:
        senha_adm_env = str(os.environ.get("ADMIN_INITIAL_PASSWORD", "")).strip()
        if not senha_adm_env:
            try:
                import streamlit as _st_adm
                if "ADMIN_INITIAL_PASSWORD" in _st_adm.secrets:
                    senha_adm_env = str(_st_adm.secrets["ADMIN_INITIAL_PASSWORD"]).strip()
            except Exception:
                senha_adm_env = ""
        if len(senha_adm_env) >= 6:
            senha_hash_e, salt_e = _gerar_hash(senha_adm_env)
            c.execute('''
                INSERT INTO usuarios (usuario, email, nome, senha_hash, salt, plano, criado_em, aceite_termos_em, exige_termo_piloto, termo_piloto_assinado)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 1)
            ''', ("emanuela", "fbconsulte@economyconty.com.br", "Emanuela Kássia Freires", senha_hash_e, salt_e, "Premium", agora, agora))

    # Garante que as contas administrativas/demo nunca fiquem bloqueadas pelo termo piloto
    c.execute("UPDATE usuarios SET exige_termo_piloto = 0 WHERE usuario IN ('demo', 'emanuela')")

    # Expurgo automático de registros de acesso acima de 6 meses (180 dias — minimização LGPD / Art. 15 MCI)
    try:
        limite_180 = (datetime.now() - timedelta(days=180)).strftime("%Y-%m-%d %H:%M:%S")
        c.execute("DELETE FROM registros_acesso WHERE registrado_em < ?", (limite_180,))
    except Exception:
        pass

    conn.commit()
    conn.close()
    _AUTH_DB_READY_KEY = target_key

def registrar_evento_acesso(evento: str, user_id: int = 0, identificador: str = "", detalhe: str = ""):
    """
    Grava registro mínimo de acesso e segurança (Art. 15 do Marco Civil da Internet — guarda de 6 meses).
    Nunca registra senhas, tokens ou dados bancários.
    """
    try:
        init_auth_db()
        conn = db_connect(DB_NAME)
        c = conn.cursor()
        agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute(
            "INSERT INTO registros_acesso (user_id, identificador, evento, detalhe, registrado_em) VALUES (?, ?, ?, ?, ?)",
            (int(user_id or 0), str(identificador or "").strip().lower()[:120], str(evento or "").strip()[:60], str(detalhe or "").strip()[:200], agora),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


def limpar_registros_acesso_expirados(dias_retencao: int = 180) -> int:
    """Remove registros de acesso com mais de 6 meses (180 dias), cumprindo minimização da LGPD."""
    init_auth_db()
    limite = (datetime.now() - timedelta(days=int(dias_retencao))).strftime("%Y-%m-%d %H:%M:%S")
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM registros_acesso WHERE registrado_em < ?", (limite,))
    removidos = c.rowcount if c.rowcount is not None and c.rowcount >= 0 else 0
    conn.commit()
    conn.close()
    return removidos


def verificar_bloqueio_tentativas(
    identificador: str,
    eventos_falha: tuple[str, ...] = ("login_falha",),
    janela_minutos: int = 15,
    max_falhas: int = 5,
) -> tuple[bool, int]:
    """
    Proteção anti-força-bruta (rate limiting): verifica se houve `max_falhas` ou mais
    tentativas falhas nos últimos `janela_minutos` desde o último sucesso.
    Retorna `(bloqueado, qtd_falhas_recentes)`.
    """
    ident = str(identificador or "").strip().lower()
    if not ident:
        return False, 0
    try:
        init_auth_db()
        limite_dt = (datetime.now() - timedelta(minutes=int(janela_minutos))).strftime("%Y-%m-%d %H:%M:%S")
        conn = db_connect(DB_NAME)
        c = conn.cursor()
        c.execute(
            """
            SELECT evento, registrado_em
            FROM registros_acesso
            WHERE identificador = ? AND registrado_em >= ?
            ORDER BY id DESC
            LIMIT 25
            """,
            (ident, limite_dt),
        )
        rows = c.fetchall()
        conn.close()
        falhas = 0
        for ev, _ in rows:
            if ev == "login_sucesso":
                break
            if ev in eventos_falha:
                falhas += 1
        return falhas >= int(max_falhas), falhas
    except Exception:
        return False, 0


def cadastrar_usuario(usuario, nome, email, senha, aceitou_termos=False, maior_18=False, dias_trial: int = 0):
    init_auth_db()
    usuario = usuario.strip().lower()
    email = email.strip().lower() if email else None
    nome = nome.strip()
    
    if not maior_18:
        return False, "O uso do EconomyContY é exclusivo para maiores de 18 anos (ou legalmente emancipados). Marque a declaração de maioridade para continuar.", None
    if not aceitou_termos:
        return False, "É obrigatório ler e marcar expressamente o aceite dos Termos de Uso, Privacidade (LGPD) e Política de Cancelamento & Reembolso para criar sua conta.", None
    if len(usuario) < 3:
        return False, "O nome de usuário deve ter pelo menos 3 caracteres.", None
    if len(senha) < 6:
        return False, "A senha deve ter pelo menos 6 caracteres.", None
        
    senha_hash, salt = _gerar_hash(senha)
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    agora_dt = datetime.now()
    agora = agora_dt.strftime("%Y-%m-%d %H:%M:%S")
    if int(dias_trial or 0) > 0:
        plano_ini = f"Trial {int(dias_trial)} Dias"
        expira_ini = (agora_dt + timedelta(days=int(dias_trial))).strftime("%Y-%m-%d")
    else:
        plano_ini = "Aguardando Assinatura"
        expira_ini = ""
    
    user_id = None
    try:
        c.execute('''
            INSERT INTO usuarios (
                usuario, email, nome, senha_hash, salt, plano, criado_em,
                aceite_termos_em, maior_18_em, termo_versao,
                exige_termo_piloto, termo_piloto_assinado, plano_expira_em
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 1, ?)
        ''', (usuario, email, nome, senha_hash, salt, plano_ini, agora, agora, agora, TERMO_LGPD_VERSAO, expira_ini))
        user_id = c.lastrowid
        conn.commit()
    except DBIntegrityError as e:
        conn.rollback()
        erro_str = str(e).lower()
        if "email" in erro_str:
            return False, "Este e-mail já está cadastrado.", None
        return False, "Este nome de usuário já está em uso.", None
    finally:
        conn.close()

    registrar_evento_acesso("cadastro", user_id=user_id, identificador=usuario, detalhe=f"termo={TERMO_LGPD_VERSAO}")
    if int(dias_trial or 0) > 0:
        return True, f"🎉 Conta criada com sucesso! Acesso promocional liberado até {expira_ini}. Faça login para começar!", user_id
    return (
        True,
        "🎉 Conta criada com sucesso! Faça login e escolha seu plano para liberar o acesso imediato (garantia de cancelamento e reembolso integral em até 7 dias — Art. 49 do CDC).",
        user_id,
    )

def verificar_credenciais(identificador, senha):
    init_auth_db()
    identificador = identificador.strip().lower()
    bloqueado_ident, _ = verificar_bloqueio_tentativas(identificador, eventos_falha=("login_falha",), janela_minutos=15, max_falhas=5)
    if bloqueado_ident:
        return False, None, None, None
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT id, usuario, nome, senha_hash, salt, plano 
        FROM usuarios 
        WHERE usuario = ? OR email = ?
    ''', (identificador, identificador))
    row = c.fetchone()
    
    if not row:
        conn.close()
        registrar_evento_acesso("login_falha", user_id=0, identificador=identificador, detalhe="usuario_nao_encontrado")
        return False, None, None, None
        
    user_id, usuario, nome, senha_hash_salva, salt, plano = row
    if usuario != identificador:
        bloqueado_usr, _ = verificar_bloqueio_tentativas(usuario, eventos_falha=("login_falha",), janela_minutos=15, max_falhas=5)
        if bloqueado_usr:
            conn.close()
            return False, None, None, None
    valida, precisa_rehash = _verificar_senha(senha, senha_hash_salva, salt)
    senha_usada = senha

    # Tolerância a espaço acidental no início/fim ao copiar e colar senha no celular
    if not valida:
        senha_limpa = str(senha or "").strip()
        if senha_limpa != senha:
            valida, precisa_rehash = _verificar_senha(senha_limpa, senha_hash_salva, salt)
            senha_usada = senha_limpa

    if valida:
        if precisa_rehash:
            try:
                novo_hash, novo_salt = _gerar_hash(senha_usada)
                c.execute("UPDATE usuarios SET senha_hash = ?, salt = ? WHERE id = ?", (novo_hash, novo_salt, user_id))
                conn.commit()
            except Exception:
                pass
        conn.close()
        registrar_evento_acesso("login_sucesso", user_id=user_id, identificador=usuario, detalhe="rehash_argon2" if precisa_rehash else "ok")
        return True, user_id, nome, plano

    conn.close()
    registrar_evento_acesso("login_falha", user_id=user_id, identificador=usuario, detalhe="senha_incorreta")
    return False, None, None, None

def alterar_senha(user_id, senha_atual, nova_senha):
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT senha_hash, salt FROM usuarios WHERE id = ?", (user_id,))
    row = c.fetchone()
    
    if not row:
        conn.close()
        return False, "Usuário não encontrado."
        
    senha_hash_salva, salt = row
    valida, _ = _verificar_senha(senha_atual, senha_hash_salva, salt)
    
    if not valida:
        conn.close()
        return False, "Senha atual incorreta."
        
    if len(nova_senha) < 6:
        conn.close()
        return False, "A nova senha deve ter no mínimo 6 caracteres."
        
    novo_hash, novo_salt = _gerar_hash(nova_senha)
    c.execute("UPDATE usuarios SET senha_hash = ?, salt = ? WHERE id = ?", (novo_hash, novo_salt, user_id))
    c.execute("UPDATE sessoes_ativas SET revogado = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    registrar_evento_acesso("alteracao_senha", user_id=user_id, identificador=str(user_id), detalhe="argon2id")
    return True, "Senha alterada com sucesso (protegida com Argon2id)!"


def excluir_conta_completa(user_id: int, senha_confirmacao: str) -> tuple[bool, str]:
    """
    Exclui definitivamente a conta inteira do titular e todos os seus dados pessoais e financeiros
    (Art. 18, VI da LGPD), exigindo confirmação de senha.
    Registros de pagamentos confirmados (obrigação fiscal/tributária) são anonimizados (user_id = 0).
    """
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT usuario, senha_hash, salt FROM usuarios WHERE id = ?", (int(user_id),))
    row = c.fetchone()
    if not row:
        conn.close()
        return False, "Conta não encontrada."

    usuario_login, senha_hash_salva, salt = row
    if str(usuario_login or "").strip().lower() == "demo":
        conn.close()
        return False, "A conta pública de demonstração (@demo) não pode ser excluída. Utilize sua própria conta pessoal para exercer a exclusão LGPD."

    valida, _ = _verificar_senha(senha_confirmacao, senha_hash_salva, salt)
    if not valida:
        conn.close()
        return False, "Senha incorreta. A exclusão definitiva da conta não foi realizada."

    tabelas_excluir_total = [
        "lancamentos",
        "metas_categorias",
        "patrimonio",
        "historico_patrimonio",
        "saldo_inicial",
        "sonhos_metas",
        "anotacoes_vencimentos",
        "bloco_notas_livre",
        "preferencias_usuario",
        "regras_classificacao",
        "assinaturas_termo",
        "codigos_recuperacao",
        "sessoes_ativas",
    ]
    try:
        for tab in tabelas_excluir_total:
            try:
                c.execute(f"DELETE FROM {tab} WHERE user_id = ?", (int(user_id),))
            except Exception:
                # Tabela pode ainda não ter sido criada em bancos mínimos de teste
                pass

        # Pagamentos Asaas: remove pendentes e anonimiza registros fiscais pagos (obrigação legal 5 anos)
        try:
            c.execute(
                "DELETE FROM pagamentos_asaas WHERE user_id = ? AND COALESCE(UPPER(status), '') NOT IN ('RECEIVED', 'CONFIRMED', 'RECEIVED_IN_CASH')",
                (int(user_id),),
            )
            c.execute(
                "UPDATE pagamentos_asaas SET user_id = 0, usuario = 'titular_excluido_lgpd' WHERE user_id = ?",
                (int(user_id),),
            )
        except Exception:
            pass

        c.execute("DELETE FROM usuarios WHERE id = ?", (int(user_id),))
        conn.commit()
        sucesso_exc = True
    except Exception as e:
        sucesso_exc = False
        try:
            conn.rollback()
        except Exception:
            pass
        return False, f"Não foi possível concluir a exclusão da conta: {e}"
    finally:
        conn.close()

    if sucesso_exc:
        # Registra evento legal de exclusão (mantido em registros_acesso por 6 meses — Marco Civil da Internet)
        registrar_evento_acesso("exclusao_conta", user_id=int(user_id), identificador=usuario_login, detalhe="art_18_lgpd")
        limpar_registros_acesso_expirados(180)
        return True, f"✅ Conta @{usuario_login} e todos os dados financeiros associados foram excluídos definitivamente (Art. 18 da LGPD)."
    return False, "Não foi possível concluir a exclusão da conta."


def exportar_dados_titular_lgpd(user_id: int) -> dict:
    """
    Reúne todos os dados pessoais e financeiros do titular (Art. 18, II e V da LGPD — Acesso e Portabilidade),
    omitindo credenciais criptográficas internas (senha_hash, salt e tokens de sessão).
    """
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()

    def _query_dicts(sql_txt: str, params: tuple):
        try:
            c.execute(sql_txt, params)
            cols = [d[0] for d in (c.description or [])]
            return [dict(zip(cols, row)) for row in c.fetchall()]
        except Exception:
            return []

    dados_conta = _query_dicts(
        """
        SELECT id, usuario, email, nome, plano, plano_expira_em, criado_em,
               aceite_termos_em, maior_18_em, termo_versao
        FROM usuarios WHERE id = ?
        """,
        (int(user_id),),
    )

    pacote = {
        "exportado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "controlador": {
            "razao_social": "E K F BASTOS FB CONSULTE ECONOMYCONTY FINANCE & CONSULTING",
            "cnpj": "69.914.088/0001-53",
            "email_privacidade": "fbconsulte@economyconty.com.br",
            "whatsapp_comercial": "(61) 99610-4437",
        },
        "termo_versao_vigente": TERMO_LGPD_VERSAO,
        "conta": dados_conta[0] if dados_conta else {},
        "lancamentos": _query_dicts("SELECT * FROM lancamentos WHERE user_id = ? ORDER BY id DESC", (int(user_id),)),
        "patrimonio": _query_dicts("SELECT * FROM patrimonio WHERE user_id = ?", (int(user_id),)),
        "historico_patrimonio": _query_dicts("SELECT * FROM historico_patrimonio WHERE user_id = ?", (int(user_id),)),
        "saldo_inicial": _query_dicts("SELECT * FROM saldo_inicial WHERE user_id = ?", (int(user_id),)),
        "metas_categorias": _query_dicts("SELECT * FROM metas_categorias WHERE user_id = ?", (int(user_id),)),
        "sonhos_metas": _query_dicts("SELECT * FROM sonhos_metas WHERE user_id = ?", (int(user_id),)),
        "anotacoes_vencimentos": _query_dicts("SELECT * FROM anotacoes_vencimentos WHERE user_id = ?", (int(user_id),)),
        "bloco_notas_livre": _query_dicts("SELECT * FROM bloco_notas_livre WHERE user_id = ?", (int(user_id),)),
        "preferencias_usuario": _query_dicts("SELECT * FROM preferencias_usuario WHERE user_id = ?", (int(user_id),)),
        "regras_classificacao": _query_dicts("SELECT * FROM regras_classificacao WHERE user_id = ?", (int(user_id),)),
        "pagamentos_asaas": _query_dicts(
            "SELECT plano_codigo, plano_nome, valor, billing_type, status, criado_em, pago_em FROM pagamentos_asaas WHERE user_id = ?",
            (int(user_id),),
        ),
        "registros_acesso": _query_dicts(
            "SELECT evento, detalhe, registrado_em FROM registros_acesso WHERE user_id = ? ORDER BY id DESC",
            (int(user_id),),
        ),
    }
    conn.close()
    return pacote


def listar_usuarios_cadastrados():
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT id, usuario, COALESCE(email, ''), nome, plano, COALESCE(criado_em, ''),
               COALESCE(aceite_termos_em, ''), COALESCE(exige_termo_piloto, 1), COALESCE(termo_piloto_assinado, 0)
        FROM usuarios
        ORDER BY id DESC
    """)
    rows = c.fetchall()
    conn.close()
    resultado = []
    for r in rows:
        resultado.append({
            "id": r[0],
            "usuario": r[1],
            "email": r[2],
            "nome": r[3],
            "plano": r[4],
            "criado_em": r[5],
            "aceite_termos_em": r[6],
            "exige_termo_piloto": int(r[7]),
            "termo_piloto_assinado": int(r[8]),
        })
    return resultado


def obter_dados_usuario(user_id):
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT id, usuario, COALESCE(email, ''), nome, plano,
               COALESCE(exige_termo_piloto, 1), COALESCE(termo_piloto_assinado, 0)
        FROM usuarios
        WHERE id = ?
    """, (int(user_id),))
    r = c.fetchone()
    conn.close()
    if not r:
        return None
    return {
        "id": r[0],
        "usuario": r[1],
        "email": r[2],
        "nome": r[3],
        "plano": r[4],
        "exige_termo_piloto": int(r[5]),
        "termo_piloto_assinado": int(r[6]),
    }


def usuario_precisa_assinar_termo(user_id) -> bool:
    dados = obter_dados_usuario(user_id)
    if not dados:
        return False
    if dados["usuario"] in ("demo", "emanuela"):
        return False
    return bool(dados["exige_termo_piloto"] == 1 and dados["termo_piloto_assinado"] == 0)


def cadastrar_participante_piloto(usuario, nome, senha, email=""):
    init_auth_db()
    usuario = usuario.strip().lower()
    email_clean = email.strip().lower() if email and email.strip() else None
    nome_clean = nome.strip()
    if len(usuario) < 3:
        return False, "O usuário de login deve ter pelo menos 3 caracteres.", None
    if len(senha) < 6:
        return False, "A senha inicial deve ter pelo menos 6 caracteres.", None
    senha_hash, salt = _gerar_hash(senha)
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        c.execute('''
            INSERT INTO usuarios (usuario, email, nome, senha_hash, salt, plano, criado_em, aceite_termos_em, exige_termo_piloto, termo_piloto_assinado)
            VALUES (?, ?, ?, ?, ?, 'Teste Piloto', ?, '', 1, 0)
        ''', (usuario, email_clean, nome_clean, senha_hash, salt, agora))
        uid = c.lastrowid
        conn.commit()
        return True, f"✅ Acesso criado para {nome_clean} (@{usuario})! No 1º login o Termo Piloto aparecerá automaticamente para assinatura.", uid
    except DBIntegrityError as e:
        conn.rollback()
        if "email" in str(e).lower():
            return False, "Este e-mail já está cadastrado.", None
        return False, "Este nome de usuário já está em uso.", None
    finally:
        conn.close()


def registrar_assinatura_termo(
    user_id,
    usuario,
    nome_assinante,
    cpf,
    email_participante,
    autoriza_gravacao,
    protocolo,
    hash_sha256,
    assinado_em,
    pdf_bytes,
    email_enviado=False,
    email_status=""
):
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO assinaturas_termo (
            user_id, usuario, nome_assinante, cpf, email_participante,
            autoriza_gravacao, protocolo, hash_sha256, assinado_em,
            pdf_blob, email_enviado, email_status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        int(user_id), str(usuario).strip().lower(), str(nome_assinante).strip(),
        str(cpf or "").strip(), str(email_participante or "").strip().lower(),
        1 if autoriza_gravacao else 0, str(protocolo), str(hash_sha256),
        str(assinado_em), to_binary(pdf_bytes),
        1 if email_enviado else 0, str(email_status or "")
    ))
    assinatura_id = c.lastrowid
    # Atualiza o usuário marcando termo assinado e faz commit seguro antes da atualização opcional do e-mail
    c.execute("UPDATE usuarios SET termo_piloto_assinado = 1, aceite_termos_em = ? WHERE id = ?", (str(assinado_em), int(user_id)))
    conn.commit()
    if email_participante and "@" in email_participante:
        try:
            email_norm = email_participante.strip().lower()
            c.execute("SELECT id FROM usuarios WHERE email = ? AND id != ?", (email_norm, int(user_id)))
            if c.fetchone() is None:
                c.execute("UPDATE usuarios SET email = ? WHERE id = ? AND (email IS NULL OR email = '')", (email_norm, int(user_id)))
                conn.commit()
        except DBIntegrityError:
            conn.rollback()
    conn.close()
    return assinatura_id


def obter_assinatura_usuario(user_id):
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT id, user_id, usuario, nome_assinante, cpf, email_participante,
               autoriza_gravacao, protocolo, hash_sha256, assinado_em,
               pdf_blob, email_enviado, email_status
        FROM assinaturas_termo
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
    ''', (int(user_id),))
    r = c.fetchone()
    conn.close()
    if not r:
        return None
    return {
        "id": r[0], "user_id": r[1], "usuario": r[2], "nome_assinante": r[3],
        "cpf": r[4], "email_participante": r[5], "autoriza_gravacao": bool(r[6]),
        "protocolo": r[7], "hash_sha256": r[8], "assinado_em": r[9],
        "pdf_blob": bytes(r[10]), "email_enviado": bool(r[11]), "email_status": r[12],
    }


def listar_assinaturas_termo():
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT id, user_id, usuario, nome_assinante, cpf, email_participante,
               autoriza_gravacao, protocolo, hash_sha256, assinado_em,
               pdf_blob, email_enviado, email_status
        FROM assinaturas_termo
        ORDER BY id DESC
    ''')
    rows = c.fetchall()
    conn.close()
    lista = []
    for r in rows:
        lista.append({
            "id": r[0], "user_id": r[1], "usuario": r[2], "nome_assinante": r[3],
            "cpf": r[4], "email_participante": r[5], "autoriza_gravacao": bool(r[6]),
            "protocolo": r[7], "hash_sha256": r[8], "assinado_em": r[9],
            "pdf_blob": bytes(r[10]), "email_enviado": bool(r[11]), "email_status": r[12],
        })
    return lista


def atualizar_status_email_termo(assinatura_id, email_enviado: bool, email_status: str):
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "UPDATE assinaturas_termo SET email_enviado = ?, email_status = ? WHERE id = ?",
        (1 if email_enviado else 0, str(email_status or ""), int(assinatura_id))
    )
    conn.commit()
    conn.close()


def _mascarar_email(email: str) -> str:
    if not email or "@" not in email:
        return ""
    local, dom = email.split("@", 1)
    if len(local) <= 2:
        return f"{local[0]}***@{dom}"
    return f"{local[:2]}{'*' * min(6, len(local) - 2)}@{dom}"


def solicitar_codigo_recuperacao(identificador: str, smtp_cfg: dict):
    """
    Gera um código de 6 dígitos válido por 15 minutos e envia para o e-mail cadastrado do usuário.
    Retorna (ok, mensagem).
    """
    import random
    import smtplib
    from datetime import timedelta
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    init_auth_db()
    ident = str(identificador or "").strip().lower()
    if not ident:
        return False, "Informe seu nome de usuário ou e-mail cadastrado."

    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "SELECT id, usuario, nome, COALESCE(email, '') FROM usuarios WHERE usuario = ? OR email = ?",
        (ident, ident),
    )
    row = c.fetchone()
    if not row:
        conn.close()
        return False, "Não encontramos nenhuma conta com este usuário ou e-mail."

    uid, usuario, nome, email_usr = row
    if not email_usr or "@" not in email_usr:
        conn.close()
        return False, (
            "Esta conta ainda não possui um e-mail cadastrado. "
            "Peça o reset rápido da sua senha para a equipe pelo WhatsApp."
        )

    smtp_email = str((smtp_cfg or {}).get("smtp_email") or "").strip()
    smtp_senha = str((smtp_cfg or {}).get("smtp_senha") or "").replace(" ", "").strip()
    smtp_servidor = str((smtp_cfg or {}).get("smtp_servidor") or "smtp.gmail.com").strip()
    smtp_porta = int((smtp_cfg or {}).get("smtp_porta") or 587)

    if not smtp_email or not smtp_senha:
        conn.close()
        return False, (
            "O envio automático de e-mail ainda não foi ativado pelo administrador. "
            "Peça o reset rápido da sua senha para a equipe pelo WhatsApp."
        )

    codigo = f"{random.randint(100000, 999999)}"
    codigo_hash = hashlib.sha256(f"{uid}:{codigo}".encode("utf-8")).hexdigest()
    agora = datetime.now()
    expira = agora + timedelta(minutes=15)

    # Invalida códigos antigos não usados deste usuário
    c.execute("UPDATE codigos_recuperacao SET usado = 1 WHERE user_id = ? AND usado = 0", (uid,))
    c.execute(
        "INSERT INTO codigos_recuperacao (user_id, codigo_hash, expira_em, usado, criado_em) VALUES (?, ?, ?, 0, ?)",
        (uid, codigo_hash, expira.strftime("%Y-%m-%d %H:%M:%S"), agora.strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🔑 Código de Recuperação de Senha ({codigo}) | EconomyContY"
        msg["From"] = f"EconomyContY • Segurança <{smtp_email}>"
        msg["To"] = email_usr

        corpo_html = f"""
        <div style="font-family: Arial, sans-serif; color: #193035; max-width: 560px; margin: 0 auto; border: 1px solid #DCD7C8; border-radius: 10px; overflow: hidden;">
            <div style="background: #193035; color: #F9F8F4; padding: 20px 24px; border-bottom: 4px solid #C2A35C;">
                <div style="font-size: 11px; color: #C2A35C; font-weight: bold; letter-spacing: 1.5px;">ECONOMYCONTY • RECUPERAÇÃO DE ACESSO</div>
                <div style="font-size: 20px; font-weight: bold; margin-top: 4px;">🔑 Código para Redefinir sua Senha</div>
            </div>
            <div style="background: #F9F8F4; padding: 24px; line-height: 1.6; font-size: 14px;">
                <p>Olá, <b>{nome}</b>!</p>
                <p>Recebemos uma solicitação para redefinir a senha da sua conta (<b>@{usuario}</b>) no <b>EconomyContY</b>.</p>
                <div style="text-align: center; margin: 22px 0;">
                    <div style="display: inline-block; background: #193035; color: #FFDE7A; border: 2px solid #C2A35C; border-radius: 10px; padding: 14px 32px; font-size: 28px; font-weight: 900; letter-spacing: 6px; font-family: Consolas, monospace;">
                        {codigo}
                    </div>
                </div>
                <p style="font-size: 13px; color: #52676C;">
                    ⏳ Este código é válido por <b>15 minutos</b> e pode ser usado apenas uma vez.<br>
                    Se você não solicitou esta alteração, pode ignorar este e-mail com segurança.
                </p>
            </div>
        </div>
        """
        msg.attach(MIMEText(f"Seu código de recuperação EconomyContY é: {codigo} (válido por 15 minutos).", "plain", "utf-8"))
        msg.attach(MIMEText(corpo_html, "html", "utf-8"))

        if smtp_porta == 465:
            with smtplib.SMTP_SSL(smtp_servidor, smtp_porta, timeout=20) as server:
                server.login(smtp_email, smtp_senha)
                server.sendmail(smtp_email, [email_usr], msg.as_string())
        else:
            with smtplib.SMTP(smtp_servidor, smtp_porta, timeout=20) as server:
                server.starttls()
                server.login(smtp_email, smtp_senha)
                server.sendmail(smtp_email, [email_usr], msg.as_string())

        return True, f"✅ Código de 6 dígitos enviado para {_mascarar_email(email_usr)}! Verifique sua caixa de entrada (ou spam)."
    except Exception as e:
        return False, f"Não foi possível enviar o e-mail agora ({str(e)})."


def redefinir_senha_com_codigo(identificador: str, codigo: str, nova_senha: str):
    """Valida o código de 6 dígitos enviado por e-mail e atualiza a senha do usuário."""
    init_auth_db()
    ident = str(identificador or "").strip().lower()
    bloqueado_rec, _ = verificar_bloqueio_tentativas(ident, eventos_falha=("recuperacao_falha",), janela_minutos=15, max_falhas=5)
    if bloqueado_rec:
        return False, "⏳ Muitas tentativas incorretas de recuperação. Aguarde 15 minutos e solicite um novo código."
    cod_limpo = "".join(c for c in str(codigo or "") if c.isdigit())
    if len(cod_limpo) != 6:
        return False, "Informe o código numérico de 6 dígitos recebido no e-mail."
    if len(str(nova_senha or "")) < 6:
        return False, "A nova senha deve ter pelo menos 6 caracteres."

    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, usuario FROM usuarios WHERE usuario = ? OR email = ?", (ident, ident))
    row_u = c.fetchone()
    if not row_u:
        conn.close()
        registrar_evento_acesso("recuperacao_falha", user_id=0, identificador=ident, detalhe="usuario_nao_encontrado")
        return False, "Usuário ou e-mail não encontrado."

    uid, usuario = row_u
    codigo_hash = hashlib.sha256(f"{uid}:{cod_limpo}".encode("utf-8")).hexdigest()
    c.execute(
        "SELECT id, expira_em FROM codigos_recuperacao WHERE user_id = ? AND codigo_hash = ? AND usado = 0 ORDER BY id DESC LIMIT 1",
        (uid, codigo_hash),
    )
    row_c = c.fetchone()
    if not row_c:
        conn.close()
        registrar_evento_acesso("recuperacao_falha", user_id=uid, identificador=ident, detalhe="codigo_invalido")
        return False, "❌ Código inválido ou já utilizado. Solicite um novo código."

    cod_id, expira_em_str = row_c
    try:
        dt_exp = datetime.strptime(expira_em_str, "%Y-%m-%d %H:%M:%S")
        if datetime.now() > dt_exp:
            c.execute("UPDATE codigos_recuperacao SET usado = 1 WHERE id = ?", (cod_id,))
            conn.commit()
            conn.close()
            return False, "⏳ Este código expirou (passaram mais de 15 minutos). Solicite um novo código."
    except Exception:
        pass

    novo_hash, novo_salt = _gerar_hash(nova_senha)
    c.execute("UPDATE usuarios SET senha_hash = ?, salt = ? WHERE id = ?", (novo_hash, novo_salt, uid))
    c.execute("UPDATE codigos_recuperacao SET usado = 1 WHERE id = ?", (cod_id,))
    c.execute("UPDATE sessoes_ativas SET revogado = 1 WHERE user_id = ?", (uid,))
    conn.commit()
    conn.close()
    registrar_evento_acesso("alteracao_senha", user_id=uid, identificador=usuario, detalhe="recuperacao_email_argon2id")
    return True, f"✅ Senha da conta @{usuario} redefinida com sucesso! Você já pode entrar com sua nova senha."


def redefinir_senha_por_cpf_termo(identificador: str, cpf_informado: str, nova_senha: str):
    """Permite redefinir a senha validando Usuário + CPF já registrado na assinatura do Termo Piloto."""
    init_auth_db()
    ident = str(identificador or "").strip().lower()
    bloqueado_cpf, _ = verificar_bloqueio_tentativas(ident, eventos_falha=("recuperacao_falha",), janela_minutos=15, max_falhas=5)
    if bloqueado_cpf:
        return False, "⏳ Muitas tentativas incorretas. Aguarde 15 minutos antes de tentar novamente."
    cpf_dig = "".join(c for c in str(cpf_informado or "") if c.isdigit())
    if len(cpf_dig) != 11:
        return False, "Informe um CPF válido com 11 dígitos."
    if len(str(nova_senha or "")) < 6:
        return False, "A nova senha deve ter pelo menos 6 caracteres."

    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, usuario FROM usuarios WHERE usuario = ? OR email = ?", (ident, ident))
    row_u = c.fetchone()
    if not row_u:
        conn.close()
        registrar_evento_acesso("recuperacao_falha", user_id=0, identificador=ident, detalhe="cpf_usuario_inexistente")
        return False, "Usuário ou e-mail não encontrado."

    uid, usuario = row_u
    c.execute("SELECT cpf FROM assinaturas_termo WHERE user_id = ? ORDER BY id DESC LIMIT 1", (uid,))
    row_t = c.fetchone()
    if not row_t or not row_t[0]:
        conn.close()
        return False, "Esta conta ainda não possui CPF registrado no Termo Piloto. Use a recuperação por e-mail ou peça ajuda no WhatsApp."

    cpf_salvo_dig = "".join(ch for ch in str(row_t[0]) if ch.isdigit())
    if cpf_dig != cpf_salvo_dig:
        conn.close()
        registrar_evento_acesso("recuperacao_falha", user_id=uid, identificador=ident, detalhe="cpf_incorreto")
        return False, "❌ O CPF informado não confere com o CPF registrado nesta conta."

    novo_hash, novo_salt = _gerar_hash(nova_senha)
    c.execute("UPDATE usuarios SET senha_hash = ?, salt = ? WHERE id = ?", (novo_hash, novo_salt, uid))
    c.execute("UPDATE sessoes_ativas SET revogado = 1 WHERE user_id = ?", (uid,))
    conn.commit()
    conn.close()
    registrar_evento_acesso("alteracao_senha", user_id=uid, identificador=usuario, detalhe="recuperacao_cpf_argon2id")
    return True, f"✅ Identidade confirmada! Nova senha salva para @{usuario}. Já pode fazer login acima!"


def admin_resetar_senha_usuario(user_id_alvo: int, nova_senha: str = ""):
    init_auth_db()
    if len(str(nova_senha or "")) < 6:
        return False, "A senha deve ter no mínimo 6 caracteres."
    novo_hash, novo_salt = _gerar_hash(nova_senha)
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE usuarios SET senha_hash = ?, salt = ? WHERE id = ?", (novo_hash, novo_salt, int(user_id_alvo)))
    c.execute("UPDATE sessoes_ativas SET revogado = 1 WHERE user_id = ?", (int(user_id_alvo),))
    conn.commit()
    conn.close()
    registrar_evento_acesso("alteracao_senha", user_id=int(user_id_alvo), identificador=str(user_id_alvo), detalhe="reset_admin_argon2id")
    return True, "✅ Senha redefinida com sucesso!"


# ==============================================================================
# SESSÃO PERSISTENTE SEGURA (PERMANECER LOGADO ATÉ CLICAR EM SAIR)
# ==============================================================================

def _hash_token_sessao(token: str) -> str:
    return hashlib.sha256(str(token or "").encode("utf-8")).hexdigest()


def criar_sessao_persistente(user_id: int, dias_validade: int = 30) -> str:
    """Gera token criptográfico de 256 bits e armazena apenas o hash SHA-256 no banco."""
    init_auth_db()
    token = secrets.token_urlsafe(32)
    token_hash = _hash_token_sessao(token)
    agora = datetime.now()
    expira = agora + timedelta(days=int(dias_validade))
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO sessoes_ativas (token_hash, user_id, criado_em, ultimo_acesso, expira_em, revogado)
        VALUES (?, ?, ?, ?, ?, 0)
    ''', (
        token_hash,
        int(user_id),
        agora.strftime("%Y-%m-%d %H:%M:%S"),
        agora.strftime("%Y-%m-%d %H:%M:%S"),
        expira.strftime("%Y-%m-%d %H:%M:%S"),
    ))
    conn.commit()
    conn.close()
    return token


def validar_sessao_persistente(token: str, renovar_dias: int = 30):
    """
    Valida token do cookie no banco (Neon/SQLite).
    Se válido e não revogado, renova a expiração automaticamente (sliding session)
    e retorna (True, user_id, nome, plano).
    """
    if not token or len(str(token).strip()) < 20:
        return False, None, None, None
    init_auth_db()
    token_hash = _hash_token_sessao(str(token).strip())
    agora = datetime.now()
    agora_str = agora.strftime("%Y-%m-%d %H:%M:%S")
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT s.id, s.user_id, s.expira_em, s.revogado, u.nome, COALESCE(u.plano, 'Gratuito')
        FROM sessoes_ativas s
        JOIN usuarios u ON u.id = s.user_id
        WHERE s.token_hash = ?
    ''', (token_hash,))
    row = c.fetchone()
    if not row:
        conn.close()
        return False, None, None, None

    sid, uid, expira_em, revogado, nome, plano = row
    if revogado or not expira_em or str(expira_em) < agora_str:
        conn.close()
        return False, None, None, None

    nova_exp = (agora + timedelta(days=int(renovar_dias))).strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "UPDATE sessoes_ativas SET ultimo_acesso = ?, expira_em = ? WHERE id = ?",
        (agora_str, nova_exp, sid)
    )
    conn.commit()
    conn.close()
    return True, uid, nome, plano


def revogar_sessao_persistente(token: str):
    """Revoga imediatamente o token no banco ao clicar em Sair."""
    if not token:
        return
    init_auth_db()
    token_hash = _hash_token_sessao(str(token).strip())
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE sessoes_ativas SET revogado = 1 WHERE token_hash = ?", (token_hash,))
    conn.commit()
    conn.close()


def revogar_todas_sessoes_usuario(user_id: int):
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE sessoes_ativas SET revogado = 1 WHERE user_id = ?", (int(user_id),))
    conn.commit()
    conn.close()


# ==============================================================================
# CONTROLE DE ACESSO ADMIN & VALIDADE DO TRIAL / ASSINATURA COMERCIAL
# ==============================================================================

ADMIN_USERS_OFICIAIS = {"emanuela"}


def eh_usuario_admin(user_id: int) -> bool:
    """Retorna True exclusivamente para contas administrativas oficiais (ex.: emanuela)."""
    if not user_id:
        return False
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT usuario FROM usuarios WHERE id = ?", (int(user_id),))
    row = c.fetchone()
    conn.close()
    if not row or not row[0]:
        return False
    return str(row[0]).strip().lower() in ADMIN_USERS_OFICIAIS


def usuario_tem_acesso_ativo(user_id: int) -> dict:
    """
    Avalia se o usuário pode usar livremente todas as abas do app ou se precisa assinar/renovar.
    - Contas admin (`emanuela`), `demo` e `Teste Piloto` têm acesso liberado.
    - Contas `Trial 7 Dias` ou planos pagos (`Mensal`, `Anual`, `VIP + Consultoria`) com validade vencida
      retornam `liberado=False` para exibir o convite suave de assinatura via Asaas.
    """
    st_ass = obter_status_assinatura_usuario(user_id)
    usr = str(st_ass.get("usuario") or "").strip().lower()
    plano = str(st_ass.get("plano") or "Gratuito").strip()
    dias_rest = st_ass.get("dias_restantes")
    exp_str = st_ass.get("plano_expira_em") or ""

    if usr in ADMIN_USERS_OFICIAIS or usr == "demo" or plano in ("Premium", "Teste Piloto"):
        return {
            "liberado": True,
            "em_trial": False,
            "motivo": "ativo",
            "plano": plano,
            "dias_restantes": dias_rest,
            "plano_expira_em": exp_str,
        }

    plano_low = plano.lower()
    if plano_low in ("aguardando assinatura", "gratuito", "expirado") and (not exp_str or (dias_rest is not None and dias_rest < 0)):
        return {
            "liberado": False,
            "em_trial": False,
            "motivo": "plano_expirado" if plano_low == "expirado" else "aguardando_assinatura",
            "plano": plano,
            "dias_restantes": dias_rest,
            "plano_expira_em": exp_str,
        }

    em_trial = ("trial" in plano_low)
    if exp_str and dias_rest is not None and dias_rest < 0:
        return {
            "liberado": False,
            "em_trial": em_trial,
            "motivo": "trial_expirado" if em_trial else "plano_expirado",
            "plano": plano,
            "dias_restantes": dias_rest,
            "plano_expira_em": exp_str,
        }

    return {
        "liberado": True,
        "em_trial": em_trial,
        "motivo": "trial_ativo" if em_trial else "ativo",
        "plano": plano,
        "dias_restantes": dias_rest,
        "plano_expira_em": exp_str,
    }


# ==============================================================================
# GESTÃO DE PAGAMENTOS & ASSINATURAS AUTOMÁTICAS (GATEWAY ASAAS)
# ==============================================================================

def obter_status_assinatura_usuario(user_id: int) -> dict:
    """Retorna o plano atual, validade e vínculo Asaas do usuário."""
    from datetime import date
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT COALESCE(plano, 'Gratuito'),
               COALESCE(plano_expira_em, ''),
               COALESCE(asaas_customer_id, ''),
               COALESCE(asaas_subscription_id, ''),
               usuario,
               COALESCE(email, ''),
               nome
        FROM usuarios WHERE id = ?
    """, (int(user_id),))
    r = c.fetchone()
    conn.close()
    if not r:
        return {
            "plano": "Gratuito",
            "plano_expira_em": "",
            "dias_restantes": None,
            "expirado": False,
            "asaas_customer_id": "",
            "asaas_subscription_id": "",
            "usuario": "",
            "email": "",
            "nome": "",
        }
    plano, exp_str, cus_id, sub_id, usuario, email, nome = r
    dias_restantes = None
    expirado = False
    if exp_str:
        try:
            dt_exp = datetime.strptime(exp_str[:10], "%Y-%m-%d").date()
            dias_restantes = (dt_exp - date.today()).days
            expirado = dias_restantes < 0
        except ValueError:
            pass
    return {
        "plano": plano,
        "plano_expira_em": exp_str,
        "dias_restantes": dias_restantes,
        "expirado": expirado,
        "asaas_customer_id": cus_id,
        "asaas_subscription_id": sub_id,
        "usuario": usuario,
        "email": email,
        "nome": nome,
    }


def registrar_pagamento_asaas(
    user_id: int,
    usuario: str,
    plano_codigo: str,
    plano_nome: str,
    valor: float,
    validade_dias: int,
    billing_type: str,
    asaas_customer_id: str,
    asaas_payment_id: str,
    asaas_subscription_id: str = "",
    status: str = "PENDING",
    invoice_url: str = "",
    pix_payload: str = "",
    pix_encoded_image: str = "",
):
    """Salva uma nova cobrança/assinatura Asaas no Neon/SQLite e vincula customer_id ao usuário."""
    init_auth_db()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO pagamentos_asaas (
                user_id, usuario, plano_codigo, plano_nome, valor, validade_dias,
                billing_type, asaas_customer_id, asaas_payment_id, asaas_subscription_id,
                status, plano_ativado, invoice_url, pix_payload, pix_encoded_image,
                criado_em, pago_em, atualizado_em
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, '', ?)
        ''', (
            int(user_id), str(usuario).strip().lower(), str(plano_codigo), str(plano_nome),
            float(valor), int(validade_dias), str(billing_type),
            str(asaas_customer_id or ""), str(asaas_payment_id), str(asaas_subscription_id or ""),
            str(status or "PENDING").upper(), str(invoice_url or ""),
            str(pix_payload or ""), str(pix_encoded_image or ""),
            agora, agora,
        ))
        reg_id = c.lastrowid
        if asaas_customer_id:
            c.execute("UPDATE usuarios SET asaas_customer_id = ? WHERE id = ?", (str(asaas_customer_id), int(user_id)))
        if asaas_subscription_id:
            c.execute("UPDATE usuarios SET asaas_subscription_id = ? WHERE id = ?", (str(asaas_subscription_id), int(user_id)))
        conn.commit()
        return reg_id
    except DBIntegrityError:
        conn.rollback()
        return None
    finally:
        conn.close()


def obter_ultimo_pagamento_pendente(user_id: int):
    """Retorna a última cobrança pendente do usuário (para manter o QR Code/link acessível)."""
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT id, user_id, usuario, plano_codigo, plano_nome, valor, validade_dias,
               billing_type, asaas_customer_id, asaas_payment_id, asaas_subscription_id,
               status, plano_ativado, invoice_url, pix_payload, pix_encoded_image,
               criado_em, pago_em, atualizado_em
        FROM pagamentos_asaas
        WHERE user_id = ? AND status IN ('PENDING', 'AWAITING_RISK_ANALYSIS', 'OVERDUE')
        ORDER BY id DESC
        LIMIT 1
    ''', (int(user_id),))
    r = c.fetchone()
    conn.close()
    if not r:
        return None
    return {
        "id": r[0], "user_id": r[1], "usuario": r[2], "plano_codigo": r[3],
        "plano_nome": r[4], "valor": float(r[5]), "validade_dias": int(r[6]),
        "billing_type": r[7], "asaas_customer_id": r[8], "asaas_payment_id": r[9],
        "asaas_subscription_id": r[10], "status": r[11], "plano_ativado": bool(r[12]),
        "invoice_url": r[13], "pix_payload": r[14], "pix_encoded_image": r[15],
        "criado_em": r[16], "pago_em": r[17], "atualizado_em": r[18],
    }


def listar_pagamentos_usuario(user_id: int) -> list:
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT id, plano_codigo, plano_nome, valor, validade_dias, billing_type,
               asaas_payment_id, asaas_subscription_id, status, plano_ativado,
               invoice_url, criado_em, pago_em
        FROM pagamentos_asaas
        WHERE user_id = ?
        ORDER BY id DESC
    ''', (int(user_id),))
    rows = c.fetchall()
    conn.close()
    return [
        {
            "id": r[0], "plano_codigo": r[1], "plano_nome": r[2], "valor": float(r[3]),
            "validade_dias": int(r[4]), "billing_type": r[5], "asaas_payment_id": r[6],
            "asaas_subscription_id": r[7], "status": r[8], "plano_ativado": bool(r[9]),
            "invoice_url": r[10], "criado_em": r[11], "pago_em": r[12],
        }
        for r in rows
    ]


def listar_todos_pagamentos_asaas() -> list:
    init_auth_db()
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT p.id, p.user_id, p.usuario, COALESCE(u.nome, p.usuario), p.plano_codigo,
               p.plano_nome, p.valor, p.validade_dias, p.billing_type,
               p.asaas_payment_id, p.asaas_subscription_id, p.status, p.plano_ativado,
               p.invoice_url, p.criado_em, p.pago_em
        FROM pagamentos_asaas p
        LEFT JOIN usuarios u ON u.id = p.user_id
        ORDER BY p.id DESC
    ''')
    rows = c.fetchall()
    conn.close()
    return [
        {
            "id": r[0], "user_id": r[1], "usuario": r[2], "nome": r[3],
            "plano_codigo": r[4], "plano_nome": r[5], "valor": float(r[6]),
            "validade_dias": int(r[7]), "billing_type": r[8], "asaas_payment_id": r[9],
            "asaas_subscription_id": r[10], "status": r[11], "plano_ativado": bool(r[12]),
            "invoice_url": r[13], "criado_em": r[14], "pago_em": r[15],
        }
        for r in rows
    ]


def atualizar_status_pagamento_asaas(asaas_payment_id: str, novo_status: str):
    init_auth_db()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "UPDATE pagamentos_asaas SET status = ?, atualizado_em = ? WHERE asaas_payment_id = ?",
        (str(novo_status).upper(), agora, str(asaas_payment_id))
    )
    conn.commit()
    conn.close()


def ativar_plano_por_pagamento(asaas_payment_id: str, novo_status: str = "RECEIVED", pago_em: str = "") -> tuple[bool, str, dict]:
    """
    Confirma um pagamento Asaas e ativa/estende automaticamente o plano do usuário.
    Operação 100% idempotente: nunca soma dias duplicados se chamada mais de uma vez.
    """
    from datetime import date, timedelta
    init_auth_db()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    pago_efetivo = str(pago_em or agora)

    conn = db_connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT id, user_id, plano_codigo, plano_nome, validade_dias, plano_ativado, asaas_subscription_id
        FROM pagamentos_asaas
        WHERE asaas_payment_id = ?
    ''', (str(asaas_payment_id),))
    r = c.fetchone()
    if not r:
        conn.close()
        return False, "Cobrança não encontrada no banco de dados.", {}

    pid, uid, plano_codigo, plano_nome, validade_dias, ja_ativado, sub_id = r
    if ja_ativado:
        c.execute("SELECT plano, COALESCE(plano_expira_em, '') FROM usuarios WHERE id = ?", (uid,))
        ru = c.fetchone() or (plano_nome, "")
        conn.close()
        return True, f"Plano '{ru[0]}' já está ativo até {ru[1]}.", {"plano": ru[0], "plano_expira_em": ru[1]}

    # Calcula nova validade somando sobre a data futura atual (se ainda vigente) ou sobre hoje
    c.execute("SELECT COALESCE(plano_expira_em, '') FROM usuarios WHERE id = ?", (uid,))
    row_exp = c.fetchone()
    base_dt = date.today()
    if row_exp and row_exp[0]:
        try:
            dt_atual = datetime.strptime(row_exp[0][:10], "%Y-%m-%d").date()
            if dt_atual > base_dt:
                base_dt = dt_atual
        except ValueError:
            pass
    nova_exp = (base_dt + timedelta(days=int(validade_dias or 30))).strftime("%Y-%m-%d")

    mapa_rotulo = {
        "mensal": "Mensal",
        "anual": "Anual",
        "vip": "VIP + Consultoria",
    }
    nome_plano_conta = mapa_rotulo.get(plano_codigo, plano_nome)

    c.execute(
        "UPDATE pagamentos_asaas SET status = ?, plano_ativado = 1, pago_em = ?, atualizado_em = ? WHERE id = ?",
        (str(novo_status).upper(), pago_efetivo, agora, pid)
    )
    c.execute(
        "UPDATE usuarios SET plano = ?, plano_expira_em = ? WHERE id = ?",
        (nome_plano_conta, nova_exp, uid)
    )
    if sub_id:
        c.execute("UPDATE usuarios SET asaas_subscription_id = ? WHERE id = ?", (str(sub_id), uid))
    conn.commit()
    conn.close()
    return True, f"🎉 Pagamento confirmado! Plano '{nome_plano_conta}' liberado automaticamente até {nova_exp}.", {
        "plano": nome_plano_conta,
        "plano_expira_em": nova_exp,
    }


def sincronizar_pagamentos_usuario_asaas(user_id: int) -> tuple[bool, str, dict]:
    """
    Consulta automaticamente cobranças pendentes (e renovações de assinatura mensal) do usuário no Asaas.
    Se alguma foi paga, ativa/estende o plano automaticamente no Neon/SQLite.
    """
    import asaas_gateway
    if not asaas_gateway.asaas_configurado():
        return False, "Gateway Asaas não configurado.", {}

    pendentes = [
        p for p in listar_pagamentos_usuario(user_id)
        if p["status"] in ("PENDING", "AWAITING_RISK_ANALYSIS", "OVERDUE") and not p["plano_ativado"]
    ]
    ativados = []
    for p in pendentes:
        ok, info, _ = asaas_gateway.consultar_status_pagamento_asaas(p["asaas_payment_id"], timeout=6)
        if not ok:
            continue
        if info.get("aprovado"):
            ok_at, msg_at, det_at = ativar_plano_por_pagamento(
                p["asaas_payment_id"],
                novo_status=info["status"],
                pago_em=info.get("pago_em", ""),
            )
            if ok_at:
                ativados.append((msg_at, det_at))
        elif info.get("status") and info["status"] != p["status"]:
            atualizar_status_pagamento_asaas(p["asaas_payment_id"], info["status"])

    # Verifica também renovações automáticas de assinatura mensal ativa no Asaas
    st_usr = obter_status_assinatura_usuario(user_id)
    sub_id = st_usr.get("asaas_subscription_id")
    if sub_id:
        ok_sub, lista_sub, _ = asaas_gateway.consultar_pagamentos_assinatura_asaas(sub_id, timeout=6)
        if ok_sub:
            ids_conhecidos = {p["asaas_payment_id"] for p in listar_pagamentos_usuario(user_id)}
            for item in lista_sub:
                pid_s = str(item.get("id") or "")
                stt_s = str(item.get("status") or "").upper()
                if pid_s and stt_s in asaas_gateway.STATUS_PAGO_ASAAS and pid_s not in ids_conhecidos:
                    registrar_pagamento_asaas(
                        user_id=user_id,
                        usuario=st_usr["usuario"],
                        plano_codigo="mensal",
                        plano_nome="Plano App Mensal (Renovação)",
                        valor=float(item.get("value") or 24.90),
                        validade_dias=30,
                        billing_type=str(item.get("billingType") or "SUBSCRIPTION"),
                        asaas_customer_id=st_usr.get("asaas_customer_id", ""),
                        asaas_payment_id=pid_s,
                        asaas_subscription_id=sub_id,
                        status="PENDING",
                        invoice_url=str(item.get("invoiceUrl") or ""),
                    )
                    ok_at, msg_at, det_at = ativar_plano_por_pagamento(
                        pid_s,
                        novo_status=stt_s,
                        pago_em=str(item.get("paymentDate") or item.get("confirmedDate") or ""),
                    )
                    if ok_at:
                        ativados.append((msg_at, det_at))

    if ativados:
        return True, ativados[-1][0], ativados[-1][1]
    return False, "Nenhum pagamento novo confirmado ainda.", {}


def gerar_html_email_boas_vindas(
    nome_participante: str,
    usuario_login: str,
    email_destino: str = "",
    link_app: str = "https://economyconty.streamlit.app",
    senha_exibicao: str = "Definida no seu cadastro (Criptografada SHA-256)"
) -> str:
    """Gera o HTML personalizado de Boas-Vindas por usuário seguindo o Guia de Identidade Cromática V1.0."""
    nome_limpo = (nome_participante or "Participante").strip()
    user_limpo = (usuario_login or "demo").strip()
    email_info = f" ({email_destino.strip()})" if email_destino and email_destino.strip() else ""
    link_limpo = (link_app or "https://economyconty.streamlit.app").strip()

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boas-Vindas ao EconomyContY • {nome_limpo}</title>
</head>
<body style="margin: 0; padding: 0; background-color: #ECEAE2; font-family: 'Aptos', 'Calibri', 'Segoe UI', Arial, sans-serif; color: #193035; -webkit-font-smoothing: antialiased;">
    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #ECEAE2; padding: 32px 12px;">
        <tr>
            <td align="center">
                <table role="presentation" width="640" cellspacing="0" cellpadding="0" border="0" style="max-width: 640px; width: 100%; background-color: #F9F8F4; border: 1px solid #DCD7C8; border-radius: 8px; overflow: hidden; box-shadow: 0 10px 30px rgba(25, 48, 53, 0.12);">
                    <!-- CABEÇALHO INSTITUCIONAL (Verde-Petróleo Profundo #193035 + Dourado Champagne #C2A35C) -->
                    <tr>
                        <td style="background-color: #193035; padding: 34px 40px 28px 40px; border-bottom: 4px solid #C2A35C;">
                            <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: #C2A35C; margin-bottom: 8px;">
                                PROGRAMA EXCLUSIVO DE AVALIAÇÃO • VERSÃO BETA
                            </div>
                            <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 28px; font-weight: normal; letter-spacing: 1px; color: #F9F8F4; line-height: 1.2;">
                                EMANUELA FREIRES
                            </div>
                            <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13px; font-weight: 700; letter-spacing: 1.4px; text-transform: uppercase; color: #C2A35C; margin-top: 6px;">
                                ECONOMYCONTY • FINANCE &amp; CONSULTING
                            </div>
                        </td>
                    </tr>
                    <!-- CORPO PRINCIPAL (Fundo Marfim #F9F8F4) -->
                    <tr>
                        <td style="padding: 38px 40px 24px 40px; background-color: #F9F8F4;">
                            <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; color: #7D5768; margin-bottom: 6px;">
                                CREDENCIAIS EXCLUSIVAS DE ACESSO
                            </div>
                            <h1 style="font-family: Georgia, 'Times New Roman', serif; font-size: 24px; font-weight: normal; color: #4A1728; margin: 0 0 18px 0; line-height: 1.35;">
                                Olá, <strong>{nome_limpo}</strong>. É uma honra ter você em nosso grupo de avaliação.
                            </h1>
                            <div style="width: 64px; height: 3px; background-color: #C2A35C; margin-bottom: 22px;"></div>
                            <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 15px; line-height: 1.65; color: #193035; margin: 0 0 16px 0;">
                                Você foi convidado(a) para experimentar, em primeira mão, a plataforma comercial <strong>EconomyContY</strong> — um sistema desenvolvido para unir <strong>credibilidade técnica, sofisticação, clareza e precisão</strong> na gestão financeira pessoal e patrimonial.
                            </p>
                            <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 15px; line-height: 1.65; color: #193035; margin: 0 0 24px 0;">
                                Ao longo deste período de testes, nossa assistente inteligente <strong>Manu</strong> guiará sua experiência na leitura de cupons com IA, diagnóstico da Regra 50/30/20, controle de faturas e planejamento de metas futuras conectadas ao seu patrimônio.
                            </p>
                            <!-- QUADRO TÉCNICO PERSONALIZADO DO USUÁRIO (Azul-Petróleo #0E3646 + Dourado Champagne #C2A35C) -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #0E3646; border-left: 5px solid #C2A35C; border-radius: 6px; margin-bottom: 28px;">
                                <tr>
                                    <td style="padding: 24px 26px;">
                                        <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 17px; color: #F9F8F4; margin-bottom: 12px;">
                                            🔑 Dados de Acesso de {nome_limpo}
                                        </div>
                                        <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14px; line-height: 1.75; color: #F9F8F4; margin: 0 0 14px 0;">
                                            • <strong>Participante:</strong> {nome_limpo}{email_info}<br>
                                            • <strong>Seu Usuário de Login:</strong> <span style="background-color: #193035; border: 1px solid #C2A35C; color: #F9F8F4; padding: 2px 9px; border-radius: 4px; font-family: Consolas, monospace; font-weight: bold;">{user_limpo}</span><br>
                                            • <strong>Senha:</strong> <span style="background-color: #193035; border: 1px solid #C2A35C; color: #F9F8F4; padding: 2px 9px; border-radius: 4px; font-family: Consolas, monospace;">{senha_exibicao}</span>
                                        </p>
                                        <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13px; line-height: 1.5; color: #DCD7C8; margin: 0 0 18px 0;">
                                            <em>Dica: Caso queira explorar também um ambiente já preenchido com dados de exemplo, você pode testar a Conta Demo (Usuário: <strong>demo</strong> | Senha: <strong>123456</strong>).</em>
                                        </p>
                                        <table role="presentation" cellspacing="0" cellpadding="0" border="0">
                                            <tr>
                                                <td align="center" style="border-radius: 5px; background-color: #C2A35C;">
                                                    <a href="{link_limpo}" target="_blank" style="display: inline-block; padding: 12px 28px; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13px; font-weight: 700; color: #193035; text-decoration: none; letter-spacing: 1px; text-transform: uppercase;">
                                                        ACESSAR MINHA CONTA NO ECONOMYCONTY &rarr;
                                                    </a>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>
                            <!-- ROTEIRO SUGERIDO -->
                            <h2 style="font-family: Georgia, 'Times New Roman', serif; font-size: 19px; font-weight: normal; color: #4A1728; margin: 0 0 14px 0; border-bottom: 1px solid #DCD7C8; padding-bottom: 8px;">
                                Roteiro Sugerido para a Sua Avaliação, {nome_limpo.split()[0]}
                            </h2>
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="margin-bottom: 24px;">
                                <tr>
                                    <td style="padding: 8px 0; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.55; color: #193035;">
                                        <strong style="color: #4A1728;">01. Lançamento Rápido em 1 Clique &amp; Categorias com Ícones:</strong><br>
                                        Experimente o botão lateral <em>"⚡ + Lançamento Rápido"</em> para registrar despesas ou receitas categorizadas visualmente (Alimentação, Moradia, Lazer, Saúde, etc.).
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.55; color: #193035;">
                                        <strong style="color: #4A1728;">02. Scanner Inteligente de Cupons (Visão com IA):</strong><br>
                                        Na aba <em>"✍️ Lançamentos"</em>, fotografe ou envie a imagem de um cupom fiscal para que a assistente Manu identifique estabelecimento, data, valor e categoria.
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.55; color: #193035;">
                                        <strong style="color: #4A1728;">03. Teto de Gastos &amp; Baixa de Fatura em 1 Clique:</strong><br>
                                        Defina limites mensais por categoria em <em>"📊 Extrato e Alertas"</em> e teste a quitação instantânea na aba <em>"💳 Faturas de Cartão"</em>.
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.55; color: #193035;">
                                        <strong style="color: #4A1728;">04. Meu Patrimônio &amp; Aba "🎯 Sonhos &amp; Caixinhas":</strong><br>
                                        Crie um objetivo futuro (ex.: <em>Comprar TV Nova, Trocar de Carro, Casa Própria</em>) conectado ao seu Patrimônio e faça um aporte simulado para ver o alerta imediato de <strong>quantos % faltam</strong> para realizar sua meta.
                                    </td>
                                </tr>
                            </table>
                            <!-- SEGURANÇA E LGPD -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #F2EFE9; border: 1px solid #D5C8CE; border-left: 4px solid #7D5768; border-radius: 6px; margin-bottom: 26px;">
                                <tr>
                                    <td style="padding: 16px 20px;">
                                        <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 15px; color: #4A1728; font-weight: bold; margin-bottom: 6px;">
                                            🛡️ Compromisso com a Segurança e Privacidade (LGPD)
                                        </div>
                                        <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13px; line-height: 1.55; color: #193035;">
                                            • <strong>Sem Senha Bancária:</strong> O aplicativo jamais solicita senhas bancárias, tokens, número completo de cartão ou CVV.<br>
                                            • <strong>Criptografia &amp; Isolamento:</strong> Sua conta (<code>{user_limpo}</code>) possui dados 100% isolados e senha protegida com <code>Argon2id</code>.<br>
                                            • <strong>Transparência e Controle (LGPD):</strong> Você pode exportar seus lançamentos ou excluir definitivamente sua conta a qualquer momento em Configurações. Contato LGPD: <code>fbconsulte@economyconty.com.br</code>.
                                        </div>
                                    </td>
                                </tr>
                            </table>
                            <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.6; color: #193035; margin: 0 0 18px 0;">
                                Seu feedback é essencial para o aperfeiçoamento contínuo da plataforma. Caso queira compartilhar sugestões ou observações durante o uso, basta responder a este e-mail ou enviar mensagem pelo WhatsApp.
                            </p>
                            <div style="border-top: 2px solid #C2A35C; padding-top: 16px; margin-top: 20px;">
                                <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 16px; color: #193035; font-weight: bold;">
                                    EMANUELA FREIRES <span style="color: #7D5768; font-weight: normal;">| Assistência Técnica Contábil e Financeira</span>
                                </div>
                                <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13.5px; color: #4A1728; font-weight: 700; margin-top: 3px;">
                                    EconomyContY • Finance &amp; Consulting
                                </div>
                            </div>
                        </td>
                    </tr>
                    <!-- RODAPÉ OFICIAL -->
                    <tr>
                        <td align="center" style="background-color: #193035; padding: 22px 30px; border-top: 1px solid #C2A35C;">
                            <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 13px; letter-spacing: 1.2px; color: #F9F8F4; font-weight: bold; text-transform: uppercase;">
                                CONHECIMENTO TÉCNICO. CLAREZA NA COMUNICAÇÃO.
                            </div>
                            <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 12px; color: #C2A35C; margin-top: 5px; font-weight: 600;">
                                Emanuela Freires &nbsp;•&nbsp; EconomyContY
                            </div>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""


def gerar_texto_whatsapp_boas_vindas(
    nome_participante: str,
    usuario_login: str,
    link_app: str = "https://economyconty.streamlit.app",
    senha_exibicao: str = "Definida no seu cadastro"
) -> str:
    nome_limpo = (nome_participante or "Participante").strip()
    user_limpo = (usuario_login or "demo").strip()
    return (
        f"👑 *BOAS-VINDAS AO ECONOMYCONTY • FINANCE & CONSULTING*\n\n"
        f"Olá, *{nome_limpo}*! É uma honra ter você em nosso grupo exclusivo de avaliação (Beta Test).\n\n"
        f"🔑 *Seus Dados de Acesso:*\n"
        f"• *Link da Plataforma:* {link_app}\n"
        f"• *Seu Usuário:* `{user_limpo}`\n"
        f"• *Senha:* `{senha_exibicao}`\n"
        f"_(Você também pode explorar a Conta Demo usando usuário `demo` e senha `123456`)_\n\n"
        f"✨ *O que testar primeiro:*\n"
        f"1️⃣ *⚡ Lançamento Rápido em 1 Clique* na barra lateral com categorias por ícones;\n"
        f"2️⃣ *📸 Scanner de Cupom com IA* (fotografe um recibo para a assistente Manu ler);\n"
        f"3️⃣ *🎯 Planejando o Futuro* (crie uma meta como TV Nova, Carro ou Casa vinculada ao Patrimônio e acompanhe seu progresso!).\n\n"
        f"🛡️ *Segurança LGPD:* Seus dados são isolados por conta, sua senha é protegida com Argon2id, nenhuma senha bancária é solicitada e você pode excluir sua conta a qualquer momento. Dúvidas LGPD: fbconsulte@economyconty.com.br | WhatsApp (61) 99610-4437.\n\n"
        f"*Emanuela Freires* | Assistência Técnica Contábil e Financeira\n"
        f"_EconomyContY • Conhecimento Técnico. Clareza na Comunicação._"
    )


def enviar_email_boas_vindas_smtp(
    destinatario_email: str,
    nome_participante: str,
    usuario_login: str,
    link_app: str,
    smtp_email: str,
    smtp_senha_app: str,
    smtp_servidor: str = "smtp.gmail.com",
    smtp_porta: int = 587,
    senha_exibicao: str = "Definida no seu cadastro"
):
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    if not destinatario_email or "@" not in destinatario_email:
        return False, "Informe um e-mail de destinatário válido."
    if not smtp_email or not smtp_senha_app:
        return False, "Informe seu e-mail remetente e a Senha de App (SMTP) para envio direto."

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"Bem-vindo(a) ao EconomyContY, {nome_participante.split()[0]}! | Credenciais & Roteiro de Avaliação"
        msg["From"] = f"Emanuela Freires • EconomyContY <{smtp_email.strip()}>"
        msg["To"] = destinatario_email.strip()

        texto_puro = gerar_texto_whatsapp_boas_vindas(nome_participante, usuario_login, link_app, senha_exibicao)
        html_corpo = gerar_html_email_boas_vindas(nome_participante, usuario_login, destinatario_email, link_app, senha_exibicao)

        msg.attach(MIMEText(texto_puro, "plain", "utf-8"))
        msg.attach(MIMEText(html_corpo, "html", "utf-8"))

        with smtplib.SMTP(smtp_servidor.strip(), int(smtp_porta), timeout=20) as server:
            server.starttls()
            server.login(smtp_email.strip(), smtp_senha_app.strip())
            server.sendmail(smtp_email.strip(), [destinatario_email.strip()], msg.as_string())

        return True, f"✅ E-mail personalizado enviado com sucesso para {destinatario_email}!"
    except Exception as e:
        return False, f"Erro ao enviar via SMTP: {str(e)}"
