---
blueprint_state: 1
project: chatbot-uniceub
starting_point: start
document_language: pt-BR
developers: 4
documents_at: docs/
tasks_at: docs/plan.md
memory: journal
observability: journal
updated: 2026-12-04T03:00:00Z
updated_by: Claude Code
---

# Project state

## Project kind

| Fact | Value | Known how |
|---|---|---|
| has-screens | yes | deduced |
| stores-data | no | deduced |
| holds-personal-data | yes | deduced |
| used-by-command-or-code | unknown | - |
| calls-a-model | yes | deduced |

Deduced: chatbot com interface de conversa que responde dúvidas de alunos do UniCEUB, usando documentos públicos e dados pessoais do Espaço Aluno.

## Criteria the person declared

- Projeto da matéria de Inteligência Artificial; desenvolvido por um grupo de quatro pessoas.
- O professor da matéria concordou que o chatbot use o token do login da página do UniCEUB para consultar o Espaço Aluno do próprio aluno.
- As respostas gerais vêm de documentos públicos da instituição (regulamentos, regras, informativos).
- No início, o chatbot usa apenas os logins do próprio grupo (Lanna, Sofia, Geovanna e Erick), sem alunos de fora.
- O objetivo por enquanto é a entrega do trabalho; futuramente, se der certo, vender ao UniCEUB.
- O chatbot só responde e orienta, sem executar ações no Espaço Aluno.
- Entrega como site.
- Tudo precisa ser gratuito: o modelo de IA e a hospedagem do site incluídos. Sem verba.
- Entrega final do trabalho em dezembro, com entregas semanais; a desta semana é a descrição formal do projeto e os requisitos funcionais e não funcionais.
- Todos do grupo têm algum conhecimento das ferramentas listadas (Python, JavaScript, serviço de IA, Git); o nível de cada um não foi dito.
- Cada conversa começa do zero: o histórico das conversas não é guardado.
- Se o chatbot não tiver conteúdo suficiente, ele deve dizer isso em vez de inventar uma resposta.
- Os dados lidos do Espaço Aluno são usados só na hora e descartados depois.
- O chatbot deve buscar sozinho a informação, ser "treinado" com os documentos abertos do UniCEUB e ter acesso ao Espaço Aluno do próprio aluno.
- Quando o modelo errar, o aluno vê a fonte e um lembrete para conferir no Espaço Aluno ou na secretaria.
- Descrição do trabalho feita pelo professor (colada pela Lanna): apresentação em aula, sem slides, com três pontos (intuição, código e funcionamento com demonstração); grupos de até 6 pessoas; Python fortemente recomendado; protótipo funcional e bem explicado vale mais que sistema complexo e inacabado. "Busca semântica" está entre as aplicações sugeridas. O texto não diz que é preciso treinar um modelo; a Lanna disse que o professor exige treino, então isso pode ter sido dito em aula.

- A v1 é um MVP simples, só para a entrega da disciplina; o escopo amplo (Docker, nuvem, BERTimbau e outras evoluções) vira próximos passos depois da v1 (D-008, decidido por Erick em 2026-11-11, o grupo ainda confirma).

## Steps

| Step | Situation | Main questions |
|---|---|---|
| system-description | closed | 4 of 4 |
| requirements | closed | 3 of 3 |
| modeling | closed | 4 of 4 |
| architecture | closed | 4 of 4 |
| plan | closed | 2 of 2 |

## Documents

| Document | Situation | Where |
|---|---|---|
| system-description | ready | docs/system-description.md |
| requirements | ready | docs/requirements.md |
| research | ready | docs/research.md |
| architecture | ready | docs/architecture.md |
| decisions | ready | docs/decisions.md |
| plan | ready | docs/plan.md |
| test-plan | ready | docs/test-plan.md |
| use-cases | ready | docs/use-cases.md |
| data-classification | ready | docs/data-classification.md |
| wireframes | ready | docs/wireframes.md |
| ai-features | ready | docs/ai-features.md |
| playbooks | ready | docs/playbooks/ |

## Main questions

### system-description

- [x] Que problema o sistema resolve, e para quem
- [x] O que o grupo quer conseguir com ele
- [x] Como ele chega a quem usa
- [x] O que fica fora da primeira versão

### requirements

- [x] O que cada tipo de usuário precisa conseguir fazer
- [x] O que limita o projeto: verba, prazo, lei, o que o grupo já usa
- [x] Como saber que deu certo

