"""Lê o ficha.json de um animal, valida e confere a aprovação da versão.

Nada aqui usa o banco nem a internet. O formato está em docs/ficha.md.
"""
import copy
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from coleta.paises import PAISES_CONFERIDOS

PASTA_RASCUNHOS = Path(__file__).parent / "dados" / "rascunhos"
ARQUIVO_APROVACOES = Path(__file__).parent / "dados" / "aprovacoes.md"

CHAVES = (
    "animal", "status", "nome_cientifico", "autoria", "classificacao",
    "gbif_id", "grupo", "nome_comum", "outros_nomes", "biomas",
    "conservacao_global", "ano_avaliacao", "tendencia_populacao",
    "conservacao_brasil", "alimentacao", "onde_vive", "textos",
    "subespecies_e_populacoes", "foto", "video", "observacoes",
)
AINDA_NAO_IMPORTADOS = ("video", "tendencia_populacao")
SO_NO_ARQUIVO = ("autoria", "classificacao", "outros_nomes", "observacoes")

# As mesmas listas das regras do banco, em database/migracoes.
GRUPOS = ("mamiferos", "aves", "peixes", "repteis", "anfibios",
          "invertebrados")
BIOMAS = ("tundra", "taiga", "floresta-tropical", "savana", "deserto",
          "oceano-aberto", "recifes-de-coral", "agua-doce")
CATEGORIAS = ("EX", "EW", "CR", "EN", "VU", "NT", "LC", "DD", "NE")
DIETAS = ("carnivoro", "herbivoro", "onivoro", "insetivoro", "filtrador")
CONTINENTES = ("africa", "america-do-norte", "america-central",
               "america-do-sul", "asia", "europa", "oceania", "oceanos")
PRESENCAS = ("atual", "incerta")
TIPOS_DE_FONTE = ("api", "artigo", "livro", "site_institucional")
CAMPOS_TEXTO = ("curiosidade", "habitos", "alimentacao", "tamanho", "peso")
CAMPOS_GERAIS = ("introducao", "proposta_de_divisao")
CAMPOS_POPULACAO = ("onde_vive", "tamanho", "alimentacao")

NAO_CONSTA = "não consta na lista oficial de espécies ameaçadas do Brasil"
# Siglas da legenda da Portaria 1.704/2026. CR (PE) é possivelmente extinta.
SITUACOES_BRASIL = ("VU", "EN", "CR", "CR (PE)", "EW", "EX", "RE")
PASTA_LISTAS = ("https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/"
                "saiba-mais/documentos-e-downloads/")
LISTAS_OFICIAIS = {
    PASTA_LISTAS + "10-portaria-mma-no-1-704-de-16-de-junho-de-2026.pdf":
        ("Portaria MMA nº 1.704/2026", 2026),
    PASTA_LISTAS + "9-portaria-gm_mma-no-1-667-de-27-de-abril-de-2026.pdf":
        ("Portaria GM/MMA nº 1.667/2026", 2026),
}

# Endereço de cada licença aceita no Creative Commons. Nenhuma ND.
LICENCAS = {
    "CC0": "publicdomain/zero",
    "CC BY": "licenses/by",
    "CC BY-SA": "licenses/by-sa",
    "CC BY-NC": "licenses/by-nc",
    "CC BY-NC-SA": "licenses/by-nc-sa",
}
LARGURA_FOTO, ALTURA_FOTO = 1200, 1600

APROVADORES = {
    "aprovado pelo verificador": "verificador-dados",
    "aprovado por Arthur": "Arthur",
}


def recusar(motivo):
    raise SystemExit(f"{motivo}. Nada foi gravado.")


def vazio(valor):
    return valor in (None, "", [], {})


def conferir_chaves(onde, bloco, aceitas):
    if not isinstance(bloco, dict):
        recusar(f"{onde}: deveria ser um bloco com chaves")
    desconhecidas = [chave for chave in bloco if chave not in aceitas]
    if desconhecidas:
        recusar(f"{onde}: chave desconhecida: {', '.join(desconhecidas)}")


def escolher(onde, valor, aceitos):
    if valor not in aceitos:
        recusar(f"{onde}: {valor} não é aceito. Use {', '.join(aceitos)}")
    return valor


