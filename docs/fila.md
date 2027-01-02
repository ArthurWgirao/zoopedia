# Fila de tarefas da Zoopédia

A equipe faz de cima para baixo, uma por vez. O Arthur acrescenta e muda a ordem.

## Primeira rodada: só esta tarefa

- [x] (feita em 31/12/2026, branch ficha-orca) Fichas: criar o card da orca (*Orcinus orca*) do começo ao fim: pesquisa, foto, conferência, publicação no banco local e PR. Está pronto quando o card aparece no site local, com foto, crédito, fontes e a ficha abrindo sem erro. Já decidido pelo Arthur: um card só, para a espécie *Orcinus orca* do Catalogue of Life. Tipos de orca e propostas de dividir a espécie ficam na seção "Subespécies e populações", com fonte, e não são motivo para chamar o Arthur.
- [x] (31/12/2026) PARAR AQUI

## Aquecimento: tarefas pequenas para testar o processo

- [x] (feita em 01/01/2027, branch fichas-orca-harpia) Fichas: na orca, preencher só a conservação no Brasil pela lista oficial de 2026 (docs/ficha.md). Vai no mesmo lote da harpia. Não refaça o resto da ficha.
- [x] (feita em 01/01/2027, branch fichas-orca-harpia) Fichas: conferir a harpia, que já está no site. Aproveite os dados existentes, procure fonte para bioma e nome comum e complete o ano da avaliação da IUCN. Campo sem fonte fica vazio.
- [x] (feita em 01/01/2027, branch fichas-orca-harpia, testes/test_telas.py) Código: criar um teste automático que confira, para cada animal do site, se a ficha abre sem erro e se a foto aparece com autor e licença. O teste só aponta problemas. O que ele achar vira tarefa nova nesta fila.
- [x] (feita em 30/12/2026, commit e5b0286: alce, coruja das neves, feneco e raposa do ártico) Fichas: corrigir a data de conferência dos 4 animais que ficaram com 31/12/2026. O certo é 30/12/2026. Confira no histórico quais são e se já não foi corrigida. Não mude mais nada neles.

## Depois do aquecimento

- [ ] Fichas: auditar os outros 10 animais do site, em dois lotes de 5, com os mesmos cuidados da harpia. Leve também os créditos das fotos para o banco, se ainda estiverem só no arquivo do site.

## Achados do revisor

Problemas em código antigo que o revisor encontrar entram aqui, depois das tarefas do Arthur.

- [ ] Código: na coleta, cinco nomes do Mammal Diversity Database não têm código de país (`coleta/paises.py`), e a espécie que tiver um deles para com "país sem código". Correção: Andaman and Nicobar Islands para IN, Ascension para SH, Prince Edward Islands para ZA, Faroe para FO, e ignorar Domesticated.
- [ ] Código: na ficha em telas de 390 px, ao rolar, o × fixo pode ficar por cima da seta de um grupo, e o toque ali fecha a ficha. Reservar espaço à direita das linhas dos grupos. (Achado do design.)
- [ ] Código: em `coleta/gravar_filtros.py`, validar nome, link e data da fonte do ano da avaliação, com mensagem clara. Fazer antes de preencher o ano da harpia.
- [ ] Código: as fotos dos cards carregam todas de uma vez, em 1200 x 1600 (`frontend/js/main.js`). Usar `loading="lazy"` e uma versão menor para o card, antes de o catálogo crescer.
- [ ] Código: `coleta/gerar_dados_site.py` faz várias consultas por espécie, em laço. Trocar por consultas em conjunto, antes de o catálogo crescer.
- [ ] Fichas: 11 cards (todos menos a orca) dizem que a foto foi cortada, mas o revisor viu que o arquivo é o quadro inteiro, só reduzido. Conferir na auditoria e corrigir o aviso onde for o caso.
- [ ] Código: em `coleta/importar_ficha.py`, avisar quando a ficha republicada deixar de trazer nome ou bioma e o site voltar ao texto escrito no card; e não presumir redução em foto só cortada.
