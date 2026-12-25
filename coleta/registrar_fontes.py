from coleta import catalogue_of_life, gbif
from coleta.banco import conectar
from coleta.fontes import garantir_fonte


def main():
    col = catalogue_of_life.versao_atual()
    backbone = gbif.versao_backbone()

    with conectar() as conexao:
        id_col = garantir_fonte(conexao, col["nome"], col["url"], "api")
        id_gbif = garantir_fonte(conexao, backbone["nome"], backbone["url"], "api")

    print(f"Fonte {id_col}: {col['nome']} - {col['url']}")
    print(f"Fonte {id_gbif}: {backbone['nome']} - {backbone['url']}")


if __name__ == "__main__":
    main()