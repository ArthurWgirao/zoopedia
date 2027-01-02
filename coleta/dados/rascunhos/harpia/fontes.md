# Harpia (Harpia harpyja): fontes, lacunas e dúvidas

Status: rascunho. Consulta em 2027-01-01. Valores, links e trechos estão em `ficha.json`.

## O que mudou em relação ao que está no site
Novo:
- Ano da avaliação da IUCN: 2021 (estava vazio). Metadados do DOI da avaliação 197957213, a mesma que o conjunto da IUCN no GBIF aponta para a categoria VU.
- Fonte para o bioma (floresta tropical, mesmo valor): Animal Diversity Web.
- Fonte para o nome comum (Harpia, mesmo valor): Catalogue of Life, pelo GBIF.
- Outro nome: Gavião real (Catálogo Taxonômico da Fauna do Brasil, que escreve "gavião-real"; sem hífen no site).
- Conservação no Brasil: não consta na lista oficial (Portaria MMA 1.704/2026).
- Principais alimentos e texto de alimentação (Animal Diversity Web).
- Autoria, classificação e identificadores do COL e do GBIF.

Corrigir no site:
- Foto: o site marca `cortada: true`, mas `harpia.jpg` (1200 x 1600) é o quadro inteiro do original (3456 x 4608, já 3:4), só reduzido. Conferido a olho contra a miniatura do Commons. Na ficha, `cortada: false`.

Sem mudança (fonte reaberta, sustenta o que está no site): textos de curiosidade, hábitos, tamanho e peso; categoria VU; tipo de alimentação (carnívoro, 100%); continentes; Brasil; autor e licença da foto.

## Trechos que o `conferir_ficha.py` não confirma
- `conservacao_brasil`: PDF. Texto do PDF pesquisado por comando por Harpia, harpyja, Vultur e Thrasaetus, sem ocorrência. O trecho mostra outros Accipitridae da lista, pois a ausência não tem trecho próprio. Cópia em `coleta/dados/brutos/portaria-mma-1704-2026.pdf`.
- `alimentacao.tipo`: o link é o do figshare; o trecho é a linha de `coleta/dados/brutos/eltontraits_aves.txt` (SpecID 4847; colunas Diet-Inv, Vend, Vect, Vfish, Vunk, Scav, Fruit, Nect, Seed, PlantO).
- Nos avisos "a página não cita Harpia harpyja": são respostas da API do GBIF para o taxonKey 2480516, que não repetem o nome.
- Catalogue of Life, GBIF e IUCN: o `link` é o da API (o script lê); a página para o site está em `link_pagina`. A página da IUCN não foi aberta.

## Campos vazios e onde procurei
- Tendência da população: o `.env` não tem token da IUCN; o registro do conjunto da IUCN no GBIF não a traz.
- Habitats e países pela avaliação da IUCN: mesmo motivo (speciesProfiles e distributions do GBIF, sem habitat).
- Vídeo: não procurei (fora da tarefa).
- Subespécies e populações: o COL não lista táxons abaixo da espécie 6LF7D.

## Divergências e ressalvas
- Nome comum: SALVE pede reCAPTCHA e não foi aberto. O COL traz "harpia" entre vários nomes; o Catálogo da Fauna do Brasil traz só "gavião-real". Mantive Harpia.
- Tamanho: a fonte principal seria a ADW (corpo de 89 a 102 cm no texto, 89 a 109 cm no quadro; envergadura 2 m). O site usa o Peregrine Fund ("1 m" e "até 2 m"), que sustenta o texto, então não troquei. Nenhuma das duas separa o comprimento por sexo.
- Peso: Miranda et al. (2021) dá médias de 5,9 kg (macho) e 7,3 kg (fêmea), citando outra referência que não abri; ADW diz média de 5 a 8 kg e de 7 a 9 kg; Peregrine Fund, 4 a 9 kg.
- Conservação: a ADW (2011) está desatualizada (diz "least concern" no texto e "Near Threatened" no quadro). Vale VU.
- Reprodução: ADW e Peregrine Fund falam em um filhote a cada 2 ou 3 anos, compatível com o ciclo de 30 a 36 meses do artigo.
- Onde vive: o COL diz "Middle America", mapeado como América Central. A ADW diz que a espécie chega ao sul do México, que o projeto conta como América do Norte (`coleta/paises.py`). Não acrescentei continente.
- Hábitos: o texto diz que localiza presas pela visão (ADW); o Peregrine Fund acrescenta que também usa a audição.

## Foto
- Recomendada: `harpia.jpg`, a atual. Não busquei outras, como pediu a tarefa.
- Ressalvas: o animal ocupa quase toda a altura do card (acima de 90% na altura), o penacho chega perto do topo, a ave é de zoológico e as cores parecem levemente tratadas.

## Para o dev
- `filtros_primeiros_animais.csv`: a linha da harpia não tem `ano_avaliacao` (2021, VU, fonte: Crossref, acessada em 2027-01-01).
- `frontend/js/dados-animais.js`: rever `cortada` da harpia.