### modeling

- [x] As jornadas que não podem dar errado
- [x] O que o sistema guarda, e se há dado pessoal
- [x] Quais são as telas principais
- [x] O que o modelo faz no produto, e o que o produto faz quando ele erra

### architecture

- [x] Stack
- [x] Hospedagem
- [x] Tratamento dos dados pessoais
- [x] Outras decisões que geram custo

### plan

- [x] O que vem primeiro
- [x] Quem faz o quê

## Refinement questions left for later

- [x] requirements: o professor avalia por alguma rubrica? Resposta parcial: a descrição do trabalho dá os três pontos da apresentação (intuição, código, funcionamento), sem pesos. Refletido em NFR-11.
- [x] architecture: "treinar" é exigência da matéria? Resposta: sim, o professor exige treinar algo. Resolvida em D-002.
- [x] architecture: o texto do trabalho não exige treino, mas o grupo quer fazer o treino e o tornou parte fixa do projeto (D-004). Perguntar ao professor o que ele aceita como treino continua útil, mas não bloqueia nada.
- [ ] modeling: em que aparelhos o site será aberto (computador, celular ou os dois)? Necessário para desenhar as telas.
- [ ] modeling: a aparência do site segue as cores do UniCEUB ou é livre? Necessário para decidir se o projeto precisa do documento de design.

## Answers

### system-description · O problema e quem usa

Idioma dos documentos: português do Brasil. Desenvolvem em grupo: Lanna, Sofia, Geovanna e Erick.
O chatbot tira dúvidas dos alunos sobre o UniCEUB. Ideia central: (1) responder a partir de documentos públicos da instituição (regulamentações, regras, informativos), extraídos para alimentar o chat; (2) consultar a página pessoal do aluno no Espaço Aluno, usando o token do login do site do UniCEUB, com a concordância do professor da matéria. Exemplos de perguntas pessoais: se há falta agendada, quem é o professor de uma matéria, quantas faltas tem em uma matéria, qual o caminho para abrir um processo no Espaço Aluno.

### system-description · Dúvida sobre o token

Foi explicado como o token funciona (crachá temporário do login; o chatbot age como o aluno que logou). A ideia inicial é usar somente os logins do grupo.

### system-description · Checagem do Espaço Aluno

Com a conta da Lanna, pelo F12 (aba Rede), na página de uma disciplina: o Espaço Aluno (ea.ceub.br (antes ea.uniceub.br)) roda em ASP.NET MVC (servidor IIS). A página com as faltas e o professor chega como HTML pronto (tipo document), não como JSON. Em Fetch/XHR só apareceram scripts e estilos, sem API de dados. Os cabeçalhos de pedido saíram "provisórios" (service worker), então ainda não se viu se há cookie de sessão ou cabeçalho Authorization. Os endereços das páginas levam parâmetros codificados.

Depois, na aba Application: não há token no Local Storage nem no Session Storage. Entre os cookies (só os nomes foram vistos) há `ASP.NET_SessionId` e `__RequestVerificationToken` (proteção contra falsificação de formulário, não é token de login); os demais são de análise e marketing. Não apareceu `.ASPXAUTH`. Leitura: o login parece ser guardado como sessão no servidor, identificada pelo cookie `ASP.NET_SessionId`.

### system-description · Objetivo, entrega e escopo

Objetivo por enquanto: entregar o trabalho da matéria; futuramente, se der certo, vender ao UniCEUB. Entrega: um site. Fora da primeira versão (tirado de "só responda minhas dúvidas e me oriente, não faça nada por mim"): o chatbot não executa ações no Espaço Aluno, só responde e orienta.

### requirements · Usuários e consultas

Só existe um tipo de usuário: o aluno. Todas as consultas citadas são importantes para a primeira versão: regras gerais (documentos públicos), faltas por matéria, falta agendada, professor da matéria, caminho para abrir um processo, notas, horários e calendário acadêmico (lido como "todas essas que você citou"). A descrição do sistema foi atualizada com notas, horários e calendário.

### requirements · Limites do projeto

Prazo: entrega final em dezembro, com entregas semanais; a desta semana é a descrição mais formal do projeto e os requisitos funcionais e não funcionais. Verba: nenhuma, tudo gratuito, incluindo o modelo de IA e onde o site roda. Ferramentas: todo o grupo tem algum conhecimento nas que foram listadas (Python, JavaScript, serviço de IA, Git). Chegou também um "7" solto no fim da resposta, que não foi interpretado.

