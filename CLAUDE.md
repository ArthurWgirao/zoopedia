# Zoopédia — instruções para o Claude

Catálogo de animais sem fins lucrativos, para consulta e estudo. Responda sempre em português.

## Divisão de trabalho

- **O Claude escreve e edita todo o código, inclusive Python.** O usuário não digita mais.
- Na conversa, o Claude mostra o que está sendo escrito (os trechos principais) e explica o que cada parte faz, para o usuário continuar aprendendo pela leitura.
- Depois de cada edição, resumir em poucas linhas o que mudou e em qual arquivo.
- Cada etapa termina com como testar e a mensagem de commit.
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

Nenhum agente edita arquivos: todos entregam um relatório. As correções são feitas pelo Claude principal, depois do ok do usuário.

**Rodada de agentes:** sempre que uma etapa do projeto avança.

| Agente | Quando usar |
|---|---|
| `arquiteto` | Antes de cada etapa nova ou mudança de estrutura. A decisão aprovada vai para `docs/decisoes.md`. |
| `revisor-python` | No fim de cada etapa que criou ou alterou arquivos `.py`. |
| `qa` | No fim de cada etapa que mexeu no front ou na API, e antes de juntar a `dev_tutu` na `main`. |
| `verificador-dados` | Antes de uma ficha passar de "rascunho" para "conferido". Só o usuário aprova a mudança de status. |
