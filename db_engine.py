"""
Camada unificada de banco de dados do EconomyContY (App Comercial).

- Quando `DATABASE_URL` está configurada (Streamlit Secrets ou variável de ambiente)
  com uma string PostgreSQL (`postgresql://...` ou `postgres://...`, ex.: Neon.tech / Supabase),
  conecta diretamente ao PostgreSQL permanente na nuvem com SSL obrigatório.
- Caso contrário, utiliza o SQLite local (`financas_comercial.db`) automaticamente.
"""

import os
import re
import sqlite3
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
import pandas as pd

try:
    import psycopg2
    import psycopg2.errors
    _PG_DRIVER = "psycopg2"
except ImportError:
    psycopg2 = None
    _PG_DRIVER = None

if _PG_DRIVER is None:
    try:
        import psycopg as _psycopg3
        _PG_DRIVER = "psycopg3"
    except ImportError:
        _psycopg3 = None
else:
    _psycopg3 = None


# Tuplas de exceções compatíveis entre SQLite e PostgreSQL
_integrity_errors = [sqlite3.IntegrityError]
_operational_errors = [sqlite3.OperationalError]
if psycopg2 is not None:
    _integrity_errors.append(psycopg2.IntegrityError)
    _operational_errors.append(psycopg2.OperationalError)
if _psycopg3 is not None:
    _integrity_errors.append(_psycopg3.IntegrityError)
    _operational_errors.append(_psycopg3.OperationalError)

DBIntegrityError = tuple(_integrity_errors)
DBOperationalError = tuple(_operational_errors)

# Tabelas que possuem coluna `id` autoincremental para popular `cursor.lastrowid` no PostgreSQL
_TABELAS_COM_ID = {
    "usuarios",
    "assinaturas_termo",
    "codigos_recuperacao",
    "lancamentos",
    "patrimonio",
    "historico_patrimonio",
    "saldo_inicial",
    "sonhos_metas",
    "anotacoes_vencimentos",
    "pagamentos_asaas",
}


def get_database_url() -> str:
    """Obtém DATABASE_URL de variável de ambiente ou st.secrets (sem nunca quebrar fora do Streamlit)."""
    url = (os.environ.get("DATABASE_URL") or "").strip()
    if not url:
        try:
            import streamlit as st
            if "DATABASE_URL" in st.secrets:
                url = str(st.secrets["DATABASE_URL"]).strip()
        except Exception:
            url = ""
    if not url:
        return ""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if not url.startswith("postgresql://"):
        return ""
    # Garante sslmode=require em conexões remotas (exigido pelo Neon.tech e Supabase)
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
        if host not in ("localhost", "127.0.0.1", "") and "sslmode" not in query_params:
            query_params["sslmode"] = "require"
            parsed = parsed._replace(query=urlencode(query_params))
            url = urlunparse(parsed)
    except Exception:
        pass
    return url


def is_postgres() -> bool:
    """Retorna True se o app estiver configurado para usar PostgreSQL na nuvem."""
    return bool(get_database_url())


def get_db_target_key(sqlite_path: str) -> str:
    """Chave identificadora do banco ativo (usada para cache de inicialização de schema)."""
    pg_url = get_database_url()
    if pg_url:
        return f"pg:{pg_url}"
    return f"sqlite:{os.path.abspath(sqlite_path)}"


def obter_status_banco() -> dict:
    """Retorna diagnóstico legível do banco ativo (sem jamais expor senha!)."""
    pg_url = get_database_url()
    em_nuvem = bool(
        os.environ.get("STREAMLIT_SHARING_MODE")
        or os.environ.get("STREAMLIT_SERVER_HEADLESS") == "true"
        and os.path.exists("/mount/src")
    )
    if pg_url:
        try:
            host = urlparse(pg_url).hostname or "postgresql"
        except Exception:
            host = "postgresql"
        return {
            "tipo": "postgresql",
            "persistente": True,
            "host": host,
            "driver": _PG_DRIVER or "ausente",
            "em_nuvem_streamlit": em_nuvem,
        }
    return {
        "tipo": "sqlite",
        "persistente": not em_nuvem,
        "host": "local (financas_comercial.db)",
        "driver": "sqlite3",
        "em_nuvem_streamlit": em_nuvem,
    }


def to_binary(data: bytes):
    """Converte bytes para o formato binário adequado ao banco ativo."""
    if data is None:
        return None
    raw = bytes(data)
    if is_postgres():
        if _PG_DRIVER == "psycopg2" and psycopg2 is not None:
            return psycopg2.Binary(raw)
        return raw
    return sqlite3.Binary(raw)


