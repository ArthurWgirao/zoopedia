"""Cards e fichas no Chromium, em uma cópia do site com dados de teste."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import Error as ErroDoNavegador
from playwright.sync_api import sync_playwright

from coleta.ficha_json import ler_licenca
from testes.apoio import (LISTA_1704, NOME, RAIZ, copiar_site, criar_foto,
                          ler_site)

FONTE = {"nome": "Fonte de teste", "url": "https://example.org/fonte"}
DADOS_DO_SITE = RAIZ / "frontend" / "js" / "dados-coletados.js"
TELAS = ({"width": 1280, "height": 900}, {"width": 390, "height": 844})
FOTO_CARREGA = """async (caixa) => {
  const foto = caixa.querySelector("img");
  if (!foto) return false;
  return foto.decode().then(() => foto.naturalWidth > 0, () => false);
}"""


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
        contexto.set_default_timeout(5000)
        contexto.route(re.compile("^https?:"), lambda pedido: pedido.abort())
        pagina = contexto.new_page()
        pagina.on("pageerror", lambda erro: self.erros.append(str(erro)))
        pagina.on("console", lambda aviso: self.erros.append(
            f"{aviso.text} ({aviso.location['url']})")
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

    def ler_credito(self, ficha, id_do_card):
        """Sem crédito na tela, usa os dados, para dizer o que falta."""
        credito = ficha.locator(".ficha-credito-foto")
        if credito.is_visible():
            return [], credito.locator("a").evaluate_all(
                "links => links.map(link => [link.textContent, link.href])")
        foto = ficha.page.evaluate(
            "id => ANIMAIS.find((animal) => animal.id === id).foto ?? {}",
            int(id_do_card))
        return ["o crédito da foto não aparece"], [
            [foto.get("autor") or "", foto.get("paginaUrl") or ""],
            [foto.get("licenca") or "", foto.get("licencaUrl") or ""]]

    def conferir_credito(self, ficha, id_do_card):
        problemas, links = self.ler_credito(ficha, id_do_card)
        if len(links) != 2:
            return ["o crédito não tem os links do autor e da licença"]

        (autor, pagina_da_foto), (licenca, licenca_url) = links
        if not autor.strip():
            problemas.append("a foto não tem autor")
        if not re.match(r"https://(?!creativecommons\.org/)[^/]+/.",
                        pagina_da_foto):
            problemas.append("não há link para a página original da foto: "
                             f"{pagina_da_foto or 'vazio'}")
        try:
            ler_licenca({"licenca": licenca, "licenca_url": licenca_url})
        except SystemExit as recusa:
            problemas.append(str(recusa).removesuffix(". Nada foi gravado."))
        return problemas

    def conferir_ficha_aberta(self, ficha, id_do_card, nome):
        problemas = []
        if ficha.locator("#ficha-nome").inner_text() != nome:
            problemas.append("a ficha aberta é de outro animal")
        if not ficha.locator(".ficha-foto").evaluate(FOTO_CARREGA):
            problemas.append("a foto não carrega na ficha")
        problemas += self.conferir_credito(ficha, id_do_card)
        if ficha.locator(".ficha-conferida").is_hidden():
            problemas.append("a ficha não mostra as fontes")
        if not ficha.evaluate("f => f.scrollWidth <= f.clientWidth"):
            problemas.append("a ficha passa da largura da tela")
        return problemas

    def conferir_animal(self, pagina, id_do_card, nome):
        """Devolve o que falta no animal e deixa a página pronta."""
        self.erros.clear()
        card = pagina.locator(f'.card[data-id="{id_do_card}"]')
        ficha = pagina.locator(".ficha")
        problemas = []
        travou = True
        try:
            if not card.locator(".card-foto").evaluate(FOTO_CARREGA):
                problemas.append("a foto não carrega no card")
            card.locator(".card-abrir").click()
            if ficha.evaluate("f => f.open"):
                problemas += self.conferir_ficha_aberta(
                    ficha, id_do_card, nome)
                self.fechar(pagina)
                travou = False
            else:
                problemas.append("a ficha não abre")
        except ErroDoNavegador as erro:
            problemas.append(f"o navegador parou: {erro.message}")
        problemas += [f"erro no console: {erro}" for erro in self.erros]
        if travou:
            pagina.reload()
        return problemas

    def listar_animais(self, pagina):
        return pagina.locator(".card").evaluate_all("""cards => cards.map(
            card => [card.dataset.id, card.querySelector(".nome").textContent,
                     card.querySelector(".nome-cientifico").textContent])""")

    def test_cada_animal_abre_com_foto_e_credito(self):
        for tela in TELAS:
            largura = tela["width"]
            self.erros.clear()
            pagina = self.abrir_site(tela)
            animais = self.listar_animais(pagina)
            com_card = {cientifico for _, _, cientifico in animais}
            with self.subTest(animal="página inicial", largura=largura):
                problemas = self.erros + [
                    f"ficha publicada sem card: {cientifico}"
                    for cientifico in ler_site(DADOS_DO_SITE)
                    if cientifico not in com_card]
                if problemas:
                    self.fail("; ".join(problemas))
            for id_do_card, nome, cientifico in animais:
                with self.subTest(animal=nome or cientifico, largura=largura):
                    problemas = self.conferir_animal(pagina, id_do_card, nome)
                    if problemas:
                        self.fail("; ".join(problemas))

    def test_a_conferencia_acusa_cada_problema(self):
        """Um animal fictício por defeito, todos na mesma página."""
        by = "https://creativecommons.org/licenses/"
        defeitos = {
            "sem autor": ({"autor": ""}, "não tem autor"),
            "autor em branco": ({"autor": " "}, "não tem autor"),
            "licença ND": ({"licenca": "CC BY-ND 4.0",
                            "licencaUrl": by + "by-nd/4.0/"},
                           "CC BY-ND 4.0 não é aceita"),
            "domínio público": ({"licenca": "Public domain"},
                                "Public domain não é aceita"),
            "licença sem versão": ({"licenca": "CC BY-NC"},
                                   "falta a versão"),
            "link de outra licença": ({"licencaUrl": by + "by-nc-nd/4.0/"},
                                      "não é o da licença"),
            "página trocada": ({"paginaUrl": by + "by-nc/4.0/"},
                               "página original"),
            "foto que não existe": ({"url": "img/animais/falta.jpg"},
                                    "a foto não carrega no card; "
                                    "a foto não carrega na ficha"),
            "erro ao abrir": ({}, "a ficha não abre; erro no console"),
            "sem fontes": ({}, "não mostra as fontes"),
            "texto largo": ({}, "passa da largura da tela"),
            "nenhum": ({}, ""),
        }
        fora_da_foto = {
            "erro ao abrir": {"populacoes": {"grupos": 1}},
            "sem fontes": {"conferidaEm": None},
            "texto largo": {"textos": {
                "peso": {"texto": "x" * 500, "fonte": FONTE}}},
        }
        criar_foto(self.site / "img" / "animais" / "animal-teste.jpg",
                   (1200, 1600))
        dados = {}
        for defeito, (troca, _) in defeitos.items():
            animal = animal_novo() | fora_da_foto.get(defeito, {})
            animal["card"] |= {"id": 2000 + len(dados), "nome": defeito}
            animal["card"]["foto"] |= troca
            dados[f"{NOME} {defeito}"] = animal
        self.gravar(dados)

        pagina = self.abrir_site()
        for id_do_card, nome, _ in self.listar_animais(pagina):
            if nome not in defeitos:
                continue
            with self.subTest(defeito=nome):
                problemas = "; ".join(
                    self.conferir_animal(pagina, id_do_card, nome))
                esperado = defeitos.pop(nome)[1]
                if esperado:
                    self.assertIn(esperado, problemas)
                else:
                    self.assertEqual(problemas, "")
        self.assertEqual(defeitos, {})
        self.assertIn("a ficha aberta é de outro animal",
                      self.conferir_animal(pagina, id_do_card, "Outro nome"))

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
