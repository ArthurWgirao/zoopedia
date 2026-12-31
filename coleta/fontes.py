from datetime import datetime
from zoneinfo import ZoneInfo

from coleta.config import FUSO

SQL_GARANTIR_FONTE = """
    INSERT INTO fontes (nome, url, tipo, acessada_em)
    VALUES (%(nome)s, %(url)s, %(tipo)s, %(acessada_em)s)
    ON CONFLICT (nome, url) DO UPDATE SET acessada_em = EXCLUDED.acessada_em
    RETURNING id
"""


def hoje():
    """A data de hoje em Brasília, em qualquer computador."""
    return datetime.now(ZoneInfo(FUSO)).date()


def garantir_fonte(conexao, nome, url, tipo, acessada_em=None):
    """Sem data informada, a fonte conta como acessada hoje."""
    parametros = {"nome": nome, "url": url, "tipo": tipo,
                  "acessada_em": acessada_em or hoje()}
    return conexao.execute(SQL_GARANTIR_FONTE, parametros).fetchone()[0]
