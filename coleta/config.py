import os

from dotenv import load_dotenv

load_dotenv()

FUSO = "America/Sao_Paulo"

def variavel(nome):
    valor = os.getenv(nome)
    if not valor:
        raise ValueError(f"Variável de ambiente {nome} não definida")
    return valor

PARAMETROS_BANCO = {
    "host": variavel("POSTGRES_HOST"),
    "port": variavel("POSTGRES_PORT"),
    "dbname": variavel("POSTGRES_DB"),
    "user": variavel("POSTGRES_USER"),
    "password": variavel("POSTGRES_PASSWORD")
}