### requirements · Como saber que deu certo

A pergunta sobre a rubrica do professor não foi entendida e ficou como pergunta de refinamento. Sobre os números de sucesso, o grupo pediu que o agente propusesse. Proposta, escrita em `docs/requirements.md`: acertar ao menos 80% de 40 perguntas de teste (NFR-07), admitir não saber em ao menos 90% de 10 perguntas fora do escopo (NFR-08) e responder em até 15 segundos em ao menos 90% dos casos (NFR-09). Os números são do agente e ainda precisam da concordância do grupo.

### modeling · Jornadas e histórico

Jornadas que não podem dar errado: A (entrar com a conta e fazer uma pergunta pessoal), por ser a função principal, e D (pergunta fora do escopo), porque o risco do sistema é o chatbot inventar uma resposta; o ideal é que ele diga que não tem conteúdo suficiente para responder. Histórico: cada conversa começa do zero. Escritas em `docs/use-cases.md`. O requisito FR-11 passou a vir do que a pessoa disse.

### modeling · O que o sistema guarda e as telas

Dados do Espaço Aluno: usados só na hora e descartados depois. Somado a "cada conversa começa do zero", o chatbot não guarda dados de usuário; por isso `stores-data` ficou `no` (dedução do agente), embora ele precise dos documentos públicos como conteúdo. Há dado pessoal, então `docs/data-classification.md` foi escrito. Telas: as três propostas (login com a conta do Espaço Aluno, conversa e aviso de privacidade), "por enquanto somente essas". Escritas em `docs/wireframes.md`. O requisito NFR-10 foi acrescentado.

### modeling · O que o modelo faz

O grupo corrigiu a proposta do agente: o modelo precisa buscar sozinho a informação, ser "treinado" com os documentos abertos do UniCEUB e ter acesso ao Espaço Aluno de cada um para responder as consultas já listadas. Isso foi escrito como um modelo que escolhe entre ferramentas de leitura que o grupo constrói (buscar nos documentos e consultar cada informação do Espaço Aluno). A palavra "treinado" ficou como decisão de arquitetura: a proposta do agente é buscar nos documentos a cada pergunta em vez de treinar o modelo. Quando o modelo errar: "pode ser assim mesmo", ou seja, mostrar a fonte e o lembrete para conferir. Escrito em `docs/ai-features.md`.

### architecture · Serviço de modelo de IA

O grupo aceitou a recomendação da Groq. Perguntou também como funciona o "treinamento": se envia os dados pessoais ou se o login dá acesso. Foi explicado que os dados pessoais não são enviados antes nem usados para treinar; são lidos na hora, com o login, e descartados. Os documentos públicos (PDF) podem ser enviados normalmente, e entram por busca a cada pergunta. A pergunta sobre o professor exigir treino de modelo continua sem resposta.

### architecture · Treino e documentos públicos

O grupo confirmou que o professor exige treinar algo ("se não, não tem sentido a aplicação de IA no trabalho"). A Lanna descreveu o pipeline dos documentos: salvar em PDF, converter para texto, gerar embeddings e fazer RAG. O agente explicou que embeddings de um modelo pronto não contam como treino do grupo e propôs ajustar os embeddings e treinar um classificador de tipo de pergunta. Ela perguntou qual seria a função do classificador (explicado: decidir se a pergunta vai para os documentos, para o Espaço Aluno ou fora do escopo) e disse para seguir assim, sem abrir mão das consultas ao Espaço Aluno de cada integrante. Registrado como D-002 (decidida pela Lanna, a partir da primeira opção). O que o professor aceita como treino segue como pergunta aberta.

### architecture · Entrada no Espaço Aluno

O grupo aceitou a recomendação: o aluno digita usuário e senha no site do chatbot, o servidor entra por ele, lê as páginas na hora e descarta tudo (D-003). Não foi possível verificar se o login tem captcha ou verificação em dois passos; vai para T-008.

### architecture · Hospedagem

O grupo aceitou a recomendação: o site e os modelos rodam no computador de um integrante, em contêiner Docker (D-005). O grupo também confirmou que quer fazer o treino e o tornou parte fixa do projeto (D-004).

### architecture · Stack, dados pessoais e fechamento

