# Ficha do animal: guia curto

Resumo de docs/estrutura-de-dados.md para o trabalho do dia. Abra o documento longo só se faltar algo aqui.

Cada informação guarda: valor, fonte, link, identificador e versão da fonte, data da consulta e `trecho` (cópia exata, no idioma original, da parte da página que comprova; use `[...]` para pular um pedaço).

| Campo | Fonte principal | Cuidado |
|---|---|---|
| Nome científico, autor, ano, classificação | Catalogue of Life | Guardar o ID e a versão. Um card por espécie |
| Grupo | Calculado da classificação | "Peixes" e "invertebrados" não são classes |
| Nome comum | Brasil: ICMBio/SALVE. Demais: Catalogue of Life | Sem hífen no site. Wikipédia em português só como apoio |
| Bioma | Habitats da avaliação da IUCN; apoio: Animal Diversity Web | Guardar o código original do habitat |
| Onde vive | Países da avaliação da IUCN | Separar nativo de introduzido. GBIF só como apoio. Sem token da IUCN: continentes pelo Mammal Diversity Database ou Catalogue of Life e, por ora, só o Brasil como país (`gravar_filtros`) |
| Conservação | IUCN; Brasil: ICMBio/SALVE | Categoria, ano da avaliação e tendência |
| Alimentação, tamanho, peso, hábitos | Animal Diversity Web | Dizer qual medida é e separar macho e fêmea se diferirem muito |
| Curiosidade | Artigo, museu ou instituição de pesquisa | Sem fonte boa, fica vazia |
| Foto | Commons ou iNaturalist (grau de pesquisa no nível de espécie) | Autor, licença, link da licença, página original |
| Vídeo | Commons | Mesmas regras da foto |

Fontes que barram o acesso (visto na rodada da orca)
- SALVE: a consulta pede reCAPTCHA. Não tente abrir nem contornar. Para o Brasil, use as listas oficiais de espécies ameaçadas, que são públicas:
  - mamíferos, aves, répteis, anfíbios e invertebrados terrestres: Portaria MMA 1.704, de 16/06/2026: https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/documentos-e-downloads/10-portaria-mma-no-1-704-de-16-de-junho-de-2026.pdf
  - peixes e invertebrados aquáticos: Portaria GM/MMA 1.667, de 27/04/2026: https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/documentos-e-downloads/9-portaria-gm_mma-no-1-667-de-27-de-abril-de-2026.pdf
  - Procure pelo nome científico e pelos sinônimos. Se a espécie está na lista, use a categoria dela. Se não está, escreva só "não consta na lista oficial de espécies ameaçadas do Brasil", com a portaria e o ano. Isso não quer dizer "pouco preocupante": nunca deduza uma categoria. Espécie que não ocorre no Brasil fica sem este campo.
  - Baixe cada PDF uma vez para coleta/dados/brutos/ e pesquise o texto por comando, sem ler o arquivo inteiro.
- IUCN: sem o token no .env, use a categoria que vem pelo GBIF e deixe vazia a tendência da população. Não tente abrir o site.
- Erro 403: uma tentativa só. Troque de fonte e anote o endereço em fontes.md.

Biomas do site: tundra, taiga, floresta tropical, savana, deserto, oceano aberto, recifes de coral, água doce.
Licenças aceitas: CC0, CC BY, CC BY-SA, CC BY-NC, CC BY-NC-SA. Nunca ND.
Status: rascunho, aguardando Arthur, conferido, publicado.

## Formato do ficha.json

Um arquivo por animal, em `coleta/dados/rascunhos/<animal>/ficha.json`. É dele que o `importar_ficha` tira tudo o que vai para o banco e o site. Espécie com `ficha.json` deixa de receber dados dos CSVs.

Cada campo é um bloco com `valor`, `fonte`, `link`, `consultado_em` (como 2026-12-31) e `trecho`. O `link` é a página que o visitante abre no site; o endereço de uma API, que mostra só dados, é recusado ali e vai em `link_api`, opcional. Podem vir também `identificador`, `versao`, `observacao` e `fonte_tipo` (`api`, `artigo`, `livro` ou `site_institucional`). Sem `fonte_tipo`, vale `api`; na dieta, `artigo`; no bioma e na lista do Brasil, `site_institucional`. Campo sem dado fica `null`.

| Chave | Valor |
|---|---|
| `animal`, `status` | Textos simples. Só `conferido` e `publicado` podem ser importados |
| `nome_cientifico`, `grupo` | Obrigatórios. `grupo`: `mamiferos`, `aves`, `peixes`, `repteis`, `anfibios` ou `invertebrados`. O ID do Catalogue of Life vai em `identificador`, como `taxon 74SZC` |
| `autoria`, `gbif_id` | Só são gravados quando a espécie ainda não está no banco |
| `classificacao`, `outros_nomes`, `observacoes` | Ficam só no arquivo |
| `nome_comum` | Sem hífen |
| `biomas` | Lista. O primeiro é o principal, que aparece no card |
| `conservacao_global`, `ano_avaliacao` | Sigla da IUCN e ano, como `2017` |
| `conservacao_brasil` | A frase "não consta na lista oficial de espécies ameaçadas do Brasil" ou a sigla da lista: `VU`, `EN`, `CR`, `CR (PE)`, `EW`, `EX` ou `RE`. O `link` é o de uma das duas portarias acima |
| `alimentacao` | `tipo` (`carnivoro`, `herbivoro`, `onivoro`, `insetivoro` ou `filtrador`, com `percentual_animal`) e `principais_alimentos`, que fica só no arquivo |
| `onde_vive` | `continentes`: lista de `{"continente", "presenca"}`. `paises`: lista de `{"codigo", "presenca"}`, por ora só `BR`. `presenca`: `atual` ou `incerta` |
| `textos` | `curiosidade`, `habitos`, `alimentacao`, `tamanho` e `peso` |
| `subespecies_e_populacoes` | `introducao`, `proposta_de_divisao` e `lista`. Cada item tem `nome` e pelo menos um destes: `onde_vive`, `tamanho`, `alimentacao` |
| `foto` | Veja abaixo |
| `video`, `tendencia_populacao` | `null`: ainda não são importados |

A foto tem `candidatas`, e `recomendada` diz o `arquivo` da escolhida. A candidata escolhida precisa de `arquivo`, `fonte`, `pagina`, `url_arquivo`, `autor`, `licenca` (com a versão, como `CC BY-NC 4.0`), `licenca_url`, `cortada` e `consultado_em`. Se `cortada` for `false`, precisa também de `largura` e `altura` do original: é por elas que o site diz se a foto foi redimensionada. Além disso, a foto traz um destes dois:

```
"corte": {"esquerda": 0, "topo": 0, "largura": 1200, "altura": 1600}    foto nova, em pixels do original
"arquivo_no_site": "img/animais/exemplo.jpg"                            foto que já está no site
```

O corte é 3:4, tem pelo menos 1200 × 1600 e sai com esse tamanho exato. `posicao_card` e `posicao_ficha` são o ponto focal, como `50% 57%`; sem eles, vale `50% 50%`.

Chave desconhecida, valor sem fonte ou dado fora dessas listas param a importação, com o motivo na tela. Animal que ainda não está no site precisa de nome comum, bioma e foto.

**Código da versão.** A prévia mostra um código de 12 letras e números, que muda com qualquer alteração na ficha, menos `status`, `posicao_card` e `posicao_ficha`. A aprovação vale só para o código anotado na coluna `Versão` do registro de aprovações.
