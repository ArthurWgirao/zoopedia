import csv
from pathlib import Path

from coleta import catalogue_of_life, gbif

ARQUIVO_LISTA = Path(__file__).parent / "dados" / "primeira_leva.csv"


def ler_lista():
    with open(ARQUIVO_LISTA, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def conferir_animal(animal):
    nome = animal["nome_cientifico"]
    col = catalogue_of_life.conferir(nome)
    resultado_gbif = gbif.conferir(nome)

    avisos = []
    if col is None:
        if animal["autoridade"] == "col":
            avisos.append("não encontrado no Catalogue of Life")
    else:
        if col["nome_aceito"] != nome:
            avisos.append(f"o Catalogue of Life aceita outro nome: {col['nome_aceito']} ({col['status']})")
        if col["grupo"] != animal["grupo"]:
            avisos.append(f"grupo pelo Catalogue of Life: {col['grupo']} (na lista: {animal['grupo']})")

    if resultado_gbif is None:
        avisos.append("não encontrado no GBIF")
    elif resultado_gbif["nome_aceito"] != nome:
        avisos.append(f"o GBIF aceita outro nome: {resultado_gbif['nome_aceito']}")

    return avisos


def main():
    lista = ler_lista()
    pendentes = 0

    for animal in lista:
        avisos = conferir_animal(animal)
        if avisos:
            pendentes += 1
            print(f"[!!] {animal['nome_cientifico']} ({animal['nome_comum']})")
            for aviso in avisos:
                print("     -", aviso)
        else:
            print(f"[ok] {animal['nome_cientifico']}")

    print(f"\n{pendentes} de {len(lista)} nomes precisam de decisão.")


if __name__ == "__main__":
    main()
