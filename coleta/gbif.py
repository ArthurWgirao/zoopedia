from coleta.catalogue_of_life import grupo_pela_classificacao
from coleta.cliente_http import cliente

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
