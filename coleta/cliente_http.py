import httpx

cliente = httpx.Client(
    headers={"User-Agent": "Zoopedia/0.1 (catalogo educacional sem fins lucrativos)"},
    timeout=20,
)
