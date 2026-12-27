"""Grava conservação, tipo de alimentação e onde vive, sempre como rascunho."""
import csv
from datetime import date
from pathlib import Path

from coleta import bases_baixadas, gbif
from coleta.banco import conectar
from coleta.fontes import garantir_fonte
from coleta.paises import (AMERICA_CENTRAL, AMERICA_DO_NORTE,
                           codigos_dos_paises)

ARQUIVO_LISTA = (Path(__file__).parent / "dados"
                 / "filtros_primeiros_animais.csv")

DATASET_IUCN = "19491596-35ae-4a91-9a98-85cf505f1bd3"
DATASET_COL = "7ddf754f-d193-4cc9-b351-99906754a03b"
DATASET_FAUNA_DO_BRASIL = "811d48a6-fd04-4a34-81f2-7605492e54b8"

# A NOAA afirma que a baleia-azul "filter feed"; o EltonTraits não diz como
# o animal se alimenta, só o quê. A data é a da leitura da página.
NOAA_BALEIA_AZUL = {
    "nome": "NOAA Fisheries: Blue Whale",
    "url": "https://www.fisheries.noaa.gov/species/blue-whale",
    "tipo": "site_institucional",
    "acessada_em": date(2026, 12, 27),
}
FILTRADORES = {"Balaenoptera musculus": NOAA_BALEIA_AZUL}

# A lista completa do MDD tem países onde a espécie já não vive (tigre no
# Laos, lobo nos Emirados). Até conferir com a IUCN, só o Brasil é gravado.
PAISES_CONFERIDOS = {"BR"}

CONTINENTES_MDD = {
    "Africa": "africa",
    "Asia": "asia",
    "Europe": "europa",
    "Oceania (Continent)": "oceania",
    "South America": "america-do-sul",
}
REGIOES_COL = {
    "Europe & Northern Asia (excluding China)": ["europa", "asia"],
    "Middle America": ["america-central"],
    "North America": ["america-do-norte"],
    "South America": ["america-do-sul"],
    "Southern Asia": ["asia"],
}

SQL_ESPECIE = """
    SELECT e.id, e.gbif_id, e.grupo, f.status
    FROM especies e LEFT JOIN fichas f ON f.especie_id = e.id
    WHERE e.nome_cientifico = %s
"""
SQL_TRAVAR_FICHA = "SELECT status FROM fichas WHERE especie_id = %s FOR UPDATE"
SQL_CONSERVACAO = """
    INSERT INTO conservacao (especie_id, categoria, fonte_id)
    VALUES (%s, %s, %s)
    ON CONFLICT (especie_id) DO UPDATE
    SET categoria = EXCLUDED.categoria, fonte_id = EXCLUDED.fonte_id,
        ano_avaliacao = NULL
"""
SQL_ALIMENTACAO = """
    UPDATE especies
    SET tipo_alimentacao = %s, percentual_animal = %s, fonte_alimentacao_id = %s
    WHERE id = %s
"""
SQL_LOCAL = """
    INSERT INTO locais (especie_id, continente, pais_codigo, presenca, fonte_id)
    VALUES (%s, %s, %s, %s, %s)
"""


def tipo_de_alimentacao(percentual_animal):
    if percentual_animal >= 90:
        return "carnivoro"
    if percentual_animal <= 10:
        return "herbivoro"
    return "onivoro"


def alimentacao(animal, dietas, fonte_elton):
    """Devolve (tipo, percentual animal, fonte)."""
    nome = animal["nome_cientifico"]
    if nome in FILTRADORES:
        return "filtrador", None, FILTRADORES[nome]

    percentual = dietas.get(animal["nome_eltontraits"])
    if percentual is None:
        return None, None, None
    return tipo_de_alimentacao(percentual), percentual, fonte_elton


