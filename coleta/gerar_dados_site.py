"""Leva as fichas publicadas do banco para o site, enquanto não há API."""
import json
from pathlib import Path

from coleta.banco import conectar

PASTA_SITE = Path(__file__).parent.parent / "frontend"
ARQUIVO_SITE = PASTA_SITE / "js" / "dados-coletados.js"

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
SQL_CONSERVACAO_BRASIL = """
    SELECT b.situacao, b.lista, b.ano_lista, f.nome, f.url
    FROM conservacao_brasil b JOIN fontes f ON f.id = b.fonte_id
    WHERE b.especie_id = %s
"""
SQL_CARD = """
    SELECT e.grupo, e.nome_comum, fn.nome, fn.url, b.bioma, fb.nome, fb.url,
           m.arquivo, m.posicao, m.posicao_ficha, m.autor, m.licenca,
           m.licenca_versao, m.licenca_url, m.pagina_url, m.cortada,
           m.redimensionada
    FROM especies e
    LEFT JOIN fontes fn ON fn.id = e.fonte_nome_comum_id
    LEFT JOIN especie_biomas b ON b.especie_id = e.id AND b.principal
    LEFT JOIN fontes fb ON fb.id = b.fonte_id
    LEFT JOIN midias m ON m.especie_id = e.id AND m.tipo = 'foto'
         AND m.principal AND m.especie_confirmada AND m.arquivo IS NOT NULL
    WHERE e.id = %s
"""

# Os cards escritos à mão em dados-animais.js usam ids abaixo de 1000.
PRIMEIRO_ID_DO_BANCO = 1000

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


def montar_conservacao_brasil(conexao, especie_id):
    linha = conexao.execute(SQL_CONSERVACAO_BRASIL, (especie_id,)).fetchone()
    if linha is None:
        return None
    situacao, lista, ano, fonte_nome, fonte_url = linha
    return {"situacao": situacao, "lista": lista, "ano": ano,
            "fonte": {"nome": fonte_nome, "url": fonte_url}}


def montar_card(conexao, especie_id):
    """Só traz o que o banco tem; devolve None sem nome, bioma nem foto."""
    (grupo, nome, nome_fonte, nome_url, bioma, bioma_fonte, bioma_url,
     arquivo, posicao, posicao_ficha, autor, licenca, versao, licenca_url,
     pagina_url, cortada, redimensionada) = conexao.execute(
         SQL_CARD, (especie_id,)).fetchone()
    if not nome and not bioma and not arquivo:
        return None

    card = {"id": PRIMEIRO_ID_DO_BANCO + especie_id, "grupo": grupo}
    fontes = {}
    if nome:
        card["nome"] = nome
        fontes["nome"] = {"nome": nome_fonte, "url": nome_url}
    if bioma:
        card["bioma"] = bioma
        fontes["bioma"] = {"nome": bioma_fonte, "url": bioma_url}
    if arquivo:
        card["foto"] = {
            "url": arquivo,
            "posicao": posicao,
            "posicaoFicha": posicao_ficha,
            "autor": autor,
            "licenca": f"{licenca} {versao}" if versao else licenca,
            "licencaUrl": licenca_url,
            "paginaUrl": pagina_url,
            "cortada": cortada,
            "redimensionada": redimensionada,
        }
    if fontes:
        card["fontes"] = fontes
    return card


def montar_ficha(conexao, linha):
    """O que nem toda ficha tem só entra quando existe no banco."""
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
    conservacao_brasil = montar_conservacao_brasil(conexao, especie_id)
    if conservacao_brasil:
        ficha["conservacaoBrasil"] = conservacao_brasil
    card = montar_card(conexao, especie_id)
    if card:
        ficha["card"] = card
    return ficha


def montar_site(conexao):
    """Nome científico -> ficha, só das publicadas."""
    return {linha[1]: montar_ficha(conexao, linha)
            for linha in conexao.execute(SQL_FICHAS).fetchall()}


def conteudo_do_site(fichas):
    conteudo = json.dumps(fichas, ensure_ascii=False, indent=2)
    return f"const DADOS_COLETADOS = {conteudo};\n"


def escrever_site(fichas):
    ARQUIVO_SITE.write_text(conteudo_do_site(fichas), encoding="utf-8")


def main():
    with conectar() as conexao:
        fichas = montar_site(conexao)

    escrever_site(fichas)
    print(f"{len(fichas)} fichas em {ARQUIVO_SITE.name}")


if __name__ == "__main__":
    main()
