from coleta.cliente_http import cliente

URL_MATCH = "https://api.gbif.org/v1/species/match"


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
    }
