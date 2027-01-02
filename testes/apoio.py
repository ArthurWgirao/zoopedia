"""Ficha fictícia e pastas temporárias usadas pelos testes."""
import json
import shutil
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).parent.parent
NOME = "Testus ficticius"
LISTA_1704 = (
    "https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/"
    "documentos-e-downloads/"
    "10-portaria-mma-no-1-704-de-16-de-junho-de-2026.pdf")
NAO_CONSTA = "não consta na lista oficial de espécies ameaçadas do Brasil"


def campo(valor, **outros):
    return {"valor": valor, "fonte": "Fonte de teste",
            "link": "https://example.org/fonte",
            "consultado_em": "2026-12-31", "trecho": "trecho de teste",
            **outros}


def ficha_de_teste():
    return {
        "animal": "animal-teste",
        "status": "conferido",
        "nome_cientifico": campo(NOME, identificador="taxon TESTE"),
        "autoria": campo("(Autor de Teste, 1900)"),
        "grupo": campo("mamiferos"),
        "nome_comum": campo("Animal Teste"),
        "biomas": campo(["savana", "deserto"]),
        "conservacao_global": campo("VU"),
        "ano_avaliacao": campo(2020),
        "conservacao_brasil": campo(NAO_CONSTA, link=LISTA_1704),
        "alimentacao": {"tipo": campo("onivoro", percentual_animal=40)},
        "onde_vive": {
            "continentes": campo([
                {"continente": "america-do-sul", "presenca": "atual"}]),
            "paises": campo([{"codigo": "BR", "presenca": "incerta"}]),
        },
        "textos": {
            "curiosidade": campo("Curiosidade de teste."),
            "peso": campo("Peso de teste."),
        },
        "subespecies_e_populacoes": {
            "introducao": campo("Introdução de teste."),
            "lista": [
                {"nome": "Grupo B", "tamanho": campo("Tamanho de teste.")},
                {"nome": "Grupo A", "onde_vive": campo("Lugar de teste."),
                 "tamanho": None},
            ],
        },
        "foto": {
            "recomendada": "teste.jpg",
            "corte": {"esquerda": 100, "topo": 50, "largura": 1275,
                      "altura": 1700},
            "candidatas": [{
                "arquivo": "teste.jpg",
                "fonte": "Acervo de teste",
                "pagina": "https://example.org/pagina-da-foto",
                "url_arquivo": "https://example.org/original.jpg",
                "autor": "Autor de Teste",
                "licenca": "CC BY-NC 4.0",
                "licenca_url":
                    "https://creativecommons.org/licenses/by-nc/4.0/",
                "cortada": False,
                "largura": 1500,
                "altura": 1800,
                "consultado_em": "2026-12-31",
            }],
        },
        "video": None,
    }


def criar_foto(caminho, tamanho=(1500, 1800), exif=None):
    """Metade vermelha e metade azul, para dar para conferir o corte."""
    imagem = Image.new("RGB", tamanho, "red")
    largura, altura = tamanho
    imagem.paste("blue", (0, altura // 2, largura, altura))
    imagem.save(caminho, **({"exif": exif} if exif else {}))


def salvar_ficha(pasta, ficha):
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "ficha.json").write_text(
        json.dumps(ficha, ensure_ascii=False), encoding="utf-8")


def copiar_site(destino):
    """Cópia do site em que os testes podem escrever."""
    origem = RAIZ / "frontend"
    for parte in ("js", "css", "fonts"):
        shutil.copytree(origem / parte, destino / parte)
    shutil.copy(origem / "index.html", destino)
    shutil.copytree(origem / "img", destino / "img",
                    ignore=shutil.ignore_patterns("biomas"))


def ler_site(arquivo):
    texto = arquivo.read_text(encoding="utf-8")
    return json.loads(texto.removeprefix("const DADOS_COLETADOS = ")
                      .removesuffix(";\n"))
