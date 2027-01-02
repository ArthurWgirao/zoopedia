"""Importação de ponta a ponta, só no banco de ensaio.

POSTGRES_DB=zoopedia_ensaio .venv/bin/python -m unittest \
    testes.test_importar_no_banco

O site e as aprovações são cópias em pasta temporária. Em qualquer outro
banco os testes não rodam.
"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

from coleta import (ficha_json, gerar_dados_site, gravar_populacoes,
                    gravar_textos, importar_ficha)
from coleta.banco import conectar
from coleta.config import PARAMETROS_BANCO
from testes.apoio import (NOME, campo, criar_foto, copiar_site,
                          ficha_de_teste, ler_site, salvar_ficha)

BANCO_DE_ENSAIO = "zoopedia_ensaio"


@unittest.skipUnless(PARAMETROS_BANCO["dbname"] == BANCO_DE_ENSAIO,
                     f"só roda com POSTGRES_DB={BANCO_DE_ENSAIO}")
class Importacao(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        raiz = Path(temporaria.name)
        self.site = raiz / "site"
        copiar_site(self.site)
        self.arquivo_site = self.site / "js" / "dados-coletados.js"
        self.foto = self.site / "img" / "animais" / "animal-teste.jpg"
        self.pasta = raiz / "rascunhos" / "animal-teste"
        self.registro = raiz / "aprovacoes.md"
        self.registro.write_text("", encoding="utf-8")
        self.trocar(importar_ficha, "PASTA_SITE", self.site)
        self.trocar(gerar_dados_site, "ARQUIVO_SITE", self.arquivo_site)
        self.trocar(ficha_json, "ARQUIVO_APROVACOES", self.registro)
        self.trocar(ficha_json, "PASTA_RASCUNHOS", self.pasta.parent)

        self.apagar_animal_teste()
        self.addCleanup(self.apagar_animal_teste)
        with conectar() as conexao:
            gerar_dados_site.escrever_site(
                gerar_dados_site.montar_site(conexao))
        self.ficha = ficha_de_teste()
        salvar_ficha(self.pasta, self.ficha)
        criar_foto(self.pasta / "teste.jpg")

    def trocar(self, objeto, nome, valor):
        troca = mock.patch.object(objeto, nome, valor)
        troca.start()
        self.addCleanup(troca.stop)

    def apagar_animal_teste(self):
        with conectar() as conexao:
            conexao.execute(
                "DELETE FROM especies WHERE nome_cientifico = %s", (NOME,))

    def aprovar(self):
        codigo = ficha_json.codigo_da_versao(self.ficha)
        self.registro.write_text(
            f"| Animal Teste (*{NOME}*) | foto | hoje | aprovado por Arthur |"
            f" | {codigo} |", encoding="utf-8")

    def importar(self, resposta="sim", remover=False):
        """Devolve o que apareceu na tela, com a mensagem de recusa."""
        salvar_ficha(self.pasta, self.ficha)
        tela = io.StringIO()
        with (mock.patch("builtins.input", return_value=resposta),
              contextlib.redirect_stdout(tela)):
            try:
                importar_ficha.importar(self.pasta, remover)
            except SystemExit as recusa:
                print(recusa)
        return tela.getvalue()

    def publicar(self):
        self.aprovar()
        self.assertIn("publicada no banco", self.importar())

    def estado(self):
        """Tudo o que a importação pode mudar."""
        with conectar() as conexao:
            fichas = gerar_dados_site.montar_site(conexao)
            tabelas = [conexao.execute(
                f"SELECT t::text FROM {tabela} t ORDER BY 1").fetchall()
                for tabela in (
                    "especies", "fichas", "informacoes", "populacoes",
                    "locais", "midias", "especie_biomas", "conservacao",
                    "conservacao_brasil", "fontes")]
        return (fichas, tabelas, self.arquivo_site.read_bytes(),
                self.foto.exists() and self.foto.read_bytes())

    def assertNadaMudou(self, antes):
        self.assertEqual(self.estado(), antes)

    def test_animal_novo_vira_card_e_ficha(self):
        outras = ler_site(self.arquivo_site)
        self.publicar()

        fichas = ler_site(self.arquivo_site)
        nova = fichas.pop(NOME)
        self.assertEqual(fichas, outras)
        self.assertEqual(nova["conservacaoBrasil"]["situacao"], "nao_consta")
        self.assertEqual(nova["conservacao"]["ano"], 2020)
        self.assertEqual(
            [grupo["nome"] for grupo in nova["populacoes"]["grupos"]],
            ["Grupo B", "Grupo A"])
        card = nova["card"]
        self.assertGreater(card["id"], 1000)
        self.assertEqual((card["nome"], card["grupo"], card["bioma"]),
                         ("Animal Teste", "mamiferos", "savana"))
        self.assertEqual(card["foto"]["licenca"], "CC BY-NC 4.0")
        self.assertTrue(card["foto"]["cortada"])
        self.assertTrue(card["foto"]["redimensionada"])
        with Image.open(self.site / card["foto"]["url"]) as foto:
            self.assertEqual(foto.size, (1200, 1600))

    def test_sem_aprovacao_nada_muda(self):
        antes = self.estado()
        tela = self.importar()
        self.assertIn("Sem aprovação", tela)
        self.assertIn(ficha_json.codigo_da_versao(self.ficha), tela)
        self.assertNadaMudou(antes)

    def test_valor_alterado_depois_da_aprovacao(self):
        self.aprovar()
        self.ficha["textos"]["peso"]["valor"] = "Outro peso de teste."
        antes = self.estado()
        self.assertIn("Sem aprovação", self.importar())
        self.assertNadaMudou(antes)

    def test_resposta_diferente_de_sim(self):
        self.aprovar()
        antes = self.estado()
        for resposta in ("nao", "", "s"):
            with self.subTest(resposta=resposta):
                self.assertIn("Nada foi publicado", self.importar(resposta))
                self.assertNadaMudou(antes)

    def test_previa_mostra_os_valores_com_fonte(self):
        tela = self.importar("nao")
        for esperado in ("Curiosidade de teste.", "nao_consta",
                         "outro bioma, deserto", "foto original",
                         "(Autor de Teste, 1900)", "Fonte de teste",
                         "https://example.org/fonte", "NOVO     peso"):
            self.assertIn(esperado, tela)

    def test_importar_de_novo_nao_publica(self):
        self.publicar()
        antes = self.estado()
        self.assertIn("Nada a publicar", self.importar())
        self.assertNadaMudou(antes)

    def test_texto_corrigido_muda_so_esse_campo(self):
        self.publicar()
        antes = ler_site(self.arquivo_site)
        self.ficha["textos"]["peso"]["valor"] = "Peso corrigido de teste."
        self.aprovar()
        tela = self.importar()
        self.assertEqual(tela.count("  MUDOU "), 1)
        self.assertNotIn("  NOVO ", tela)
        antes[NOME]["textos"]["peso"]["texto"] = "Peso corrigido de teste."
        self.assertEqual(ler_site(self.arquivo_site), antes)

    def test_corte_novo_troca_a_imagem(self):
        self.publicar()
        imagem = self.foto.read_bytes()
        self.ficha["foto"]["corte"]["topo"] = 0
        self.aprovar()
        self.assertIn("MUDOU    arquivo img/animais/animal-teste.jpg",
                      self.importar())
        self.assertNotEqual(self.foto.read_bytes(), imagem)

    def test_remover_precisa_ser_pedido(self):
        self.publicar()
        del self.ficha["textos"]["peso"]
        self.aprovar()
        antes = self.estado()
        tela = self.importar()
        self.assertIn("REMOVIDO peso", tela)
        self.assertIn("--remover", tela)
        self.assertNadaMudou(antes)

        self.importar(remover=True)
        self.assertNotIn("peso", ler_site(self.arquivo_site)[NOME]["textos"])

    def test_banco_e_site_diferentes(self):
        self.aprovar()
        self.arquivo_site.write_text("outro conteúdo", encoding="utf-8")
        antes = self.estado()
        self.assertIn("divergem", self.importar())
        self.assertNadaMudou(antes)

    def test_foto_que_ja_e_de_outro_animal(self):
        self.ficha["nome_comum"] = campo("Orca")
        self.aprovar()
        antes = self.estado()
        self.assertIn("já é a foto de Orcinus orca", self.importar())
        self.assertNadaMudou(antes)

    def test_scripts_antigos_nao_mexem_na_ficha_importada(self):
        self.publicar()
        antes = self.estado()
        fonte = "Fonte antiga,https://example.org/a,artigo,2026-01-01"
        textos = self.pasta / "textos.csv"
        textos.write_text(
            "nome_cientifico,campo,texto,fonte_nome,fonte_url,fonte_tipo,"
            f"fonte_acessada_em\n{NOME},peso,Peso antigo.,{fonte}\n",
            encoding="utf-8")
        populacoes = self.pasta / "populacoes.csv"
        populacoes.write_text(
            "nome_cientifico,ordem,nome,campo,texto,fonte_nome,fonte_url,"
            "fonte_tipo,fonte_acessada_em\n"
            f"{NOME},0,,introducao,Texto antigo.,{fonte}\n",
            encoding="utf-8")
        self.trocar(gravar_textos, "ARQUIVO_TEXTOS", textos)
        self.trocar(gravar_populacoes, "ARQUIVO_POPULACOES", populacoes)
        with contextlib.redirect_stdout(io.StringIO()) as tela:
            gravar_textos.main()
            gravar_populacoes.main()
        self.assertEqual(tela.getvalue().count(f"[pulada] {NOME}"), 2)
        self.assertNotIn(f"Atenção: {NOME}", tela.getvalue())
        self.assertNadaMudou(antes)


if __name__ == "__main__":
    unittest.main()
