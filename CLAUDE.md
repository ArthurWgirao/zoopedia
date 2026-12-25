# Zoopédia — instruções para o Claude

Catálogo de animais sem fins lucrativos, para consulta e estudo. Responda sempre em português.

## Divisão de trabalho

- **Python: só o usuário digita.** O Claude explica o que fazer e o porquê, mostra o trecho e confere depois, mas não edita arquivos `.py`. Os agentes também não.
- Se uma tarefa exigir mexer em Python, pare e guie o usuário para ele digitar.
- Todo o resto (HTML, CSS, JavaScript, SQL, configuração, Git): o Claude escreve e edita direto nos arquivos, e depois resume em poucas linhas o que mudou e em qual arquivo.
- Sem comentários dentro dos arquivos de CSS e JS; as explicações ficam na conversa.
- Nunca descartar mudanças do usuário. Nada vai para o GitHub sem o usuário pedir.
- Nunca ler o conteúdo do `.env`.

## Regra de ouro

- Nenhum dado pode ser falso. Cada informação guarda a sua fonte.
- Dados e fotos vêm sempre pelas APIs, nunca copiados de tela.
- Fotos e vídeos: espécie confirmada, licença CC0, CC BY, CC BY-SA, CC BY-NC ou CC BY-NC-SA (nunca ND), crédito ao autor. Vídeos primeiro do Wikimedia Commons.
- Textos das fichas com palavras próprias, em português, citando a fonte.
- Curiosidade só com fonte confiável; sem fonte, o campo fica vazio.
- Cada ficha passa por rascunho, conferido e publicado. O usuário faz a conferência final.

## Agentes (`.claude/agents/`)

Nenhum agente edita arquivos: todos entregam um relatório. Correções em HTML, CSS, JS, SQL e configuração são feitas pelo Claude principal depois do ok do usuário; correções em Python, pelo usuário.

| Agente | Quando usar |
|---|---|
| `arquiteto` | Antes de cada etapa nova ou mudança de estrutura. A decisão aprovada vai para `docs/decisoes.md`. |
| `revisor-python` | Logo depois que o usuário digitar ou alterar um arquivo `.py`. |
| `qa` | Depois de mudar o front ou a API, e antes de juntar a `dev_tutu` na `main`. |
| `verificador-dados` | Antes de uma ficha passar de "rascunho" para "conferido". Só o usuário aprova a mudança de status. |
