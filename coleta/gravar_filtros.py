"""Grava conservação, tipo de alimentação e onde vive, sempre como rascunho."""
import csv
from datetime import date
from pathlib import Path

import httpx

from coleta import bases_baixadas, gbif
from coleta.banco import conectar
from coleta.fontes import garantir_fonte
from coleta.ficha_json import especies_com_ficha
from coleta.paises import (AMERICA_CENTRAL, AMERICA_DO_NORTE,
                           PAISES_CONFERIDOS, codigos_dos_paises)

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

# Origem e status no GBIF. None quer dizer que o registro não conta.
ORIGENS = {None: "atual", "NATIVE": "atual", "UNCERTAIN": "incerta",
           "INTRODUCED": None, "NATURALISED": None, "INVASIVE": None,
           "MANAGED": None}
STATUS = {None: "atual", "PRESENT": "atual", "DETECTED": "atual",
          "COMMON": "atual", "RARE": "atual", "IRREGULAR": "incerta",
          "DOUBTFUL": "incerta", "ABSENT": None, "NOT_DETECTED": None,
          "EXCLUDED": None}

SQL_ESPECIE = """
    SELECT e.id, e.gbif_id, e.grupo, f.status
    FROM especies e LEFT JOIN fichas f ON f.especie_id = e.id
    WHERE e.nome_cientifico = %s
"""
SQL_TRAVAR_FICHA = "SELECT status FROM fichas WHERE especie_id = %s FOR UPDATE"
SQL_CONSERVACAO = """
    INSERT INTO conservacao
        (especie_id, categoria, fonte_id, ano_avaliacao, fonte_ano_id)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (especie_id) DO UPDATE
    SET categoria = EXCLUDED.categoria, fonte_id = EXCLUDED.fonte_id,
        ano_avaliacao = EXCLUDED.ano_avaliacao,
        fonte_ano_id = EXCLUDED.fonte_ano_id
"""
SQL_ALIMENTACAO = """
    UPDATE especies
    SET tipo_alimentacao = %s, percentual_animal = %s, fonte_alimentacao_id = %s
    WHERE id = %s
"""
# Regiões escritas à mão não são tocadas pela coleta.
SQL_LOCAIS_ANTIGOS = """
    SELECT id, continente, pais_codigo, presenca
    FROM locais WHERE especie_id = %s AND regiao IS NULL
"""
SQL_LOCAL = """
    INSERT INTO locais (especie_id, continente, pais_codigo, presenca, fonte_id)
    VALUES (%s, %s, %s, %s, %s)
"""


def tipo_de_alimentacao(percentual_animal, invertebrados, marinho):
    if invertebrados >= 90 and not marinho:
        return "insetivoro"
    if percentual_animal >= 90:
        return "carnivoro"
    if percentual_animal <= 10:
        return "herbivoro"
    return "onivoro"


def ano_da_avaliacao(animal, categoria):
    """Devolve (ano, fonte, aviso).

    O GBIF não informa o ano, que vem da lista. Ele só vale para a categoria
    daquela avaliação: se a do GBIF mudou, houve outra, de ano desconhecido.
    """
    ano = animal["ano_avaliacao"]
    if not ano or not categoria:
        return None, None, None
    if categoria != animal["categoria_do_ano"]:
        return None, None, (
            f"ano da avaliação: {ano} é da categoria "
            f"{animal['categoria_do_ano']}, e a atual é {categoria}; "
            "o ano ficou vazio")
    fonte = {
        "nome": animal["fonte_ano_nome"],
        "url": animal["fonte_ano_url"],
        "tipo": "api",
        "acessada_em": date.fromisoformat(animal["fonte_ano_acessada_em"]),
    }
    return int(ano), fonte, None


