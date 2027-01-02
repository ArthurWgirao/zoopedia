# Decisões da Zoopédia

Registro das decisões de estrutura, da mais antiga para a mais nova. Cada uma diz o contexto, o que foi decidido, o motivo e o que se ganha e se perde.

## 2026-12-25 — Gravação das espécies da primeira leva (parte 7d)

**Contexto:** As 24 espécies de `coleta/dados/primeira_leva.csv` precisam entrar na tabela `especies`. O nome comum e o bioma do CSV não têm fonte registrada. A rã *Boreorana sylvatica* não é achada no GBIF pelo nome aceito (backbone de 2023), só pelos sinônimos *Lithobates sylvaticus* e *Rana sylvatica*.

**Decisão:** Um script, `coleta/gravar_especies.py`, numa só transação, obtém os ids das fontes com `garantir_fonte`, confere cada nome no Catalogue of Life (ou no GBIF quando `autoridade = "gbif"`) e grava com `INSERT ... ON CONFLICT (nome_cientifico) DO NOTHING`. Nome comum e bioma ficam fora (NULL / sem linha) até haver fonte. Se o nome aceito ou o grupo vier diferente do CSV, a espécie é pulada com aviso. O `gbif_id` vem do match EXACT pelo nome aceito; se não houver, o script procura os sinônimos de nível espécie que o Catalogue of Life lista para aquele `col_id` e tenta cada um no GBIF, imprimindo qual sinônimo foi usado. Se nenhum der EXACT, o `gbif_id` fica NULL.

**Motivo:** Reaproveita o código existente, pode ser rodado de novo sem duplicar e não grava dado sem fonte. Os sinônimos vêm da mesma autoridade (Catalogue of Life), então a ligação com o GBIF continua baseada em fonte, não em escolha manual.

**Consequências:** Ganha-se a tabela `especies` confiável e repetível, e a rã fica ligada às ocorrências do GBIF. Perde-se, por ora, o nome comum e o bioma nos cards. O código ganha um passo a mais (a busca por sinônimo), que só é usado quando o nome aceito falha no GBIF.

## 2026-12-27 — Dados dos filtros novos

**Contexto:** O design aprovado pede filtros por conservação, alimentação e onde vive. O banco já tinha `conservacao` e `locais`, mas faltavam o tipo de alimentação e uma lista fixa de continentes.

**Decisão:** A migração `003_filtros.sql` cria `tipo_alimentacao` em `especies`, com fonte obrigatória e um só valor por espécie, e limita `locais.continente` a oito valores. "Ocorre no Brasil" vem de `pais_codigo = 'BR'`. No site, cada animal passa a ter `conservacao`, `tipoAlimentacao` e `locais`, sempre com fonte. A API e os campos de foto (corte e ponto focal) ficam para outra etapa.

**Motivo:** É a menor mudança que mantém a regra de não ter dado sem fonte.

**Consequências:** Os filtros funcionam, mas ficam apagados até a coleta dos dados. Falta de dado não vira "Não avaliado", que é uma categoria da IUCN. Quem marcar "Carnívoro" não verá insetívoros nem filtradores.

## 2026-12-27 — Fundos dos biomas e animais de exemplo

**Contexto:** Os fundos desfocados do design não têm crédito nem licença, e o repositório é público. Os animais fictícios entrariam nas contagens dos filtros.

**Decisão:** Os fundos ficam em `frontend/img/biomas/`, fora do Git, até serem trocados por imagens com licença. Os animais de exemplo só aparecem abrindo o site com `?exemplos` no fim do endereço.

**Motivo:** Nada sem licença vai para o repositório, e a página normal mostra só animais reais.

**Consequências:** Em outro computador, os biomas mudam só de cor até os fundos terem licença. A ficha completa pode ser testada antes de haver dados conferidos.

## 2026-12-27 — Coleta de conservação, alimentação e onde vive

**Contexto:** Os filtros existiam, mas sem dados, e ainda não há API.

**Decisão:** `gravar_filtros.py` grava no banco, em rascunho, a categoria da IUCN (pelo GBIF), a dieta do EltonTraits e os continentes do Mammal Diversity Database e do Catalogue of Life. `aprovar_fichas.py` publica o que o usuário conferiu, e `gerar_dados_site.py` leva as fichas publicadas para `frontend/js/dados-coletados.js`. As bases baixadas ficam fora do Git, com versão, DOI e MD5 no código. Regras aprovadas: 90% ou mais de origem animal é carnívoro, 90% ou mais vegetal é herbívoro, o resto é onívoro, e a parte menor é informada na ficha; a América Central vai de Belize ao Panamá e o México é América do Norte. A baleia azul é filtradora pela página da NOAA.

**Motivo:** O banco continua sendo a origem dos dados, e nada aparece no site sem a aprovação do usuário.

**Consequências:** É preciso gerar o arquivo de novo a cada publicação, até existir a API. A lista de países fica fora até ser conferida com a IUCN, porque a base usada inclui países onde a espécie já não vive (tigre no Laos, lobo nos Emirados). Por ora, só o Brasil é gravado. Falta confirmar se a harpia ocorre no México.

## 2026-12-27 — Insetívoros, dados duvidosos e aprovação das fichas

**Contexto:** A regra de 90% classificaria um tamanduá como carnívoro. O GBIF responde "NE" (não avaliado) quando a IUCN não tem registro da espécie. A aprovação publicava as fichas pelo nome, sem mostrar os valores.

**Decisão:** Animal não marinho com 90% ou mais de invertebrados na dieta é insetívoro. "NE" sem registro da IUCN é tratado como falta de dado. Nas aves, registro duvidoso entra como "incerta", e introduzido ou ausente não entra. Se a fonte principal vier vazia, os locais antigos ficam; se algum sumir, a coleta avisa. `aprovar_fichas.py` mostra cada valor com a fonte e só publica depois de a pessoa digitar "sim".

