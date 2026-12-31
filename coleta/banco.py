import psycopg

from coleta.config import PARAMETROS_BANCO

FUSO = "America/Sao_Paulo"


def conectar():
    """Conecta com o horário de Brasília: é ele que define a data de hoje."""
    return psycopg.connect(**PARAMETROS_BANCO, options=f"-c timezone={FUSO}")
