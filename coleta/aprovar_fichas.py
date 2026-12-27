"""Mostra as fichas em rascunho e publica depois da confirmação do usuário."""
import argparse

from coleta.banco import conectar
from coleta.gerar_dados_site import montar_ficha, SQL_CAMPOS_FICHA

SQL_RASCUNHO = f"""
    {SQL_CAMPOS_FICHA}
    WHERE f.status = 'rascunho' AND e.nome_cientifico = %s
    FOR UPDATE OF f
"""
SQL_APROVAR = """
    UPDATE fichas
    SET status = 'publicado', conferida_em = current_date, conferida_por = %s,
        atualizada_em = now()
    WHERE especie_id = %s
"""


def descrever(ficha):
    conservacao = ficha["conservacao"]
    dieta = ficha["tipoAlimentacao"]

    if conservacao:
        yield "conservação", conservacao["categoria"], conservacao["fonte"]
    if dieta:
        percentual = dieta["percentualAnimal"]
        detalhe = "" if percentual is None else f" ({percentual}% animal)"
        yield "alimentação", dieta["valor"] + detalhe, dieta["fonte"]
    for local in ficha["locais"]:
        lugar = local["continente"] or local["regiao"] or local["pais"]
        incerta = " (incerta)" if local["presenca"] == "incerta" else ""
        yield "onde vive", lugar + incerta, local["fonte"]


def main():
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--por", required=True, help="quem conferiu")
    argumentos.add_argument("nomes", nargs="+", help="nomes científicos")
    opcoes = argumentos.parse_args()

    # As fichas ficam travadas até a resposta: o que aparece na tela é
    # exatamente o que será publicado.
    with conectar() as conexao:
        ids = []
        for nome in opcoes.nomes:
            linha = conexao.execute(SQL_RASCUNHO, (nome,)).fetchone()
            if linha is None:
                raise SystemExit(
                    f"{nome}: não há ficha em rascunho. Nenhuma foi publicada.")
            ids.append(linha[0])

            print(f"\n{nome}")
            for assunto, valor, fonte in descrever(
                    montar_ficha(conexao, linha)):
                print(f"  {assunto}: {valor}  [{fonte['nome']}]")

        resposta = input(f"\nPublicar {len(ids)} ficha(s)? Digite sim: ")
        if resposta.strip().lower() != "sim":
            raise SystemExit("Nada foi publicado.")

        for especie_id in ids:
            conexao.execute(SQL_APROVAR, (opcoes.por, especie_id))

    print(f"{len(ids)} ficha(s) publicada(s). "
          "Agora rode: python -m coleta.gerar_dados_site")


if __name__ == "__main__":
    main()
