import psycopg

from coleta.config import PARAMETROS_BANCO

def conectar():
    return psycopg.connect(**PARAMETROS_BANCO)