O grupo aceitou a stack só em Python (D-006) e o envio à Groq só dos campos necessários, sem gravar nada em disco nem em log (D-007). Não restaram outras decisões que gerem custo: tudo é gratuito e o treino usa Kaggle ou Colab (D-002, D-004). A arquitetura foi escrita em `docs/architecture.md` e a etapa foi fechada.

### plan · O que vem primeiro e quem faz o quê

Apresentação em aula na primeira quinzena de dezembro (data exata ainda não definida). O grupo aceitou uma frente por pessoa: (A) Espaço Aluno, (B) documentos, (C) classificador, (D) servidor, tela e Groq. Quem leva cada frente ainda será escolhido pelo grupo. O plano começa pelo teste de entrar no Espaço Aluno (o maior risco), em paralelo com os documentos, as perguntas de treino e o servidor. Escrito em `docs/plan.md`, com 11 tarefas em 3 fases e uma especificação por tarefa em `docs/specs/`. As metas de data (17/11, 29/11 e 6/12) foram propostas pelo agente.

### scope · O que entra na v1

Depois de uma análise de viabilidade (4 pessoas, cerca de 2 semanas), o plano completo foi considerado grande demais. Erick decidiu que a v1 é um MVP simples, só para a entrega da disciplina, e que o escopo amplo já mapeado (Docker, servidores e nuvem, BERTimbau e qualquer outra evolução) vai para os próximos passos, depois da v1. Registrado em D-008 e em `docs/next-steps.md`. Os cortes concretos (3 consultas pessoais, classificador simples, sem Docker, 20 perguntas de teste) foram propostos pelo agente e aceitos por Erick; o grupo ainda precisa confirmar.

### architecture · Como entrar no Espaço Aluno (revisão)

Em 2026-11-27, com a apresentação já feita (dito pela Lanna), ela trouxe o teste do professor (`test.py`: cookie de sessão informado na hora, na Sala Online/Moodle) e pediu que o aluno faça o login na página do próprio Espaço Aluno. Adotada a janela de login controlada pelo chatbot (D-011, substitui a D-003). Só contas do grupo.

No mesmo dia, o captcha travou a janela controlada, e a Lanna escolheu a extensão no navegador comum (D-012).

## Decisions

- D-001 · Serviço de modelo de IA: Groq no plano gratuito · decided
- D-002 · Documentos públicos por busca (RAG) e treino de embeddings e classificador de pergunta · decided
- D-003 · Entrada no Espaço Aluno: login com usuário e senha no site do chatbot, sessão e dados descartados · replaced by D-011
- D-004 · O treino (embeddings e classificador) faz parte fixa do projeto · decided
- D-005 · Hospedagem: no computador de um integrante, em contêiner Docker · decided
- D-006 · Stack: só Python (FastAPI, sentence-transformers, scikit-learn, FAISS, pdfplumber, requests e BeautifulSoup) · decided
- D-007 · Dados pessoais: só os campos necessários vão à Groq; nada em disco nem em log · decided
- D-008 · A v1 é um MVP simples; o escopo amplo vira próximos passos depois da v1 · decided (confirmado em 2026-11-25)
- D-009 · "Falta agendada" sai do projeto; classificador com 4 tipos · decided
- D-010 · BERTimbau + regressão volta como classificador da v1 (90% no teste) · decided
- D-011 · Entrada no Espaço Aluno: janela de login controlada pelo chatbot (Playwright), cookie só na memória · replaced by D-012
- D-012 · Entrada no Espaço Aluno: extensão no navegador do aluno entrega o cookie de sessão ao chatbot local · decided
- D-013 · A extensão entrega a sessão ao chatbot sozinha, sem clique (o grupo ainda confirma) · decided

## Open points

