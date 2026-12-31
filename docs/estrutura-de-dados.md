# Zoopédia: estrutura dos dados de cada animal

Documento de planejamento, 18/12/2026. Ainda não é código nem banco de dados: é o "molde" da ficha de cada animal e de onde vem cada informação.

Marcações usadas:
- **[SUPOSIÇÃO]**: escolhi assim, mas pode mudar.
- **[A CONFIRMAR]**: ainda não verifiquei.
- **[PERGUNTA]**: preciso da sua decisão.

---

## 1. A regra de ouro: todo dado tem fonte

Para cumprir a sua regra ("nenhuma informação pode ser falsa, tudo validado e com fonte"), proponho que **nenhum valor fique solto**. Cada informação da ficha guarda junto dela uma "etiqueta de fonte" com:

| Item da etiqueta | Para que serve | Exemplo |
|---|---|---|
| fonte | Qual base usamos | Lista Vermelha da IUCN |
| identificador na fonte | O código do animal lá dentro, para achar de novo | ID de avaliação IUCN, ID do táxon no COL |
| link | Endereço da página exata | https://... |
| versão / data da fonte | Fontes mudam; guardamos qual versão lemos | "IUCN 2025-2", "COL 2026-04-18" |
| data da consulta | Quando você (ou o robô) buscou | 18/12/2026 |
| verificado por | Quem conferiu à mão | Arthur |
| data da verificação | Quando foi conferido | 20/12/2026 |
| observação | Dúvidas, divergências entre fontes | "ADW e IUCN discordam no peso máximo" |

E a ficha inteira tem um **status de revisão**: `rascunho` → `aguardando Arthur` (só nos casos duvidosos) → `conferido` → `publicado`. Só fichas "publicado" aparecem no site.

**Decidido (Arthur, 31/12):** o verificador-dados aprova os casos normais, inclusive a foto, e o Arthur decide os duvidosos. Isso substitui a decisão de 18/12, em que o Arthur conferia todas. Cada ficha publicada mostra no site **"Conferida em <data>"**.

Quando duas fontes discordarem, a ficha mostra a da fonte principal e a observação registra a divergência. Nunca "tiramos a média". O verificador-dados valida cada dado com outra fonte independente; se a diferença for grande, o Arthur decide.

---

## 2. Os campos da ficha e a fonte de cada um

### 2.1 Nome científico e taxonomia
- **Campos:** nome científico, autor e ano da descrição (ex.: *Panthera onca* (Linnaeus, 1758)), reino, filo, classe, ordem, família, gênero.
- **Fonte principal:** Catalogue of Life (COL).
- **O que confirmei:** tem API (a ChecklistBank API, que é a recomendada hoje). Licença **CC BY 4.0**, ou seja, pode usar com crédito. Versão atual: 2026-04-18, DOI 10.48580/dgxjw.
- **Guardar:** ID do táxon no COL + versão do COL usada.
- **Cuidado:** a taxonomia muda (espécies são divididas ou juntadas). Por isso guardamos a versão, e de tempos em tempos conferimos se mudou.

### 2.2 Grupo no site (o filtro da barra lateral)
Aqui tem uma armadilha que vale decidir já. Na biologia:
- Mamíferos, aves, répteis e anfíbios **são classes** de verdade.
- **"Peixes" não é uma classe**: são várias (peixes ósseos, tubarões e raias, etc.).
- **"Invertebrados" também não**: são dezenas de filos (insetos, moluscos, corais...).

**Decidido (Arthur, 18/12):** o filtro da barra lateral passa a se chamar **"Grupo"** em vez de "Classe". A classe científica verdadeira aparece dentro da ficha. O grupo é calculado a partir da taxonomia do COL, não digitado à mão.

### 2.3 Nome comum (em português)
- **Campos:** nome comum principal, outros nomes populares.
- **Fonte:** não existe uma fonte oficial única para nomes em português. Proposta: para espécies brasileiras, o nome usado pelo ICMBio (SALVE); para as demais, nomes populares do COL quando houver, e depois Wikipédia em português como apoio. **[SUPOSIÇÃO]**
- **Guardar:** de onde veio cada nome.

