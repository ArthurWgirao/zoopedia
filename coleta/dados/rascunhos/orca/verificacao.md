# Verificação da ficha da orca (Orcinus orca), 2ª conferência, 31/12/2026

**Resultado: DEVOLVIDO.** Os 12 apontamentos anteriores foram tratados, mas o texto novo de peso está errado. Os 6,6 e 4,7 t são de orcas medidas no **Japão**, não de orcas de Bigg.

**O erro começou em mim.** No relatório anterior sugeri esses números como "do tipo de Bigg", sem seguir a citação até a origem. O pesquisador seguiu a sugestão.

Ficha conferida: `/home/arthu/zoopedia/coleta/dados/rascunhos/orca/ficha.json`.

## Para o pesquisador corrigir

### 13. Peso: REPROVADO

- **A ficha diz:** nas orcas de Bigg, machos chegam a 6,6 t e fêmeas a 4,7 t.
- **[MORIN], a principal:** diz isso, citando para o peso um livro (Ford, 2014, *Marine Mammals of British Columbia*), que não abri.
- **[COSEWIC08], p. 4:** as maiores massas registradas são "6,600 kg for a 7.65 m male and 4,700 kg for a 6.58 m female **from Japanese waters** (Yamada et al. 2007)". John Ford, autor do livro, é um dos redatores desse relatório. O trabalho de Yamada trata de orcas presas no gelo no norte do Japão.
- **Máximo da espécie:** continua em disputa. [CAN-REC] dá 5.568 e 4.000 kg; [NOAA] diz até 11 toneladas americanas (cerca de 10 t).

**Como resolver**, em ordem de preferência:

1. "Em águas do Japão, já foram registrados um macho de 6,6 toneladas e uma fêmea de 4,7 toneladas."
   - Principal: [COSEWIC08], que abri e diz isso.
   - Apoio pela ordem de grandeza: [CAN-REC] (5,6 e 4,0 t, diferença menor que 20%) e [ADFG] (macho até 6 t).
   - Não chamar de máximo da espécie nem citar Bigg.
2. Deixar o peso vazio, com a explicação.

Atualizar também a linha do peso em `fontes.md`.

### 14. Tamanho: uma frase sem fonte

- **Os números estão aprovados.**
- "O tamanho varia muito entre os tipos de orca" não está na fonte do campo. A [ADW] não fala de tipos.
- O [PÔSTER] mostra a variação (machos de 6 m no tipo C, talvez 9,5 m no tipo A).
- **Como resolver:** registrar o pôster como segunda fonte do campo, ou tirar a frase.

### 15. Foto

Trocar `recomendada`, `motivo` e o corte conforme a seção "Fotos", e marcar `cortada: true` na foto usada.

## Os 12 apontamentos anteriores

| Nº | Assunto | Situação |
|---|---|---|
| 1 | Peso médio do macho, 7,2 t | Resolvido (retirado). O substituto está errado (13) |
| 2 | "Fêmea um pouco menor e mais leve" | Resolvido (retirado) |
| 3 | Filhote de 136 kg | Resolvido (retirado) |
| 4 | Comprimentos médios | Resolvido: ficaram só os máximos |
| 5 | Nadadeira dorsal 1,8 m | Resolvido (retirada) |
| 6 | Grupos de até 50 | Resolvido (retirado) |
| 7 | Filhotes ficam com a mãe | Resolvido (retirado) |
| 8 | "Leste do Pacífico Norte" | Resolvido; confere com [MORIN] |
| 9 | Frases traduzidas (Gerlache e D) | Resolvido; texto próprio e fiel ao pôster |
| 10 | Tipo de medida nos tamanhos | Resolvido |
| 11 | Nova candidata de foto | Resolvido: vieram duas |
| 12 | Conservação no Brasil | Tentado de novo; segue vazio e vai para o Arthur |

## Campo a campo

(=) indica campo sem mudança, com fontes abertas na 1ª conferência, hoje.