def _converter_placeholders_qmark(sql: str, escapar_percentual: bool = True) -> str:
    """
    Substitui placeholders `?` por `%s` apenas FORA de strings SQL ('...'),
    e escapa `%` literais (`%%`) apenas quando a execução tiver `params` (evitando erro no psycopg2).
    """
    out = []
    em_string = False
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if ch == "'":
            out.append(ch)
            if em_string and i + 1 < n and sql[i + 1] == "'":
                # Aspas escapadas '' dentro de string SQL
                out.append("'")
                i += 2
                continue
            em_string = not em_string
            i += 1
            continue
        if not em_string and ch == "?":
            out.append("%s")
        elif ch == "%" and escapar_percentual:
            out.append("%%")
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def traduzir_sql_postgres(sql: str, tem_params: bool = True) -> tuple[str, bool]:
    """
    Traduz SQL escrito no estilo SQLite para PostgreSQL padrão.
    Retorna `(sql_traduzido, usa_returning_id)`.
    """
    sql_limpo = sql.strip()

    # 1. PRAGMA table_info(tabela) -> information_schema.columns no mesmo formato do SQLite (col[1] = nome)
    m_pragma = re.match(r"^PRAGMA\s+table_info\s*\(\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?\s*\)\s*;?$", sql_limpo, flags=re.IGNORECASE)
    if m_pragma:
        tabela = m_pragma.group(1).lower()
        pg_pragma = (
            "SELECT ordinal_position - 1 AS cid, column_name, data_type, "
            "0 AS notnull, column_default, 0 AS pk "
            "FROM information_schema.columns "
            f"WHERE table_schema = 'public' AND table_name = '{tabela}' "
            "ORDER BY ordinal_position"
        )
        return pg_pragma, False

    # 2. DDL: AUTOINCREMENT -> SERIAL PRIMARY KEY e BLOB -> BYTEA
    traduzido = re.sub(
        r"\bINTEGER\s+PRIMARY\s+KEY\s+AUTOINCREMENT\b",
        "SERIAL PRIMARY KEY",
        sql_limpo,
        flags=re.IGNORECASE,
    )
    traduzido = re.sub(r"\bBLOB\b", "BYTEA", traduzido, flags=re.IGNORECASE)

    # 3. Placeholders `?` -> `%s` (respeitando strings literais e escapando `%` somente com params)
    traduzido = _converter_placeholders_qmark(traduzido, escapar_percentual=tem_params)

    # 4. INSERT em tabela com coluna `id` -> adiciona `RETURNING id` para popular cursor.lastrowid
    usa_returning_id = False
    m_ins = re.match(r"^INSERT\s+INTO\s+([A-Za-z_][A-Za-z0-9_]*)\b", traduzido, flags=re.IGNORECASE)
    if m_ins:
        tabela_ins = m_ins.group(1).lower()
        if (
            tabela_ins in _TABELAS_COM_ID
            and "returning" not in traduzido.lower()
            and "on conflict" not in traduzido.lower()
        ):
            traduzido = traduzido.rstrip(";") + " RETURNING id"
            usa_returning_id = True

    return traduzido, usa_returning_id


class _PgCursorWrapper:
    """Wrapper de cursor PostgreSQL compatível com a interface usada no SQLite."""

    def __init__(self, raw_cursor):
        self._cur = raw_cursor
        self.lastrowid = None

    @property
    def description(self):
        return self._cur.description

    @property
    def rowcount(self):
        return self._cur.rowcount

    def execute(self, sql: str, params=None):
        pg_sql, usa_returning = traduzir_sql_postgres(sql, tem_params=(params is not None))
        self.lastrowid = None
        if params is None:
            self._cur.execute(pg_sql)
        else:
            self._cur.execute(pg_sql, tuple(params) if isinstance(params, list) else params)
        if usa_returning:
            row = self._cur.fetchone()
            if row:
                self.lastrowid = row[0]
        return self

    def executemany(self, sql: str, seq_of_params):
        pg_sql, _ = traduzir_sql_postgres(sql, tem_params=True)
        # Remove RETURNING id se adicionado em executemany
        pg_sql = re.sub(r"\s+RETURNING\s+id\s*$", "", pg_sql, flags=re.IGNORECASE)
        self._cur.executemany(pg_sql, seq_of_params)
        return self

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    def close(self):
        try:
            self._cur.close()
        except Exception:
            pass


class _PgConnectionWrapper:
    """Wrapper de conexão PostgreSQL compatível com sqlite3.Connection."""

    def __init__(self, raw_conn):
        self._conn = raw_conn
        self.is_postgres = True

    def cursor(self):
        return _PgCursorWrapper(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def rollback(self):
        try:
            self._conn.rollback()
        except Exception:
            pass

    def close(self):
        try:
            self._conn.close()
        except Exception:
            pass


def connect(sqlite_path: str):
    """
    Abre uma conexão compatível:
    - PostgreSQL na nuvem se `DATABASE_URL` estiver configurada;
    - SQLite local (`sqlite_path`) caso contrário.
    """
    pg_url = get_database_url()
    if pg_url:
        if _PG_DRIVER == "psycopg2" and psycopg2 is not None:
            raw = psycopg2.connect(pg_url, connect_timeout=15)
            return _PgConnectionWrapper(raw)
        if _PG_DRIVER == "psycopg3" and _psycopg3 is not None:
            raw = _psycopg3.connect(pg_url, connect_timeout=15)
            return _PgConnectionWrapper(raw)
        raise RuntimeError(
            "DATABASE_URL está configurada para PostgreSQL, mas nenhum driver PostgreSQL "
            "('psycopg2-binary' ou 'psycopg') está instalado. Adicione 'psycopg2-binary' ao requirements.txt."
        )
    return sqlite3.connect(sqlite_path)


def read_sql_df(query: str, conn, params=None) -> pd.DataFrame:
    """Executa SELECT em SQLite ou PostgreSQL e retorna um DataFrame pandas com os nomes de coluna."""
    cur = conn.cursor()
    try:
        if params is None:
            cur.execute(query)
        else:
            cur.execute(query, params)
        rows = cur.fetchall()
        cols = [d[0] for d in (cur.description or [])]
        return pd.DataFrame(rows, columns=cols)
    finally:
        try:
            cur.close()
        except Exception:
            pass