### 2.4 Bioma(s)
- **Campos:** lista de biomas do site (tundra, taiga, floresta tropical, savana, deserto, oceano aberto, recifes de coral, água doce).
- **Fonte principal:** os **habitats da avaliação da IUCN** (a IUCN usa uma classificação oficial de habitats, que vem pela API dentro de cada avaliação). Nós fazemos uma tabela de tradução fixa, por exemplo "Floresta – úmida tropical de baixada" → *Floresta tropical*.
- **Apoio:** Animal Diversity Web (seção de habitat) para espécies sem avaliação IUCN.
- **Guardar:** o código de habitat original da IUCN, não só o nosso bioma. Assim dá para revisar a tradução depois.
- **Atenção:** os biomas do site são uma **simplificação nossa**. Vale um texto curto no site explicando isso. **[SUPOSIÇÃO]**

### 2.5 Onde vive (continente, região, países)
- **Campos:** continentes, regiões (ex.: "Bacia Amazônica"), países, e se a presença é **nativa** ou **introduzida**.
- **Fonte principal:** lista de países da avaliação IUCN, que já diz se o animal é nativo, introduzido ou extinto naquele país.
- **Apoio:** GBIF (registros de ocorrência). A API do GBIF conta registros por país, o que serve para o mapa.
- **Por que o GBIF não é a principal:** os registros incluem animais de zoológico, introduzidos e alguns erros. Usar só o GBIF poderia dizer, por exemplo, que um animal "vive" num país onde só existe em zoológico. Então o GBIF serve como conferência e mapa, com filtro.
- **Regra de citação do GBIF:** os dados são livres, mas é obrigatório citar com DOI. Busca direta pela API não gera DOI. Para isso o GBIF tem o "derived dataset": você registra quais conjuntos de dados usou e ganha um DOI próprio para citar.
- **Guardar:** ID da avaliação IUCN; para o GBIF, o código do táxon (taxonKey) e o DOI do derived dataset.

### 2.6 Alimentação
- **Campos:** tipo (carnívoro, herbívoro, onívoro, insetívoro, filtrador...) e principais alimentos.
- **Fonte principal:** Animal Diversity Web (seção "Food Habits").
- **Apoio [A CONFIRMAR]:** para mamíferos e aves existem bases científicas de dieta (ex.: EltonTraits). Ainda não verifiquei licença e acesso.

### 2.7 Tamanho e peso
- **Campos:** valor mínimo e máximo, unidade, e de qual medida se trata (comprimento do corpo, envergadura, altura no ombro...). Se machos e fêmeas forem muito diferentes, guardar separado.
- **Fonte principal:** Animal Diversity Web ("Physical Description"). Lá os números já vêm com a referência científica de onde saíram, que também guardamos.
- **Cuidado:** "tamanho" sozinho é ambíguo. Uma baleia é medida em comprimento total, uma ave em envergadura. O campo sempre diz o tipo de medida.

### 2.8 Hábitos / dia a dia
- **Campos:** período de atividade (diurno, noturno...), vive sozinho ou em grupo, reprodução.
- **Fonte principal:** Animal Diversity Web ("Behavior", "Reproduction").
- **O que confirmei:** o ADW **não tem API**. Os textos são licença **CC BY-NC-SA 3.0** (uso não comercial, com crédito, e quem adapta tem que manter a mesma licença).
- **Decidido (Arthur, 18/12):** **não copiar** o texto do ADW. Escrevemos nosso próprio texto em português com base nos fatos, sempre citando a fonte.

### 2.8b Curiosidade
- **Campo:** uma curiosidade inusitada sobre o animal (pedido do Arthur, 18/12). Pode ter mais de uma.
- **Regra:** só entra se tiver fonte confiável e verificada (artigo científico, ADW, IUCN, museu ou instituição de pesquisa). Se não houver fonte boa, o campo fica vazio e o card não mostra nada.
- **Guardar:** a mesma etiqueta de fonte dos outros campos. De preferência, o artigo original, e não só o site que o divulgou.
- **Cuidado:** curiosidades são o tipo de informação que mais circula errada na internet ("fatos" repetidos sem origem). Se a única origem for blog, rede social ou lista de curiosidades, não entra.

