"""Publica no banco e no site a ficha aprovada de um animal.

Recebe a pasta do animal em coleta/dados/rascunhos, mostra tudo o que muda e
só publica depois do "sim". Para ver sem publicar, responda outra coisa.
"""
import argparse
import hashlib
import json
import re
import shutil
import tempfile
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps

from coleta import ficha_json, gerar_dados_site, gravar_especies
from coleta.aprovar_fichas import (SQL_APROVAR, SQL_FICHA, descrever,
                                   descrever_card, mostrar)
from coleta.banco import conectar
from coleta.fontes import garantir_fonte
from coleta.gerar_dados_site import (PASTA_SITE, conteudo_do_site,
                                     escrever_site, montar_ficha, montar_site)
from coleta.gravar_filtros import (SQL_ALIMENTACAO, SQL_CONSERVACAO,
                                   SQL_LOCAL)
from coleta.gravar_populacoes import SQL_GRAVAR as SQL_POPULACAO
from coleta.gravar_textos import SQL_GRAVAR as SQL_TEXTO

SQL_ESPECIE = "SELECT id, grupo FROM especies WHERE nome_cientifico = %s"
SQL_CRIAR_FICHA = """
    INSERT INTO fichas (especie_id) VALUES (%s)
    ON CONFLICT (especie_id) DO NOTHING
"""
SQL_TRAVAR_FICHA = "SELECT id FROM fichas WHERE especie_id = %s FOR UPDATE"
SQL_DONOS_DA_FOTO = """
    SELECT e.nome_cientifico
    FROM midias m JOIN especies e ON e.id = m.especie_id
    WHERE m.arquivo = %s
"""
SQL_OUTROS_BIOMAS = """
    SELECT b.bioma, f.nome, f.url
    FROM especie_biomas b JOIN fontes f ON f.id = b.fonte_id
    WHERE b.especie_id = %s AND NOT b.principal
    ORDER BY b.bioma
"""
SQL_FOTO_ORIGINAL = """
    SELECT m.url, f.nome, f.url
    FROM midias m JOIN fontes f ON f.id = m.fonte_id
    WHERE m.especie_id = %s AND m.tipo = 'foto' AND m.principal
"""

# Regiões escritas à mão e vídeos não vêm do ficha.json e ficam como estão.
SQL_LIMPAR_DA_ESPECIE = (
    "DELETE FROM conservacao WHERE especie_id = %s",
    "DELETE FROM conservacao_brasil WHERE especie_id = %s",
    "DELETE FROM especie_biomas WHERE especie_id = %s",
    "DELETE FROM locais WHERE especie_id = %s AND regiao IS NULL",
    "DELETE FROM midias WHERE especie_id = %s AND tipo = 'foto'",
)
SQL_LIMPAR_DA_FICHA = (
    "DELETE FROM informacoes WHERE ficha_id = %s",
    "DELETE FROM populacoes WHERE ficha_id = %s",
)
SQL_NOME_COMUM = """
    UPDATE especies SET nome_comum = %s, fonte_nome_comum_id = %s
    WHERE id = %s
"""
SQL_BIOMA = """
    INSERT INTO especie_biomas (especie_id, bioma, principal, fonte_id)
    VALUES (%s, %s, %s, %s)
"""
SQL_CONSERVACAO_BRASIL = """
    INSERT INTO conservacao_brasil
        (especie_id, situacao, lista, ano_lista, fonte_id)
    VALUES (%s, %s, %s, %s, %s)
"""
SQL_FOTO = """
    INSERT INTO midias
        (especie_id, tipo, url, pagina_url, autor, licenca, licenca_versao,
         licenca_url, arquivo, cortada, redimensionada, posicao,
         posicao_ficha, especie_confirmada, principal, fonte_id)
    VALUES
        (%(especie_id)s, 'foto', %(url)s, %(pagina_url)s, %(autor)s,
         %(licenca)s, %(licenca_versao)s, %(licenca_url)s, %(arquivo)s,
         %(cortada)s, %(redimensionada)s, %(posicao)s, %(posicao_ficha)s,
         true, true, %(fonte_id)s)
"""


# Os cards de dados-animais.js são de antes de nome e bioma terem fonte.
CARD_ESCRITO = {"nome": "card escrito à mão, sem fonte",
                "url": "js/dados-animais.js"}


def parar(motivo):
    raise SystemExit(f"{motivo}. Nada foi publicado.")