- Troca de FAISS por ONNX + numpy na busca (D-006 cita FAISS): o grupo ainda não confirmou. Motivo: o Windows desta máquina bloqueia PyTorch e FAISS.
- As 32 perguntas de `documentos/perguntas_busca.csv` foram escritas pelo agente e o grupo ainda não as revisou.
- O limite de semelhança 0,86 da busca é frágil (as faixas se sobrepõem) e foi escolhido nas mesmas perguntas em que foi medido; refazer depois da 02-02.
- O que a Groq faz com o texto recebido (retenção e uso). À Groq vão só a pergunta e os campos necessários (D-007). Depende de ler a página oficial dela (T-003), antes de usar dados reais.
- Se os abonos de falta mostram o motivo, o que pode ser dado de saúde. Depende do grupo conferir no Espaço Aluno.
- Os números de NFR-07, NFR-08 e NFR-09 foram propostos pelo agente e precisam da concordância do grupo.
- A confirmar: o professor concordou com o uso do token de login, mas não sabemos se a área de TI do UniCEUB também sabe e autoriza. Fica mais urgente antes de abrir o chatbot para outros alunos. Depende do grupo.
- A conversar com o professor: ele sugeriu usar "tokens do login", mas o Espaço Aluno não parece usar token e sim sessão por cookie. Vale confirmar o que ele tinha em mente. Depende do grupo.
- A verificar: se existe API oficial do UniCEUB. Hoje os dados chegam como páginas HTML, e a sessão (cookie) expira, então o chatbot precisaria ler páginas e renovar o login. Como obter e guardar a sessão entra como decisão na etapa de arquitetura. Nenhum cookie, token ou senha vai para o chat nem para os arquivos do projeto.

- Os dados de treino do classificador e dos embeddings (perguntas de exemplo e pares pergunta-trecho) precisam ser escritos pelo grupo; quantos exemplos bastam depende dos documentos que a Lanna enviar.
- Qual integrante hospeda o site na demonstração, e se a turma acessa só pela tela da demonstração ou também pelo celular (túnel gratuito, ainda não pesquisado). Vai para o plano.
- Entrada no Espaço Aluno (D-012): o grupo ainda não confirmou; a duração da sessão não foi medida; não se sabe por que os dois primeiros envios da extensão foram recusados.
- `testar_login.py`, `mapear_pagina.py` e `espaco_aluno/requirements.txt` (Playwright) são da tentativa da D-011; decidir se saem antes do commit.
- `docs/requirements.md` e `docs/architecture.md` ainda citam falta agendada, Docker ou TF-IDF, mudados por D-008 a D-010.

## Next question

**Onde paramos (2026-12-04, fim do dia).** Esta entrada vale; as de baixo são anteriores. Ramo `frente-b-documentos`, enviado ao GitHub.

- **Feito hoje:** D-012 e D-013 confirmadas pela Lanna (botão Desconectar e atalho testados); D-014 (modelo de busca **ajustado** como padrão, decidida pela Lanna, o grupo ainda não confirmou); rota pessoal mais natural (lista todos os professores, diz quem está perto de reprovar).
- **03-02, medição:** as 6 perguntas pessoais estão certas (6 de 6, conferidas pela Lanna). Com o modelo **pronto** (por engano, antes da D-014) as 14 gerais deram 6 certas, 1 parcial e 7 erradas (precisão 12/20 = 60%), honestidade 10/10, tempo 24/24 em até 15 s. Esse número não vale: com o ajustado a rodada anterior foi 11/14 gerais (17/20 = 85%).
- **Próximo (amanhã):** subir o servidor sem variável (ajustado padrão), esperar a extensão reconectar (~40 s) e repetir `python avaliacao/medir.py --so geral,fora_do_escopo --auto --sem-marcar --pausa 20` (uns 8 min; não usar o chatbot durante); marcar as gerais, escrever os três números e as limitações no spec 03-02; depois 03-03 (ensaio). Antes do ensaio, confirmar que não há questionário pendente no Espaço Aluno.
- **Ainda do grupo:** testar a extensão e o leitor com as contas da Sofia, da Geovanna e do Erick (NFR-02); distribuir os arquivos do modelo ajustado (fora do Git); confirmar D-006, D-013, D-014; revisar as 32 perguntas de busca, os pares de treino e a amostra de trechos (Erick); retreinar os embeddings com os 644 pares.
- **Aberto na extensão:** a detecção automática do Sair funcionou na última rodada (0.15), mas o botão Desconectar é o caminho garantido, pois o site não invalida a sessão no Sair.

**Onde paramos (2026-12-04, meio do dia).** Anterior.

