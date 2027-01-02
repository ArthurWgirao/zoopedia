# Andamento

## Próxima tarefa: conservação da orca no Brasil e harpia (mesmo lote)
- Branch: `fichas-orca-harpia`, já criada a partir da `main`, só neste computador. Use esta branch, não crie outra.
- Etapa: orca com a conservação no Brasil APROVADA, ainda fora do site. Harpia em rascunho, 23 de 25 trechos achados pelo conferidor; pesquisador ajustando o formato das duas fichas para a importação. Depois, verificador-dados (harpia inteira; orca só o que mudou).
- Já feito na branch: "domínio público" saiu das licenças aceitas em `docs/ficha.md`, por decisão do Arthur em 31/12/2026. Vai na PR deste lote.
- A saber: a conservação no Brasil ainda não tem coluna no banco nem lugar no site. O pesquisador traz o dado; o dev, com o arquiteto se precisar, cria o caminho.
- Próximo passo: dev executa `coleta/dados/brutos/plano-importacao.md` (só neste computador); revisor, qa e design; coordenador aplica a migração 007 e publica orca e harpia; analista-pr. O ensaio e a publicação precisam do Docker ligado.

## Última entrega
- Orca publicada no banco local (PR 2) e equipe atualizada (PR 3), em 31/12/2026.
- Pendência: o banco `zoopedia_teste` ainda existe, para o Arthur apagar.
