<div align="center">

# Zoopédia

**Um catálogo de animais em que cada informação mostra de onde veio.**

Projeto brasileiro, sem fins lucrativos, para consulta e estudo.

![Catálogo da Zoopédia, com os cards dos animais e os filtros](docs/imagens/catalogo.jpg)

</div>

## O que dá para fazer

- **Explorar** os animais por bioma, grupo, grau de ameaça, alimentação e lugar onde vivem.
- **Buscar** pelo nome comum ou científico, com ou sem acento.
- **Abrir a ficha** de cada animal, com as fontes e os créditos no fim da página.

O catálogo tem hoje **12 animais**. Todos têm a ficha completa, com curiosidade, hábitos, tamanho, peso, conservação, alimentação e onde vivem: onça pintada, elefante africano, harpia, tigre, lobo cinzento, urso polar, baleia azul, orca, alce, coruja das neves, feneco e raposa do ártico.

![Ficha da onça pintada](docs/imagens/ficha.jpg)

## Nossa regra: nenhum dado sem fonte

- Cada informação guarda a fonte de onde saiu.
- Sem fonte confiável, o campo fica vazio.
- Os textos são próprios, escritos em português a partir das fontes citadas.
- Toda ficha é conferida com as fontes antes de ser publicada: um agente de IA verificador confere todas, e os casos duvidosos são decididos por uma pessoa.
- As fotos têm espécie confirmada, licença aberta e crédito ao autor.