- **01-01 e 02-04 feitas:** `espaco_aluno/leitor.py` lê faltas, limite, percentual e professor com a sessão da extensão; conferido pela Lanna com a conta dela (percentual e todas as disciplinas batem). Achado: o Espaço Aluno redireciona todas as telas ao painel enquanto houver questionário pendente; o leitor avisa (`PendenciaNoEspacoAluno`).
- **03-01 feita (rota pessoal):** `servidor/conexao.py` (receptor 127.0.0.1:8765) e `servidor/fluxo.py`: a Groq escreve só com os campos necessários (decisão da Lanna, D-007); número trocado pela Groq vira texto fixo; pergunta sobre outra pessoa é recusada; "estou conectada?" responde o estado da conexão. Também corrigi um erro de sintaxe na tela que impedia enviar perguntas.
- **D-013, em aberto:** o Sair do Espaço Aluno **não invalida a sessão no servidor** (medido: `/Painel` continua abrindo). A extensão (0.15) não conseguiu perceber o Sair: o Edge não entregou eventos de aba nem rodou o script da página. Solução entregue: botão **Desconectar** na tela do chatbot (apaga a sessão e recusa a mesma até entrar de novo). A 0.15 relata em `/api/saude` as abas que enxerga; ainda não testei o Sair com ela nem o botão Desconectar no navegador.
- **Próximo:** testar o botão Desconectar e a 0.15; decidir o que fazer com a detecção automática do Sair; medir as 6 perguntas pessoais (03-02) e ensaiar (03-03); testar com as 4 contas (NFR-02).
- **Decisões do grupo pendentes:** as mesmas de antes, mais confirmar D-013 (inclusive o botão Desconectar).

**Onde paramos (2026-12-03, fim do dia).** Anterior. Ramo `frente-b-documentos`, enviado ao GitHub (ec0c218).

- **02-03:** classificador BERTimbau + regressão retreinado com 198 perguntas: 95% de acerto e 100% de fora do escopo no teste congelado (metas atingidas).
- **03-01 em andamento:** `servidor/fluxo.py` liga classificador, busca e Groq (rotas geral e fora do escopo). Falta a rota pessoal (faltas e professor), que espera 01-01 e 02-04.
- **03-02, medição parcial:** gerais 11/14 (79%), honestidade 10/10, tempo 100% em até 15 s. Sem as 6 perguntas pessoais a meta de 80% sobre as 20 não fecha (com elas certas, 17/20). Limite da busca do modelo ajustado: 0,25 (a Groq decide quando os trechos não respondem). Número otimista; testar a honestidade da Groq com mais perguntas; o plano gratuito da Groq devolve 429 sem pausa entre perguntas.
- **02-02:** os 644 pares limpos ainda não foram usados num retreino (o modelo ajustado foi treinado com os 670 antigos).
- **Próximo:** começar o Espaço Aluno (01-01, depois 02-04 e a rota pessoal de 03-01). `espaco_aluno/`, `test.py` e `.claude/` ainda sem commit; antes, abrir exceção no `.gitignore` para `espaco_aluno/sessao.py` (a regra `sessao*` o esconderia).
- **Decisões do grupo pendentes:** FAISS → ONNX + numpy (D-006); modelo de busca pronto ou ajustado; revisão das 32 perguntas de busca, dos pares e da amostra de trechos; confirmar a extensão (D-012).

**Onde paramos (2026-12-02).**