def alimentacao(animal, dietas, fonte_elton):
    """Devolve (tipo, percentual animal, fonte)."""
    nome = animal["nome_cientifico"]
    if nome in FILTRADORES:
        return "filtrador", None, FILTRADORES[nome]

    dieta = dietas.get(animal["nome_eltontraits"])
    if dieta is None:
        return None, None, None
    tipo = tipo_de_alimentacao(
        dieta["animal"], dieta["invertebrados"], animal["marinho"] == "sim")
    return tipo, dieta["animal"], fonte_elton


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
    """Devolve (linhas, sem_resposta).

    Cada linha é (continente, país, presença, fonte). sem_resposta diz que
    partes a fonte não informou: o que já está no banco fica como está.
    """
    nome = animal["nome_cientifico"]
    distribuicao = distribuicoes.get(nome)
    if distribuicao is None:
        return [], {"continentes", "paises"}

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
    ), set()


def presenca_do_registro(registro):
    """'atual', 'incerta' ou None (introduzida ou ausente)."""
    origem = registro.get("establishmentMeans")
    status = registro.get("status")

    if origem not in ORIGENS or status not in STATUS:
        raise ValueError(f"registro do GBIF não previsto: {origem}, {status}")
    if None in (ORIGENS[origem], STATUS[status]):
        return None
    if "incerta" in (ORIGENS[origem], STATUS[status]):
        return "incerta"
    return "atual"


def juntar_presenca(presencas, chave, presenca):
    if presenca and presencas.get(chave) != "atual":
        presencas[chave] = presenca


def locais_da_ave(nome, gbif_id, fonte_col, fonte_brasil):
    """Aves: continentes pelo Catalogue of Life e só o Brasil como país.

    Devolve o mesmo que locais_do_mamifero.
    """
    registros_col = gbif.distribuicao(gbif_id, "Catalogue of Life")
    registros_brasil = gbif.distribuicao(
        gbif_id, "Catálogo Taxonômico da Fauna do Brasil")

    sem_resposta = set()
    if not registros_col:
        sem_resposta.add("continentes")
    if not registros_brasil:
        sem_resposta.add("paises")

    continentes = {}
    for registro in registros_col:
        if registro["locality"] not in REGIOES_COL:
            raise ValueError(f"{nome}: região desconhecida: "
                             f"{registro['locality']}")
        for continente in REGIOES_COL[registro["locality"]]:
            juntar_presenca(continentes, continente,
                            presenca_do_registro(registro))

    brasil = {}
    for registro in registros_brasil:
        if registro.get("country") == "BR":
            juntar_presenca(brasil, "BR", presenca_do_registro(registro))

    return (
        [(c, None, presenca, fonte_col)
         for c, presenca in sorted(continentes.items())]
        + [(None, pais, presenca, fonte_brasil)
           for pais, presenca in brasil.items()]
    ), sem_resposta


def coletar(animal, especie, bases):
    """Busca tudo antes de gravar, sem prender o banco durante a internet."""
    _, gbif_id, grupo, _ = especie
    nome = animal["nome_cientifico"]

    if grupo == "mamiferos":
        locais, sem_resposta = locais_do_mamifero(
            animal, bases["distribuicoes"], bases["codigos"], bases["mdd"])
    elif grupo == "aves":
        locais, sem_resposta = locais_da_ave(
            nome, gbif_id, bases["col"], bases["fauna_do_brasil"])
    else:
        locais, sem_resposta = [], {"continentes", "paises"}

    categoria = gbif.categoria_iucn(gbif_id, nome)
    return {
        "categoria": categoria,
        "ano": ano_da_avaliacao(animal, categoria),
        "dieta": alimentacao(animal, bases["dietas"], bases["elton"]),
        "locais": locais,
        "sem_resposta": sem_resposta,
    }


