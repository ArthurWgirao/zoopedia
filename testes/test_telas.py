"""Cards e fichas no Chromium, em uma cópia do site com dados de teste."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

from testes.apoio import (LISTA_1704, NOME, RAIZ, copiar_site, criar_foto,
                          ler_site)

FONTE = {"nome": "Fonte de teste", "url": "https://example.org/fonte"}
DADOS_DO_SITE = RAIZ / "frontend" / "js" / "dados-coletados.js"
TELAS = ({"width": 1280, "height": 900}, {"width": 390, "height": 844})


def brasil(situacao):
    return {"situacao": situacao, "lista": "Portaria MMA nº 1.704/2026",
            "ano": 2026, "fonte": {"nome": "Lista de teste",
                                   "url": LISTA_1704}}


def animal_novo():
    return {
        "conferidaEm": "2026-12-31",
        "conservacao": {"categoria": "VU", "ano": None, "fonte": FONTE},
        "tipoAlimentacao": None,
        "locais": [],
        "textos": {"peso": {"texto": "Peso de teste.", "fonte": FONTE}},
        "conservacaoBrasil": brasil("CR (PE)"),
        "card": {
            "id": 1999,
            "grupo": "mamiferos",
            "nome": "Animal Teste",
            "bioma": "savana",
            "foto": {
                "url": "img/animais/animal-teste.jpg",
                "posicao": "50% 50%",
                "posicaoFicha": "50% 30%",
                "autor": "Autor de Teste",
                "licenca": "CC BY-NC 4.0",
                "licencaUrl":
                    "https://creativecommons.org/licenses/by-nc/4.0/",
                "paginaUrl": "https://example.org/pagina-da-foto",
                "cortada": True,
                "redimensionada": True,
            },
            "fontes": {"nome": FONTE, "bioma": FONTE},
        },
    }


class Telas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.navegador = playwright.chromium.launch()
        cls.addClassCleanup(cls.navegador.close)

    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.site = Path(temporaria.name) / "site"
        copiar_site(self.site)
        self.erros = []
        self.total = len(ler_site(DADOS_DO_SITE))

    def gravar(self, dados):
        (self.site / "js" / "dados-coletados.js").write_text(
            f"const DADOS_COLETADOS = {json.dumps(dados)};\n",
            encoding="utf-8")

    def abrir_site(self, tela=TELAS[0]):
        """Com menos movimento, a ficha abre e fecha sem girar."""
        contexto = self.navegador.new_context(
            viewport=tela, reduced_motion="reduce")
        self.addCleanup(contexto.close)
        pagina = contexto.new_page()
        pagina.on("pageerror", lambda erro: self.erros.append(str(erro)))
        pagina.on("console", lambda aviso: self.erros.append(aviso.text)
                  if aviso.type == "error" else None)
        pagina.goto((self.site / "index.html").as_uri())
        return pagina

    def abrir_ficha(self, pagina, nome):
        pagina.get_by_role("button", name=f"Abrir ficha de {nome}",
                           exact=True).click()
        return pagina.locator(".ficha")

    def fechar(self, pagina):
        pagina.keyboard.press("Escape")
        pagina.wait_for_function("!document.querySelector('.ficha').open")

    def test_todas_as_fichas_abrem_e_fecham(self):
        for tela in TELAS:
            with self.subTest(largura=tela["width"]):
                pagina = self.abrir_site(tela)
                nomes = pagina.locator(".card .nome").all_inner_texts()
                self.assertEqual(len(nomes), self.total)
                for nome in nomes:
                    ficha = self.abrir_ficha(pagina, nome)
                    self.assertTrue(ficha.locator(".ficha-foto img")
                                    .evaluate("img => img.decode().then("
                                              "() => img.naturalWidth > 0)"))
                    self.assertIn("CC", ficha.locator(
                        ".ficha-credito-foto").inner_text())
                    self.assertTrue(ficha.locator(
                        ".ficha-conferida").is_visible())
                    self.assertTrue(ficha.evaluate(
                        "f => f.scrollWidth <= f.clientWidth"), nome)
                    self.fechar(pagina)
        self.assertEqual(self.erros, [])

    def test_sem_o_campo_o_bloco_do_brasil_nao_aparece(self):
        dados = ler_site(DADOS_DO_SITE)
        for ficha in dados.values():
            ficha.pop("conservacaoBrasil", None)
        self.gravar(dados)
        pagina = self.abrir_site()
        ficha = self.abrir_ficha(pagina, "Orca")
        self.assertTrue(ficha.locator(
            '[data-campo="conservacao-brasil"]').is_hidden())
        self.assertNotIn("conservação no Brasil",
                         ficha.locator(".ficha-rodape").inner_text())

    def test_nao_consta_na_lista_do_brasil(self):
        dados = ler_site(DADOS_DO_SITE)
        dados["Orcinus orca"].pop("conservacaoBrasil", None)
        self.gravar(dados)
        contagem = '[data-filtro="conservacao"] .contagem'
        sem_campo = self.abrir_site().locator(contagem).all_inner_texts()

        dados["Orcinus orca"]["conservacaoBrasil"] = brasil("nao_consta")
        self.gravar(dados)
        for tela in TELAS:
            with self.subTest(largura=tela["width"]):
                pagina = self.abrir_site(tela)
                ficha = self.abrir_ficha(pagina, "Orca")
                bloco = ficha.locator('[data-campo="conservacao-brasil"]')
                self.assertEqual(bloco.inner_text().split("\n"), [
                    "Conservação no Brasil",
                    "Não consta na lista oficial de espécies ameaçadas",
                    "Lista de 2026: Portaria MMA nº 1.704/2026",
                    "Não é o mesmo que pouco preocupante"])
                self.assertIn("(conservação no Brasil)", ficha.locator(
                    ".ficha-conferida").inner_text())
                self.assertEqual(ficha.get_by_role(
                    "link", name="Lista de teste").get_attribute("href"),
                    LISTA_1704)
                self.assertIn("Dados insuficientes", ficha.locator(
                    '[data-campo="conservacao"]').inner_text())
                self.assertTrue(ficha.locator(".escala-iucn").is_hidden())
        pagina = self.abrir_site()
        self.assertEqual(pagina.locator(contagem).all_inner_texts(),
                         sem_campo)
        self.assertEqual(self.erros, [])

    def test_animal_que_so_esta_no_banco_vira_card(self):
        criar_foto(self.site / "img" / "animais" / "animal-teste.jpg",
                   (1200, 1600))
        dados = ler_site(DADOS_DO_SITE)
        dados[NOME] = animal_novo()
        self.gravar(dados)
        pagina = self.abrir_site()
        self.assertEqual(pagina.locator(".card").count(),
                         self.total + 1)
        card = pagina.locator('.card[data-id="1999"]')
        self.assertEqual(card.locator(".card-info").inner_text(),
                         "Mamíferos · Savana")

        ficha = self.abrir_ficha(pagina, "Animal Teste")
        self.assertEqual(ficha.locator(".ficha-foto img").evaluate(
            "img => img.decode().then("
            "() => [img.naturalWidth, img.naturalHeight])"), [1200, 1600])
        self.assertIn("Criticamente em perigo (possivelmente extinta)",
                      ficha.locator(
                          '[data-campo="conservacao-brasil"]').inner_text())
        self.assertNotIn("pouco preocupante", ficha.inner_text().lower())
        self.assertEqual(
            ficha.locator(".ficha-credito-foto").inner_text(),
            "Foto: Autor de Teste, CC BY-NC 4.0, cortada e redimensionada")
        self.assertRegex(
            ficha.locator(".ficha-conferida").inner_text(),
            re.escape("Fonte de teste (nome comum, bioma, peso, "
                      "conservação)"))
        self.fechar(pagina)
        self.assertEqual(self.erros, [])

    def test_credito_diz_o_que_mudou_na_foto(self):
        casos = (((True, True), ", cortada e redimensionada"),
                 ((False, True), ", redimensionada"),
                 ((True, False), ", cortada"), ((False, False), ""))
        for (cortada, redimensionada), fim in casos:
            with self.subTest(fim=fim):
                dados = ler_site(DADOS_DO_SITE)
                card = animal_novo()["card"]
                card["foto"] |= {"url": "img/animais/harpia.jpg",
                                 "cortada": cortada,
                                 "redimensionada": redimensionada}
                dados["Harpia harpyja"]["card"] = card
                self.gravar(dados)
                ficha = self.abrir_ficha(self.abrir_site(), "Animal Teste")
                self.assertEqual(
                    ficha.locator(".ficha-credito-foto").inner_text(),
                    "Foto: Autor de Teste, CC BY-NC 4.0" + fim)

    def test_sem_nome_bioma_ou_foto_nao_vira_card(self):
        for parte in ("nome", "bioma", "foto"):
            with self.subTest(parte=parte):
                dados = ler_site(DADOS_DO_SITE)
                dados[NOME] = animal_novo()
                del dados[NOME]["card"][parte]
                self.gravar(dados)
                self.assertEqual(
                    self.abrir_site().locator(".card").count(), self.total)

    def test_card_do_banco_vale_sobre_o_escrito(self):
        dados = ler_site(DADOS_DO_SITE)
        card = animal_novo()["card"]
        card["foto"]["url"] = "img/animais/alce.jpg"
        dados["Orcinus orca"]["card"] = card
        self.gravar(dados)
        pagina = self.abrir_site()
        orca = pagina.locator('.card[data-id="112"]')
        self.assertEqual(orca.locator(".nome").inner_text(), "Animal Teste")
        self.assertEqual(orca.locator("img").get_attribute("src"),
                         "img/animais/alce.jpg")
        self.assertEqual(pagina.locator(".card").count(), self.total)


if __name__ == "__main__":
    unittest.main()
