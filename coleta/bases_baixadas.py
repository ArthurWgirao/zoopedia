"""Bases que vêm em arquivo: EltonTraits (dieta) e MDD (países dos mamíferos)."""
import csv
import hashlib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from coleta.cliente_http import cliente
from coleta.config import FUSO

PASTA = Path(__file__).parent / "dados" / "brutos"

ELTONTRAITS = {
    "nome": "EltonTraits 1.0 (Wilman et al., 2014)",
    "url": "https://doi.org/10.6084/m9.figshare.3559887.v1",
}
MDD = {
    "nome": "Mammal Diversity Database 2.5",
    "url": "https://doi.org/10.5281/zenodo.21654811",
}

# url, nome local e soma MD5 publicada pelo Figshare e pelo Zenodo
ARQUIVO_ELTON_MAMIFEROS = (
    "https://ndownloader.figshare.com/files/5631084",
    "eltontraits_mamiferos.txt", "59c3eee29d3ed0a33a002975a5a8cc75")
ARQUIVO_ELTON_AVES = (
    "https://ndownloader.figshare.com/files/5631081",
    "eltontraits_aves.txt", "d6197b2cd90ca3ece0a7393abbf8b7fc")
ARQUIVO_MDD = (
    "https://zenodo.org/api/records/21654811/files/"
    "MDD_v2.5_6904species.csv/content",
    "mdd_2.5.csv", "533e662fd5b8f66a5f56c191e7efac44")

COLUNAS_ANIMAIS = ["Diet-Inv", "Diet-Vend", "Diet-Vect", "Diet-Vfish",
                   "Diet-Vunk", "Diet-Scav"]
COLUNAS_VEGETAIS = ["Diet-Fruit", "Diet-Nect", "Diet-Seed", "Diet-PlantO"]


def conferir_md5(conteudo, md5, arquivo):
    if hashlib.md5(conteudo).hexdigest() != md5:
        raise ValueError(f"{arquivo}: conteúdo diferente do publicado na fonte")


def baixar(url, arquivo, md5):
    """Baixa uma vez só e confere a soma MD5 sempre que o arquivo é usado."""
    destino = PASTA / arquivo
    if destino.exists():
        conferir_md5(destino.read_bytes(), md5, arquivo)
        return destino

    PASTA.mkdir(parents=True, exist_ok=True)
    resposta = cliente.get(url, follow_redirects=True, timeout=120)
    resposta.raise_for_status()
    conferir_md5(resposta.content, md5, arquivo)
    provisorio = destino.with_suffix(".parcial")
    provisorio.write_bytes(resposta.content)
    provisorio.replace(destino)
    return destino


def baixado_em(arquivo):
    baixado = (PASTA / arquivo[1]).stat().st_mtime
    return datetime.fromtimestamp(baixado, ZoneInfo(FUSO)).date()


def dietas():
    """Nome científico -> percentuais de animais e de invertebrados."""
    resultado = {}
    for arquivo in (ARQUIVO_ELTON_MAMIFEROS, ARQUIVO_ELTON_AVES):
        with open(baixar(*arquivo), encoding="latin-1", newline="") as f:
            for linha in csv.DictReader(f, delimiter="\t"):
                if not linha["Diet-Inv"]:
                    continue
                animal = sum(int(linha[c]) for c in COLUNAS_ANIMAIS)
                vegetal = sum(int(linha[c]) for c in COLUNAS_VEGETAIS)
                if animal + vegetal == 100:
                    resultado[linha["Scientific"]] = {
                        "animal": animal,
                        "invertebrados": int(linha["Diet-Inv"]),
                    }
    return resultado


def separar(texto):
    """'Russia|Vietnam?' -> [('Russia', 'atual'), ('Vietnam', 'incerta')]"""
    return [
        (item.rstrip("?"), "incerta" if item.endswith("?") else "atual")
        for item in texto.split("|") if item and item != "NA"
    ]


def distribuicao_mamiferos():
    """Nome científico -> países e continentes, com a presença de cada um."""
    with open(baixar(*ARQUIVO_MDD), encoding="utf-8", newline="") as f:
        return {
            linha["sciName"].replace("_", " "): {
                "paises": separar(linha["countryDistribution"]),
                "continentes": separar(linha["continentDistribution"]),
            }
            for linha in csv.DictReader(f)
        }