| Campo | Principal e o que diz | Outra fonte e o que diz | Validação | Resultado |
|---|---|---|---|---|
| Nome científico (=) | [COL] *Orcinus orca*, aceito, 74SZC, COL26 Base | [GBIF] aceito | Confirmado | APROVADO |
| Autoria (=) | [COL] (Linnaeus, 1758) | [GBIF] igual | Confirmado | APROVADO |
| Classificação (=) | [COL] Mammalia, Cetacea, Delphinidae, *Orcinus* | [NOAA] Cetacea; [MDD] usa Artiodactyla | Confirmado | APROVADO |
| gbif_id (=) | [GBIF] 2440483 | não se aplica | Confirmado | APROVADO |
| Grupo (=) | [COL] Mammalia | [GBIF] igual | Confirmado | APROVADO |
| Nome comum "Orca" (=) | [NOMES] "orca", Catálogo da Fauna do Brasil | [SALVE-PSEUDO] "orca (Orcinus orca)" | Confirmado | APROVADO |
| "Baleia assassina" (=) | [NOMES] "Baleia-assassina" | [NATGEO] "baleia assassina" | Confirmado | APROVADO |
| Bioma: oceano aberto (=) | [ADW] pelágico e costeiro, todos os oceanos | [AUSMUS] e [COSEWIC08] p. 16: da costa ao alto-mar | Confirmado | APROVADO |
| Conservação global: DD (=) | [GBIF-IUCN] Data Deficient, táxon 15421, conjunto de 2026-07-28 | [CROSSREF] avaliação 15421/50368125 | Dados oficiais da IUCN; a página iucnredlist.org deu 403 | APROVADO |
| Ano 2017 (=) | [CROSSREF] 2017 | Trecho de busca do site da IUCN: 2017 | Confirmado | APROVADO |
| Tendência (=) | vazio, sem token | O trecho de busca diz "Unknown" | | Vazio explicado |
| Conservação no Brasil | vazio | [PORTARIA] não lista a orca (ver "Para o Arthur") | Sem fonte para categoria | Vazio; vai para o Arthur |
| Alimentação: carnívoro, 100% animal (=) | [ELTON] invertebrados 25, endotérmicos 50, peixes 25 | [ADFG] peixes e mamíferos marinhos | Confirmado | APROVADO |
| Principais alimentos (=) | [ADW] focas, leões marinhos, cetáceos, peixes, tubarões, lulas, polvos, tartarugas, aves, lontras | [ADFG] focas, leões marinhos, baleias, peixes, lulas, aves, lontras; [AUSMUS] tartarugas | Confirmado; "polvos" só a principal (procurei em ADFG, AUSMUS, UCSD, NOAA) | APROVADO |
| Continentes: oceanos (=) | [MDD] Marine | [ADW], [NOAA] todos os oceanos | Confirmado | APROVADO |
| País BR (=) | [MDD] Brazil, sem "?" | [USP] macho no sudeste do Brasil; [COSEWIC08] p. 10: sul do Brasil | Confirmado | APROVADO |
| **Hábitos (novo)** | [NOAA], atualizada em 22/09/2026 (data e trechos conferidos) | ver abaixo | Confirmado | **APROVADO** |
| Tamanho: máximos 9,75 e 8,5 m | [ADW] igual à ficha | [COSEWIC08] 9,0 e 7,7 m; [FWS] 9,5 e 8,5 m; [NOAA] 32 pés | Confirmado (até 10%) | APROVADO |
| Tamanho: "varia muito entre os tipos" | [ADW] não diz | [PÔSTER], [EISERT] dizem | Fonte não registrada | **REPROVADO** (14) |
| **Peso (novo)** | [MORIN] Bigg, 6,6 e 4,7 t | [COSEWIC08] os mesmos valores, do Japão | Divergente na origem | **REPROVADO** (13) |
| Curiosidade (=) | [BRENT] fêmeas pós-reprodutivas lideram, sobretudo com pouco salmão | Vida longa após reproduzir: [COSEWIC08] p. 19 confirma. Liderança: só o estudo | Só a principal na liderança, que é o estudo original | APROVADO |
| Vídeo (=) | vazio | | | Vazio explicado |

