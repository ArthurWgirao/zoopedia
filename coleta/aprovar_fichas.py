"""Mostra as fichas ainda não publicadas e publica depois da confirmação."""
import argparse

from coleta.banco import conectar
from coleta.gerar_dados_site import montar_ficha, SQL_CAMPOS_FICHA

SQL_TRAVAR = """
    SELECT f.especie_id
    FROM fichas f JOIN especies e ON e.id = f.especie_id
    WHERE f.status IN ('rascunho', 'aguardando Arthur')
      AND e.nome_cientifico = %s
    FOR UPDATE OF f
"""
SQL_FICHA = f"""
    {SQL_CAMPOS_FICHA}
    WHERE f.especie_id = %s
"""
SQL_APROVAR = """
    UPDATE fichas
    SET status = 'publicado', conferida_em = current_date, conferida_por = %s,
        atualizada_em = now()
    WHERE especie_id = %s
"""


NOMES_POPULACOES = {
    "introducao": "introdução",
    "propostaDeDivisao": "proposta de divisão",
    "ondeVive": "onde vive",
    "tamanho": "tamanho",
    "alimentacao": "alimentação",
}


def descrever_populacoes(populacoes):
    partes = [("populações", populacoes)] + [
        (grupo["nome"], grupo) for grupo in populacoes["grupos"]]
    for titulo, parte in partes:
        for chave, nome in NOMES_POPULACOES.items():
            if chave in parte:
                yield (f"{titulo}, {nome}", parte[chave]["texto"],
                       parte[chave]["fonte"])


def descrever_card(card):
    if "nome" in card:
        yield "nome comum", card["nome"], card["fontes"]["nome"]
    if "bioma" in card:
        yield "bioma", card["bioma"], card["fontes"]["bioma"]
    if "foto" in card:
        foto = card["foto"]
        alteracoes = " e ".join(
            chave for chave in ("cortada", "redimensionada") if foto[chave])
        yield ("foto",
               f"{foto['url']}, de {foto['autor']}, {foto['licenca']} "
               f"({foto['licencaUrl']}), {alteracoes or 'sem alteração'}, "
               f"posição {foto['posicao']} no card e {foto['posicaoFicha']} na ficha",
               {"nome": "página da foto", "url": foto["paginaUrl"]})


def descrever(ficha):
    """Cada assunto aparece uma só vez, para dar para comparar versões."""
    conservacao = ficha["conservacao"]
    dieta = ficha["tipoAlimentacao"]

    if conservacao:
        ano = conservacao["ano"] or "sem ano"
        yield ("conservação", f"{conservacao['categoria']} ({ano})",
               conservacao["fonte"])
        if "fonteAno" in conservacao:
            yield ("ano da avaliação", conservacao["ano"],
                   conservacao["fonteAno"])
    if dieta:
        percentual = dieta["percentualAnimal"]
        detalhe = "" if percentual is None else f" ({percentual}% animal)"
        yield "alimentação", dieta["valor"] + detalhe, dieta["fonte"]
    for local in ficha["locais"]:
        lugar = ", ".join(
            local[parte] for parte in ("continente", "regiao", "pais")
            if local[parte])
        yield f"onde vive, {lugar}", local["presenca"], local["fonte"]
    for campo, conteudo in ficha["textos"].items():
        yield campo, conteudo["texto"], conteudo["fonte"]
    if "populacoes" in ficha:
        yield from descrever_populacoes(ficha["populacoes"])
    if "conservacaoBrasil" in ficha:
        brasil = ficha["conservacaoBrasil"]
        yield ("conservação no Brasil",
               f"{brasil['situacao']} ({brasil['lista']}, lista de "
               f"{brasil['ano']})", brasil["fonte"])
    if "card" in ficha:
        yield from descrever_card(ficha["card"])


def mostrar(itens):
    for assunto, valor, fonte in itens:
        print(f"  {assunto}: {valor}")
        print(f"    fonte: {fonte['nome']}, {fonte['url']}")


def main():
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--por", required=True, help="quem conferiu")
    argumentos.add_argument("nomes", nargs="+", help="nomes científicos")
    opcoes = argumentos.parse_args()

    # As fichas ficam travadas até a resposta, e os dados são lidos só
    # depois da trava: o que aparece na tela é o que será publicado.
    with conectar() as conexao:
        ids = []
        for nome in opcoes.nomes:
            travada = conexao.execute(SQL_TRAVAR, (nome,)).fetchone()
            if travada is None:
                raise SystemExit(
                    f"{nome}: não há ficha a aprovar. Nenhuma foi publicada.")
            ids.append(travada[0])
            linha = conexao.execute(SQL_FICHA, travada).fetchone()

            print(f"\n{nome}")
            mostrar(descrever(montar_ficha(conexao, linha)))

        resposta = input(f"\nPublicar {len(ids)} ficha(s)? Digite sim: ")
        if resposta.strip().lower() != "sim":
            raise SystemExit("Nada foi publicado.")

        for especie_id in ids:
            conexao.execute(SQL_APROVAR, (opcoes.por, especie_id))

    print(f"{len(ids)} ficha(s) publicada(s). "
          "Agora rode: python -m coleta.gerar_dados_site")


if __name__ == "__main__":
    main()
