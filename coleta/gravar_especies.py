from coleta import catalogue_of_life, gbif
from coleta.banco import conectar
from coleta.conferir_nomes import ler_lista
from coleta.fontes import garantir_fonte

SQL_GRAVAR_ESPECIE = """
    INSERT INTO especies
        (nome_cientifico, autoria, grupo, col_id, gbif_id, fonte_taxonomia_id)
    VALUES
        (%(nome_cientifico)s, %(autoria)s, %(grupo)s, %(col_id)s, %(gbif_id)s,
         %(fonte_taxonomia_id)s)
    ON CONFLICT (nome_cientifico) DO NOTHING
    RETURNING id
"""


def gbif_ids_pelos_sinonimos(col_id):
    encontrados = {}
    for sinonimo in catalogue_of_life.sinonimos_de_especie(col_id):
        resultado = gbif.conferir(sinonimo)
        if resultado is not None:
            encontrados.setdefault(resultado["gbif_id"], sinonimo)
    return encontrados


def buscar_gbif_id(nome, col_id):
    resultado = gbif.conferir(nome)
    if resultado is not None:
        return resultado["gbif_id"], None

    encontrados = gbif_ids_pelos_sinonimos(col_id)
    if len(encontrados) == 1:
        gbif_id, sinonimo = next(iter(encontrados.items()))
        return gbif_id, f"gbif_id {gbif_id} achado pelo sinônimo {sinonimo}"
    if len(encontrados) > 1:
        return None, f"sinônimos levam a ids diferentes no GBIF {sorted(encontrados)}: gbif_id fica vazio"
    return None, "não achado no GBIF nem pelos sinônimos: gbif_id fica vazio"


def especie_pelo_col(nome, fontes):
    col = catalogue_of_life.conferir(nome)
    if col is None:
        return None, "não encontrado no Catalogue of Life"
    if col["nome_aceito"] != nome:
        return None, f"o Catalogue of Life aceita outro nome: {col['nome_aceito']}"

    gbif_id, nota = buscar_gbif_id(nome, col["col_id"])
    especie = {
        "nome_cientifico": nome,
        "autoria": col["autoria"],
        "grupo": col["grupo"],
        "col_id": col["col_id"],
        "gbif_id": gbif_id,
        "fonte_taxonomia_id": fontes["col"],
    }
    return especie, nota


def especie_pelo_gbif(nome, fontes):
    resultado = gbif.conferir(nome)
    if resultado is None:
        return None, "não encontrado no GBIF"
    if resultado["nome_aceito"] != nome:
        return None, f"o GBIF aceita outro nome: {resultado['nome_aceito']}"

    especie = {
        "nome_cientifico": nome,
        "autoria": None,
        "grupo": resultado["grupo"],
        "col_id": None,
        "gbif_id": resultado["gbif_id"],
        "fonte_taxonomia_id": fontes["gbif"],
    }
    return especie, None


def montar_especie(animal, fontes):
    nome = animal["nome_cientifico"]
    if animal["autoridade"] == "col":
        especie, nota = especie_pelo_col(nome, fontes)
    elif animal["autoridade"] == "gbif":
        especie, nota = especie_pelo_gbif(nome, fontes)
    else:
        return None, f"autoridade desconhecida na lista: {animal['autoridade']}"

    if especie is not None and especie["grupo"] != animal["grupo"]:
        return None, f"grupo pela autoridade: {especie['grupo']} (na lista: {animal['grupo']})"
    return especie, nota


def main():
    col = catalogue_of_life.versao_atual()
    backbone = gbif.versao_backbone()
    lista = ler_lista()
    contagem = {"gravada": 0, "já existia": 0, "pulada": 0}

    with conectar() as conexao:
        fontes = {
            "col": garantir_fonte(conexao, col["nome"], col["url"], "api"),
            "gbif": garantir_fonte(conexao, backbone["nome"], backbone["url"], "api"),
        }

        for animal in lista:
            especie, nota = montar_especie(animal, fontes)
            if especie is None:
                situacao = "pulada"
            elif conexao.execute(SQL_GRAVAR_ESPECIE, especie).fetchone():
                situacao = "gravada"
            else:
                situacao = "já existia"

            contagem[situacao] += 1
            print(f"[{situacao}] {animal['nome_cientifico']}")
            if nota:
                print("     -", nota)

    print(f"\n{contagem['gravada']} gravadas, {contagem['já existia']} já existiam, "
          f"{contagem['pulada']} puladas, de {len(lista)}.")


if __name__ == "__main__":
    main()
