"""Grava os textos das fichas como rascunho, cada um com a sua fonte."""
import csv
from datetime import date
from pathlib import Path

from coleta.banco import conectar
from coleta.ficha_json import especies_com_ficha
from coleta.fontes import garantir_fonte

ARQUIVO_TEXTOS = Path(__file__).parent / "dados" / "textos_fichas.csv"

SQL_FICHA = """
    SELECT f.id, f.status
    FROM fichas f JOIN especies e ON e.id = f.especie_id
    WHERE e.nome_cientifico = %s
    FOR UPDATE OF f
"""
SQL_ATUAL = """
    SELECT texto, fonte_id FROM informacoes
    WHERE ficha_id = %s AND campo = %s
"""
SQL_TODOS = """
    SELECT e.nome_cientifico, i.campo
    FROM informacoes i
    JOIN fichas f ON f.id = i.ficha_id
    JOIN especies e ON e.id = f.especie_id
    ORDER BY e.nome_cientifico, i.campo
"""
SQL_GRAVAR = """
    INSERT INTO informacoes (ficha_id, campo, texto, fonte_id)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (ficha_id, campo)
    DO UPDATE SET texto = EXCLUDED.texto, fonte_id = EXCLUDED.fonte_id
"""
SQL_REABRIR = """
    UPDATE fichas
    SET status = 'rascunho', conferida_em = NULL, conferida_por = NULL,
        atualizada_em = now()
    WHERE id = %s
"""


def ler_textos(caminho):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo))

    for linha in linhas:
        onde = f"{linha['nome_cientifico']}, {linha['campo']}"
        if not linha["fonte_url"].startswith(("https://", "http://")):
            raise SystemExit(f"{onde}: a fonte precisa de um link. "
                             "Nenhum texto foi gravado.")
        try:
            linha["fonte_acessada_em"] = date.fromisoformat(
                linha["fonte_acessada_em"])
        except ValueError:
            raise SystemExit(f"{onde}: a data de leitura da fonte deve ser "
                             "como 2026-12-27. Nenhum texto foi gravado.")
    return linhas


def pular_com_ficha(linhas, com_ficha):
    """Sem isto, um texto antigo do CSV tiraria do site a ficha importada."""
    for nome in sorted({linha["nome_cientifico"] for linha in linhas}
                       & com_ficha):
        print(f"[pulada] {nome}: os dados vêm do ficha.json")
    return [linha for linha in linhas
            if linha["nome_cientifico"] not in com_ficha]


def gravar_texto(conexao, linha):
    """Devolve o status anterior da ficha, ou None se nada mudou."""
    nome, campo = linha["nome_cientifico"], linha["campo"]
    ficha = conexao.execute(SQL_FICHA, (nome,)).fetchone()
    if ficha is None:
        raise SystemExit(f"{nome}: não há ficha. Nenhum texto foi gravado.")

    ficha_id, status = ficha
    fonte_id = garantir_fonte(conexao, linha["fonte_nome"],
                              linha["fonte_url"], linha["fonte_tipo"],
                              linha["fonte_acessada_em"])
    novo = (linha["texto"], fonte_id)
    if conexao.execute(SQL_ATUAL, (ficha_id, campo)).fetchone() == novo:
        return None

    conexao.execute(SQL_GRAVAR, (ficha_id, campo, linha["texto"], fonte_id))
    # Texto novo ainda não foi conferido, então a ficha volta a rascunho.
    conexao.execute(SQL_REABRIR, (ficha_id,))
    return status


def main():
    com_ficha = especies_com_ficha()
    linhas = pular_com_ficha(ler_textos(ARQUIVO_TEXTOS), com_ficha)
    no_arquivo = {(linha["nome_cientifico"], linha["campo"])
                  for linha in linhas}

    gravados = 0
    with conectar() as conexao:
        for linha in linhas:
            status = gravar_texto(conexao, linha)
            if status is None:
                continue
            gravados += 1
            if status != "rascunho":
                print(f"{linha['nome_cientifico']}: ficha voltou de "
                      f"{status} para rascunho")
        sobras = [par for par in conexao.execute(SQL_TODOS)
                  if par not in no_arquivo and par[0] not in com_ficha]

    print(f"{gravados} texto(s) gravado(s), "
          f"{len(linhas) - gravados} sem mudança")
    for nome, campo in sobras:
        print(f"Atenção: {nome}, {campo}: está no banco, mas não no arquivo")


if __name__ == "__main__":
    main()