def ler_texto(onde, valor):
    if not isinstance(valor, str) or not valor.strip():
        recusar(f"{onde}: deveria ser um texto")
    return valor


def ler_link(onde, valor, inicio=("https://", "http://")):
    if not isinstance(valor, str) or not valor.startswith(inicio):
        recusar(f"{onde}: precisa de um link")
    return valor


def ler_pagina(onde, valor):
    """O link da fonte abre para o visitante; o da API vai em link_api."""
    partes = urlsplit(ler_link(onde, valor))
    if partes.netloc.startswith("api.") or re.search(
            r"/api(\.php)?(/|$)", partes.path):
        recusar(f"{onde}: {valor} é de uma API. Use a página que o visitante "
                "abre e deixe a API em link_api")
    return valor


def ler_fonte(onde, bloco, tipo="api"):
    """O tipo informado vale quando a ficha não traz fonte_tipo."""
    try:
        acessada_em = date.fromisoformat(bloco.get("consultado_em"))
    except (TypeError, ValueError):
        recusar(f"{onde}: consultado_em deve ser uma data como 2026-12-31")
    return {
        "nome": ler_texto(f"{onde}, fonte", bloco.get("fonte")),
        "url": ler_pagina(f"{onde}, link", bloco.get("link")),
        "tipo": escolher(f"{onde}, fonte_tipo",
                         bloco.get("fonte_tipo", tipo), TIPOS_DE_FONTE),
        "acessada_em": acessada_em,
    }


def ler_campo(onde, campo, tipo="api"):
    """Devolve {valor, fonte}, ou None se o campo está vazio."""
    if campo is None:
        return None
    if not isinstance(campo, dict) or "valor" not in campo:
        recusar(f"{onde}: falta a chave valor")
    if vazio(campo["valor"]):
        return None
    return {"valor": campo["valor"], "fonte": ler_fonte(onde, campo, tipo)}


def ler_campo_texto(onde, campo, tipo="api"):
    lido = ler_campo(onde, campo, tipo)
    if lido:
        ler_texto(onde, lido["valor"])
    return lido


def ler_especie(ficha):
    nome = ler_campo_texto("nome_cientifico", ficha.get("nome_cientifico"))
    grupo = ler_campo("grupo", ficha.get("grupo"))
    if nome is None or grupo is None:
        recusar("nome_cientifico e grupo são obrigatórios")
    escolher("grupo", grupo["valor"], GRUPOS)

    gbif_id = ler_campo("gbif_id", ficha.get("gbif_id"))
    if gbif_id and type(gbif_id["valor"]) is not int:
        recusar("gbif_id: deveria ser um número")
    taxon = re.fullmatch(r"taxon (\w+)",
                         ficha["nome_cientifico"].get("identificador", ""))
    return {
        "nome_cientifico": nome,
        "grupo": grupo,
        "autoria": ler_campo_texto("autoria", ficha.get("autoria")),
        "gbif_id": gbif_id,
        "col_id": taxon and taxon[1],
    }


def ler_nome_comum(ficha):
    nome = ler_campo_texto("nome_comum", ficha.get("nome_comum"))
    if nome and re.search("[-\u2010-\u2015]", nome["valor"]):
        recusar(f"nome_comum: {nome['valor']} tem hífen")
    return nome


def ler_biomas(ficha):
    """O primeiro bioma da lista é o principal, que aparece no card."""
    biomas = ler_campo("biomas", ficha.get("biomas"), "site_institucional")
    if biomas is None:
        return None
    if not isinstance(biomas["valor"], list):
        recusar("biomas: deveria ser uma lista")
    for bioma in biomas["valor"]:
        escolher("biomas", bioma, BIOMAS)
    if len(set(biomas["valor"])) < len(biomas["valor"]):
        recusar("biomas: há um bioma repetido")
    return biomas


def ler_conservacao(ficha):
    """Devolve (categoria, ano). Ano sem categoria não quer dizer nada."""
    categoria = ler_campo("conservacao_global",
                          ficha.get("conservacao_global"))
    ano = ler_campo("ano_avaliacao", ficha.get("ano_avaliacao"))
    if categoria:
        escolher("conservacao_global", categoria["valor"], CATEGORIAS)
    if ano and categoria is None:
        recusar("ano_avaliacao: há ano, mas não há conservacao_global")
    if ano and (type(ano["valor"]) is not int
                or not 1900 <= ano["valor"] <= 2100):
        recusar("ano_avaliacao: deveria ser um ano, como 2017")
    return categoria, ano


