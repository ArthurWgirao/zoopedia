"""Leva as fichas publicadas do banco para o site, enquanto não há API."""
import json
from pathlib import Path

from coleta.banco import conectar

ARQUIVO_SITE = (Path(__file__).parent.parent / "frontend" / "js"
                / "dados-coletados.js")

SQL_CAMPOS_FICHA = """
    SELECT e.id, e.nome_cientifico, f.conferida_em,
           c.categoria, c.ano_avaliacao, fc.nome, fc.url,
           e.tipo_alimentacao, e.percentual_animal, fa.nome, fa.url
    FROM fichas f
    JOIN especies e ON e.id = f.especie_id
    LEFT JOIN conservacao c ON c.especie_id = e.id
    LEFT JOIN fontes fc ON fc.id = c.fonte_id
    LEFT JOIN fontes fa ON fa.id = e.fonte_alimentacao_id
"""
SQL_FICHAS = f"""
    {SQL_CAMPOS_FICHA}
    WHERE f.status = 'publicado'
    ORDER BY e.nome_cientifico
"""
SQL_LOCAIS = """
    SELECT l.continente, l.regiao, l.pais_codigo, l.presenca, f.nome, f.url
    FROM locais l JOIN fontes f ON f.id = l.fonte_id
    WHERE l.especie_id = %s
    ORDER BY l.continente NULLS LAST, l.regiao, l.pais_codigo
"""
SQL_TEXTOS = """
    SELECT i.campo, i.texto, f.nome, f.url
    FROM informacoes i
    JOIN fichas fi ON fi.id = i.ficha_id
    JOIN fontes f ON f.id = i.fonte_id
    WHERE fi.especie_id = %s
    ORDER BY i.campo
"""


def montar_ficha(conexao, linha):
    (especie_id, _, conferida_em, categoria, ano, iucn_nome, iucn_url,
     tipo, percentual, dieta_nome, dieta_url) = linha

    return {
        "conferidaEm": conferida_em and conferida_em.isoformat(),
        "conservacao": categoria and {
            "categoria": categoria,
            "ano": ano,
            "fonte": {"nome": iucn_nome, "url": iucn_url},
        },
        "tipoAlimentacao": tipo and {
            "valor": tipo,
            "percentualAnimal": percentual,
            "fonte": {"nome": dieta_nome, "url": dieta_url},
        },
        "locais": [
            {
                "continente": continente,
                "regiao": regiao,
                "pais": pais,
                "presenca": presenca,
                "fonte": {"nome": nome, "url": url},
            }
            for continente, regiao, pais, presenca, nome, url
            in conexao.execute(SQL_LOCAIS, (especie_id,))
        ],
        "textos": {
            campo: {"texto": texto, "fonte": {"nome": nome, "url": url}}
            for campo, texto, nome, url
            in conexao.execute(SQL_TEXTOS, (especie_id,))
        },
    }


def main():
    with conectar() as conexao:
        fichas = {
            linha[1]: montar_ficha(conexao, linha)
            for linha in conexao.execute(SQL_FICHAS).fetchall()
        }

    conteudo = json.dumps(fichas, ensure_ascii=False, indent=2)
    ARQUIVO_SITE.write_text(
        f"const DADOS_COLETADOS = {conteudo};\n", encoding="utf-8")
    print(f"{len(fichas)} fichas em {ARQUIVO_SITE.name}")


if __name__ == "__main__":
    main()
