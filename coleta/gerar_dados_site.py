"""Leva as fichas publicadas do banco para o site, enquanto não há API."""
import json
from pathlib import Path

from coleta.banco import conectar

ARQUIVO_SITE = (Path(__file__).parent.parent / "frontend" / "js"
                / "dados-coletados.js")

SQL_CAMPOS_FICHA = """
    SELECT e.id, e.nome_cientifico, f.conferida_em,
           c.categoria, c.ano_avaliacao, fc.nome, fc.url,
           fano.nome, fano.url,
           e.tipo_alimentacao, e.percentual_animal, fa.nome, fa.url
    FROM fichas f
    JOIN especies e ON e.id = f.especie_id
    LEFT JOIN conservacao c ON c.especie_id = e.id
    LEFT JOIN fontes fc ON fc.id = c.fonte_id
    LEFT JOIN fontes fano ON fano.id = c.fonte_ano_id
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
SQL_POPULACOES = """
    SELECT p.nome, p.campo, p.texto, f.nome, f.url
    FROM populacoes p
    JOIN fichas fi ON fi.id = p.ficha_id
    JOIN fontes f ON f.id = p.fonte_id
    WHERE fi.especie_id = %s
    ORDER BY p.ordem, p.nome, p.campo
"""

CHAVES_POPULACOES = {
    "introducao": "introducao",
    "proposta_de_divisao": "propostaDeDivisao",
    "onde_vive": "ondeVive",
    "tamanho": "tamanho",
    "alimentacao": "alimentacao",
}


def montar_populacoes(conexao, especie_id):
    """Devolve None se a ficha não tem nada sobre populações."""
    gerais, grupos = {}, {}
    for nome, campo, texto, fonte_nome, fonte_url in conexao.execute(
            SQL_POPULACOES, (especie_id,)):
        destino = gerais if nome is None else grupos.setdefault(
            nome, {"nome": nome})
        destino[CHAVES_POPULACOES[campo]] = {
            "texto": texto, "fonte": {"nome": fonte_nome, "url": fonte_url}}

    if not gerais and not grupos:
        return None
    return {**gerais, "grupos": list(grupos.values())}


def montar_ficha(conexao, linha):
    """Ano com fonte e populações só entram na ficha quando existem."""
    (especie_id, _, conferida_em, categoria, ano, iucn_nome, iucn_url,
     ano_nome, ano_url, tipo, percentual, dieta_nome, dieta_url) = linha

    ficha = {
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

    if ano:
        ficha["conservacao"]["fonteAno"] = {"nome": ano_nome, "url": ano_url}
    populacoes = montar_populacoes(conexao, especie_id)
    if populacoes:
        ficha["populacoes"] = populacoes
    return ficha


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