def ler_cards_escritos():
    """Nome científico -> card de dados-animais.js.

    O arquivo é uma lista em JavaScript: com aspas nas chaves e sem a vírgula
    final de cada bloco, vira JSON.
    """
    texto = (PASTA_SITE / "js" / "dados-animais.js").read_text(
        encoding="utf-8")
    lista = texto[texto.index("["):texto.rindex("]") + 1]
    lista = re.sub(r"^(\s*)(\w+):", r'\1"\2":', lista, flags=re.MULTILINE)
    lista = re.sub(r",(\s*[}\]])", r"\1", lista)
    return {card["nomeCientifico"]: card for card in json.loads(lista)}


def exigir_card(nome, dados):
    """Sem card em dados-animais.js, nome, bioma e foto só vêm da ficha."""
    faltam = [parte for parte in ("nome_comum", "biomas", "foto")
              if dados[parte] is None]
    if faltam:
        parar(f"{nome}: animal novo precisa de {', '.join(faltam)}")


def nome_do_arquivo(nome_comum):
    """Devolve img/animais/<nome sem acento, com hífens>.jpg."""
    sem_acento = unicodedata.normalize("NFD", nome_comum).encode(
        "ascii", "ignore").decode().lower()
    nome = re.sub(r"[^a-z0-9]+", "-", sem_acento).strip("-")
    return f"img/animais/{nome}.jpg"


def cortar_foto(origem, corte, destino):
    """Corta e reduz para 1200 x 1600. Nunca amplia."""
    if not origem.exists():
        parar(f"{origem}: a foto não existe")
    with Image.open(origem) as original:
        imagem = ImageOps.exif_transpose(original)
    if imagem.mode != "RGB":
        parar(f"{origem.name}: a foto está em {imagem.mode}, e não em RGB")

    direita = corte["esquerda"] + corte["largura"]
    base = corte["topo"] + corte["altura"]
    if direita > imagem.width or base > imagem.height:
        parar(f"{origem.name}: o corte vai até {direita} x {base}, e a foto "
              f"tem {imagem.width} x {imagem.height}")

    recorte = imagem.crop((corte["esquerda"], corte["topo"], direita, base))
    tamanho = (ficha_json.LARGURA_FOTO, ficha_json.ALTURA_FOTO)
    ImageOps.fit(recorte, tamanho, Image.Resampling.LANCZOS).save(
        destino, "JPEG", quality=88, optimize=True, progressive=True,
        icc_profile=imagem.info.get("icc_profile"))


def foi_reduzida(foto):
    """Compara a foto inteira do site com o tamanho do original."""
    largura, altura = foto["tamanho_original"]
    with Image.open(PASTA_SITE / foto["arquivo"]) as imagem:
        no_site = imagem.size
    if abs(no_site[0] / no_site[1] / (largura / altura) - 1) > 0.01:
        parar(f"{foto['arquivo']}: tem {no_site[0]} x {no_site[1]}, e o "
              f"original, {largura} x {altura}. Com outra proporção, a foto "
              "foi cortada, mas a ficha diz que não")
    return no_site != (largura, altura)


def preparar_foto(dados, pasta_temporaria):
    """Completa o nome do arquivo e devolve a foto cortada, se houver corte."""
    foto = dados["foto"]
    if foto is None:
        return None
    if foto["corte"] is None:
        if not (PASTA_SITE / foto["arquivo"]).exists():
            parar(f"{foto['arquivo']}: não está no site")
        # As fotos cortadas que já estão no site foram todas reduzidas.
        foto["redimensionada"] = foto["cortada"] or foi_reduzida(foto)
        return None

    if dados["nome_comum"] is None:
        parar("A foto nova precisa do nome comum, que dá o nome ao arquivo")
    foto["arquivo"] = nome_do_arquivo(dados["nome_comum"]["valor"])
    cortada = pasta_temporaria / Path(foto["arquivo"]).name
    cortar_foto(foto["origem"], foto["corte"], cortada)
    foto["redimensionada"] = (
        foto["corte"]["largura"] > ficha_json.LARGURA_FOTO
        and foto["corte"]["altura"] > ficha_json.ALTURA_FOTO)
    return cortada


def conferir_dono_da_foto(conexao, nome, foto, escritos):
    """Dois animais com o mesmo arquivo trocariam a foto um do outro."""
    if foto is None:
        return
    donos = {dono for dono, card in escritos.items()
             if card["foto"]["url"] == foto["arquivo"]}
    donos |= {linha[0] for linha in conexao.execute(
        SQL_DONOS_DA_FOTO, (foto["arquivo"],))}
    if donos - {nome}:
        parar(f"{foto['arquivo']} já é a foto de "
              f"{', '.join(sorted(donos - {nome}))}")