**Hábitos, frase a frase**

| Frase | [NOAA] | Outra fonte |
|---|---|---|
| Muito social; maioria em grupos de parentes maternos | "highly social", pods de parentes maternos | [ADFG] pods matrilineais (Alasca e noroeste do Pacífico) |
| Caça em equipe | caça coordenada | [ADFG] alimentam-se em cooperação |
| Sons para achar comida, comunicar e orientar | som para comer, comunicar e navegar; cliques, assobios, chamados | [ADW] cliques para ecolocalização, assobios, chamados |
| Chamados diferem entre populações e são aprendidos | únicos por população, aprendidos | [ADFG] cada grupo tem os seus; [COSEWIC08] p. 29: o filhote aprende o dialeto com a mãe e parentes |
| Um filhote por vez | "a single calf" | [ADW] um filhote por vez |

## Subespécies e populações

- **Introdução (=): APROVADO.** O [PÔSTER] fala em uma só espécie, com pelo menos 10 formas, e em quem proponha mais. [MORIN] e [EISERT] confirmam.
- **Proposta de 2024: APROVADO.** [MORIN] propõe *O. ater* e *O. rectipinnus* para o leste do Pacífico Norte.

Reli o pôster inteiro nesta rodada. Os textos dos tipos conferem com ele.

| Tipo | Onde vive (outra fonte) | Tamanho (principal; outra) | Alimentação (outra fonte) | Resultado |
|---|---|---|---|---|
| Residentes | [ADFG], confirmado | até 7,2 m; [MORIN] ao menos 7,25 m | peixe e salmão: [ADFG], [COSEWIC08] | APROVADO |
| Bigg | [ADFG], confirmado | talvez 8 m; [MORIN] ao menos 8,3 m, [EISERT] 7,3 m | mamíferos: [ADFG]; focas e minke: [COSEWIC08] p. 20 | APROVADO |
| Oceânicas | [CAN-OFF], confirmado | até 6,7 m; só a principal ([CAN-OFF] sem número; [COSEWIC08] diz que são menores) | tubarões: [ADFG], [CAN-OFF] | APROVADO |
| Antártica A | [DURBAN21] em parte; migração só a principal | talvez até 9,5 m; [EISERT] 8,2 m, faixa até 9,2 | cetáceos: [EISERT]; minke e elefantes marinhos só a principal | APROVADO |
| B grande | [DURBAN21] em parte | moda dos machos 7 m ([EISERT], principal); [DURBAN21] médias de 6,44 a 7,80 m em A, B1, B2 | focas: [EISERT] | APROVADO |
| B pequena (Gerlache) | [DURBAN21] | vazio explicado | pinguins: [EISERT] | APROVADO |
| C | [PITMAN07] | machos até 6 m; só a principal ([PITMAN07], 6,1 m, é do mesmo autor) | peixes: [EISERT] | APROVADO |
| D | só a principal; [MOLLIER26] registra em parte | vazio explicado | roubo em espinhel: [MOLLIER26] | APROVADO |
| Atlântico NE 1 | [FOOTE09], [JOURDAIN26] | até 6,6 m; [FOOTE09] | arenque e focas: [JOURDAIN26]; cavala só a principal | APROVADO |
| Atlântico NE 2 | [FOOTE09] | até 8,5 m; [FOOTE09] | cetáceos e minke: só a principal (procurei no Europe PMC) | APROVADO |

Os itens "só a principal" passam: a fonte é um centro de pesquisa da NOAA e o texto é cauteloso.

## Fotos