def paises_por_presenca(distribuicao, codigos):
    """Código do país -> presença. Se houver as duas, vale a atual."""
    paises = {}
    for nome, presenca in distribuicao["paises"]:
        if nome not in codigos:
            raise ValueError(f"país sem código: {nome}")
        codigo = codigos[nome]
        if paises.get(codigo) != "atual":
            paises[codigo] = presenca
    return paises


def continentes_do_mamifero(nome, distribuicao, paises):
    """Continente -> presença. A América Central é separada pelos países."""
    continentes = {}
    for continente, presenca in distribuicao["continentes"]:
        if continente != "North America":
            if continente not in CONTINENTES_MDD:
                raise ValueError(f"{nome}: continente desconhecido: {continente}")
            continentes[CONTINENTES_MDD[continente]] = presenca
            continue

        partes = {"america-do-norte": AMERICA_DO_NORTE,
                  "america-central": AMERICA_CENTRAL}
        achou = False
        for parte, codigos in partes.items():
            presencas = {paises[c] for c in codigos if c in paises}
            if presencas:
                achou = True
                atual = presenca == "atual" and "atual" in presencas
                continentes[parte] = "atual" if atual else "incerta"
        if not achou:
            print(f"[aviso] {nome}: só ocorre no Caribe, que ainda não tem "
                  "continente definido")
    return continentes


def locais_do_mamifero(animal, distribuicoes, codigos, fonte_mdd):
    """Linhas (continente, país, presença, fonte)."""
    nome = animal["nome_cientifico"]
    distribuicao = distribuicoes.get(nome)
    if distribuicao is None:
        return []

    paises = paises_por_presenca(distribuicao, codigos)
    if animal["marinho"] == "sim":
        continentes = {"oceanos": "atual"}
    else:
        continentes = continentes_do_mamifero(nome, distribuicao, paises)

    return (
        [(c, None, presenca, fonte_mdd)
         for c, presenca in sorted(continentes.items())]
        + [(None, codigo, presenca, fonte_mdd)
           for codigo, presenca in sorted(paises.items())
           if codigo in PAISES_CONFERIDOS]
    )


def nativa_e_atual(registro):
    return (registro.get("establishmentMeans") in (None, "NATIVE")
            and registro.get("status") in (None, "PRESENT", "COMMON"))


def locais_da_ave(gbif_id, fonte_col, fonte_brasil):
    """Aves: continentes pelo Catalogue of Life e só o Brasil como país."""
    continentes = set()
    for registro in gbif.distribuicao(gbif_id, "Catalogue of Life"):
        if nativa_e_atual(registro):
            continentes.update(REGIOES_COL[registro["locality"]])
    linhas = [(c, None, "atual", fonte_col) for c in sorted(continentes)]

    fauna = gbif.distribuicao(
        gbif_id, "Catálogo Taxonômico da Fauna do Brasil")
    if any(r.get("country") == "BR" and nativa_e_atual(r) for r in fauna):
        linhas.append((None, "BR", "atual", fonte_brasil))
    return linhas


def coletar(animal, especie, bases):
    """Busca tudo antes de gravar, sem prender o banco durante a internet."""
    _, gbif_id, grupo, _ = especie
    nome = animal["nome_cientifico"]

    if grupo == "mamiferos":
        locais = locais_do_mamifero(
            animal, bases["distribuicoes"], bases["codigos"], bases["mdd"])
    elif grupo == "aves":
        locais = locais_da_ave(gbif_id, bases["col"], bases["fauna_do_brasil"])
    else:
        locais = []

    return {
        "categoria": gbif.categoria_iucn(gbif_id, nome),
        "dieta": alimentacao(animal, bases["dietas"], bases["elton"]),
        "locais": locais,
    }