def id_da_fonte(conexao, campo):
    return garantir_fonte(conexao, **campo["fonte"])


def garantir_especie(conexao, dados):
    """Devolve (id, se foi criada). A taxonomia da que existe não muda."""
    nome = dados["nome_cientifico"]["valor"]
    grupo = dados["grupo"]["valor"]
    linha = conexao.execute(SQL_ESPECIE, (nome,)).fetchone()
    criada = linha is None
    if criada:
        situacao, nota = gravar_especies.gravar(conexao, {
            "nome_cientifico": nome,
            "autoria": dados["autoria"] and dados["autoria"]["valor"],
            "grupo": grupo,
            "col_id": dados["col_id"],
            "gbif_id": dados["gbif_id"] and dados["gbif_id"]["valor"],
            "fonte_taxonomia_id": id_da_fonte(
                conexao, dados["nome_cientifico"]),
        })
        if situacao == "pulada":
            parar(f"{nome}: {nota}")
        linha = conexao.execute(SQL_ESPECIE, (nome,)).fetchone()

    especie_id, grupo_no_banco = linha
    if grupo_no_banco != grupo:
        parar(f"{nome}: o grupo é {grupo} na ficha e {grupo_no_banco} no "
              "banco")
    return especie_id, criada


def garantir_ficha(conexao, especie_id):
    """Devolve o id da ficha, travada até o fim da transação."""
    conexao.execute(SQL_CRIAR_FICHA, (especie_id,))
    return conexao.execute(SQL_TRAVAR_FICHA, (especie_id,)).fetchone()[0]


def gravar_dados_da_especie(conexao, especie_id, dados):
    nome = dados["nome_comum"]
    conexao.execute(SQL_NOME_COMUM, (
        nome and nome["valor"], nome and id_da_fonte(conexao, nome),
        especie_id))

    dieta = dados["dieta"]
    conexao.execute(SQL_ALIMENTACAO, (
        dieta and dieta["valor"], dieta and dieta["percentual_animal"],
        dieta and id_da_fonte(conexao, dieta), especie_id))

    biomas = dados["biomas"]
    for posicao, bioma in enumerate(biomas["valor"] if biomas else []):
        conexao.execute(SQL_BIOMA, (
            especie_id, bioma, posicao == 0, id_da_fonte(conexao, biomas)))

    conservacao, ano = dados["conservacao"], dados["ano_avaliacao"]
    if conservacao:
        conexao.execute(SQL_CONSERVACAO, (
            especie_id, conservacao["valor"],
            id_da_fonte(conexao, conservacao),
            ano and ano["valor"], ano and id_da_fonte(conexao, ano)))

    brasil = dados["conservacao_brasil"]
    if brasil:
        conexao.execute(SQL_CONSERVACAO_BRASIL, (
            especie_id, brasil["situacao"], brasil["lista"], brasil["ano"],
            id_da_fonte(conexao, brasil)))

    for local in dados["locais"]:
        conexao.execute(SQL_LOCAL, (
            especie_id, local["continente"], local["pais"],
            local["presenca"], id_da_fonte(conexao, local)))

    foto = dados["foto"]
    if foto:
        conexao.execute(SQL_FOTO, {
            **{chave: foto[chave] for chave in (
                "url", "pagina_url", "autor", "licenca", "licenca_versao",
                "licenca_url", "arquivo", "cortada",
                "redimensionada", "posicao", "posicao_ficha")},
            "especie_id": especie_id,
            "fonte_id": id_da_fonte(conexao, foto)})


def gravar_textos_da_ficha(conexao, ficha_id, dados):
    for campo, texto in dados["textos"].items():
        conexao.execute(SQL_TEXTO, (
            ficha_id, campo, texto["valor"], id_da_fonte(conexao, texto)))
    for linha in dados["populacoes"]:
        conexao.execute(SQL_POPULACAO, (
            ficha_id, linha["nome"], linha["campo"], linha["ordem"],
            linha["texto"], id_da_fonte(conexao, linha)))


def substituir(conexao, especie_id, ficha_id, dados):
    """Troca os dados da espécie pelos da ficha, sem tocar nas outras."""
    for sql in SQL_LIMPAR_DA_ESPECIE:
        conexao.execute(sql, (especie_id,))
    for sql in SQL_LIMPAR_DA_FICHA:
        conexao.execute(sql, (ficha_id,))
    gravar_dados_da_especie(conexao, especie_id, dados)
    gravar_textos_da_ficha(conexao, ficha_id, dados)


