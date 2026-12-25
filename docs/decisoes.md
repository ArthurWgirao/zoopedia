# Decisões da Zoopédia

Registro das decisões de estrutura, da mais antiga para a mais nova. Cada uma diz o contexto, o que foi decidido, o motivo e o que se ganha e se perde.

## 2026-12-25 — Gravação das espécies da primeira leva (parte 7d)

**Contexto:** As 24 espécies de `coleta/dados/primeira_leva.csv` precisam entrar na tabela `especies`. O nome comum e o bioma do CSV não têm fonte registrada. A rã *Boreorana sylvatica* não é achada no GBIF pelo nome aceito (backbone de 2023), só pelos sinônimos *Lithobates sylvaticus* e *Rana sylvatica*.

**Decisão:** Um script, `coleta/gravar_especies.py`, numa só transação, obtém os ids das fontes com `garantir_fonte`, confere cada nome no Catalogue of Life (ou no GBIF quando `autoridade = "gbif"`) e grava com `INSERT ... ON CONFLICT (nome_cientifico) DO NOTHING`. Nome comum e bioma ficam fora (NULL / sem linha) até haver fonte. Se o nome aceito ou o grupo vier diferente do CSV, a espécie é pulada com aviso. O `gbif_id` vem do match EXACT pelo nome aceito; se não houver, o script procura os sinônimos de nível espécie que o Catalogue of Life lista para aquele `col_id` e tenta cada um no GBIF, imprimindo qual sinônimo foi usado. Se nenhum der EXACT, o `gbif_id` fica NULL.

**Motivo:** Reaproveita o código existente, pode ser rodado de novo sem duplicar e não grava dado sem fonte. Os sinônimos vêm da mesma autoridade (Catalogue of Life), então a ligação com o GBIF continua baseada em fonte, não em escolha manual.

**Consequências:** Ganha-se a tabela `especies` confiável e repetível, e a rã fica ligada às ocorrências do GBIF. Perde-se, por ora, o nome comum e o bioma nos cards. O código ganha um passo a mais (a busca por sinônimo), que só é usado quando o nome aceito falha no GBIF.
