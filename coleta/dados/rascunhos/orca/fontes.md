# Orca (Orcinus orca): fontes, lacunas e dúvidas

Status: rascunho. Consulta em 31/12/2026. Valores, links e trechos estão em `ficha.json`.

## Fontes principais usadas
- Classificação: Catalogue of Life, COL26 Base (https://doi.org/10.48580/dgzzv), táxon 74SZC. O COL reconhece uma só espécie, sem subespécies na lista.
- Conservação: IUCN pelo GBIF (DD). Ano 2017 pelos metadados do DOI da avaliação no Crossref.
- Alimentação: EltonTraits (tipo) e Animal Diversity Web (alimentos).
- Onde vive: Mammal Diversity Database 2.5; só o Brasil como país, como faz `gravar_filtros`.
- Hábitos, tamanho, peso e bioma: Animal Diversity Web.
- Tipos de orca: pôster da NOAA/SWFSC; proposta de divisão: Morin et al., 2024.
- Curiosidade: Brent et al., 2015. Li o resumo (Europe PMC), não o artigo completo.

## Campos vazios e onde procurei
- Conservação nacional (Brasil): o SALVE (https://salve.icmbio.gov.br) é uma página em JavaScript com reCAPTCHA, que não contornei. Não achei ficha com DOI para Orcinus orca no DataCite nem no Crossref. O link da Portaria MMA 148/2022 citado em `docs/estrutura-de-dados.md` devolveu 404.
- Tendência da população: exige a API da IUCN, e o `.env` não tem token. O site da IUCN não foi lido.
- Habitats e países pela avaliação da IUCN: mesmo motivo. O bioma vem da ADW, que o documento aceita só como apoio.
- Peso das fêmeas em número: a ADW só diz que é um pouco menor.
- Tamanho dos tipos B pequeno (Gerlache) e D: o pôster não dá número. Eisert (2026) traz só estimativas calculadas (5,7 m e 6,1 m para machos), que não usei.
- Vídeo: há arquivos no Commons (por exemplo, "Killer whales swimming in the wild.webm"), mas não os abri; campo vazio.

## Divergências que encontrei
- Número de espécies: o COL tem uma; o MDD 2.5 já separa Orcinus ater e Orcinus rectipinnus (os países usados são os da linha O. orca dele). Morin et al. (2024) propõe a divisão; Eisert (2026) escreve O. o. ater e O. o. rectipinnus, como subespécies. A lista da Society for Marine Mammalogy devolveu 403 e não foi lida. Por decisão do Arthur, fica um card só.
- Ordem: Cetacea no COL e na ADW; Artiodactyla no MDD e no conjunto da IUCN no GBIF. A ficha segue o COL.
- Tamanho máximo: ADW dá 9,75 m (machos); a página da NOAA (https://www.fisheries.noaa.gov/species/killer-whale) diz até 32 pés (cerca de 9,8 m) e até 11 toneladas.
- Nadadeira das costas: ADW, até 1,8 m; Morin et al. (2024), até 2,25 m nas residentes.
- Gestação: ADW, cerca de 14 meses (e faixa de 12 a 18); NOAA, 15 a 18 meses. Não entrou no texto.
- Massa média: ADW 7.200 kg (machos); o campo do AnAge na mesma página dá 3.988 kg e o EltonTraits, 4.300 kg (sem separar sexo).
- A ADW diz que há pouca ou nenhuma migração; o pôster diz que o tipo A provavelmente migra. Não entrou nos textos gerais.
- Dieta do tipo de Bigg: a página da NOAA cita mamíferos marinhos e lulas; o pôster, mamíferos marinhos.

## Para o verificador-dados
- A ADW foi escrita por estudante, em 2009.
- O pôster da NOAA não tem data impressa.
- A observação recomendada tem uma identificação individual como O. o. rectipinnus; o consenso é Orcinus orca.

## Fotos
- Recomendada: `inat-375643021.jpg` (um só animal, saltando, centralizado, sem marca d'água, já em 3:4).
- Alternativa: `commons-anim1110.jpg` (rosto e mancha do olho mais claros, mas com grão e precisa de corte).
- Descartada: iNaturalist 332657550 (espia-fora-d'água, muito boa, mas com marca d'água do autor embaixo). Se o verificador aceitar cortar a marca, vale rever.
- O Commons veio primeiro na busca; não achei nele, entre as que olhei, foto melhor de um só animal em vida livre.

## Para o dev (o pesquisador não altera esses arquivos)
- `filtros_primeiros_animais.csv`: falta a linha `Orcinus orca,Orcinus orca,sim`.
- `textos_fichas.csv`: faltam as quatro linhas de `textos` da ficha.
- `gravar_filtros` grava `ano_avaliacao = NULL`; o ano 2017 precisa de outro caminho.
- Nada lê ainda a seção "Subespécies e populações" de `ficha.json`, e o site pode não ter onde mostrá-la.