Abri as três. Nas duas novas, a imagem do link original é a mesma do arquivo, e a API do iNaturalist confere espécie, grau de pesquisa, concordâncias, data, lugar, autor e licença CC BY-NC. Para a 375643021 vale a conferência da 1ª rodada. Os percentuais abaixo são estimativas visuais sobre o corte.

**Escolhida para o card: `inat-337304074.jpg`** (Jack Rogers, [INAT-337])
- É um retrato fechado da cabeça, nítido, com boa luz, cores naturais, água simples ao fundo e sem marca d'água.
- A mancha do olho, grande e oval, separa a orca da falsa orca e das baleias piloto.
- A cabeça ocupa cerca de 76% da largura do card. Os textos caem sobre água e respingos.
- O corpo sai cortado à esquerda, o que é aceitável num retrato.
- **Ressalva:** o olho não se distingue no preto, e o padrão pede olhos nítidos.
- **Corte:** 1228 x 1638, esquerda **540**, topo 0, sem ampliar. Com o 470 da ficha, o focinho fica a cerca de 70 px da borda; com 540 sobram cerca de 145 px de cada lado. Se o site cortar a original por CSS, `object-position: 66% center`.

**`inat-218569923.jpg`** (recomendada pelo pesquisador; Tobin Sparling, [INAT-218]): não escolhida.
- Mostra quase o corpo inteiro e a mancha do olho.
- No corte, o animal tem cerca de 62% da largura e só **34% da altura**, com muita água escura. O corte já está no tamanho mínimo, então não dá para aproximar.

**`inat-375643021.jpg`** (Tobin Sparling, [INAT-375]): não escolhida.
- É a maior no card (cerca de 84% x 58% com o corte registrado, que preserva o animal).
- É vista pelo ventre: não mostra o olho nem a mancha.

## Para o Arthur, depois das correções

1. **Foto.**
   - Dúvida: nenhuma das três mostra o olho com nitidez.
   - Recomendação: aceitar a [INAT-337] com o corte acima. Numa orca, o olho preto sobre pele preta raramente aparece.
2. **Conservação no Brasil (vazia).**
   - A [PORTARIA] 1.704/2026 não traz *Orcinus orca* no Anexo I nem no II. Conferi as 21 páginas; os delfinídeos listados são *Sotalia fluviatilis*, *S. guianensis* e *Tursiops gephyreus*.
   - Não estar na lista não diz se a categoria é LC, NT ou DD.
   - Não achei a ficha da orca no SALVE. Um link por DOI da busca deu 403, e não sei de que espécie é.
   - Recomendação: publicar o campo vazio.

## Observações (não devolvem)

- O bioma usa a [ADW]; `/home/arthu/zoopedia/docs/estrutura-de-dados.md` pede os habitats da IUCN, e falta o token.
- Só o BR é gravado como país, e o site pode dar a entender que a orca só vive aqui.
- O documento de estrutura ainda cita a Portaria 148/2022, substituída para mamíferos pela 1.704.
- "Pinguins estão entre as presas já observadas" sugere outras presas; o pôster cita só pinguins.

## Links