def ler_conservacao_brasil(ficha):
    """Não constar na lista é uma situação, nunca uma categoria."""
    onde = "conservacao_brasil"
    campo = ler_campo(onde, ficha.get(onde), "site_institucional")
    if campo is None:
        return None
    if campo["fonte"]["url"] not in LISTAS_OFICIAIS:
        recusar(f"{onde}: o link não é de uma das duas listas oficiais de "
                "docs/ficha.md")
    if campo["valor"] == NAO_CONSTA:
        situacao = "nao_consta"
    else:
        situacao = escolher(onde, campo["valor"],
                            (NAO_CONSTA, *SITUACOES_BRASIL))
    lista, ano = LISTAS_OFICIAIS[campo["fonte"]["url"]]
    return {"situacao": situacao, "lista": lista, "ano": ano,
            "fonte": campo["fonte"]}


def ler_dieta(ficha):
    alimentacao = ficha.get("alimentacao") or {}
    conferir_chaves("alimentacao", alimentacao,
                    ("tipo", "principais_alimentos"))
    dieta = ler_campo("alimentacao, tipo", alimentacao.get("tipo"), "artigo")
    if dieta is None:
        return None
    escolher("alimentacao, tipo", dieta["valor"], DIETAS)
    percentual = alimentacao["tipo"].get("percentual_animal")
    if percentual is not None and (type(percentual) is not int
                                   or not 0 <= percentual <= 100):
        recusar("alimentacao, percentual_animal: deveria ir de 0 a 100")
    return {**dieta, "percentual_animal": percentual}


def ler_locais(ficha):
    onde_vive = ficha.get("onde_vive") or {}
    conferir_chaves("onde_vive", onde_vive, ("continentes", "paises"))
    partes = (("continentes", "continente", CONTINENTES),
              ("paises", "codigo", tuple(sorted(PAISES_CONFERIDOS))))
    locais = []
    for parte, chave, aceitos in partes:
        onde = f"onde_vive, {parte}"
        campo = ler_campo(onde, onde_vive.get(parte))
        if campo is None:
            continue
        if not isinstance(campo["valor"], list):
            recusar(f"{onde}: deveria ser uma lista")
        for item in campo["valor"]:
            conferir_chaves(onde, item, (chave, "presenca"))
            lugar = escolher(onde, item.get(chave), aceitos)
            locais.append({
                "continente": lugar if parte == "continentes" else None,
                "pais": lugar if parte == "paises" else None,
                "presenca": escolher(f"{onde}, {lugar}, presenca",
                                     item.get("presenca"), PRESENCAS),
                "fonte": campo["fonte"],
            })
    lugares = [local["continente"] or local["pais"] for local in locais]
    if len(set(lugares)) < len(lugares):
        recusar("onde_vive: há um lugar repetido")
    return locais


def ler_textos(ficha):
    textos = ficha.get("textos") or {}
    conferir_chaves("textos", textos, CAMPOS_TEXTO)
    lidos = {campo: ler_campo_texto(f"textos, {campo}", textos[campo])
             for campo in textos}
    return {campo: lido for campo, lido in lidos.items() if lido}


def ler_populacoes(ficha):
    """Uma linha por texto. A ordem é a da lista; a introdução é da espécie."""
    onde = "subespecies_e_populacoes"
    bloco = ficha.get(onde) or {}
    conferir_chaves(onde, bloco, (*CAMPOS_GERAIS, "lista"))
    grupos = bloco.get("lista") or []
    if not isinstance(grupos, list):
        recusar(f"{onde}, lista: deveria ser uma lista")

    linhas = []
    partes = [(0, None, bloco, CAMPOS_GERAIS)]
    for ordem, grupo in enumerate(grupos, 1):
        conferir_chaves(f"{onde}, item {ordem}", grupo,
                        ("nome", "nome_na_fonte", "observacao",
                         *CAMPOS_POPULACAO))
        nome = ler_texto(f"{onde}, item {ordem}, nome", grupo.get("nome"))
        partes.append((ordem, nome, grupo, CAMPOS_POPULACAO))

    nomes = [nome for _, nome, _, _ in partes]
    if len(set(nomes)) < len(nomes):
        recusar(f"{onde}: há um nome repetido")

    for ordem, nome, parte, campos in partes:
        lidos = [(campo, ler_campo_texto(f"{onde}, {nome or 'geral'}, {campo}",
                                         parte.get(campo)))
                 for campo in campos]
        novas = [{"ordem": ordem, "nome": nome, "campo": campo,
                  "texto": lido["valor"], "fonte": lido["fonte"]}
                 for campo, lido in lidos if lido]
        if nome and not novas:
            recusar(f"{onde}, {nome}: não há nenhum texto")
        linhas += novas
    return linhas