def ler_valores(conexao, especie_id):
    """Assunto -> (valor, fonte), com o que o site ainda não mostra."""
    ficha = montar_ficha(
        conexao, conexao.execute(SQL_FICHA, (especie_id,)).fetchone())
    valores = {assunto: (valor, fonte)
               for assunto, valor, fonte in descrever(ficha)}
    for bioma, nome, url in conexao.execute(
            SQL_OUTROS_BIOMAS, (especie_id,)):
        valores[f"outro bioma, {bioma}"] = ("sim", {"nome": nome, "url": url})
    for original, nome, url in conexao.execute(
            SQL_FOTO_ORIGINAL, (especie_id,)):
        valores["foto original"] = (original, {"nome": nome, "url": url})
    return valores


def juntar_card_escrito(antes, depois, card):
    """Onde o banco não tem o dado, o que está no ar é o card escrito."""
    if card is None:
        return
    fontes = {"nome": CARD_ESCRITO, "bioma": CARD_ESCRITO}
    for assunto, valor, fonte in descrever_card({**card, "fontes": fontes}):
        antes.setdefault(assunto, (valor, fonte))
        depois.setdefault(assunto, (valor, fonte))


def comparar(antes, depois):
    """Devolve os assuntos (novos, mudados, removidos)."""
    return ([assunto for assunto in depois if assunto not in antes],
            [assunto for assunto in depois
             if assunto in antes and antes[assunto] != depois[assunto]],
            [assunto for assunto in antes if assunto not in depois])


def ordem_das_populacoes(ficha):
    grupos = ficha.get("populacoes", {}).get("grupos", [])
    return [grupo["nome"] for grupo in grupos]


def juntar_ordem(antes, depois, ficha_antes, ficha_depois):
    """Trocar só a ordem dos grupos muda o site e precisa aparecer."""
    ordem_antes = ordem_das_populacoes(ficha_antes)
    ordem_depois = ordem_das_populacoes(ficha_depois)
    if (ordem_antes != ordem_depois
            and sorted(ordem_antes) == sorted(ordem_depois)):
        antes["ordem das populações"] = ("; ".join(ordem_antes), None)
        depois["ordem das populações"] = ("; ".join(ordem_depois), None)


def resumo_do_arquivo(caminho):
    conteudo = caminho.read_bytes()
    return (f"{len(conteudo) // 1024} KB, SHA-256 "
            f"{hashlib.sha256(conteudo).hexdigest()[:12]}")


def juntar_arquivo_da_foto(antes, depois, foto, cortada):
    """Um corte novo pode mudar só a imagem, com o mesmo nome de arquivo."""
    if cortada is None:
        return
    assunto = f"arquivo {foto['arquivo']}"
    destino = PASTA_SITE / foto["arquivo"]
    if destino.exists():
        antes[assunto] = (resumo_do_arquivo(destino), None)
    depois[assunto] = (resumo_do_arquivo(cortada), None)


def mostrar_mudancas(antes, depois, mudancas):
    def escrever(valor_e_fonte):
        valor, fonte = valor_e_fonte
        return f"{valor} [{fonte['nome']}, {fonte['url']}]" if fonte else valor

    novos, mudados, removidos = mudancas
    for assunto in novos:
        print(f"  NOVO     {assunto}: {escrever(depois[assunto])}")
    for assunto in mudados:
        print(f"  MUDOU    {assunto}")
        print(f"           de:   {escrever(antes[assunto])}")
        print(f"           para: {escrever(depois[assunto])}")
    for assunto in removidos:
        print(f"  REMOVIDO {assunto}: {escrever(antes[assunto])}")


def mostrar_ficha(ficha, dados, codigo, criada, valores):
    """Autoria e gbif_id só são gravados ao criar a espécie."""
    print(f"\n{dados['nome_cientifico']['valor']} (código {codigo})")
    da_especie = ["nome_cientifico", "grupo"]
    if criada:
        da_especie += ["autoria", "gbif_id"]
    mostrar((chave, dados[chave]["valor"], dados[chave]["fonte"])
            for chave in da_especie if dados[chave])
    mostrar((assunto, valor, fonte)
            for assunto, (valor, fonte) in valores.items())

    guardados = [chave for chave in ficha_json.SO_NO_ARQUIVO
                 if ficha.get(chave) and chave not in da_especie]
    if (ficha.get("alimentacao") or {}).get("principais_alimentos"):
        guardados.append("principais_alimentos")
    if guardados:
        print(f"\nFicam só no ficha.json: {', '.join(guardados)}")


