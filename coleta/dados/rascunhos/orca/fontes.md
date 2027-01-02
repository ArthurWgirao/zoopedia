# Orca (Orcinus orca): fontes, lacunas e dúvidas

Status: rascunho. Consulta em 31/12/2026. Valores, links e trechos estão em `ficha.json`.

## Fontes principais usadas
- Classificação: Catalogue of Life, COL26 Base (https://doi.org/10.48580/dgzzv), táxon 74SZC. O COL reconhece uma só espécie, sem subespécies na lista.
- Conservação: IUCN pelo GBIF (DD). Ano 2017 pelos metadados do DOI da avaliação no Crossref.
- Alimentação: EltonTraits (tipo) e Animal Diversity Web (alimentos).
- Conservação no Brasil (consulta de 2027-01-01): a Portaria MMA 1.704/2026 não traz a orca nos Anexos I nem II (texto do PDF pesquisado por Orcinus, orca e gladiator, sem ocorrência). O campo diz só que ela não consta na lista, sem categoria. O trecho mostra os Delphinidae listados, pois a ausência não tem trecho próprio. O `conferir_ficha.py` não lê PDF: conferir à mão (cópia em `coleta/dados/brutos/portaria-mma-1704-2026.pdf`, página 16).
- Onde vive: Mammal Diversity Database 2.5; só o Brasil como país, como faz `gravar_filtros`.
- Tamanho e bioma: Animal Diversity Web. Hábitos: NOAA Fisheries. Peso: COSEWIC, 2008, p. 4.
- Tipos de orca: pôster da NOAA/SWFSC; proposta de divisão: Morin et al., 2024.
- Curiosidade: Brent et al., 2015. Li o resumo (Europe PMC), não o artigo completo.

## Campos vazios e onde procurei
- Tendência da população: exige a API da IUCN, e o `.env` não tem token. O site da IUCN não foi lido.
- Habitats e países pela avaliação da IUCN: mesmo motivo. O bioma vem da ADW, que o documento aceita só como apoio.
- Peso médio e peso máximo da espécie: as fontes divergem, então o texto traz só os registros de águas do Japão.
- Comprimento médio e altura da nadadeira dorsal: retirados do texto por divergência entre as fontes.
- Tamanho dos tipos B pequeno (Gerlache) e D: o pôster não dá número. Eisert (2026) traz só estimativas calculadas (5,7 m e 6,1 m para machos), que não usei. Para o Gerlache, o verificador indicou Durban (2021), mas https://repository.library.noaa.gov/view/noaa/63292 me devolveu 403.
- Vídeo: há arquivos no Commons (por exemplo, "Killer whales swimming in the wild.webm"), mas não os abri; campo vazio.

## Divergências que encontrei
- Número de espécies: o COL tem uma; o MDD 2.5 já separa Orcinus ater e Orcinus rectipinnus (os países usados são os da linha O. orca dele). Morin et al. (2024) propõe a divisão; Eisert (2026) escreve O. o. ater e O. o. rectipinnus, como subespécies. A lista da Society for Marine Mammalogy devolveu 403 e não foi lida. Por decisão do Arthur, fica um card só.
- Ordem: Cetacea no COL e na ADW; Artiodactyla no MDD e no conjunto da IUCN no GBIF. A ficha segue o COL.
- Comprimento máximo: ADW dá 9,75 m (machos) e 8,5 m (fêmeas); a NOAA diz até 32 pés (cerca de 9,8 m).
- A frase sobre o tamanho variar entre os tipos saiu do texto: a ADW, fonte do campo, não fala de tipos.
- Comprimento médio: ADW dá 8 m e 7 m; Eisert (2026) mostra tipos bem menores. Não entrou.
- Nadadeira das costas: ADW, até 1,8 m; Morin et al. (2024), até 2,25 m nas residentes. Não entrou.
- Peso: ADW dá média de 7.200 kg para machos; o AnAge citado na mesma página, 3.988 kg; EltonTraits, 4.300 kg; NOAA, até 11 toneladas americanas. COSEWIC (2008) dá 6.600 kg (macho) e 4.700 kg (fêmea) como maiores massas registradas, de águas do Japão; é o que a ficha usa, sem chamar de máximo da espécie. Morin et al. (2024) atribui os mesmos números às orcas de Bigg, citando um livro que não abri; não segui essa atribuição. O verificador apontou ainda CAN-REC (5.568 e 4.000 kg) e ADFG (links em verificacao.md). Peso do filhote: retirado (ADW 136 kg; FWS, segundo o verificador, 180 kg).
- Tamanho dos grupos: ADW diz até 50; o pôster diz 100 a 200 nas oceânicas. Não entrou número.
- Filhotes no grupo da mãe: Morin indica que fêmeas de Bigg se dispersam. Frase retirada.
- Gestação: ADW, cerca de 14 meses (faixa de 12 a 18); NOAA, 15 a 18 meses. Não entrou.
- A ADW diz que há pouca ou nenhuma migração; o pôster diz que o tipo A provavelmente migra. Não entrou.
- Dieta do tipo de Bigg: a página da NOAA cita mamíferos marinhos e lulas; o pôster, mamíferos marinhos.

## Para o verificador-dados
- A ADW foi escrita por estudante, em 2009.
- O pôster da NOAA não tem data impressa; os metadados do PDF dizem modificado em 2014-05-19.
- Bioma: o documento pede os habitats da IUCN como fonte principal; sem token, usei a ADW.
- País: só o Brasil é gravado (regra do `gravar_filtros`), e o site pode dar a entender que a orca só vive aqui.
- A observação recomendada tem uma identificação individual como O. o. rectipinnus; o consenso é Orcinus orca.

## Fotos
- Recomendada: `inat-337304074.jpg` (retrato da cabeça, mancha do olho muito nítida). Cortar para 1228 x 1638, esquerda 540, topo 0.
- Alternativa 1: `inat-218569923.jpg` (salto, quase o corpo todo; no corte o animal fica com só cerca de 34% da altura).
- Alternativa 2: `inat-375643021.jpg` (vista pelo ventre, sem olho nem mancha visíveis).
- Retirada: foto da NOAA no Commons (Anim1110), que o verificador considerou fora do padrão.
- Descartada: iNaturalist 332657550, por marca d'água. Nenhuma foto teve marca cortada.
- Commons: a busca trouxe como Featured/Quality de Orcinus orca cenas de caça com foca e uma orca em cativeiro (Loro Parque); nenhuma atende. No iNaturalist olhei miniaturas das observações mais votadas que passavam no filtro de licença e tamanho.
- O olho em si, preto sobre preto, não se distingue bem em nenhuma das três; a mancha do olho aparece em duas.

## Para o dev (o pesquisador não altera esses arquivos)
- `filtros_primeiros_animais.csv`: falta a linha `Orcinus orca,Orcinus orca,sim`.
- `textos_fichas.csv`: faltam as quatro linhas de `textos` da ficha.
- `gravar_filtros` grava `ano_avaliacao = NULL`; o ano 2017 precisa de outro caminho.
- Nada lê ainda a seção "Subespécies e populações" de `ficha.json`, e o site pode não ter onde mostrá-la.

## Links para o visitante (ajuste de 2027-01-01)
`link` é a página que o visitante abre; `link_api` é o endereço que o conferidor lê. Nenhum valor mudou.
- https://www.gbif.org/species/2440483 devolveu 403 a acesso automático (uma tentativa); o identificador vem da API.
- DOI da avaliação (2017): responde 302 para https://www.iucnredlist.org/species/15421/50368125, o mesmo endereço de `conservacao_global`. O site da IUCN não foi aberto.