def trocar_locais(conexao, especie_id, dados, id_da_fonte):
    """Troca os locais e devolve um aviso para cada diferença."""
    novos = {continente or pais: presenca
             for continente, pais, presenca, _ in dados["locais"]}
    avisos = []

    antigos = conexao.execute(SQL_LOCAIS_ANTIGOS, (especie_id,)).fetchall()
    for local_id, continente, pais, presenca in antigos:
        lugar = continente or pais
        parte = "continentes" if continente else "paises"
        if parte in dados["sem_resposta"]:
            avisos.append(f"onde vive: a fonte não trouxe dado; {lugar} "
                          "foi mantido")
            continue

        conexao.execute("DELETE FROM locais WHERE id = %s", (local_id,))
        if lugar not in novos:
            avisos.append(f"onde vive: {lugar} saiu, a fonte não confirma mais")
        elif novos[lugar] != presenca:
            avisos.append(f"onde vive: {lugar} mudou de {presenca} para "
                          f"{novos[lugar]}")

    for continente, pais, presenca, fonte in dados["locais"]:
        conexao.execute(SQL_LOCAL, (
            especie_id, continente, pais, presenca, id_da_fonte(fonte)))

    if not antigos and not novos:
        avisos.append("onde vive: a fonte não trouxe dado")
    return avisos


def gravar(conexao, especie_id, dados, fonte_iucn):
    """Dado que veio vazio não apaga o que já existe. Devolve os avisos."""
    def id_da_fonte(fonte):
        return garantir_fonte(conexao, fonte["nome"], fonte["url"],
                              fonte.get("tipo", "api"),
                              fonte.get("acessada_em"))

    avisos = []
    if dados["categoria"]:
        ano, fonte_ano, aviso_ano = dados["ano"]
        conexao.execute(SQL_CONSERVACAO, (
            especie_id, dados["categoria"], id_da_fonte(fonte_iucn),
            ano, id_da_fonte(fonte_ano) if ano else None))
        if aviso_ano:
            avisos.append(aviso_ano)
    else:
        avisos.append("conservação: a fonte não trouxe dado; nada mudou")

    tipo, percentual, fonte = dados["dieta"]
    if tipo:
        conexao.execute(SQL_ALIMENTACAO, (
            tipo, percentual, id_da_fonte(fonte), especie_id))
    else:
        avisos.append("alimentação: a fonte não trouxe dado; nada mudou")

    avisos += trocar_locais(conexao, especie_id, dados, id_da_fonte)
    return avisos


def descrever(dados):
    tipo, percentual, _ = dados["dieta"]
    detalhe = f" ({percentual}% animal)" if percentual is not None else ""
    ano = f" ({dados['ano'][0]})" if dados["ano"][0] else ""
    locais = [
        (continente or pais) + ("?" if presenca == "incerta" else "")
        for continente, pais, presenca, _ in dados["locais"]
    ]
    return [
        f"conservação: {dados['categoria'] or 'sem dado'}{ano}",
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

    com_ficha = especies_com_ficha()
    bases = carregar_bases()
    falhas = []

    for animal in lista:
        nome = animal["nome_cientifico"]
        if nome in com_ficha:
            print(f"[pulada] {nome}: os dados vêm do ficha.json")
            continue
        with conectar() as conexao:
            especie = conexao.execute(SQL_ESPECIE, (nome,)).fetchone()

        if especie is None:
            print(f"[pulada] {nome}: não está na tabela especies")
            continue
        especie_id, gbif_id, _, status = especie
        if gbif_id is None:
            print(f"[pulada] {nome}: sem gbif_id")
            continue
        if status in ("aguardando Arthur", "conferido", "publicado"):
            print(f"[pulada] {nome}: ficha já está como {status}")
            continue

        try:
            dados = coletar(animal, especie, bases)
        except (ValueError, httpx.HTTPError) as erro:
            falhas.append(nome)
            print(f"[erro] {nome}: {erro}; nada mudou")
            continue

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

    if falhas:
        raise SystemExit(f"\nCom erro, a coletar de novo: {', '.join(falhas)}")


if __name__ == "__main__":
    main()
