from coleta.cliente_http import cliente

URL_MATCH = "https://api.checklistbank.org/dataset/3LR/match/nameusage"

CLASSES_PARA_GRUPO = {
    "Mammalia": "mamiferos",
    "Aves": "aves",
    "Reptilia": "repteis",
    "Amphibia": "anfibios",
    "Elasmobranchii": "peixes",
    "Holocephali": "peixes",
    "Actinopterygii": "peixes",
    "Teleostei": "peixes",
}


def grupo_pela_classificacao(classificacao):
    niveis = {item["rank"]: item["name"] for item in classificacao}
    if niveis.get("phylum") != "Chordata":
        return "invertebrados"
    return CLASSES_PARA_GRUPO.get(niveis.get("class"))


def conferir(nome):
    resposta = cliente.get(URL_MATCH, params={"q": nome})
    resposta.raise_for_status()
    dados = resposta.json()

    if not dados["match"]:
        return None

    uso = dados["usage"]
    classificacao = uso.get("classification", [])
    sinonimo = "synonym" in uso["status"]
    aceito = classificacao[0] if sinonimo else uso

    return {
        "status": uso["status"],
        "nome_aceito": aceito["name"],
        "autoria": aceito.get("authorship"),
        "col_id": aceito["id"],
        "grupo": grupo_pela_classificacao(classificacao),
    }


URL_DATASET = "https://api.checklistbank.org/dataset/3LR"


def versao_atual():
    resposta = cliente.get(URL_DATASET)
    resposta.raise_for_status()
    dados = resposta.json()

    return {
        "nome": f"{dados['title']} ({dados['version']})",
        "url": f"https://doi.org/{dados['doi']}",
    }


URL_SINONIMOS = "https://api.checklistbank.org/dataset/3LR/taxon/{col_id}/synonyms"


def sinonimos_de_especie(col_id):
    resposta = cliente.get(URL_SINONIMOS.format(col_id=col_id))
    resposta.raise_for_status()
    dados = resposta.json()

    nomes = []
    for tipo in ("homotypic", "heterotypic"):
        for sinonimo in dados.get(tipo, []):
            nome = sinonimo["name"]
            if nome["rank"] == "species" and nome["scientificName"] not in nomes:
                nomes.append(nome["scientificName"])
    return nomes