- [COL] https://api.checklistbank.org/dataset/3LR/match/nameusage?q=Orcinus%20orca
- [GBIF] https://api.gbif.org/v1/species/2440483
- [NOMES] https://api.gbif.org/v1/species/2440483/vernacularNames
- [GBIF-IUCN] https://api.gbif.org/v1/species/2440483/iucnRedListCategory
- [CROSSREF] https://api.crossref.org/works/10.2305/iucn.uk.2017-3.rlts.t15421a50368125.en
- [ADW] https://animaldiversity.org/accounts/Orcinus_orca/
- [NOAA] https://www.fisheries.noaa.gov/species/killer-whale
- [PÔSTER] https://media.fisheries.noaa.gov/2024-02/KillerWhalePoster-SWFSC-MMTD-UkoGorter-0.pdf
- [COSEWIC08] https://wildlife-species.canada.ca/species-risk-registry/virtual_sara/files/cosewic/sr_killer_whale_0809_e.pdf
- [CAN-REC] https://www.canada.ca/en/environment-climate-change/services/species-risk-public-registry/recovery-strategies/killer-whales/chapter-1.html
- [CAN-OFF] https://www.canada.ca/en/environment-climate-change/services/species-risk-public-registry/management-plans/offshore-killer-whale/chapter-1.html
- [ADFG] https://www.adfg.alaska.gov/static/education/wns/orca.pdf
- [FWS] https://www.fws.gov/species/orca-orcinus-orca
- [AUSMUS] https://australian.museum/learn/animals/mammals/killer-whale/
- [MORIN] https://doi.org/10.1098/rsos.231368 (lido em https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=10966402)
- [EISERT] https://doi.org/10.1098/rspb.2026.2020 (lido em https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=13847658)
- [BRENT] https://doi.org/10.1016/j.cub.2015.01.037 (só o resumo)
- [DURBAN21] https://repository.library.noaa.gov/view/noaa/63292
- [PITMAN07] https://digitalcommons.unl.edu/usdeptcommercepub/506
- [FOOTE09] https://doi.org/10.1111/j.1365-294X.2009.04407.x (resumo)
- [JOURDAIN26] https://doi.org/10.1002/ece3.74121 (resumo)
- [MOLLIER26] https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%22type%20D%22%20AND%20%22killer%20whales%22%20AND%20(toothfish%20OR%20longline)&format=json&resultType=core
- [ELTON] https://doi.org/10.6084/m9.figshare.3559887.v1
- [MDD] https://doi.org/10.5281/zenodo.21654811
- [USP] https://revistas.usp.br/bjoce/article/view/38526 (título)
- [NATGEO] https://www.nationalgeographicbrasil.com/animais/2025/07/dia-mundial-das-baleias-e-golfinhos-afinal-as-orcas-sao-baleias-ou-nao
- [SALVE-PSEUDO] https://salve.icmbio.gov.br/salve-api/api/fichaEspecie?sqFichaVersao=13564&language=pt-br&download=true&cache=true
- [PORTARIA] https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/documentos-e-downloads/10-portaria-mma-no-1-704-de-16-de-junho-de-2026.pdf
- [UCSD] https://voicesinthesea.ucsd.edu/species/mobile/dolphins/killer.html
- [INAT-337] https://www.inaturalist.org/observations/337304074 (API: https://api.inaturalist.org/v1/observations/337304074)
- [INAT-218] https://www.inaturalist.org/observations/218569923 (API: https://api.inaturalist.org/v1/observations/218569923)
- [INAT-375] https://www.inaturalist.org/observations/375643021 (API: https://api.inaturalist.org/v1/observations/375643021)

VEREDITO: DEVOLVIDO

---

## Terceira conferência, 31/12/2026

**Resultado:** os apontamentos 13, 14 e 15 estão resolvidos e não há campo reprovado. Restam duas decisões do Arthur.

### Conferido agora