def sem_data(ficha):
    return {chave: valor for chave, valor in ficha.items()
            if chave != "conferidaEm"}


def conferir_banco_e_site(fichas):
    arquivo = gerar_dados_site.ARQUIVO_SITE
    if conteudo_do_site(fichas) != arquivo.read_text(encoding="utf-8"):
        parar(f"O banco e o site divergem: {arquivo.name} não é o que o "
              "banco geraria. Rode coleta.gerar_dados_site e confira a "
              "diferença antes de importar")


def publicar(conexao, pasta, ficha, dados, cortada, escritos, remover):
    """Devolve o site novo, ou None se não há nada a publicar.

    Tudo acontece em uma transação: sair com erro desfaz o que foi gravado.
    """
    nome = dados["nome_cientifico"]["valor"]
    codigo = ficha_json.codigo_da_versao(ficha)
    por, motivo = ficha_json.conferir_aprovacao(pasta, nome, codigo)

    site_antes = montar_site(conexao)
    conferir_banco_e_site(site_antes)
    conferir_dono_da_foto(conexao, nome, dados["foto"], escritos)

    especie_id, criada = garantir_especie(conexao, dados)
    ficha_id = garantir_ficha(conexao, especie_id)
    antes = ler_valores(conexao, especie_id)
    substituir(conexao, especie_id, ficha_id, dados)
    conexao.execute(SQL_APROVAR, (por or "sem aprovação", especie_id))
    depois = ler_valores(conexao, especie_id)
    site_depois = montar_site(conexao)

    ficha_antes = site_antes.pop(nome, None)
    ficha_depois = site_depois[nome]
    if site_antes != {outra: dela for outra, dela in site_depois.items()
                      if outra != nome}:
        parar("A importação mudaria outra espécie")

    mostrar_ficha(ficha, dados, codigo, criada, depois)
    juntar_card_escrito(antes, depois, escritos.get(nome))
    juntar_ordem(antes, depois, ficha_antes or {}, ficha_depois)
    juntar_arquivo_da_foto(antes, depois, dados["foto"], cortada)
    mudancas = comparar(antes, depois)

    if ficha_antes and not any(mudancas):
        if sem_data(ficha_antes) != sem_data(ficha_depois):
            parar("Há uma mudança que a prévia não sabe mostrar")
        conexao.rollback()
        print("\nNada a publicar: a ficha do site já é esta.")
        return None

    print("\nMudanças:" if ficha_antes
          else "\nA ficha ainda não está no site. Mudanças no banco:")
    mostrar_mudancas(antes, depois, mudancas)

    if mudancas[2] and not remover:
        parar("\nHá dados REMOVIDOS. Se for isso mesmo, rode de novo com "
              "--remover")
    if por is None:
        parar(f"\nSem aprovação: {motivo}")
    resposta = input(f"\nAprovada por {por}. Publicar {nome}? Digite sim: ")
    if resposta.strip().lower() != "sim":
        raise SystemExit("Nada foi publicado.")
    return site_depois


def importar(pasta, remover=False):
    ficha = ficha_json.ler_json(pasta / "ficha.json")
    dados = ficha_json.montar_dados(ficha, pasta)
    nome = dados["nome_cientifico"]["valor"]
    escritos = ler_cards_escritos()
    if nome not in escritos:
        exigir_card(nome, dados)

    with tempfile.TemporaryDirectory() as temporaria:
        cortada = preparar_foto(dados, Path(temporaria))
        with conectar() as conexao:
            site = publicar(conexao, pasta, ficha, dados, cortada, escritos,
                            remover)
        if site is None:
            return
        try:
            if cortada:
                shutil.move(cortada, PASTA_SITE / dados["foto"]["arquivo"])
            escrever_site(site)
        except OSError as erro:
            raise SystemExit(
                f"{nome}: a ficha já está no banco, mas os arquivos do site "
                f"não foram todos gravados ({erro}). Resolva a causa, rode "
                "coleta.gerar_dados_site e importe este animal de novo, para "
                "a foto ir para o lugar.")

    print(f"{nome}: publicada no banco e em "
          f"{gerar_dados_site.ARQUIVO_SITE.name}.")


def main():
    argumentos = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    argumentos.add_argument("pasta", type=Path,
                            help="coleta/dados/rascunhos/<animal>")
    argumentos.add_argument("--remover", action="store_true",
                            help="aceita tirar do site o que a ficha não tem")
    opcoes = argumentos.parse_args()
    importar(opcoes.pasta, opcoes.remover)


if __name__ == "__main__":
    main()