def ler_licenca(candidata):
    """Separa "CC BY-NC 4.0" em nome e versão e confere o link."""
    escrita = candidata.get("licenca")
    partes = re.fullmatch(r"(.+?)(?: (\d\.\d))?", str(escrita))
    licenca, versao = partes.groups() if partes else (None, None)
    if licenca not in LICENCAS:
        recusar(f"foto: a licença {escrita} não é aceita")
    if versao is None and licenca != "CC0":
        recusar(f"foto: falta a versão da licença {licenca}")

    url = ler_link("foto, licenca_url", candidata.get("licenca_url"))
    endereco = ("https://creativecommons.org/"
                f"{LICENCAS[licenca]}/{versao or '1.0'}")
    if url != endereco and not url.startswith(endereco + "/"):
        recusar(f"foto: o link {url} não é o da licença {escrita}")
    return {"licenca": licenca, "licenca_versao": versao, "licenca_url": url}


def ler_corte(corte):
    conferir_chaves("foto, corte", corte,
                    ("esquerda", "topo", "largura", "altura"))
    medidas = [corte.get(lado)
               for lado in ("esquerda", "topo", "largura", "altura")]
    if any(type(medida) is not int or medida < 0 for medida in medidas):
        recusar("foto, corte: esquerda, topo, largura e altura em pixels")
    _, _, largura, altura = medidas
    if largura < LARGURA_FOTO or altura < ALTURA_FOTO:
        recusar(f"foto, corte: {largura} x {altura} é menor que "
                f"{LARGURA_FOTO} x {ALTURA_FOTO}")
    proporcao = LARGURA_FOTO / ALTURA_FOTO
    if abs(largura / altura / proporcao - 1) > 0.01:
        recusar(f"foto, corte: {largura} x {altura} não é 3:4")
    return corte


def ler_posicao(foto, chave):
    posicao = foto.get(chave, "50% 50%")
    if not re.fullmatch(r"(\d{1,2}|100)% (\d{1,2}|100)%", str(posicao)):
        recusar(f"foto, {chave}: deveria ser como 50% 50%")
    return posicao


def ler_tamanho_original(candidata):
    """Serve para saber se a foto inteira do site foi reduzida."""
    tamanho = candidata.get("largura"), candidata.get("altura")
    if any(type(lado) is not int or lado <= 0 for lado in tamanho):
        recusar("foto: faltam largura e altura do original, em pixels")
    return tamanho


def ler_foto(ficha, pasta):
    """A foto nova traz corte e ainda não tem arquivo no site."""
    foto = ficha.get("foto")
    if vazio(foto):
        return None
    recomendada = foto.get("recomendada")
    escolhidas = [candidata for candidata in foto.get("candidatas") or []
                  if candidata.get("arquivo") == recomendada]
    if len(escolhidas) != 1:
        recusar(f"foto: {recomendada} não é uma das candidatas")
    candidata = escolhidas[0]

    corte, arquivo = foto.get("corte"), foto.get("arquivo_no_site")
    if (corte is None) == (arquivo is None):
        recusar("foto: informe corte ou arquivo_no_site, e só um deles")
    if corte is None:
        if not re.fullmatch(r"img/animais/[a-z0-9-]+\.jpg", str(arquivo)):
            recusar(f"foto: {arquivo} não é um arquivo de img/animais")
        origem, cortada = None, candidata.get("cortada")
        if type(cortada) is not bool:
            recusar("foto: cortada deve ser true ou false")
    else:
        ler_corte(corte)
        if Path(str(recomendada)).name != recomendada:
            recusar(f"foto: {recomendada} não está na pasta da ficha")
        origem, cortada = pasta / recomendada, True

    return {
        "arquivo": arquivo,
        "origem": origem,
        "corte": corte,
        "cortada": cortada,
        "tamanho_original": (None if cortada
                             else ler_tamanho_original(candidata)),
        "url": ler_link("foto, url_arquivo", candidata.get("url_arquivo"),
                        "https://"),
        "pagina_url": ler_link("foto, pagina", candidata.get("pagina"),
                               "https://"),
        "autor": ler_texto("foto, autor", candidata.get("autor")),
        **ler_licenca(candidata),
        "posicao": ler_posicao(foto, "posicao_card"),
        "posicao_ficha": ler_posicao(foto, "posicao_ficha"),
        "fonte": ler_fonte(
            "foto", {**candidata, "link": candidata.get("pagina")}),
    }