**Motivo:** Nenhum dado deve mudar, sumir ou ser publicado sem alguém ver.

**Consequências:** "Insetívoro" inclui quem come outros invertebrados, como minhocas, porque a fonte não separa insetos. Uma categoria "não avaliado" verdadeira precisará de outra fonte.

## 2026-12-31 — Equipe de agentes e status "aguardando Arthur"

**Contexto:** As fichas passam a ser pesquisadas e conferidas por agentes. Os casos duvidosos precisam esperar a decisão do Arthur sem se confundir com os rascunhos.

**Decisão:** A migração `005_status_aguardando_arthur.sql` acrescenta o status "aguardando Arthur" às fichas, sem exigir data de conferência. `aprovar_fichas.py` publica a partir de "rascunho" ou "aguardando Arthur", e `gravar_filtros.py` não altera ficha que espera decisão. O verificador-dados aprova os casos normais, e o Arthur decide os duvidosos.

**Motivo:** É a menor mudança que separa o que ainda está em pesquisa do que depende do Arthur.

**Consequências:** O banco já criado precisa receber a migração à mão. Para desfazer, volte essas fichas a "rascunho" e recrie as duas regras da tabela `fichas` como estavam na migração 001.

## 2026-12-31 — Subespécies e populações, e ano da avaliação da IUCN

**Contexto:** A ficha da orca descreve dez tipos da espécie, cada dado com a sua fonte, e o banco não tinha onde guardá-los. O ano da avaliação da IUCN também não tinha fonte própria, e a coleta o deixava sempre vazio, porque o GBIF não informa o ano.

**Decisão:** A migração `006_ano_avaliacao_e_populacoes.sql` cria a tabela `populacoes`, com um texto por linha e fonte obrigatória, e a coluna `conservacao.fonte_ano_id`: ano e fonte só existem juntos. Os textos ficam em `coleta/dados/populacoes.csv` e são gravados por `gravar_populacoes.py`. O ano fica em `filtros_primeiros_animais.csv`, com a categoria daquela avaliação, e `gravar_filtros.py` só o grava se a categoria atual do GBIF for a mesma. No site, a ficha ganha a seção "Subespécies e populações", com um marcador de fonte em cada texto, e "Avaliação de 2017" embaixo da categoria.

**Motivo:** Segue o caminho que já existia, do CSV ao site, e mantém a regra de não ter dado sem fonte. Um ano que não é da categoria mostrada seria um dado falso.

**Consequências:** A seção e o ano só aparecem nas fichas que têm esses dados; as outras não mudam. O banco já criado precisa receber a migração à mão. Para desfazer, junto com a volta do código:

```sql
BEGIN;
DROP TABLE populacoes;
UPDATE conservacao SET ano_avaliacao = NULL, fonte_ano_id = NULL WHERE fonte_ano_id IS NOT NULL;
ALTER TABLE conservacao DROP CONSTRAINT ano_com_fonte, DROP COLUMN fonte_ano_id;
COMMIT;
```

Este SQL apaga os textos de populações do banco e não deve ficar em `database/migracoes/`, porque o Docker o rodaria ao criar um banco novo.

## 2027-01-01 — Conservação no Brasil e importação da ficha com um comando

**Contexto:** A categoria da IUCN vale para o mundo todo, e faltava a situação no Brasil. Além disso, cada ficha aprovada precisava ser passada à mão para três CSVs e para `dados-animais.js`, o que pede um desenvolvedor a cada animal.

**Decisão:** A migração `007_conservacao_brasil_e_fotos.sql` cria a tabela `conservacao_brasil`, separada da IUCN, e completa `midias` com arquivo, versão da licença, corte e ponto focal. "Não consta" é uma situação própria, e não uma categoria: não entra no filtro nem na escala da IUCN. As siglas são as das Portarias MMA nº 1.704/2026 e GM/MMA nº 1.667/2026; "CR (PE)" é "criticamente em perigo (possivelmente extinta)".

`importar_ficha.py` lê o `ficha.json`, valida, corta a foto, mostra o que é novo, o que mudou e o que some, e publica no banco e no site. Ele só publica a versão aprovada: o código da versão, calculado a partir do conteúdo, precisa estar no registro de aprovações. Espécie com `ficha.json` é pulada por `gravar_filtros.py`, `gravar_textos.py` e `gravar_populacoes.py`. No site, nome, bioma e foto que vêm do banco valem sobre os de `dados-animais.js`, e um animal que só está no banco também vira card. A biblioteca Pillow, gratuita, entra para cortar a foto.

**Motivo:** O que é publicado passa a ser exatamente o que foi conferido, sem cópia à mão, e um animal novo não precisa de mudança no código.

**Consequências:** Os animais passam do CSV para o `ficha.json` um a um, e os dois caminhos convivem até lá. Se o banco e o site estiverem diferentes, a importação para. Vídeo, tendência da população e outros países ainda não são importados. O banco já criado precisa receber a migração à mão:

```bash
docker compose exec -T banco sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < database/migracoes/007_conservacao_brasil_e_fotos.sql
```

Para desfazer, junto com a volta do código:

```sql
BEGIN;
DROP TABLE conservacao_brasil;
ALTER TABLE midias DROP COLUMN arquivo, DROP COLUMN licenca_versao,
  DROP COLUMN cortada, DROP COLUMN redimensionada, DROP COLUMN posicao,
  DROP COLUMN posicao_ficha;
COMMIT;
```

Este SQL apaga a conservação no Brasil e os dados de arquivo das fotos. Como o anterior, não deve ficar em `database/migracoes/`.