### 2.9 Status de conservação
- **Campos:** categoria global (LC, NT, VU, EN, CR, EW, EX, DD), ano da avaliação, tendência da população; e, para espécies brasileiras, a categoria nacional.
- **Fonte global:** Lista Vermelha da IUCN.
  - **O que confirmei:** tem API (versão 4) e precisa de **token gratuito**, pedido no site api.iucnredlist.org. **Uso comercial é proibido**; uso não comercial é aceito. Aviso deles: usos fora de conservação (ex.: apps) podem ter o token limitado ou cancelado. Ao pedir o token, vale explicar que é um site educativo sem fins lucrativos.
  - **Guardar:** ID da avaliação, ano da avaliação, versão da Lista Vermelha.
- **Fonte nacional:** ICMBio, pelo sistema **SALVE** (salve.icmbio.gov.br), que mostra as fichas das espécies brasileiras avaliadas. A lista oficial é publicada por portaria do Ministério do Meio Ambiente (a Portaria MMA nº 148/2022).
  - **[A CONFIRMAR]:** não achei API pública do SALVE; parece ser consulta pela página. Também preciso confirmar se a lista oficial foi atualizada em 2026.

### 2.10 Foto
- **Campos:** endereço da imagem, autor, licença, link da licença, link da página original, fonte (iNaturalist ou Wikimedia Commons), ID da observação/arquivo, se foi recortada, e a **verificação da identificação**.
- **Licenças aceitas:** CC0, CC BY, CC BY-SA, CC BY-NC e CC BY-NC-SA. Nenhuma licença ND.
  - **Cuidado com "ND" (sem derivações), ex.: CC BY-NC-ND:** recortar a foto para o formato do card e pôr texto por cima conta como alteração. **Decidido (Arthur, 18/12): fotos e vídeos com licença ND ficam de fora.**
  - Fotos "todos os direitos reservados" (©) só com autorização escrita do autor.
- **iNaturalist:**
  - **O que confirmei:** API pública, limite de 100 pedidos por minuto (pedem para ficar em 60), e bloqueio se baixar mais de 5 GB de mídia por hora. A licença vem em cada foto. O padrão do site é CC BY-NC.
  - **"Grau de pesquisa" (Research Grade):** exige data, local e foto, animal não pode ser de cativeiro, e mais de 2/3 dos identificadores concordarem. **Atenção:** uma observação pode virar grau de pesquisa no nível de gênero ou família. Então exigimos **grau de pesquisa no nível de espécie**.
  - **Crédito:** copiar exatamente a linha de crédito da observação, ex.: "© Nome (via iNaturalist), alguns direitos reservados (CC BY-NC)".
- **Wikimedia Commons:**
  - A API devolve autor, licença e se exige crédito em cada arquivo (campos de metadados, como "Artist" e "LicenseShortName").
  - **Cuidado:** no Commons ninguém confere a identificação da espécie. Uma foto de "cobra-coral" pode ser de uma falsa-coral.
- **Regra de identificação:** grau de pesquisa no nível de espécie (iNaturalist) ou nome científico na página do arquivo (Commons), **mais** a conferência do verificador-dados, que abre a foto e procura a característica da espécie. Em caso de dúvida, a decisão é do Arthur. Para casos difíceis (ex.: coral verdadeira vs. falsa), anotar na ficha qual característica confirmou a espécie.

### 2.11 Vídeo (o recorte em loop)
- **Campos:** iguais aos da foto, mais o trecho usado (início e fim em segundos).
- **Macaulay Library (Cornell):**
  - **O que confirmei:** não achei API pública. Eles permitem **incorporar (embed)** o player deles em sites, **só para uso não comercial**, e o crédito aparece sozinho. **Baixar e recortar** o vídeo exige pedido pelo help desk (pedidos de pesquisa são gratuitos; usos comerciais e alguns usos educativos pedem licença).
  - **Problema:** o player incorporado provavelmente não faz o "recorte em loop" sem controles que você imaginou. Para isso teríamos que pedir permissão vídeo a vídeo. **[A CONFIRMAR]**
- **Alternativa:** Wikimedia Commons também tem vídeos com licença livre (CC), que podemos recortar se a licença não for ND. Mesma regra de conferir a identificação.
- **Decidido (Arthur, 18/12):** procurar vídeos primeiro no Wikimedia Commons; pedir à Macaulay só o que faltar.

