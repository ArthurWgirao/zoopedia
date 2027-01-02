"""Validação, código da versão, aprovação, foto e proteções, sem o banco."""
import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

from coleta import ficha_json, gravar_filtros, gravar_textos, importar_ficha
from testes.apoio import (NAO_CONSTA, NOME, RAIZ, campo, criar_foto,
                          ficha_de_teste, salvar_ficha)


class ComPasta(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.pasta = Path(temporaria.name)
        self.ficha = ficha_de_teste()

    def trocar(self, objeto, nome, valor):
        troca = mock.patch.object(objeto, nome, valor)
        troca.start()
        self.addCleanup(troca.stop)


class Validacao(ComPasta):
    def montar(self):
        return ficha_json.montar_dados(self.ficha, self.pasta)

    def recusa(self, motivo):
        with self.assertRaises(SystemExit) as erro:
            self.montar()
        self.assertIn(motivo, str(erro.exception))

    def test_ficha_completa_e_aceita(self):
        dados = self.montar()
        self.assertEqual(dados["nome_comum"]["valor"], "Animal Teste")
        self.assertEqual(dados["col_id"], "TESTE")
        self.assertEqual(
            [(local["continente"], local["pais"], local["presenca"])
             for local in dados["locais"]],
            [("america-do-sul", None, "atual"), (None, "BR", "incerta")])
        self.assertEqual(
            [(linha["ordem"], linha["nome"], linha["campo"])
             for linha in dados["populacoes"]],
            [(0, None, "introducao"), (1, "Grupo B", "tamanho"),
             (2, "Grupo A", "onde_vive")])

    def test_tipo_da_fonte_quando_a_ficha_nao_diz(self):
        dados = self.montar()
        self.assertEqual(dados["conservacao"]["fonte"]["tipo"], "api")
        self.assertEqual(dados["dieta"]["fonte"]["tipo"], "artigo")
        self.assertEqual(dados["biomas"]["fonte"]["tipo"],
                         "site_institucional")
        self.assertEqual(dados["conservacao_brasil"]["fonte"]["tipo"],
                         "site_institucional")

    def test_status_que_nao_pode_publicar(self):
        for status in ("rascunho", "aguardando Arthur", None):
            with self.subTest(status=status):
                self.ficha["status"] = status
                self.recusa("status")

    def test_chave_desconhecida(self):
        self.ficha["conservacao_basil"] = campo("VU")
        self.recusa("conservacao_basil")

    def test_chave_desconhecida_dentro_de_um_bloco(self):
        self.ficha["textos"]["habito"] = campo("Texto de teste.")
        self.recusa("habito")

    def test_video_e_tendencia_ainda_nao_entram(self):
        for chave in ("video", "tendencia_populacao"):
            with self.subTest(chave=chave):
                self.ficha = ficha_de_teste()
                self.ficha[chave] = campo(None)
                self.montar()
                self.ficha[chave] = campo("valor de teste")
                self.recusa(chave)

    def test_valor_sem_fonte_link_ou_data(self):
        for chave, motivo in (("fonte", "fonte"), ("link", "link"),
                              ("consultado_em", "data")):
            with self.subTest(chave=chave):
                self.ficha = ficha_de_teste()
                del self.ficha["textos"]["peso"][chave]
                self.recusa(motivo)

    def test_link_que_nao_e_da_internet(self):
        self.ficha["biomas"]["link"] = "javascript:alert(1)"
        self.recusa("link")

    def test_link_da_fonte_nao_e_de_api(self):
        for link in ("https://api.gbif.org/v1/species/1",
                     "https://api.crossref.org/works/10.1/x",
                     "https://commons.wikimedia.org/w/api.php?action=query",
                     "https://example.org/api/v1/x"):
            with self.subTest(link=link):
                self.ficha["biomas"]["link"] = link
                self.recusa("link_api")
        self.ficha["biomas"] |= {"link": "https://example.org/apiario",
                                 "link_api": "https://api.gbif.org/v1/x"}
        self.assertEqual(self.montar()["biomas"]["fonte"]["url"],
                         "https://example.org/apiario")

    def test_data_invalida(self):
        self.ficha["biomas"]["consultado_em"] = "31/12/2026"
        self.recusa("data")

    def test_nome_com_hifen(self):
        for hifen in "-\u2011":
            with self.subTest(hifen=hifen):
                self.ficha["nome_comum"]["valor"] = f"Animal{hifen}teste"
                self.recusa("hífen")

    def test_valores_fora_das_listas(self):
        trocas = {
            "grupo": "mamífero",
            "biomas": ["cerrado"],
            "conservacao_global": "PV",
            "ano_avaliacao": "2020",
        }
        for chave, valor in trocas.items():
            with self.subTest(chave=chave):
                self.ficha = ficha_de_teste()
                self.ficha[chave]["valor"] = valor
                self.recusa(chave)

    def test_ano_sem_categoria(self):
        self.ficha["conservacao_global"] = None
        self.recusa("ano_avaliacao")

    def test_pais_ainda_nao_conferido(self):
        self.ficha["onde_vive"]["paises"]["valor"][0]["codigo"] = "MX"
        self.recusa("MX")

    def test_brasil_nao_consta(self):
        brasil = self.montar()["conservacao_brasil"]
        self.assertEqual(brasil["situacao"], "nao_consta")
        self.assertEqual(brasil["lista"], "Portaria MMA nº 1.704/2026")
        self.assertEqual(brasil["ano"], 2026)

    def test_brasil_com_categoria(self):
        self.ficha["conservacao_brasil"]["valor"] = "CR (PE)"
        self.assertEqual(self.montar()["conservacao_brasil"]["situacao"],
                         "CR (PE)")

    def test_brasil_recusa_o_que_a_lista_nao_diz(self):
        for valor in ("LC", "CR (PEX)", NAO_CONSTA.capitalize()):
            with self.subTest(valor=valor):
                self.ficha["conservacao_brasil"]["valor"] = valor
                self.recusa("conservacao_brasil")

    def test_brasil_so_aceita_as_duas_listas(self):
        self.ficha["conservacao_brasil"]["link"] = "https://example.org/lista"
        self.recusa("listas oficiais")

    def test_links_das_listas_sao_os_do_guia(self):
        guia = (RAIZ / "docs" / "ficha.md").read_text(encoding="utf-8")
        for link in ficha_json.LISTAS_OFICIAIS:
            self.assertIn(link, guia)

    def test_licencas(self):
        candidata = self.ficha["foto"]["candidatas"][0]
        base = "https://creativecommons.org/"
        recusadas = (
            ("CC BY-ND 4.0", base + "licenses/by-nd/4.0/"),
            ("CC BY-NC-ND 4.0", base + "licenses/by-nc-nd/4.0/"),
            ("CC BY-NC 4.0", base + "licenses/by-nc-nd/4.0/"),
            ("CC BY 4.0", base + "licenses/by/3.0/"),
            ("CC BY", base + "licenses/by/4.0/"),
            (None, base + "licenses/by/4.0/"),
        )
        for licenca, link in recusadas:
            with self.subTest(licenca=licenca, link=link):
                candidata |= {"licenca": licenca, "licenca_url": link}
                self.recusa("licença")

        candidata |= {"licenca": "CC0",
                      "licenca_url": base + "publicdomain/zero/1.0/"}
        self.assertIsNone(self.montar()["foto"]["licenca_versao"])

    def test_corte_ruim(self):
        cortes = (((1199, 1600), "menor"), ((1200, 1599), "menor"),
                  ((1300, 1600), "3:4"), ((1200, 1700), "3:4"))
        for (largura, altura), motivo in cortes:
            with self.subTest(largura=largura, altura=altura):
                self.ficha["foto"]["corte"] |= {"largura": largura,
                                                "altura": altura}
                self.recusa(motivo)

    def test_foto_nova_ou_do_site_mas_nao_as_duas(self):
        self.ficha["foto"]["arquivo_no_site"] = "img/animais/teste.jpg"
        self.recusa("só um deles")
        del self.ficha["foto"]["corte"]
        foto = self.montar()["foto"]
        self.assertEqual((foto["posicao"], foto["posicao_ficha"]),
                         ("50% 50%", "50% 50%"))
        del self.ficha["foto"]["candidatas"][0]["largura"]
        self.recusa("largura e altura")
        del self.ficha["foto"]["arquivo_no_site"]
        self.recusa("só um deles")

    def test_foto_fora_da_pasta(self):
        foto = self.ficha["foto"]
        foto["recomendada"] = foto["candidatas"][0]["arquivo"] = "../a.jpg"
        self.recusa("pasta da ficha")

    def test_animal_novo_precisa_de_nome_bioma_e_foto(self):
        for chave in ("nome_comum", "biomas", "foto"):
            with self.subTest(chave=chave):
                self.ficha = ficha_de_teste()
                self.ficha[chave] = None
                with self.assertRaisesRegex(SystemExit, chave):
                    importar_ficha.exigir_card(NOME, self.montar())


class Versao(ComPasta):
    def setUp(self):
        super().setUp()
        self.codigo = ficha_json.codigo_da_versao(self.ficha)
        self.registro = self.pasta / "aprovacoes.md"
        self.trocar(ficha_json, "ARQUIVO_APROVACOES", self.registro)

    def registrar(self, *linhas):
        self.registro.write_text("\n".join((
            "| Animal | Foto | Data | Aprovação | Observação | Versão |",
            "|---|---|---|---|---|---|", *linhas)), encoding="utf-8")

    def linha(self, aprovacao="aprovado por Arthur", codigo=None):
        return (f"| Animal Teste (*{NOME}*) | foto | hoje | {aprovacao} | "
                f"| {codigo or self.codigo} |")

    def aprovacao(self):
        return ficha_json.conferir_aprovacao(self.pasta, NOME, self.codigo)

    def verificar(self, *vereditos):
        (self.pasta / "verificacao.md").write_text(
            "\n\n".join(f"VEREDITO: {v}" for v in vereditos),
            encoding="utf-8")

    def test_codigo_ignora_status_e_posicoes(self):
        self.ficha["status"] = "publicado"
        self.ficha["foto"] |= {"posicao_card": "10% 20%",
                               "posicao_ficha": "30% 40%"}
        self.assertEqual(ficha_json.codigo_da_versao(self.ficha), self.codigo)
        self.assertEqual(self.ficha["status"], "publicado")

    def test_codigo_nao_depende_da_ordem_das_chaves(self):
        ao_contrario = dict(reversed(self.ficha.items()))
        self.assertEqual(ficha_json.codigo_da_versao(ao_contrario),
                         self.codigo)

    def test_codigo_muda_com_qualquer_valor(self):
        self.ficha["textos"]["peso"]["valor"] += " "
        self.assertNotEqual(ficha_json.codigo_da_versao(self.ficha),
                            self.codigo)

    def test_sem_linha_ou_com_codigo_antigo(self):
        antiga = self.linha(codigo="000000000000")
        sem_codigo = (f"| Animal Teste (*{NOME}*) | foto | hoje | "
                      "aprovado por Arthur | observação |")
        for linhas in ((), (antiga,), (sem_codigo,)):
            with self.subTest(linhas=linhas):
                self.registrar(*linhas)
                self.assertIsNone(self.aprovacao()[0])

    def test_linha_de_outro_animal(self):
        self.registrar(self.linha().replace(NOME, "Outrus ficticius"))
        self.assertIsNone(self.aprovacao()[0])

    def test_aprovada_por_arthur(self):
        self.registrar(self.linha())
        self.assertEqual(self.aprovacao(), ("Arthur", None))

    def test_linha_que_nao_aprova(self):
        self.registrar(self.linha("não aprovado por Arthur"))
        self.assertIsNone(self.aprovacao()[0])

    def test_verificador_depende_do_ultimo_veredito(self):
        self.registrar(self.linha("aprovado pelo verificador"))
        self.assertIsNone(self.aprovacao()[0])
        self.verificar("APROVADO", "DEVOLVIDO")
        self.assertIsNone(self.aprovacao()[0])
        self.verificar("DEVOLVIDO", "APROVADO")
        self.assertEqual(self.aprovacao(), ("verificador-dados", None))


class Foto(ComPasta):
    def setUp(self):
        super().setUp()
        self.site = self.pasta / "site"
        (self.site / "img" / "animais").mkdir(parents=True)
        self.trocar(importar_ficha, "PASTA_SITE", self.site)

    def preparar(self):
        dados = ficha_json.montar_dados(self.ficha, self.pasta)
        return dados, importar_ficha.preparar_foto(dados, self.pasta)

    def test_nome_do_arquivo(self):
        self.assertEqual(
            importar_ficha.nome_do_arquivo("Ânimal d'água de Teste"),
            "img/animais/animal-d-agua-de-teste.jpg")

    def test_corte_sai_com_1200_por_1600(self):
        criar_foto(self.pasta / "teste.jpg")
        dados, cortada = self.preparar()
        with Image.open(cortada) as foto:
            self.assertEqual((foto.format, foto.size),
                             ("JPEG", (1200, 1600)))
            self.assertGreater(foto.getpixel((600, 100))[0], 200)
            self.assertGreater(foto.getpixel((600, 1500))[2], 200)
        self.assertEqual(dados["foto"]["arquivo"],
                         "img/animais/animal-teste.jpg")
        self.assertTrue(dados["foto"]["cortada"])
        self.assertTrue(dados["foto"]["redimensionada"])
        self.assertEqual(list((self.site / "img/animais").iterdir()), [])

    def test_corte_no_tamanho_final_nao_e_redimensionado(self):
        criar_foto(self.pasta / "teste.jpg")
        self.ficha["foto"]["corte"] |= {"largura": 1200, "altura": 1600}
        self.assertFalse(self.preparar()[0]["foto"]["redimensionada"])

    def usar_foto_do_site(self, original, cortada=False):
        criar_foto(self.site / "img/animais/teste.jpg", (1200, 1600))
        foto = self.ficha["foto"]
        foto.pop("corte", None)
        foto["arquivo_no_site"] = "img/animais/teste.jpg"
        foto["candidatas"][0] |= {"largura": original[0],
                                  "altura": original[1], "cortada": cortada}
        foto = self.preparar()[0]["foto"]
        return foto["cortada"], foto["redimensionada"]

    def test_foto_inteira_reduzida_e_redimensionada_sem_ser_cortada(self):
        self.assertEqual(self.usar_foto_do_site((3456, 4608)), (False, True))
        self.assertEqual(self.usar_foto_do_site((1200, 1600)), (False, False))
        self.assertEqual(self.usar_foto_do_site((2048, 1638), True),
                         (True, True))

    def test_foto_com_outra_proporcao_nao_pode_ser_inteira(self):
        with self.assertRaisesRegex(SystemExit, "foi cortada"):
            self.usar_foto_do_site((2048, 1638))

    def test_orientacao_da_camera_vem_antes_do_corte(self):
        girada = Image.Exif()
        girada[0x0112] = 6
        criar_foto(self.pasta / "teste.jpg", (1800, 1500), girada)
        _, cortada = self.preparar()
        with Image.open(cortada) as foto:
            self.assertEqual(foto.size, (1200, 1600))
            self.assertGreater(foto.getpixel((1100, 800))[0], 200)
            self.assertGreater(foto.getpixel((100, 800))[2], 200)

    def test_corte_que_nao_cabe_na_foto(self):
        criar_foto(self.pasta / "teste.jpg", (1300, 1800))
        with self.assertRaisesRegex(SystemExit, "o corte vai até"):
            self.preparar()

    def test_foto_que_falta(self):
        with self.assertRaisesRegex(SystemExit, "não existe"):
            self.preparar()
        del self.ficha["foto"]["corte"]
        self.ficha["foto"]["arquivo_no_site"] = "img/animais/falta.jpg"
        with self.assertRaisesRegex(SystemExit, "não está no site"):
            self.preparar()

    def test_le_todos_os_cards_escritos(self):
        self.trocar(importar_ficha, "PASTA_SITE", RAIZ / "frontend")
        cards = (RAIZ / "frontend" / "js" / "dados-animais.js").read_text(
            encoding="utf-8")
        lidos = importar_ficha.ler_cards_escritos()
        self.assertEqual(len(lidos), cards.count("nomeCientifico:"))
        self.assertEqual(lidos["Orcinus orca"]["nome"], "Orca")
        self.assertEqual(lidos["Orcinus orca"]["foto"]["url"],
                         "img/animais/orca.jpg")

    def test_falha_depois_do_banco_diz_como_recuperar(self):
        criar_foto(self.pasta / "teste.jpg")
        salvar_ficha(self.pasta, self.ficha)
        self.trocar(importar_ficha, "ler_cards_escritos", dict)
        self.trocar(importar_ficha, "conectar", mock.MagicMock())
        self.trocar(importar_ficha, "publicar", mock.Mock(return_value={}))
        self.trocar(importar_ficha.shutil, "move",
                    mock.Mock(side_effect=OSError("disco cheio")))
        escrever = mock.Mock()
        self.trocar(importar_ficha, "escrever_site", escrever)
        with self.assertRaisesRegex(
                SystemExit, "já está no banco.*disco cheio.*gerar_dados_site"):
            importar_ficha.importar(self.pasta)
        escrever.assert_not_called()


class Mudancas(unittest.TestCase):
    FONTE = {"nome": "Fonte de teste", "url": "https://example.org/"}

    def test_novo_mudou_e_removido(self):
        antes = {"peso": ("10 kg", self.FONTE), "bioma": ("taiga", None),
                 "tamanho": ("1 m", self.FONTE)}
        depois = {"peso": ("20 kg", self.FONTE), "habitos": ("x", self.FONTE),
                  "tamanho": ("1 m", self.FONTE)}
        mudancas = importar_ficha.comparar(antes, depois)
        self.assertEqual(mudancas, (["habitos"], ["peso"], ["bioma"]))

        with contextlib.redirect_stdout(io.StringIO()) as tela:
            importar_ficha.mostrar_mudancas(antes, depois, mudancas)
        for esperado in ("NOVO     habitos: x [Fonte de teste, https",
                         "MUDOU    peso", "de:   10 kg", "para: 20 kg",
                         "REMOVIDO bioma: taiga"):
            self.assertIn(esperado, tela.getvalue())

    def card(self, nome, **foto):
        return {"nome": nome, "bioma": "savana", "foto": {
            "url": "img/animais/teste.jpg", "posicao": "50% 50%",
            "posicaoFicha": "50% 50%", "autor": "Autor de Teste",
            "licenca": "CC BY 4.0", "licencaUrl": "https://example.org/l",
            "paginaUrl": "https://example.org/p", "cortada": True,
            "redimensionada": True, **foto}}

    def test_primeira_importacao_compara_com_o_card_no_ar(self):
        novo = self.card("Animal Teste", autor="Outro Autor", cortada=False)
        novo["fontes"] = {"nome": self.FONTE, "bioma": self.FONTE}
        antes = {}
        depois = {assunto: (valor, fonte) for assunto, valor, fonte
                  in importar_ficha.descrever_card(novo)}
        importar_ficha.juntar_card_escrito(
            antes, depois, self.card("Nome no Ar"))
        mudancas = importar_ficha.comparar(antes, depois)
        self.assertEqual(mudancas, ([], ["nome comum", "bioma", "foto"], []))
        with contextlib.redirect_stdout(io.StringIO()) as tela:
            importar_ficha.mostrar_mudancas(antes, depois, mudancas)
        for esperado in ("de:   Nome no Ar", "para: Animal Teste",
                         "de Autor de Teste", "de Outro Autor",
                         "cortada e redimensionada"):
            self.assertIn(esperado, tela.getvalue())

    def test_card_no_ar_que_a_ficha_nao_traz_continua(self):
        antes, depois = {}, {}
        importar_ficha.juntar_card_escrito(antes, depois, self.card("Teste"))
        self.assertEqual(importar_ficha.comparar(antes, depois),
                         ([], [], []))

    def test_troca_so_da_fonte_tambem_e_mudanca(self):
        outra = {"nome": "Outra fonte", "url": "https://example.org/"}
        self.assertEqual(
            importar_ficha.comparar({"peso": ("1 kg", self.FONTE)},
                                    {"peso": ("1 kg", outra)}),
            ([], ["peso"], []))

    def test_troca_so_da_ordem_das_populacoes(self):
        def ficha(*nomes):
            return {"populacoes": {
                "grupos": [{"nome": nome} for nome in nomes]}}

        antes, depois = {}, {}
        importar_ficha.juntar_ordem(antes, depois, ficha("A", "B"),
                                    ficha("B", "A"))
        self.assertEqual(importar_ficha.comparar(antes, depois)[1],
                         ["ordem das populações"])


class ScriptsAntigos(ComPasta):
    def setUp(self):
        super().setUp()
        salvar_ficha(self.pasta / "animal-teste", self.ficha)
        self.trocar(ficha_json, "PASTA_RASCUNHOS", self.pasta)

    def test_especies_com_ficha(self):
        self.assertEqual(ficha_json.especies_com_ficha(), {NOME})

    def test_linhas_do_csv_sao_puladas_com_aviso(self):
        linhas = [{"nome_cientifico": NOME},
                  {"nome_cientifico": "Outrus ficticius"}]
        with contextlib.redirect_stdout(io.StringIO()) as tela:
            restantes = gravar_textos.pular_com_ficha(linhas, {NOME})
        self.assertEqual(restantes, linhas[1:])
        self.assertIn(f"[pulada] {NOME}", tela.getvalue())

    def test_gravar_filtros_nem_abre_o_banco(self):
        lista = self.pasta / "filtros.csv"
        with lista.open("w", encoding="utf-8", newline="") as arquivo:
            csv.writer(arquivo).writerows([["nome_cientifico"], [NOME]])
        self.trocar(gravar_filtros, "ARQUIVO_LISTA", lista)
        self.trocar(gravar_filtros, "carregar_bases", dict)
        conectar = mock.Mock(side_effect=AssertionError("abriu o banco"))
        self.trocar(gravar_filtros, "conectar", conectar)
        with contextlib.redirect_stdout(io.StringIO()) as tela:
            gravar_filtros.main()
        self.assertIn(f"[pulada] {NOME}", tela.getvalue())


if __name__ == "__main__":
    unittest.main()