**13. Peso: APROVADO, CONFIRMADO**
- Ficha: "Em águas do Japão, já foram registrados um macho de 6,6 toneladas e uma fêmea de 4,7 toneladas."
- Principal: [COSEWIC, 2008, p. 4](https://wildlife-species.canada.ca/species-risk-registry/virtual_sara/files/cosewic/sr_killer_whale_0809_e.pdf): 6.600 kg (macho) e 4.700 kg (fêmea), de águas do Japão, citando Yamada et al., 2007. A frase foi lida no arquivo na 2ª conferência, hoje, e é igual ao trecho da ficha.
- Outra: [Uni, Tazawa e Masuda, 2005, relatório preliminar do encalhe em Rausu](https://nodaiweb.university.jp/muse/unisan/data/imc9_akw/imc9_akw.html): na tabela, um macho de 6,6 t e uma fêmea de 4,7 t, pesados com guindaste. É o registro de campo dos próprios animais, não uma segunda pesagem.
- Observação sem efeito na ficha: o COSEWIC dá 6,58 m para a fêmea de 4,7 t, e o relatório de Rausu dá 6,86 m (os 6,58 m são de outra fêmea, de 3,7 t). Não acrescentar o comprimento dela.

**14. Tamanho: APROVADO, CONFIRMADO**
- Ficha: "Os maiores machos chegam a 9,75 m de comprimento, e as maiores fêmeas, a 8,5 m."
- Principal: [ADW](https://animaldiversity.org/accounts/Orcinus_orca/), reaberta agora: máximos de 9,75 e 8,5 m.
- Outra: COSEWIC, 9,0 e 7,7 m; [FWS](https://www.fws.gov/species/orca-orcinus-orca), 9,5 e 8,5 m (abertas nas rodadas anteriores). A diferença é de até 10%.
- A frase sem fonte saiu.

**15. Foto `inat-337304074.jpg` e corte: APROVADO nos critérios de espécie, licença e arquivo; a escolha vai para o Arthur**
- [Observação 337304074](https://www.inaturalist.org/observations/337304074) ([API](https://api.inaturalist.org/v1/observations/337304074)): *Orcinus orca*, grau de pesquisa, 12 concordâncias, 0 discordâncias, não cativo. A foto 613142850 é de Jack Rogers, CC BY-NC, 2048 x 1638.
- Reabri a imagem: a mancha branca oval atrás do olho é bem visível. É um só animal, nítido, sem marca d'água.
- Corte 1228 x 1638, esquerda 540, topo 0: não amplia e não corta a cabeça. Sobram cerca de 140 px à frente do focinho. Os textos do alto e de baixo caem sobre água e respingos. O `object-position: 66% center` corresponde a esse corte num card 3:4.
- `cortada: true` está certo, mas o arquivo salvo é o original: o corte precisa ser feito na publicação.

**Campos já aprovados:** comparei todos os valores com os da 2ª conferência. Mudaram só o tamanho, o peso, a foto recomendada e o corte, conferidos acima. Os demais seguem aprovados, e as lacunas seguem explicadas.

### Para o Arthur

**A. Foto do card: o olho não se distingue**
- Dúvida: o padrão pede olhos nítidos, e o olho preto se perde na pele preta nas três candidatas.
- Também pesa: a cabeça e o dorso ocupam quase 90% da largura do corte, mas só cerca de um terço da altura, por ser um animal deitado num card em pé. Não destaquei isso na 2ª conferência.
- Opções:
  - [337304074](https://www.inaturalist.org/observations/337304074): cabeça de perto, nítida, mancha do olho clara.
  - [218569923](https://www.inaturalist.org/observations/218569923): salto com quase o corpo todo, mas pequena no card, com muita água escura.
  - [375643021](https://www.inaturalist.org/observations/375643021): a maior no card, mas vista pelo ventre, sem olho nem mancha.
- **Recomendação:** aceitar a 337304074 com o corte acima.

**B. Conservação no Brasil: campo vazio, sem fonte para a categoria**
- A [Portaria MMA 1.704/2026](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/documentos-e-downloads/10-portaria-mma-no-1-704-de-16-de-junho-de-2026.pdf), lida na 2ª conferência, não traz *Orcinus orca* no Anexo I nem no II. Isso não diz se a categoria é LC, NT ou DD.
- Não foi achada a ficha da orca no SALVE, nem por mim nem pelo pesquisador.
- A categoria global, à parte, é DD ([IUCN pelo GBIF](https://api.gbif.org/v1/species/2440483/iucnRedListCategory)) e não vale como categoria nacional.
- **Recomendação:** publicar com o campo vazio.

### Sem efeito no veredito
- Em `/home/arthu/zoopedia/coleta/dados/rascunhos/orca/fontes.md`, a nota sobre a "observação recomendada" com identificação *O. o. rectipinnus* é de uma recomendação anterior. Na 337304074, as identificações que li são todas *Orcinus orca*.
- Continuam valendo as notas para o dev em `fontes.md` e as observações da 2ª conferência.

VEREDITO: PARA O ARTHUR

---

## Conferência da frase de alimentação da orca, 31/12/2026

**Frase:** "Entre as presas estão focas e leões marinhos, outras baleias e golfinhos, peixes e tubarões, lulas e polvos, tartarugas marinhas, aves marinhas e lontras."

Linha 50 de `/home/arthu/zoopedia/coleta/dados/textos_fichas.csv`, a única de `alimentacao` da orca.

| O que conferi | Resultado |
|---|---|
| Fonte ([ADW](https://animaldiversity.org/accounts/Orcinus_orca/), reaberta agora) | Diz "a wide variety of large prey including: seals, sea lions, smaller whales and dolphins, fish, sharks, squid, octopi, sea turtles, sea birds, sea otters, river otters, and other animals". A frase não acrescenta presa nem frequência, e "Entre as presas" mantém a lista aberta |
| Lista aprovada em `/home/arthu/zoopedia/coleta/dados/rascunhos/orca/ficha.json` | Os sete itens de `principais_alimentos` estão todos, na mesma ordem, sem sobra nem falta |
| "outras baleias e golfinhos" | A fonte diz "smaller whales and dolphins" e, adiante, que também caçam baleias maiores em grupo. A frase está correta |
| "lontras" | Cobre "sea otters" e "river otters" |
| Fonte, link, tipo e data na linha | Nome, link, `site_institucional` e 2026-12-31 batem com a ficha |
| Texto próprio | É uma enumeração de fatos, agrupada em português, sem prosa traduzida |

**Outras fontes**, abertas nas conferências anteriores:
- [ADFG](https://www.adfg.alaska.gov/static/education/wns/orca.pdf): focas, leões marinhos, baleias, peixes, lulas, aves e lontras.
- [Australian Museum](https://australian.museum/learn/animals/mammals/killer-whale/): tartarugas.
- "Polvos" segue só com a fonte principal (procurei em ADFG, Australian Museum, UCSD e NOAA), sem motivo para desconfiar.

**Resultado:** APROVADO, CONFIRMADO, com a ressalva de "polvos" acima. O veredito vale só para esta frase.

VEREDITO: APROVADO

---

## Conferência do campo conservacao_brasil, 01/01/2027

Só este campo mudou. Os demais não foram conferidos de novo.

**Valor na ficha:** "não consta na lista oficial de espécies ameaçadas do Brasil".

| Campo | Fonte principal e o que diz | Outra fonte | Validação | Resultado |
|---|---|---|---|---|
| Conservação no Brasil | [Portaria MMA 1.704/2026](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/documentos-e-downloads/10-portaria-mma-no-1-704-de-16-de-junho-de-2026.pdf): nem o Anexo I (ameaçadas, itens 1 a 790) nem o Anexo II (extintas, 1 a 9) trazem a orca | É a própria fonte oficial. Outras páginas só a repetem | Confirmado na fonte oficial | **APROVADO** |

**O que conferi**
- Baixei o PDF do link da ficha e li as 21 páginas. Não usei o trecho nem a nota do pesquisador como prova.
- Não há *Orcinus orca*, nem os nomes *Orca gladiator*, *Delphinus orca*, *Orcinus ater* ou *Orcinus rectipinnus*.
- Os únicos Delphinidae da lista são os itens 573 a 575: *Sotalia fluviatilis* (EN), *Sotalia guianensis* (EN) e *Tursiops gephyreus* (CR).
- O `trecho` é cópia fiel (título do Anexo I e itens 573 a 575).
- Número, data e publicação conferem: 16/06/2026; DOU de 17/06/2026, edição 111-B, seção 1 - Extra B.
- É a portaria que `/home/arthu/zoopedia/docs/ficha.md` indica para mamíferos. A frase é a que o guia manda usar e não atribui categoria.
- Fiz uma busca por retificação ou alteração posterior da 1.704 e não achei nenhuma.

Este resultado substitui o item B de "Para o Arthur" (campo vazio), da terceira conferência.

**Observação (não devolve):** a portaria e o ano estão em `fonte`, não no texto do valor. O site precisa mostrar a fonte junto da frase, para o leitor saber de que lista e de que ano se trata.

VEREDITO: APROVADO

---

## Conferência de textos.alimentacao e do formato da foto, 01/01/2027

Só estes campos mudaram.

**Pendência:** a pasta da orca não tem mais o `conferencia.md`, e o que havia antes não trazia `textos.alimentacao`. É preciso rodar o script de conferência nesta ficha. Abri o link eu mesmo, e não achei erro.

| Campo | O que conferi | Resultado |
|---|---|---|
| `textos.alimentacao.valor` | Igual à frase aprovada em 31/12 e à que está em `/home/arthu/zoopedia/frontend/js/dados-coletados.js` | Conteúdo confere |
| `textos.alimentacao.trecho` | A [ADW](https://animaldiversity.org/accounts/Orcinus_orca/), reaberta em duas partes, diz "seals, sea lions, smaller whales and dolphins, fish, sharks, squid, octopi, sea turtles, sea birds, sea otters, river otters, and other animals". O trecho tem as mesmas palavras; só há um espaço a mais antes de algumas vírgulas | Conteúdo confere; falta o script |
| Fonte, link, versão, data e tipo | Iguais aos de `principais_alimentos`, já aprovado | Confere |
| `foto.arquivo_no_site` | `/home/arthu/zoopedia/frontend/img/animais/orca.jpg` existe, é em pé (3:4) e mostra o enquadramento aprovado da 337304074 | Confere |
| `foto.posicao_card` e `posicao_ficha` | "50% 50%" e "50% 57%", iguais aos de `/home/arthu/zoopedia/frontend/js/dados-animais.js` | Confere |

A validação por outras fontes é a de 31/12: confirmada, com "polvos" só na fonte principal.

VEREDITO: BLOQUEADO

---

## Fechamento do ajuste de formato, 01/01/2027

O `conferencia.md` foi gerado, e a pendência acima está resolvida.

| Campo | O que o script achou | Resultado |
|---|---|---|
| `textos.alimentacao` | TRECHO ACHADO na [ADW](https://animaldiversity.org/accounts/Orcinus_orca/). O texto em volta é sobre a dieta de *Orcinus orca* e traz todas as presas da frase | **APROVADO** |
| `foto.arquivo_no_site`, `posicao_card`, `posicao_ficha` | Campos de formato, conferidos acima | **APROVADO** |

VEREDITO: APROVADO

---

## Conferência dos links, 01/01/2027

Mudaram só links: `link` passou a ser a página para o visitante, e `link_api`, o endereço da conferência do trecho. Comparei os identificadores dos dois.

| Campo | `link` e `link_api` | Resultado |
|---|---|---|
| Ano da avaliação | [DOI](https://doi.org/10.2305/IUCN.UK.2017-3.RLTS.T15421A50368125.en), o mesmo do Crossref; redireciona para a avaliação 15421/50368125, a mesma da conservação global | APROVADO |
| Nome comum e outros nomes | [GBIF 2440483](https://www.gbif.org/species/2440483); a API é do mesmo táxon | APROVADO |

As páginas do GBIF e da IUCN não foram abertas; valem os identificadores.

**Observação (não devolve):** o `link_api` do nome comum não traz o limite de resultados, e "orca" não aparece na primeira página da resposta. Por isso o script marca TRECHO NÃO ACHADO. Com [limit=200](https://api.gbif.org/v1/species/2440483/vernacularNames?limit=200), o registro aparece: "orca", sourceTaxonKey 244859046, Catálogo Taxonômico da Fauna do Brasil.

VEREDITO: APROVADO
