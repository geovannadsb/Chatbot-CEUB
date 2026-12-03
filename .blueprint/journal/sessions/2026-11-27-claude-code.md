# Sessão de 2026-11-27 · Claude Code

**Pedido:** a Lanna quis o repositório na máquina para abrir a tela do chat.

**O que aconteceu:**
- A pasta já era um clone de `lannacsoares/Chatbot-CEUB`, 14 commits atrás. Foi atualizada com `git pull --ff-only` até `e05e809`.
- Criado `.venv` com `servidor/requirements.txt` e `.claude/launch.json` (não commitado).
- Servidor subiu na porta 8000 e a tela abriu. Nesta primeira parte, nenhum código do projeto foi alterado.

**Depois:** a Lanna configurou a `GROQ_API_KEY` com `setx`. Uma pergunta de teste ("Como funciona a prova substitutiva?") foi respondida em 2,13 s por `openai/gpt-oss-120b`.

**Pendente:** na tarefa 01-04, o esperado para essa pergunta é o chatbot dizer que não tem o regulamento. Neste teste ele afirmou regras (justificativa, limite de uma por semestre, substituição da nota) sem ter nenhum documento.

**Ajuste (tarefa 01-04, a pedido da Lanna):** as instruções em `servidor/groq_cliente.py` agora mandam responder só que não há conteúdo suficiente, sem explicar como a regra "costuma" funcionar. Com 11 perguntas próprias (fora do conjunto de teste da 03-02), as 9 respostas a perguntas acadêmicas recusaram sem inventar e as 2 fora do escopo também recusaram, inclusive uma saudação. A pedido da Lanna, enviado ao GitHub no ramo `ajuste-instrucoes-groq`, por pull request. A medição de "depois" da 03-02 não foi feita.

**Como testar:** `.\.venv\Scripts\python.exe -m uvicorn servidor.app:app --port 8000` na raiz e abrir http://localhost:8000. Deve aparecer a tela "Chatbot UniCEUB" com a saudação.

## Mais tarde: acesso ao Espaço Aluno (tarefa 01-01)

**Pedido:** decidir como o chatbot acessa o perfil do aluno, a partir do teste do professor (`test.py`, Sala Online).

**Feito:** adotada a D-011 (janela de login controlada pelo chatbot), no lugar da D-003. Criados `espaco_aluno/testar_login.py` e `espaco_aluno/requirements.txt`; Playwright instalado no `.venv`. A página de login foi conferida sem credenciais: há campo de senha e sinais de captcha. A apresentação já foi feita (dito pela Lanna).

**Em aberto:** ninguém fez o login pelo teste ainda (T-009). Faltas e professor não são lidos. O botão no site não existe. O grupo não confirmou a D-011. Nada commitado.

**Próximo passo:** a Lanna roda `python espaco_aluno/testar_login.py` e conta o que apareceu.

**Resultado (a Lanna rodou):** chegou ao Painel; cookies `ASP.NET_SessionId` e `__RequestVerificationToken`; com a janela fechada, o pedido ao Painel deu 200. T-009 feito em parte.

**Depois:** em nova tentativa, o captcha se repetiu (cerca de 50 vezes, segundo a Lanna) e o login travou. Não se tenta disfarçar o navegador nem contornar o captcha. A D-011 volta para decisão.

## Extensão (D-012)

**Decidido pela Lanna:** extensão no navegador comum, no lugar da janela controlada (D-011).

**Feito:** `espaco_aluno/extensao/`, `espaco_aluno/sessao.py` e `espaco_aluno/testar_extensao.py`. Testado sem login: o receptor recusa pedido de site comum e corpo inválido, e o Espaço Aluno não aceita uma sessão falsa.

**Em aberto:** a extensão não foi instalada nem testada em navegador (T-010). O botão no site do chat e as consultas de faltas e professor não existem. O grupo não confirmou a D-012. Nada commitado.

**Como testar:** ver "Como testar" em `docs/specs/01-01-login-e-leitura-do-espaco-aluno.md`.

**Resultado do teste da extensão:** dois envios recusados e o terceiro aceito (T-010 feito). Falta ler faltas e professor.

**Sessão encerrada a pedido da Lanna.** Estado salvo em `.blueprint/state.md`; arquivos só neste computador, sem commit. Próximo passo: o mapeamento das telas de faltas e professor pela extensão.
