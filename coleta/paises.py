from coleta.cliente_http import cliente

URL_PAISES = "https://api.gbif.org/v1/enumeration/country"

# A lista completa do MDD tem países onde a espécie já não vive (tigre no
# Laos, lobo nos Emirados). Até conferir com a IUCN, só o Brasil é gravado.
PAISES_CONFERIDOS = {"BR"}

# Nomes que o MDD escreve de um jeito e o GBIF de outro.
# Açores, Madeira, Canárias e Galápagos entram no país a que pertencem.
OUTROS_NOMES = {
    "Azores": "PT",
    "Bolivia": "BO",
    "Bonaire": "BQ",
    "British Virgin Islands": "VG",
    "Brunei": "BN",
    "Canary Islands": "ES",
    "Cape Verde": "CV",
    "Cocos Islands": "CC",
    "Cote d'Ivoire": "CI",
    "Czech Republic": "CZ",
    "Democratic Republic of the Congo": "CD",
    "East Timor": "TL",
    "Falkland Islands": "FK",
    "French Southern and Antarctic Lands": "TF",
    "Galápagos Islands": "EC",
    "Iran": "IR",
    "Laos": "LA",
    "Madeira": "PT",
    "Micronesia": "FM",
    "Moldova": "MD",
    "North Korea": "KP",
    "Northern Marianas": "MP",
    "Palestine": "PS",
    "Republic of the Congo": "CG",
    "Russia": "RU",
    "Saba": "BQ",
    "Saint Helena": "SH",
    "Sint Eustatius": "BQ",
    "Sint Maarten": "SX",
    "South Korea": "KR",
    "São Tomé and Príncipe": "ST",
    "Syria": "SY",
    "Taiwan": "TW",
    "Tanzania": "TZ",
    "Turkey": "TR",
    "United Kingdom": "GB",
    "United States": "US",
    "United States Virgin Islands": "VI",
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
