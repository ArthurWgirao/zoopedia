from coleta.catalogue_of_life import grupo_pela_classificacao
from coleta.cliente_http import cliente

URL_API = "https://api.gbif.org/v1"
URL_MATCH = "https://api.gbif.org/v1/species/match"
URL_BACKBONE = ("https://api.gbif.org/v1/dataset/"
                "d7dddbf4-2cf0-4f39-9b2a-bb099caae36c")


def conferir(nome):
    resposta = cliente.get(URL_MATCH, params={"name": nome, "strict": "true"})
    resposta.raise_for_status()
    dados = resposta.json()

    if dados["matchType"] != "EXACT":
        return None

    return {
        "status": dados["status"],
        "nome_aceito": dados.get("species", dados["canonicalName"]),
        "gbif_id": dados.get("speciesKey", dados["usageKey"]),
        "grupo": grupo_pela_classificacao([
            {"rank": "kingdom", "name": dados.get("kingdom")},
            {"rank": "phylum", "name": dados.get("phylum")},
            {"rank": "class", "name": dados.get("class")},
        ]),
    }


def versao_backbone():
    resposta = cliente.get(URL_BACKBONE)
    resposta.raise_for_status()
    dados = resposta.json()

    return {
        "nome": f"{dados['title']} ({dados['pubDate'][:10]})",
        "url": f"https://doi.org/{dados['doi']}",
    }


def versao_dataset(chave):
    resposta = cliente.get(f"{URL_API}/dataset/{chave}")
    resposta.raise_for_status()
    dados = resposta.json()

    return {
        "nome": f"{dados['title']} ({dados['pubDate'][:10]}), pelo GBIF",
        "url": f"https://doi.org/{dados['doi']}",
    }


def categoria_iucn(gbif_id, nome):
    """Devolve o código da Lista Vermelha (LC, EN...) ou None.

    Sem registro na IUCN, o GBIF responde NE por padrão. Isso é falta de
    dado, não uma avaliação, e por isso vira None.
    """
    resposta = cliente.get(f"{URL_API}/species/{gbif_id}/iucnRedListCategory")
    if resposta.status_code in (204, 404):
        return None
    resposta.raise_for_status()
    dados = resposta.json()

    if not dados.get("iucnTaxonID"):
        return None
    if not dados["scientificName"].startswith(f"{nome} "):
        raise ValueError(f"{nome}: a IUCN devolveu {dados['scientificName']}")
    return dados["code"]


def distribuicao(gbif_id, nome_da_lista):
    """Registros de distribuição que vieram de uma lista específica."""
    resposta = cliente.get(
        f"{URL_API}/species/{gbif_id}/distributions", params={"limit": 500})
    resposta.raise_for_status()
    dados = resposta.json()

    if not dados["endOfRecords"]:
        raise ValueError(f"GBIF {gbif_id}: distribuição com mais de 500 linhas")
    return [r for r in dados["results"] if r.get("source") == nome_da_lista]
