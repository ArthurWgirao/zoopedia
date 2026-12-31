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
Licenças aceitas: CC0, domínio público, CC BY, CC BY-SA, CC BY-NC, CC BY-NC-SA. Nunca ND.
Status: rascunho, aguardando Arthur, conferido, publicado.
