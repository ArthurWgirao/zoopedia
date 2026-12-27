from coleta.cliente_http import cliente

URL_PAISES = "https://api.gbif.org/v1/enumeration/country"

# Nomes que o MDD escreve de um jeito e o GBIF de outro.
# Açores, Madeira e Canárias entram no país a que pertencem.
OUTROS_NOMES = {
    "Azores": "PT",
    "Bolivia": "BO",
    "Canary Islands": "ES",
    "Cape Verde": "CV",
    "Cocos Islands": "CC",
    "Cote d'Ivoire": "CI",
    "Czech Republic": "CZ",
    "Democratic Republic of the Congo": "CD",
    "East Timor": "TL",
    "Falkland Islands": "FK",
    "Iran": "IR",
    "Laos": "LA",
    "Madeira": "PT",
    "Moldova": "MD",
    "North Korea": "KP",
    "Palestine": "PS",
    "Russia": "RU",
    "South Korea": "KR",
    "Syria": "SY",
    "Taiwan": "TW",
    "Tanzania": "TZ",
    "Turkey": "TR",
    "United Kingdom": "GB",
    "United States": "US",
    "Venezuela": "VE",
    "Vietnam": "VN",
}

# De Belize ao Panamá. O México conta como América do Norte.
AMERICA_CENTRAL = {"BZ", "CR", "SV", "GT", "HN", "NI", "PA"}
AMERICA_DO_NORTE = {"CA", "US", "MX", "GL", "BM", "PM"}


def codigos_dos_paises():
    resposta = cliente.get(URL_PAISES)
    resposta.raise_for_status()
    codigos = {pais["title"]: pais["iso2"] for pais in resposta.json()}
    return codigos | OUTROS_NOMES