def gravar(conexao, especie_id, dados, fonte_iucn):
    """Dado que veio vazio não apaga o que já existe. Devolve os avisos."""
    def id_da_fonte(fonte):
        return garantir_fonte(conexao, fonte["nome"], fonte["url"],
                              fonte.get("tipo", "api"),
                              fonte.get("acessada_em"))

    avisos = []
    if dados["categoria"]:
        conexao.execute(SQL_CONSERVACAO, (
            especie_id, dados["categoria"], id_da_fonte(fonte_iucn)))
    else:
        avisos.append("conservação: a fonte não trouxe dado; nada mudou")

    tipo, percentual, fonte = dados["dieta"]
    if tipo:
        conexao.execute(SQL_ALIMENTACAO, (
            tipo, percentual, id_da_fonte(fonte), especie_id))
    else:
        avisos.append("alimentação: a fonte não trouxe dado; nada mudou")

    if dados["locais"]:
        conexao.execute("DELETE FROM locais WHERE especie_id = %s",
                        (especie_id,))
        for continente, pais, presenca, fonte in dados["locais"]:
            conexao.execute(SQL_LOCAL, (
                especie_id, continente, pais, presenca, id_da_fonte(fonte)))
    else:
        avisos.append("onde vive: a fonte não trouxe dado; nada mudou")
    return avisos


def descrever(dados):
    tipo, percentual, _ = dados["dieta"]
    detalhe = f" ({percentual}% animal)" if percentual is not None else ""
    locais = [
        (continente or pais) + ("?" if presenca == "incerta" else "")
        for continente, pais, presenca, _ in dados["locais"]
    ]
    return [
        f"conservação: {dados['categoria'] or 'sem dado'}",
        f"alimentação: {tipo or 'sem dado'}{detalhe}",
        f"onde vive: {', '.join(locais) or 'sem dado'}",
    ]


def carregar_bases():
    dietas = bases_baixadas.dietas()
    distribuicoes = bases_baixadas.distribuicao_mamiferos()
    return {
        "dietas": dietas,
        "distribuicoes": distribuicoes,
        "codigos": codigos_dos_paises(),
        "elton": bases_baixadas.ELTONTRAITS | {
            "tipo": "artigo",
            "acessada_em": bases_baixadas.baixado_em(
                bases_baixadas.ARQUIVO_ELTON_MAMIFEROS)},
        "mdd": bases_baixadas.MDD | {
            "acessada_em": bases_baixadas.baixado_em(
                bases_baixadas.ARQUIVO_MDD)},
        "iucn": gbif.versao_dataset(DATASET_IUCN),
        "col": gbif.versao_dataset(DATASET_COL),
        "fauna_do_brasil": gbif.versao_dataset(DATASET_FAUNA_DO_BRASIL),
    }


def main():
    with open(ARQUIVO_LISTA, encoding="utf-8", newline="") as arquivo:
        lista = list(csv.DictReader(arquivo))

    bases = carregar_bases()

    for animal in lista:
        nome = animal["nome_cientifico"]
        with conectar() as conexao:
            especie = conexao.execute(SQL_ESPECIE, (nome,)).fetchone()

        if especie is None:
            print(f"[pulada] {nome}: não está na tabela especies")
            continue
        especie_id, gbif_id, _, status = especie
        if gbif_id is None:
            print(f"[pulada] {nome}: sem gbif_id")
            continue
        if status in ("conferido", "publicado"):
            print(f"[pulada] {nome}: ficha já está como {status}")
            continue

        dados = coletar(animal, especie, bases)

        with conectar() as conexao:
            conexao.execute(
                "INSERT INTO fichas (especie_id) VALUES (%s) "
                "ON CONFLICT (especie_id) DO NOTHING", (especie_id,))
            status = conexao.execute(
                SQL_TRAVAR_FICHA, (especie_id,)).fetchone()[0]
            gravada = status == "rascunho"
            avisos = (gravar(conexao, especie_id, dados, bases["iucn"])
                      if gravada else [])

        if not gravada:
            print(f"[pulada] {nome}: ficha passou a {status} durante a coleta")
            continue
        print(f"[rascunho] {nome}")
        for linha in descrever(dados) + avisos:
            print("     -", linha)


if __name__ == "__main__":
    main()
