"""Grava as subespécies e populações como rascunho, cada texto com a fonte."""
from pathlib import Path

from coleta.banco import conectar
from coleta.ficha_json import especies_com_ficha
from coleta.fontes import garantir_fonte
from coleta.gravar_textos import (SQL_FICHA, SQL_REABRIR, ler_textos,
                                  pular_com_ficha)

ARQUIVO_POPULACOES = Path(__file__).parent / "dados" / "populacoes.csv"

SQL_ATUAL = """
    SELECT ordem, texto, fonte_id FROM populacoes
    WHERE ficha_id = %s AND nome IS NOT DISTINCT FROM %s AND campo = %s
"""
SQL_TODOS = """
    SELECT e.nome_cientifico, p.nome, p.campo
    FROM populacoes p
    JOIN fichas f ON f.id = p.ficha_id
    JOIN especies e ON e.id = f.especie_id
    ORDER BY e.nome_cientifico, p.ordem, p.nome, p.campo
"""
SQL_GRAVAR = """
    INSERT INTO populacoes (ficha_id, nome, campo, ordem, texto, fonte_id)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (ficha_id, nome, campo)
    DO UPDATE SET ordem = EXCLUDED.ordem, texto = EXCLUDED.texto,
                  fonte_id = EXCLUDED.fonte_id
"""


def chave(linha):
    """Introdução e proposta de divisão são da espécie toda, sem nome."""
    return linha["nome_cientifico"], linha["nome"] or None, linha["campo"]


def gravar_populacao(conexao, linha):
    """Devolve o status anterior da ficha, ou None se nada mudou."""
    nome_cientifico, nome, campo = chave(linha)
    ficha = conexao.execute(SQL_FICHA, (nome_cientifico,)).fetchone()
    if ficha is None:
        raise SystemExit(f"{nome_cientifico}: não há ficha. "
                         "Nenhum texto foi gravado.")

    ficha_id, status = ficha
    fonte_id = garantir_fonte(conexao, linha["fonte_nome"],
                              linha["fonte_url"], linha["fonte_tipo"],
                              linha["fonte_acessada_em"])
    novo = (int(linha["ordem"]), linha["texto"], fonte_id)
    atual = conexao.execute(SQL_ATUAL, (ficha_id, nome, campo)).fetchone()
    if atual == novo:
        return None

    conexao.execute(SQL_GRAVAR, (ficha_id, nome, campo, *novo))
    # Texto novo ainda não foi conferido, então a ficha volta a rascunho.
    conexao.execute(SQL_REABRIR, (ficha_id,))
    return status


def main():
    com_ficha = especies_com_ficha()
    linhas = pular_com_ficha(ler_textos(ARQUIVO_POPULACOES), com_ficha)
    no_arquivo = {chave(linha) for linha in linhas}

    gravados = 0
    with conectar() as conexao:
        for linha in linhas:
            status = gravar_populacao(conexao, linha)
            if status is None:
                continue
            gravados += 1
            if status != "rascunho":
                print(f"{linha['nome_cientifico']}: ficha voltou de "
                      f"{status} para rascunho")
        sobras = [item for item in conexao.execute(SQL_TODOS)
                  if item not in no_arquivo and item[0] not in com_ficha]

    print(f"{gravados} texto(s) de populações gravado(s), "
          f"{len(linhas) - gravados} sem mudança")
    for nome_cientifico, nome, campo in sobras:
        print(f"Atenção: {nome_cientifico}, {nome or 'geral'}, {campo}: "
              "está no banco, mas não no arquivo")


if __name__ == "__main__":
    main()
