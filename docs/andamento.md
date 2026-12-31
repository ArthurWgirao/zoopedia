# Andamento

## Tarefa atual
- Fila: card da orca (*Orcinus orca*), do começo ao fim.
- Branch: `ficha-orca` (criada de `main` em 31/12/2026), só neste computador, sem PR.
- Etapa: construção, fase A (dev): código, migração, CSVs, foto e tela, ensaiados em banco de teste. O banco local ainda não foi alterado.
- Decisões do Arthur: foto 1 (iNaturalist 337304074) e publicar com a conservação no Brasil vazia. Registro: `coleta/dados/aprovacoes.md`.
- Próximo passo: revisor confere a fase A; com APROVADO, fase B (dev aplica a migração no banco local, grava e publica a orca); depois revisor, qa, design e analista-pr.
- Plano do arquiteto, com critérios de aceite: `coleta/dados/brutos/plano-orca.md` (só neste computador).
- Para o dev: linhas em `filtros_primeiros_animais.csv`, `textos_fichas.csv` e `primeira_leva.csv`; caminho para gravar o ano da avaliação da IUCN (`gravar_filtros` grava vazio); seção "Subespécies e populações" no site; card, foto cortada e créditos. Depois, revisor, qa, design e analista-pr.
