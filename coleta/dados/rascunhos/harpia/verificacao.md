# Verificação da ficha da harpia (Harpia harpyja), 1ª conferência, 01/01/2027

Ficha: `/home/arthu/zoopedia/coleta/dados/rascunhos/harpia/ficha.json`.

**Resultado:** um campo reprovado (continentes) e uma divergência para o Arthur (território, dentro de hábitos). O resto está aprovado.

## Para o pesquisador corrigir

### 1. onde_vive.continentes: REPROVADO

- **A ficha diz:** América Central e América do Sul.
- **A fonte do campo** ([COL pelo GBIF](https://api.gbif.org/v1/species/2480516/distributions?limit=500)) diz "Middle America" e "South America". Não diz "América Central". "Middle America" costuma incluir o México, e o projeto conta o México como América do Norte (`/home/arthu/zoopedia/coleta/paises.py`).
- **[Peregrine Fund](https://peregrinefund.org/explore-raptors-species/eagles/harpy-eagle):** "Historically, they lived from southern Mexico through Central and South America to northern Argentina."
- **[ADW](https://animaldiversity.org/accounts/Harpia_harpyja/):** vive "from southern Mexico to eastern Bolivia, southern Brazil, and northern Argentina".
- **Presença atual no México:** a [Universidade Veracruzana](https://www.uv.mx/prensa/?p=155025) (14/05/2025) relata o registro fotográfico confirmado na Selva Lacandona, em Chiapas. A [Mongabay](https://es.mongabay.com/2025/05/aguila-harpia-reaparece-la-majestuosa-ave-rapaz-que-se-creia-extinta-en-mexico/) data as fotos de junho de 2023.
- **O que resolver:** rever os continentes com uma fonte que trate do México, inclusive a presença.
- **Para o dev:** a tabela `REGIOES_COL`, em `/home/arthu/zoopedia/coleta/gravar_filtros.py`, traduz "Middle America" só como América Central. Isso pode afetar outras espécies.

## Para o Arthur

### A. Território de "cerca de 30 km²" (textos.habitos): DIVERGENTE

- **[ADW](https://animaldiversity.org/accounts/Harpia_harpyja/), a principal:** "Harpy eagles require territories of about 30 square km for adequate hunting."
- **[Miranda et al., 2021](https://www.nature.com/articles/s41598-021-92372-z):** "A rough approximation between these (4 km, or 50 km2) was used as the breeding territory size". O artigo cita Aguiar-Silva, 2016 (INPA).
- Vi só no resumo de uma busca, sem abrir a página: a ficha da [BirdLife](https://datazone.birdlife.org/species/factsheet/harpy-eagle-harpia-harpyja) traria de 10 a 79 km² por casal, conforme o país. A página deu erro 429.
- **Recomendação:** publicar o texto sem a frase do território.

### B. Ressalva no mesmo texto: "Forma casais para a vida toda"

- A [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/) afirma: "mate for life".
- O [Peregrine Fund](https://peregrinefund.org/explore-raptors-species/eagles/harpy-eagle) diz que os cientistas acreditam que o casal pode ficar junto a vida toda, e o [San Diego Zoo](https://animals.sandiegozoo.org/animals/harpy-eagle) diz "may mate for life".
- **Recomendação:** já que o texto vai ser revisto, pedir que a frase tenha a mesma cautela dessas duas fontes.

## Campo a campo

| Campo | Fonte principal e o que diz | Outra fonte e o que diz | Validação | Resultado |
|---|---|---|---|---|
| Nome científico | [COL](https://api.checklistbank.org/dataset/3LR/match/nameusage?q=Harpia%20harpyja): *Harpia harpyja*, aceito, 6LF7D | [GBIF](https://api.gbif.org/v1/species/match?name=Harpia%20harpyja&strict=true): aceito | Confirmado | APROVADO |
| Autoria | [COL](https://api.checklistbank.org/dataset/3LR/match/nameusage?q=Harpia%20harpyja): (Linnaeus, 1758) | [GBIF](https://api.gbif.org/v1/species/match?name=Harpia%20harpyja&strict=true): igual | Confirmado | APROVADO |
| Classificação | [COL](https://api.checklistbank.org/dataset/3LR/match/nameusage?q=Harpia%20harpyja): Animalia, Chordata, Aves, Accipitriformes, Accipitridae, *Harpia* | [GBIF](https://api.gbif.org/v1/species/match?name=Harpia%20harpyja&strict=true): igual | Confirmado | APROVADO |
| gbif_id | [GBIF](https://api.gbif.org/v1/species/match?name=Harpia%20harpyja&strict=true): 2480516 | não se aplica | Confirmado | APROVADO |
| Grupo | [COL](https://api.checklistbank.org/dataset/3LR/match/nameusage?q=Harpia%20harpyja): classe Aves | [GBIF](https://api.gbif.org/v1/species/match?name=Harpia%20harpyja&strict=true): igual | Confirmado | APROVADO |
| Nome comum "Harpia" | [COL pelo GBIF](https://api.gbif.org/v1/species/2480516/vernacularNames?limit=100): "harpia" | Mesmo endereço, registro do ITIS: "harpia" | Confirmado | APROVADO |
| "Gavião real" | [Catálogo da Fauna do Brasil](https://api.gbif.org/v1/species/2480516/vernacularNames?limit=100): "gavião-real" | Mesmo endereço, registro do COL: "gavião-real" | Confirmado; sem hífen na ficha | APROVADO |
| Bioma: floresta tropical | [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/): dossel de florestas tropicais de baixada | [Peregrine Fund](https://peregrinefund.org/explore-raptors-species/eagles/harpy-eagle): florestas neotropicais de baixa altitude | Confirmado | APROVADO |
| Conservação global: VU | [IUCN pelo GBIF](https://api.gbif.org/v1/species/2480516/iucnRedListCategory): Vulnerable, táxon 22695998 | [Registro no conjunto da IUCN](https://api.gbif.org/v1/species/176612857): aponta a avaliação 197957213, coletado em 31/10/2026 | Dados oficiais da IUCN; o site da IUCN não foi aberto | APROVADO |
| Ano: 2021 | [Crossref](https://api.crossref.org/works/10.2305/iucn.uk.2021-3.rlts.t22695998a197957213.en): 2021, e.T22695998A197957213 | O registro acima aponta a mesma avaliação | Confirmado; não achei avaliação mais nova | APROVADO |
| Tendência | vazio, sem token | | | Vazio explicado |
| Conservação no Brasil | [Portaria MMA 1.704/2026](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/saiba-mais/documentos-e-downloads/10-portaria-mma-no-1-704-de-16-de-junho-de-2026.pdf): não traz a harpia no Anexo I nem no II | É a própria fonte oficial | Confirmado na fonte oficial (ver observação) | APROVADO |
| Alimentação: carnívoro, 100% animal | [EltonTraits](https://doi.org/10.6084/m9.figshare.3559887.v1): SpecID 4847, endotérmicos 80 e ectotérmicos 20 | [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/): carnívora | Confirmado | APROVADO |
| Principais alimentos | [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/): preguiças e primatas; também lagartos, aves, pequenos roedores e, às vezes, pequenos veados | [Peregrine](https://peregrinefund.org/explore-raptors-species/eagles/harpy-eagle): bugios, preguiças, iguanas, papagaios; [San Diego](https://sdzwildlifeexplorers.org/animals/harpy-eagle): macacos, preguiças, filhotes de veado, iguanas | Confirmado; "pequenos roedores" só a principal (as outras citam porcos-espinhos) | APROVADO |
| Texto de alimentação | Mesmo trecho da [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/); não acrescenta presa | Como acima | Confirmado | APROVADO |
| Continentes | [COL](https://api.gbif.org/v1/species/2480516/distributions?limit=500): "Middle America", "South America" | [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/), [Peregrine](https://peregrinefund.org/explore-raptors-species/eagles/harpy-eagle): desde o sul do México | Falta o México | **REPROVADO** (1) |
| País BR | [Catálogo da Fauna do Brasil](https://api.gbif.org/v1/species/2480516/distributions?limit=500): BR, nativa | [ICMBio, PAN Aves da Amazônia](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/pan-aves-da-amazonia/2-ciclo/pan-aves-da-amazonia-portaria-aprovacao.pdf) cita a espécie | Confirmado | APROVADO |
| Hábitos | [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/): o texto é próprio e fiel a ela | ver abaixo | Território divergente | **PARA O ARTHUR** (A e B) |
| Tamanho: cerca de 1 m, asas até 2 m | [Peregrine](https://peregrinefund.org/explore-raptors-species/eagles/harpy-eagle): "3 to 3.5 ft (1 m)", "Up to 6.5 ft (2 m)" | [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/): 89 a 102 cm e 2 m; [San Diego](https://animals.sandiegozoo.org/animals/harpy-eagle): 89 a 105 cm de altura e até 2 m | Confirmado | APROVADO |
| Peso: 7,3 e 5,9 kg | [Miranda](https://www.nature.com/articles/s41598-021-92372-z): médias de 5,9 (macho) e 7,3 kg (fêmea), citando Vargas González et al., 2020 | [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/): médias de 5 a 8 e 7 a 9 kg; [San Diego](https://animals.sandiegozoo.org/animals/harpy-eagle): 3,8 a 5,4 e 6,3 a 9 kg; [Peregrine](https://peregrinefund.org/explore-raptors-species/eagles/harpy-eagle): 4 a 9 kg | Confirmado; no macho, San Diego fica 9% abaixo no limite de cima | APROVADO |
| Curiosidade | [Miranda](https://www.nature.com/articles/s41598-021-92372-z): ciclo de 30 a 36 meses, dois ovos, um filhote | [ADW](https://animaldiversity.org/accounts/Harpia_harpyja/): dois ovos, um filhote, a cada 2 a 3 anos; [Peregrine](https://peregrinefund.org/explore-raptors-species/eagles/harpy-eagle) e [San Diego](https://animals.sandiegozoo.org/animals/harpy-eagle): um ou dois ovos, em geral um filhote | Confirmado; duas fontes dizem que às vezes é um ovo só | APROVADO |
| Subespécies | vazio: o COL não lista | | | Vazio explicado |
| Vídeo | vazio: não procurado | | | Vazio explicado |
| Foto `harpia.jpg` | [Commons](https://commons.wikimedia.org/wiki/File:Harpia_(Harpia_harpyja).JPG): *Harpia harpyja* no título, na descrição e na categoria; Jamile Cesar; CC BY-SA 4.0; 3456 x 4608 | não se aplica | Espécie e licença confirmadas | APROVADO |

**Hábitos, frase a frase**

| Frase | Outra fonte | Resultado |
|---|---|---|
| Casais para a vida toda | Peregrine e San Diego dizem "pode" | Com ressalva (B) |
| Caça sozinha | Não achei em Peregrine, San Diego nem em duas buscas | Só a principal |
| Caça de dia | Peregrine: ativa de dia | Confirmado |
| Localiza as presas pela visão | Peregrine fala em disco facial que ajuda a ouvir; não nega a visão | Só a principal |
| Manobra na mata fechada | Peregrine: asas curtas e cauda longa para a vegetação densa | Confirmado |
| Território de cerca de 30 km² | Miranda: 50 km² | Divergente (A) |

## Foto

- Abri a imagem do rascunho, a do site (`/home/arthu/zoopedia/frontend/img/animais/harpia.jpg`) e a miniatura do Commons. É o mesmo quadro inteiro, só reduzido.
- **Escolhida: `harpia.jpg`.** Um só animal, de frente, olhos e bico nítidos, fundo desfocado. A faixa escura do peito, a cabeça cinza e o penacho aparecem. Os olhos ficam longe dos textos.
- **Ressalvas, que não reprovam:**
  - a ave ocupa quase o card inteiro, acima da faixa de 60% a 90%;
  - o penacho encosta no alto, e uma pena lateral já sai cortada no original;
  - é uma ave de zoológico, e as cores parecem tratadas (igual no Commons).

## Observações (não devolvem)

- **Conservação no Brasil mudou.** Em 2023, o ICMBio tratava a harpia como VU na lista nacional, nos planos do [PAN Aves da Amazônia](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/pan-aves-da-amazonia/2-ciclo/pan-aves-da-amazonia-portaria-aprovacao.pdf) e do [PAN Aves da Mata Atlântica](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/pan/pan-aves-da-mata-atlantica/2-ciclo/20231005-pan-aves-da-mata-atlantica-portaria.pdf). Na Portaria 1.704/2026 ela não está. A frase da ficha está certa, e não diz qual é a categoria atual.
- O `trecho` da conservação no Brasil é cópia fiel dos itens 60 a 63 do Anexo I. Não achei a harpia em nenhum outro ponto das 21 páginas.
- A portaria e o ano estão em `fonte`, não na frase. O site precisa mostrar a fonte junto.
- O site marca a foto como `cortada: true` (`/home/arthu/zoopedia/frontend/js/dados-animais.js`). A imagem não foi cortada, como a ficha diz.
- EltonTraits: a página do figshare deu 403. A [API do figshare](https://api.figshare.com/v2/articles/3559887/versions/1) confirma o arquivo `BirdFuncDat.txt`, e li a linha da espécie na cópia local, `/home/arthu/zoopedia/coleta/dados/brutos/eltontraits_aves.txt`.

VEREDITO: DEVOLVIDO
