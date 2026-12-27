"""Marca fichas como publicadas. Só usar depois da conferência do usuário."""
import argparse

from coleta.banco import conectar

SQL_APROVAR = """
    UPDATE fichas f
    SET status = 'publicado', conferida_em = current_date, conferida_por = %s,
        atualizada_em = now()
    FROM especies e
    WHERE e.id = f.especie_id AND e.nome_cientifico = %s
      AND f.status = 'rascunho'
    RETURNING f.id
"""


def main():
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--por", required=True, help="quem conferiu")
    argumentos.add_argument("nomes", nargs="+", help="nomes científicos")
    opcoes = argumentos.parse_args()

    with conectar() as conexao:
        for nome in opcoes.nomes:
            if not conexao.execute(SQL_APROVAR, (opcoes.por, nome)).fetchone():
                raise SystemExit(
                    f"{nome}: não há ficha em rascunho. Nenhuma foi aprovada.")

    print(f"{len(opcoes.nomes)} fichas publicadas.")


if __name__ == "__main__":
    main()