---

## 3. Exemplo de ficha montada

Só para visualizar (os valores entre <> ainda serão buscados, nada aqui é dado real):

```
Animal: onca-pintada
  status_revisao: rascunho
  nome_cientifico: Panthera onca (Linnaeus, 1758)
    fonte: Catalogue of Life | id: <id COL> | versão: 2026-04-18 | consultado: <data>
  grupo: Mamíferos (calculado da classe Mammalia)
  nome_comum: onça-pintada
  curiosidade: <texto> (só se houver)
    fonte: <artigo / instituição> | link: <link>
    fonte: ICMBio/SALVE | link: <link>
  biomas: [floresta tropical, ...]
    fonte: IUCN habitats | códigos originais: <códigos> | avaliação: <id>
  conservacao_global: <categoria>
    fonte: IUCN | avaliação de <ano> | versão: <versão>
  conservacao_brasil: <categoria>
    fonte: ICMBio/SALVE | portaria: <nº>
  foto:
    origem: iNaturalist | observação: <id> | grau de pesquisa: espécie
    autor: <nome> | licença: CC BY-NC | recortada: sim
    conferido por: Arthur em <data> | característica usada: <padrão das rosetas>
```

---

## 4. Primeira leva: 24 animais (aprovada)

Critério: cobrir os 8 biomas e os 6 grupos, misturar animais famosos com alguns brasileiros (para testar o ICMBio) e incluir de propósito alguns "casos difíceis" para testar as regras. **Nenhum status de conservação foi preenchido aqui**: isso será buscado na fonte.

| # | Nome comum | Nome científico | Grupo | Bioma principal | Por que está na lista |
|---|---|---|---|---|---|
| 1 | Raposa-do-ártico | *Vulpes lagopus* | Mamíferos | Tundra | Clássico da tundra |
| 2 | Coruja-das-neves | *Bubo scandiacus* | Aves | Tundra | Ave da tundra |
| 3 | Alce | *Alces alces* | Mamíferos | Taiga | Símbolo da taiga |
| 4 | Rã-da-floresta | *Lithobates sylvaticus* | Anfíbios | Taiga | Congela no inverno e sobrevive |
| 5 | Onça-pintada | *Panthera onca* | Mamíferos | Floresta tropical | Brasileira, testa ICMBio |
| 6 | Harpia | *Harpia harpyja* | Aves | Floresta tropical | Brasileira |
| 7 | Perereca-de-olhos-vermelhos | *Agalychnis callidryas* | Anfíbios | Floresta tropical | Fotos fáceis de achar |
| 8 | Cobra-coral-verdadeira | *Micrurus corallinus* | Répteis | Floresta tropical (Mata Atlântica) | **Caso-teste** da regra de identificação (vs. falsas-corais) |
| 9 | Elefante-africano-da-savana | *Loxodonta africana* | Mamíferos | Savana | Separado do elefante-da-floresta há poucos anos: testa taxonomia |
| 10 | Avestruz | *Struthio camelus* | Aves | Savana | Ave da savana |
| 11 | Lobo-guará | *Chrysocyon brachyurus* | Mamíferos | Savana (Cerrado) | Brasileiro, testa ICMBio |
| 12 | Feneco | *Vulpes zerda* | Mamíferos | Deserto | Clássico do deserto |
| 13 | Monstro-de-gila | *Heloderma suspectum* | Répteis | Deserto | Réptil do deserto |
| 14 | Besouro-da-névoa | *Onymacris unguicularis* | Invertebrados | Deserto (Namibe) | Bebe água da neblina |
| 15 | Baleia-azul | *Balaenoptera musculus* | Mamíferos | Oceano aberto | Seu exemplo do vídeo |
| 16 | Tubarão-branco | *Carcharodon carcharias* | Peixes | Oceano aberto | Peixe cartilaginoso |
| 17 | Tartaruga-de-pente | *Eretmochelys imbricata* | Répteis | Recifes de coral | Ocorre no Brasil |
| 18 | Peixe-palhaço | *Amphiprion ocellaris* | Peixes | Recifes de coral | Muito procurado |
| 19 | Coral-chifre-de-veado | *Acropora cervicornis* | Invertebrados | Recifes de coral | Mostra que coral é animal |
| 20 | Boto-cor-de-rosa | *Inia geoffrensis* | Mamíferos | Água doce | Brasileiro |
| 21 | Pirarucu | *Arapaima gigas* | Peixes | Água doce | **Caso-teste**: o gênero foi revisado e há debate sobre quantas espécies existem |
| 22 | Axolote | *Ambystoma mexicanum* | Anfíbios | Água doce | Anfíbio famoso |
| 23 | Tigre | *Panthera tigris* | Mamíferos | Floresta tropical | Pedido do Arthur (20/12). Testa subespécies (2 reconhecidas desde 2017 pelo Cat Specialist Group da IUCN) |
| 24 | Orca | *Orcinus orca* | Mamíferos | Oceano aberto | Pedido do Arthur (20/12). Testa ecótipos e proposta de 2024 de separar espécies |

