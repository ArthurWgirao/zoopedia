SQL_GARANTIR_FONTE = """
    INSERT INTO fontes (nome, url, tipo)
    VALUES (%(nome)s, %(url)s, %(tipo)s)
    ON CONFLICT (nome, url) DO UPDATE SET acessada_em = current_date
    RETURNING id
"""


def garantir_fonte(conexao, nome, url, tipo):
    parametros = {"nome": nome, "url": url, "tipo": tipo}
    return conexao.execute(SQL_GARANTIR_FONTE, parametros).fetchone()[0]