Encontrou um erro? [Abra uma issue](https://github.com/ArthurWgirao/zoopedia/issues), de preferência com a fonte correta.

## De onde vêm os dados

| Informação | Fonte |
|---|---|
| Nomes e classificação | [Catalogue of Life](https://www.catalogueoflife.org/) e [GBIF](https://www.gbif.org/) |
| Conservação | [Lista Vermelha da IUCN](https://www.iucnredlist.org/), pelo GBIF; ano da avaliação da orca pelo [Crossref](https://www.crossref.org/) |
| Conservação no Brasil | Listas oficiais de espécies ameaçadas: [Portaria MMA nº 1.704/2026](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/documentos-e-downloads/10-portaria-mma-no-1-704-de-16-de-junho-de-2026.pdf) e [Portaria GM/MMA nº 1.667/2026](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/documentos-e-downloads/9-portaria-gm_mma-no-1-667-de-27-de-abril-de-2026.pdf) |
| Alimentação | [EltonTraits 1.0](https://doi.org/10.6084/m9.figshare.3559887.v1); baleia azul pela [NOAA](https://www.fisheries.noaa.gov/species/blue-whale) |
| Onde vivem os mamíferos | [Mammal Diversity Database](https://doi.org/10.5281/zenodo.21654811) |
| Onde vivem as aves | Catalogue of Life e Catálogo Taxonômico da Fauna do Brasil, pelo GBIF |
| Textos | Artigos científicos e instituições, citados em cada ficha |
| Fotos | [Wikimedia Commons](https://commons.wikimedia.org/) e [iNaturalist](https://www.inaturalist.org/) |

## Como abrir

O site não precisa de instalação. Baixe o projeto e abra `frontend/index.html` no navegador.

As imagens de fundo dos biomas ainda não estão no repositório, porque faltam versões com licença aberta. Sem elas, só as cores mudam.

<details>
<summary><strong>Rodar o banco e a coleta de dados</strong></summary>

<br>

Só é necessário para atualizar os dados. Você precisa de Docker e Python 3.12. Os comandos são para Linux, macOS ou WSL.

```bash
cp .env.example .env          # depois, troque a senha no arquivo
docker compose up -d          # cria o banco e as tabelas

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m coleta.testar_conexao
```

Com o banco no ar, rode a coleta nesta ordem:

```bash
python -m coleta.gravar_especies     # nomes e classificação
python -m coleta.gravar_filtros      # conservação, alimentação e onde vivem
python -m coleta.gravar_textos       # textos das fichas
python -m coleta.gravar_populacoes   # subespécies e populações
python -m coleta.aprovar_fichas --por "Seu nome" "Panthera onca"
python -m coleta.gerar_dados_site    # leva as fichas publicadas para o site
```

O `aprovar_fichas` mostra cada dado com a sua fonte e só publica depois que você digita "sim". Aprove todas as fichas que quer manter antes de rodar o `gerar_dados_site`: ele refaz o arquivo do site só com as publicadas no seu banco.

Os scripts `gravar_filtros`, `gravar_textos` e `gravar_populacoes` pulam os animais que já têm `ficha.json`, porque os dados deles vêm desse arquivo. Depois do `gerar_dados_site`, importe cada um, com a foto e o card:

```bash
python -m coleta.importar_ficha coleta/dados/rascunhos/<animal>
```

O comando mostra o que é novo, o que mudou e o que sai, e só publica a versão aprovada, depois do "sim". O formato do arquivo está em [docs/ficha.md](docs/ficha.md).

**Testes**

```bash
pip install -r requirements-testes.txt
playwright install chromium
python -m unittest discover -s testes -t .
```

Os testes que gravam dados só rodam em um banco separado, chamado `zoopedia_ensaio`. Nos outros, eles são pulados.

</details>

## Como é feito

| Parte | Tecnologia |
|---|---|
| Site | HTML, CSS e JavaScript, sem frameworks |
| Coleta de dados | Python |
| Banco | PostgreSQL 17, no Docker |

```text
frontend/    o site
coleta/      scripts que buscam, conferem e publicam os dados
database/    estrutura do banco
docs/        decisões do projeto e imagens
testes/      testes automáticos
```

## Próximos passos

- [ ] Mais espécies, incluindo peixes, répteis, anfíbios e invertebrados
- [ ] Fundos dos biomas com licença aberta
- [ ] API para o site ler os dados direto do banco

## Créditos das fotos

Todas foram cortadas e redimensionadas. As capturas de tela desta página usam as mesmas fotos.

| Animal | Nome científico | Autor | Licença |
|---|---|---|---|
| Baleia azul | *Balaenoptera musculus* | [Don Ramey Logan](https://commons.wikimedia.org/wiki/File:Large_Blue_Whale_Off_Southern_California_Coast_Photo_Don_Ramey_Logan.jpg) | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
| Urso polar | *Ursus maritimus* | [Alexander Leisser](https://commons.wikimedia.org/wiki/File:Eisb%C3%A4r_%28Ursus_maritimus%29_im_Schnee.jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| Lobo cinzento | *Canis lupus* | [Clément Bardot](https://commons.wikimedia.org/wiki/File:Loup_gris_%28Canis_lupus_%29.jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| Onça pintada | *Panthera onca* | [Charles J. Sharp](https://commons.wikimedia.org/wiki/File:Jaguar_%28Panthera_onca_palustris%29_female_Piquiri_River_4.jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| Elefante africano | *Loxodonta africana* | [Diego Delso](https://commons.wikimedia.org/wiki/File:Elefante_africano_de_sabana_%28Loxodonta_africana%29,_parque_nacional_de_Amboseli,_Kenia,_2024-05-22,_DD_07.jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| Feneco | *Vulpes zerda* | [Drew Avery](https://commons.wikimedia.org/wiki/File:Fennec_Fox_Vulpes_zerda.jpg) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0) |
| Coruja das neves | *Bubo scandiacus* | [Frank Vassen](https://commons.wikimedia.org/wiki/File:Snowy_owl_%28Bubo_scandiacus%29,_Vlieland,_Netherlands.jpg) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0) |
| Raposa do ártico | *Vulpes lagopus* | [Marc Steensma](https://commons.wikimedia.org/wiki/File:20121110-20121110-IMG_6521.JPG) | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
| Alce | *Alces alces* | [Larry Lamsa](https://commons.wikimedia.org/wiki/File:Moose_%2851397722087%29.jpg) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0) |
| Harpia | *Harpia harpyja* | [Jamile Cesar](https://commons.wikimedia.org/wiki/File:Harpia_%28Harpia_harpyja%29.JPG) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| Tigre | *Panthera tigris* | [Albinfo](https://commons.wikimedia.org/wiki/File:Siberian_Tiger_enjoying_snow_47.jpg) | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) |
| Orca | *Orcinus orca* | [Jack Rogers](https://www.inaturalist.org/observations/337304074) | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |

As fontes tipográficas Fraunces e Outfit usam a licença [SIL Open Font License](frontend/fonts/OFL-Fraunces.txt).