Contagem por grupo (com tigre e orca, 20/12): 10 mamíferos, 3 aves, 3 répteis, 3 anfíbios, 3 peixes, 2 invertebrados. **Lista aprovada pelo Arthur em 18/12/2026; tigre e orca acrescentados em 20/12/2026.**

**Regra de subespécies (decidida em 20/12/2026):** um card por espécie, seguindo o Catalogue of Life. Subespécies, ecótipos e populações aparecem numa seção "Subespécies e populações" dentro da ficha, cada uma com onde vive, tamanho e alimentação, e cada dado com sua fonte. Se uma subespécie for reconhecida como espécie, ganha card próprio.

Os nomes científicos acima são os de uso corrente, mas **ainda serão conferidos no Catalogue of Life** antes de entrar no site. **[A CONFIRMAR]**

---

## 5. Perguntas para você

1. ~~Trocar "Classe" por "Grupo"~~ **Decidido: sim, o filtro se chama "Grupo".**
2. ~~Recusar licença ND~~ **Decidido: fotos e vídeos ND ficam de fora.**
3. ~~Vídeos: Commons primeiro?~~ **Decidido: Commons primeiro, Macaulay só para o que faltar.**
4. ~~Textos próprios?~~ **Decidido: textos próprios, citando a fonte, com um campo de curiosidade inusitada quando houver fonte confiável.**
5. ~~Trocar animais?~~ **Decidido: lista de 22 aprovada como está.**
6. ~~Quem confere?~~ **Decidido em 31/12: o verificador-dados aprova os casos normais e o Arthur decide os duvidosos.**

---

## 6. Tecnologias aprovadas

Registrado em 18/12/2026:
- **Site (front-end):** HTML, CSS e JavaScript.
- **Servidor (back-end):** Python com FastAPI.
- **Scripts de coleta de dados das fontes:** Python.
- **Banco de dados:** PostgreSQL.
- **Versionamento:** GitHub.
- Hospedagem: ainda a decidir, mais para o fim.

---

## 7. Fontes consultadas para este documento

- Catalogue of Life, uso e API: https://catalogueoflife.org/about/colusage e metadados/licença: https://catalogueoflife.org/data/metadata
- IUCN Red List API (token, termos): https://iucn-uk.github.io/iucnredlist
- GBIF, citação e derived datasets: https://gbif.org/citation-guidelines
- Animal Diversity Web, condições de uso: https://animaldiversity.org/about/use_conditions
- iNaturalist, regras da API: https://inaturalist.org/pages/developers
- iNaturalist, critério de grau de pesquisa: https://help.inaturalist.org/support/solutions/articles/151000169936
- iNaturalist, licenças e crédito de fotos: https://blogs.ifas.ufl.edu/ifascomm/2025/09/03/research-grade-photos-on-inaturalist-how-to-find-them-and-how-to-use-them/
- Macaulay Library, pedidos e embed: https://support.ebird.org/support/solutions/articles/48001064551
- ICMBio, SALVE: https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/fauna-brasileira/salve
- Portaria MMA 148/2022: https://www.gov.br/icmbio/pt-br/assuntos/centros-de-pesquisa/cemave/arquivos/portaria-148-2022.pdf