def ler_json(caminho):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        recusar(f"{caminho}: não existe")
    except ValueError as erro:
        recusar(f"{caminho}: não é um JSON válido ({erro})")


def montar_dados(ficha, pasta):
    """Valida a ficha inteira e devolve só o que vai para o banco."""
    conferir_chaves("ficha.json", ficha, CHAVES)
    escolher("status", ficha.get("status"), ("conferido", "publicado"))
    for chave in AINDA_NAO_IMPORTADOS:
        campo = ficha.get(chave)
        if isinstance(campo, dict) and "valor" in campo:
            campo = campo["valor"]
        if not vazio(campo):
            recusar(f"{chave}: ainda não é importado. Deixe vazio")

    conservacao, ano = ler_conservacao(ficha)
    return {
        **ler_especie(ficha),
        "nome_comum": ler_nome_comum(ficha),
        "biomas": ler_biomas(ficha),
        "conservacao": conservacao,
        "ano_avaliacao": ano,
        "conservacao_brasil": ler_conservacao_brasil(ficha),
        "dieta": ler_dieta(ficha),
        "locais": ler_locais(ficha),
        "textos": ler_textos(ficha),
        "populacoes": ler_populacoes(ficha),
        "foto": ler_foto(ficha, pasta),
    }


def codigo_da_versao(ficha):
    """Muda com qualquer valor, menos o status e o enquadramento da foto."""
    conteudo = copy.deepcopy(ficha)
    conteudo.pop("status", None)
    for chave in ("posicao_card", "posicao_ficha"):
        (conteudo.get("foto") or {}).pop(chave, None)
    texto = json.dumps(conteudo, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def ultimo_veredito(pasta):
    caminho = pasta / "verificacao.md"
    if not caminho.exists():
        return None
    vereditos = re.findall(r"^\W*VEREDITO:(.*)$",
                           caminho.read_text(encoding="utf-8"), re.MULTILINE)
    return vereditos[-1].strip(" *.") if vereditos else None


def conferir_aprovacao(pasta, nome, codigo):
    """Devolve (quem aprovou, None) ou (None, motivo da recusa).

    A linha precisa ter o nome científico e o código desta versão. Se houver
    mais de uma, vale a última.
    """
    linhas = [
        [celula.strip(" `") for celula in linha.strip().strip("|").split("|")]
        for linha in ARQUIVO_APROVACOES.read_text(
            encoding="utf-8").splitlines()
        if linha.startswith("|")]
    desta_versao = [celulas for celulas in linhas
                    if f"*{nome}*" in celulas[0] and celulas[-1] == codigo]
    if not desta_versao:
        return None, (f"não há aprovação de {nome} com o código {codigo} em "
                      f"{ARQUIVO_APROVACOES.name}")

    por = next((APROVADORES[celula] for celula in desta_versao[-1]
                if celula in APROVADORES), None)
    if por is None:
        return None, f"a linha de {nome} não diz quem aprovou"
    if por == "verificador-dados" and ultimo_veredito(pasta) != "APROVADO":
        return None, "o último VEREDITO de verificacao.md não é APROVADO"
    return por, None


def especies_com_ficha():
    """Espécies cujos dados vêm do ficha.json, e não mais dos CSVs."""
    return {(ler_json(caminho).get("nome_cientifico") or {}).get("valor")
            for caminho in PASTA_RASCUNHOS.glob("*/ficha.json")}