- A Lanna pediu para deixar o Espaço Aluno (01-01, 02-04) para depois, porque faltam decisões. O resto andou na frente B, no ramo `frente-b-documentos` (6 commits, sem push).
- **01-02 feita:** 8 PDFs viraram 137 trechos (`documentos/trechos.jsonl`). Os 4 escaneados passaram por OCR do Windows (o Tesseract não baixou nesta rede) e foram conferidos contra as imagens. A conferência de uma amostra ficou com o Erick.
- **02-01 feita:** busca com `multilingual-e5-small` em ONNX e numpy. Linha de base: trecho certo em 1º lugar em 68% e entre os 5 primeiros em 86% (22 perguntas, depois de revisar 18); limite 0,86 barra as 10 perguntas sem resposta e deixa passar 20 das 22 com resposta. O limite é frágil (as faixas se sobrepõem em 0,854 a 0,859).
- **Mudança de rota:** o Controle Inteligente de Aplicativos do Windows bloqueia PyTorch e FAISS neste computador. A busca usa ONNX + numpy em vez de FAISS (D-006 cita FAISS; o grupo confirma). A 02-02 treina no Kaggle/Colab e precisa exportar o modelo ajustado para ONNX.
- **02-02 em andamento (mesmo dia):** o agente escreveu 670 pares pergunta-trecho (`documentos/pares_treino.csv`, 80 trechos, 5 formulações por pergunta, conferidos por script) e o script de treino `documentos/treinar_embeddings.py` (sentence-transformers, exporta para ONNX). Falta: o grupo conferir os pares; alguém rodar o treino no Kaggle/Colab (passo a passo em `docs/specs/02-02-ajuste-dos-embeddings.md`); refazer o índice e recalibrar o limite 0,86. O script ainda não foi rodado de ponta a ponta, porque o PyTorch é bloqueado aqui.
- **02-02 rodada (2026-12-03):** treino no Colab (T4, 32 s). Modelo pronto: 15/22 em 1º e 19/22 entre os 5; modelo ajustado: 13/22 em 1º e 22/22 entre os 5. Limite do ajustado: 0,35 (18/22 passam, 10/10 barradas); o do pronto: 0,86 (20/22, 10/10). Resultado misto: o grupo decide qual modelo usa no chatbot (recomendação: o ajustado, porque o chatbot usa vários trechos e a margem do limite é maior; a decisão é do grupo). Modelo em `models/e5-small-ajustado/` (local). Falta o grupo conferir os 670 pares.
- **Pendente:** o grupo revisa as 22 + 10 perguntas de `documentos/perguntas_busca.csv` (escritas pelo agente; 18 já reescritas como um aluno perguntaria) e os 670 pares de treino. As 32 perguntas ficam só como teste.
- Nada do Espaço Aluno (D-011, D-012) foi commitado; `state.md` e o diário seguem só neste computador.

**Onde paramos (2026-11-27, 17:02 UTC).** Esta entrada vale; as de baixo são anteriores.

- Apresentação já feita (dito pela Lanna).
- Tarefa 01-01, em andamento. A extensão (D-012) funcionou: o Espaço Aluno aceitou a sessão no terceiro envio (T-010).
- Próxima pergunta à Lanna: "Posso adicionar à extensão o botão que mapeia as telas de faltas e professor?" (esqueleto sem os dados, reaproveitando o filtro de `espaco_aluno/mapear_pagina.py`). Depois: as funções de faltas e professor (02-04) e o botão no site (03-01).
- Nada disso foi commitado nem está no GitHub. `test.py` é o teste do professor (Sala Online), sem chaves.

Em 2026-11-25, mais tarde: a 01-04 está feita no ramo `frente-d-servidor` (modelo openai/gpt-oss-120b; T-001 a T-003 feitos). A frente C espera as perguntas de Erick. As próximas tarefas da frente D (03-01) dependem das frentes A, B e C.

Respostas de 2026-11-25 (Erick e a líder, `docs/perguntas-para-o-grupo.md`): frentes A Lanna, B Sophia e Lanna, C Erick, D Geovanna e Erick; entrega parcial em 27/11, apresentação final sem data; D-008 confirmado; metas de acerto (80% geral, 90% fora do escopo) e NFR-07 a NFR-09 aceitas; baixa confiança (< 50%) vira fora do escopo; falta agendada sai (D-009); abonos não mostram motivo; demonstração no computador de Erick; o professor aceita classificador e ajuste dos embeddings como treino. Os documentos públicos serão buscados pelo agente no navegador (web e Espaço Aluno de Erick).

Em 2026-11-25: Erick leva a frente C. A 01-03 está em andamento (tipos, rascunho de 10 perguntas por tipo e scripts em `classificador/`); faltam as perguntas do grupo e a separação do teste. As metas de data do plano já passaram e precisam ser refeitas quando a data da apresentação for conhecida.

O plano foi reduzido para a v1 (D-008, `docs/plan.md` versão 0.2). Ponto de decisão até 13/11: o resultado de 01-01 diz se as consultas pessoais são possíveis. As frases abaixo são do estado anterior e continuam valendo, com o escopo menor.


O repositório está preparado (`AGENTS.md` com o bloco do Blueprint, `CLAUDE.md` e `GEMINI.md`, um guia por frente em `docs/playbooks/` e o diário em `.blueprint/journal/`). A primeira tarefa é a 01-01, Login e leitura do Espaço Aluno (`docs/specs/01-01-login-e-leitura-do-espaco-aluno.md`). O grupo escolhe quem leva cada frente (A, B, C, D), e a Lanna envia os PDFs para a 01-02 e informa a data da apresentação. Em paralelo, a Lanna pode enviar os PDFs dos documentos públicos.
