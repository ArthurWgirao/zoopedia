# Andamento

## Próxima tarefa: conservação da orca no Brasil e harpia (mesmo lote)
- Branch: `fichas-orca-harpia`, já criada a partir da `main`, só neste computador. Use esta branch, não crie outra.
- Etapa: orca e harpia publicadas no banco local em 01/01/2027, com revisor, verificador, qa e design aprovando. Ensaio aprovado, menos o SQL de desfazer, que a trava não deixa testar. Falta o analista-pr.
- Já feito na branch: "domínio público" saiu das licenças aceitas em `docs/ficha.md`, por decisão do Arthur em 31/12/2026. Vai na PR deste lote.
- A saber: a conservação no Brasil ainda não tem coluna no banco nem lugar no site. O pesquisador traz o dado; o dev, com o arquiteto se precisar, cria o caminho.
- Próximo passo: com o Docker ligado, fazer o ensaio (passos 1 a 5 do plano e roteiro da entrega do dev em `coleta/dados/brutos/ensaio-007.md`); qa e design; coordenador aplica a 007, registra a versão em `aprovacoes.md` e publica orca e harpia; analista-pr.

## Teste automático das fichas (fila, item 3)
- Mesma branch `fichas-orca-harpia`. Aprovado pelo revisor em b0d5fcb, na segunda rodada. Nenhum problema nos 12 animais. Falta o qa, junto com o lote acima.

## Em paralelo, sem depender do banco: auditoria, lote 1
- Branch: `auditoria-lote-1`, criada a partir de `fichas-orca-harpia`, porque usa o formato novo da ficha. Só entra na `main` depois dela.
- Animais, nesta ordem: baleia azul, urso polar, lobo cinzento, onça pintada, elefante africano. Um commit por animal.
- Etapa: pesquisador na baleia azul.
- Com o Docker ligado: voltar a `fichas-orca-harpia`, fechar aquele lote primeiro e só então publicar este.

## Como o processo se saiu no aquecimento (para o relatório)
- Devoluções, todas resolvidas: harpia 1 (faltava o México, território e "casais para a vida toda" sem apoio); importação 1 (3 apontamentos); teste das fichas 1 (2 apontamentos).
- Travas: leituras de `aprovacoes.md` e comandos que só citavam palavras proibidas foram barrados, e ninguém contornou. O SQL de desfazer a migração 007 não foi testado por causa da trava.
- Docker desligado segurou o lote até o Arthur abri-lo.
- Qa e design rodaram juntos e usaram a mesma porta; o qa refez o teste. A ajustar: cada agente escolher uma porta livre.

## Última entrega
- Orca publicada no banco local (PR 2) e equipe atualizada (PR 3), em 31/12/2026.
- Pendência: o banco `zoopedia_teste` ainda existe, para o Arthur apagar.
