# Decisões

Todas as decisões do projeto, em um só lugar, a mais nova por último. Uma decisão nunca é reescrita: quando ela muda, uma nova entrada a substitui e diz qual.

## D-001 · Serviço de modelo de IA

- **Decisão:** usar a Groq (GroqCloud), no plano gratuito, com um modelo aberto que suporte chamada de ferramentas. O modelo exato será escolhido nos testes.
- **Motivo:** custo zero (NFR-01) e, pelos termos descritos, o plano gratuito não usa o que se envia para treinar modelos, o que pesa porque dados pessoais de alunos passam pelo modelo.
- **Alternativas:** Google Gemini (a cota gratuita permite uso do conteúdo pelo Google e leitura por revisores humanos), Mistral (plano gratuito pode ser usado para treino) e OpenRouter (só 50 requisições por dia e chamada de ferramentas instável em modelos gratuitos). Detalhes em `docs/research.md`.
- **Decidido por:** Lanna, aceitando a recomendação · **Data:** 2026-11-09
- **Fontes:** `docs/research.md`, lidas em 2026-11-09.
- **Situação:** decided
- **Para testar:** T-001, T-002 e T-003, em `docs/test-plan.md`.

## D-002 · Como os documentos públicos entram no chatbot e o que o grupo treina

- **Decisão:** os documentos públicos do UniCEUB entram por busca a cada pergunta, no pipeline proposto pela Lanna: salvar em PDF, converter para texto, quebrar em trechos, gerar embeddings e fazer RAG (buscar os trechos mais parecidos com a pergunta e entregá-los ao modelo da Groq, que escreve a resposta citando a fonte). Sobre essa base, o grupo treina dois componentes pequenos em GPU gratuita (Kaggle ou Colab): (1) o ajuste do modelo de embeddings com pares de pergunta e trecho dos documentos do UniCEUB; (2) um classificador do tipo de pergunta (geral, pessoal ou fora do escopo, e qual consulta pessoal). A consulta ao Espaço Aluno de cada integrante do grupo continua parte do produto: o classificador é o que decide quando a pergunta vai para a busca nos documentos e quando vai para a consulta pessoal.
- **Motivo:** o professor exige treinar algo, e a Groq não serve modelo ajustado no plano gratuito (adaptadores LoRA só no plano Enterprise). Dois componentes pequenos treinam de graça, rodam em CPU e dão trabalho de IA medível (conjunto de dados, separação treino e teste, métricas). A busca mantém a fonte citável (FR-12) e permite dizer "não tenho conteúdo suficiente" (FR-11).
- **Alternativas:** só ajustar os embeddings; só o classificador; ajustar um modelo de linguagem (LoRA) e hospedar por conta própria; só busca, sem treino. Detalhes em `docs/research.md`.
- **Decidido por:** Lanna, que escolheu manter o pipeline dela como base e treinar embeddings e classificador (primeira opção), com a condição de não abrir mão das consultas ao Espaço Aluno · **Data:** 2026-11-09
- **Fontes:** `docs/research.md`, pesquisadas em 2026-11-09.
- **Situação:** decided
- **Efeito em D-001:** a Groq continua só para escrever as respostas; não é treinada nem ajustada.
- **Para testar:** T-004 a T-007, em `docs/test-plan.md`.

## D-003 · Como o chatbot entra no Espaço Aluno

- **Decisão:** o aluno digita usuário e senha da conta do Espaço Aluno no site do chatbot. O servidor do chatbot entra no Espaço Aluno por ele, lê só as páginas necessárias para a pergunta e descarta tudo ao fim da conversa: senha, cookie de sessão e dados lidos. Nada é gravado (NFR-10). Na primeira versão vale só para as contas do grupo (NFR-03).
- **Motivo:** é o caminho mais simples para entregar como site, sem instalar nada no computador do aluno, e é compatível com o que se viu do Espaço Aluno: login por cookie de sessão e páginas HTML, sem token nem API.
- **Alternativas:** extensão de navegador que lê as páginas na sessão já aberta do aluno (a senha não passa pelo servidor do grupo, mas dá mais trabalho e exige instalar a extensão); o aluno colar os dados na conversa (mais simples e seguro, mas não é o acesso ao Espaço Aluno que o grupo descreveu).
- **Riscos aceitos:** a senha passa pelo servidor do grupo; a leitura das páginas pode quebrar se o layout do Espaço Aluno mudar; a área de TI do UniCEUB pode não saber desse acesso (ponto aberto no estado do projeto).
- **Decidido por:** Lanna, aceitando a recomendação · **Data:** 2026-11-09
- **Fontes:** o que foi visto no Espaço Aluno com a conta da Lanna (DevTools), registrado em `.blueprint/state.md`. Sem pesquisa externa.
- **Situação:** replaced by D-011
- **Para testar:** T-008, em `docs/test-plan.md`.

## D-004 · O treino faz parte fixa do projeto

- **Decisão:** o grupo vai treinar os dois componentes de D-002 (ajuste dos embeddings e classificador de tipo de pergunta). O treino deixa de ser um reforço opcional e passa a ser parte fixa do escopo, mesmo que o texto do trabalho do professor não o exija. Se o tempo apertar, o que se corta é outra coisa (por exemplo, consultas do Espaço Aluno além das primeiras), não o treino.
- **Motivo:** o grupo quer fazer o treino. Ele dá o que explicar em "intuição" e "código" na apresentação e o que medir em "funcionamento" (acerto antes e depois do ajuste; acerto do classificador).
- **Alternativas:** manter o treino como opcional, decidido só se sobrar tempo; ou só busca com embeddings prontos. O grupo descartou as duas.
- **Decidido por:** Lanna, em nome do grupo · **Data:** 2026-11-09
- **Fontes:** descrição do trabalho feita pelo professor, colada pela Lanna em 2026-11-09 (não exige treino, mas não o impede).
- **Situação:** decided
- **Efeito em D-002:** confirma o que D-002 já dizia e torna fixo o treino de T-004, T-005 e T-006.

## D-005 · Onde o site e os modelos treinados rodam

- **Decisão:** o site e os modelos treinados rodam no computador de um integrante do grupo, durante a demonstração e os testes, empacotados em contêiner Docker para poder migrar para uma nuvem depois. Quem hospeda e como a turma acessa (só na tela da demonstração ou também pelo celular, com um túnel gratuito) fica para o plano.
- **Motivo:** custo zero sem cartão (NFR-01), sem sono nem partida lenta no dia da apresentação (NFR-11), e a senha e os dados dos alunos passam só por um computador do grupo (NFR-05, NFR-10).
- **Alternativas:** Google Cloud Run (cota gratuita boa, mas exige conta de cobrança com cartão e o alerta de orçamento não corta o gasto); Render gratuito (512 MB, 0,1 CPU e dorme após 15 minutos, provavelmente pouco para o modelo de busca); Hugging Face Spaces (a documentação oficial exige plano pago para rodar modelos). Detalhes em `docs/research.md`.
- **Riscos aceitos:** o site não fica no ar o tempo todo; a demonstração depende do computador e da internet do integrante; para vender ao UniCEUB depois será preciso uma hospedagem de verdade.
- **Decidido por:** Lanna, aceitando a recomendação · **Data:** 2026-11-09
- **Fontes:** `docs/research.md`, pesquisadas em 2026-11-09.
- **Situação:** decided
- **Para testar:** T-007 (tempo de resposta no computador escolhido), em `docs/test-plan.md`.

## D-006 · Stack

- **Decisão:** só Python. FastAPI para o servidor, com uma tela simples em HTML e JavaScript servida pelo próprio servidor; sentence-transformers para ajustar os embeddings; scikit-learn e, se couber, BERTimbau para o classificador; FAISS para guardar e buscar os vetores dos documentos; pdfplumber para ler os PDFs; requests e BeautifulSoup para ler as páginas do Espaço Aluno; Docker para empacotar (D-005). Tudo de código aberto e gratuito.
- **Motivo:** o professor recomenda Python, todo o grupo conhece (informado pelo grupo), há uma só base de código e poucas peças para explicar na apresentação.
- **Alternativas:** Python na IA com o site em React (mais bonito, mas duas bases de código); tudo em Streamlit ou Gradio (rápido, mas a tela e o login do Espaço Aluno ficam menos controláveis).
- **Decidido por:** Lanna, aceitando a recomendação · **Data:** 2026-11-09
- **Fontes:** nenhuma pesquisa; escolhas padrão para este tipo de trabalho, propostas pelo agente. Versões das bibliotecas não foram conferidas.
- **Situação:** decided
- **Para testar:** que as bibliotecas escolhidas funcionam juntas no computador do grupo, o que aparece nos primeiros passos do plano.

## D-007 · O que dos dados do Espaço Aluno vai para a Groq

- **Decisão:** o servidor lê a página do Espaço Aluno, extrai só os campos que a pergunta precisa (por exemplo, "Cálculo: 15 faltas, 25%") e manda à Groq apenas esses campos mais a pergunta. Senha e cookie de sessão nunca saem do servidor; páginas inteiras, nome, matrícula e o motivo de abonos de falta (que pode ser dado de saúde) não são enviados. Nada é gravado em disco nem em log, e os registros do servidor não guardam texto de perguntas nem de respostas.
- **Motivo:** sai menos dado pessoal do computador do grupo (NFR-02, NFR-10, NFR-05), e dá para mostrar na apresentação exatamente o que foi enviado. Reduz também o risco de a Groq se confundir lendo uma página inteira.
- **Alternativas:** mandar a página inteira como texto (mais simples de programar, mas sai muito mais dado pessoal); extrair só os campos e pedir confirmação do aluno na tela a cada pergunta pessoal (mais transparência, conversa mais lenta).
- **Decidido por:** Lanna, aceitando a recomendação · **Data:** 2026-11-09
- **Fontes:** nenhuma pesquisa; a página oficial da Groq sobre retenção de dados não foi lida (T-003).
- **Situação:** decided
- **Para testar:** T-003, antes de usar dados reais de alunos, em `docs/test-plan.md`.

## D-008 · O que entra na v1 (MVP da disciplina) e o que fica para depois

- **Decisão:** a v1 é um MVP simples, feito só para a entrega da disciplina. O escopo amplo que já estava mapeado (Docker, servidores e nuvem, BERTimbau e qualquer outra evolução) continua registrado, mas passa a ser **próximos passos, depois da v1**, em `docs/next-steps.md`.
  - **Entra na v1:** servidor FastAPI rodando direto no computador de um integrante, sem Docker, sem túnel e sem nuvem; consultas pessoais de faltas por matéria, falta agendada e professor (FR-03 a FR-05); classificador com TF-IDF e regressão logística; ajuste pequeno dos embeddings, com medição antes e depois; conjunto de teste de 20 perguntas mais 10 fora do escopo.
  - **Fica para depois da v1:** notas, horários, calendário e caminho de processo (FR-06 a FR-09); pergunta que mistura os dois tipos; BERTimbau; Docker; hospedagem em nuvem; túnel e acesso pelo celular; conjunto de teste de 40 perguntas; uso por alunos de fora do grupo.
  - Na v1, uma pergunta sobre algo que ficou para depois (por exemplo, notas) conta como fora do escopo: o chatbot diz que ainda não consulta isso e indica o Espaço Aluno ou a secretaria (FR-11).
- **Motivo:** o plano completo foi estimado em 24 a 34 pessoa-dias, contra 16 a 20 realmente disponíveis em cerca de 2 semanas de trabalho (estimativas do agente, não medidas). O professor pediu um protótipo funcional e bem explicado, em vez de um sistema complexo e inacabado. O maior risco (entrar no Espaço Aluno, T-008) ainda não foi testado, e cada tipo de consulta exige um leitor de página diferente.
- **Alternativas:** manter o escopo completo (descartada pelo prazo); cortar o treino (descartada, D-004 continua valendo).
- **Efeito em decisões anteriores:** D-004 continua: o treino segue fixo, em tamanho menor. D-005 muda em parte: o Docker sai da v1, e o computador de um integrante continua sendo onde roda. D-006 muda em parte: BERTimbau e Docker saem da v1. D-001, D-002, D-003 e D-007 não mudam.
- **Decidido por:** Erick, em 2026-11-11, depois da análise de viabilidade do plano. Confirmado por Erick e a líder em 2026-11-25 (`docs/perguntas-para-o-grupo.md`).
- **Fontes:** análise de viabilidade desta sessão, sobre `docs/plan.md`, `docs/requirements.md` e `docs/architecture.md`. Sem pesquisa externa.
- **Situação:** decided
- **Para testar:** T-008 decide, até 13/11, se as consultas pessoais da v1 são possíveis; sem isso, a v1 segue só com documentos públicos.

## D-009 · "Falta agendada" sai do projeto

- **Decisão:** a consulta de "falta agendada" (FR-04) sai da v1 e do classificador. A v1 tem duas consultas pessoais: faltas por matéria e professor. O classificador tem 4 tipos: geral, faltas, professor e fora do escopo. Uma pergunta sobre falta agendada conta como fora do escopo.
- **Motivo:** o grupo não sabe a que a expressão se refere e acha que isso não existe no Espaço Aluno. Também tira trabalho de um prazo que encurtou (apresentação em 27/11).
- **Alternativas:** manter o tipo e descobrir o significado na tarefa 01-01 (descartada pelo prazo).
- **Efeito em decisões anteriores:** muda D-008 só na lista de consultas pessoais. As menções a "falta agendada" nos outros documentos ficam valendo como histórico; esta decisão prevalece.
- **Decidido por:** Erick e a líder · **Data:** 2026-11-25
- **Fontes:** respostas em `docs/perguntas-para-o-grupo.md`.
- **Situação:** decided
- **Para testar:** nada a testar.

## D-010 · BERTimbau volta para o classificador da v1

- **Decisão:** o classificador da v1 passa a ser o BERTimbau (`neuralmind/bert-base-portuguese-cased`) congelado, que transforma cada pergunta em vetor, com uma regressão logística treinada em cima. O TF-IDF fica como linha de base. O ajuste fino do BERTimbau também foi treinado e medido, para comparação.
- **Motivo:**
  - Erick achou a regressão sobre TF-IDF fraca: 75% de acerto no teste, abaixo da meta de 80%.
  - O BERTimbau entende o sentido da frase e treina em minutos na CPU do computador de Erick, sem Colab.
  - A escolha entre os três foi feita por validação cruzada só no treino, e o escolhido também foi o melhor no teste: 90%.
- **Alternativas:**
  - manter o TF-IDF e escrever mais perguntas;
  - só o ajuste fino (85% no teste; com 80 exemplos tende a decorar).
- **Efeito em decisões anteriores:** muda D-008 só no classificador. O BERTimbau no ajuste dos embeddings continua fora da v1.
- **Custos e riscos:**
  - nenhum custo em dinheiro;
  - baixa ~650 MB uma vez (PyTorch e o modelo), que ficam no cache do usuário;
  - carregar o modelo leva cerca de 20 s na primeira pergunta;
  - cada pergunta leva cerca de 10 ms;
  - funciona sem internet depois de baixado.
- **Decidido por:** Erick · **Data:** 2026-11-25
- **Fontes:** `classificador/comparar.py` e os resultados em `docs/specs/02-03-treino-do-classificador.md`.
- **Situação:** decided
- **Para testar:** a medição do tempo de partida do servidor com o modelo carregado (T-007), em 03-02.

## D-011 · Entrada no Espaço Aluno por janela de login controlada pelo chatbot

- **Decisão:** o aluno clica em um botão do chatbot, que abre uma janela do navegador controlada pelo programa (Playwright) na página oficial de login do Espaço Aluno. O aluno digita usuário e senha direto na página do CEUB. Depois do login, o programa pega o cookie de sessão, guarda só na memória e o usa nas consultas, uma função por consulta. Nada é gravado (NFR-05, NFR-10).
- **Motivo:** a Lanna quer que o aluno faça o login na página do próprio Espaço Aluno; a senha não passa pela tela do chatbot. É a mesma ideia do teste do professor (`test.py`, que usa o cookie de sessão na Sala Online), sem copiar o cookie à mão.
- **Alternativas:** usuário e senha digitados no site do chatbot (D-003, substituída); o aluno copiar o cookie no F12 e informar na hora (como no teste do professor); um link comum para o Espaço Aluno (descartado: o chatbot não consegue ler o login feito em outro site).
- **Efeito em decisões anteriores:** substitui a D-003. D-006 ganha a biblioteca Playwright (gratuita). D-007 não muda. Só as contas do grupo (NFR-03).
- **Riscos aceitos:** a janela só abre no computador que roda o chatbot; o Espaço Aluno pode bloquear um navegador controlado por programa; o programa controla a janela, então o código não pode ler nem registrar o que é digitado nela; a TI do UniCEUB pode não saber desse acesso (ponto aberto).
- **Decidido por:** Lanna, aceitando a recomendação (o grupo ainda não confirmou) · **Data:** 2026-11-27
- **Fontes:** `test.py` do professor e o que já foi visto no Espaço Aluno. Sem pesquisa externa.
- **Situação:** replaced by D-012
- **Para testar:** T-009, em `docs/test-plan.md`.

## D-012 · Entrada no Espaço Aluno por extensão no navegador do aluno

- **Decisão:** o aluno faz o login no Espaço Aluno no próprio Chrome ou Edge, como em qualquer dia. Uma extensão feita pelo grupo, instalada uma vez por computador, pega o cookie de sessão (só `ASP.NET_SessionId`, só de `ea.ceub.br`) quando o aluno clica em "Conectar" e o entrega ao chatbot no mesmo computador (`127.0.0.1`). O servidor guarda o cookie só na memória e o usa nas consultas, só para abrir páginas.
- **Motivo:** na janela controlada pelo programa (D-011), o captcha se repetiu até travar o login. Com a extensão, o login acontece no navegador comum e o aluno não precisa copiar nada.
- **Alternativas:** a janela controlada (D-011, substituída); o aluno copiar o cookie no F12, como no teste do professor (sem instalar nada, mas a cada sessão); publicar a extensão numa loja (descartada para um grupo de quatro).
- **Efeito em decisões anteriores:** substitui a D-011. D-006 passa a ter, além de Python, uma extensão pequena em JavaScript; o Playwright deixa de ser necessário para o login. D-007 não muda. Só as contas do grupo (NFR-03).
- **Riscos aceitos:** instalação manual por computador, no modo do desenvolvedor; o cookie dá acesso à conta toda, então o código só faz leitura e nunca o grava nem imprime; não serve para alunos de fora do grupo; a TI do UniCEUB pode não saber desse acesso (ponto aberto).
- **No futuro (se o projeto crescer):** integração autorizada pelo UniCEUB (API oficial com login e consentimento na página dele), no lugar de reaproveitar o cookie.
- **Decidido por:** Lanna, aceitando a recomendação · **Data:** 2026-11-27 · **Confirmada pela Lanna em 2026-12-04**, depois de testar a extensão com a conta dela (os demais integrantes ainda não testaram)
- **Fontes:** T-009 (o que aconteceu com a janela controlada). Sem pesquisa externa.
- **Situação:** decided
- **Para testar:** T-010, em `docs/test-plan.md`.

## D-013 · A extensão entrega a sessão ao chatbot sozinha

- **Decisão:** a extensão passa a entregar o cookie de sessão (`ASP.NET_SessionId`, só de `ea.ceub.br`) ao chatbot deste computador sem o aluno clicar em "Conectar": quando o login acontece (o cookie muda) e a cada minuto enquanto não tiver sido aceito (para o caso de o chatbot abrir depois). O botão "Conectar" fica como plano B. O cookie só vai para `127.0.0.1`, nunca é mostrado nem registrado; o navegador guarda só uma impressão digital (hash) dele, na memória da sessão, para não reenviar.
- **Motivo:** a Lanna achou o passo manual a cada sessão trabalhoso; o aluno só precisa entrar no Espaço Aluno como sempre.
- **Alternativas:** manter o clique (D-012); colar o cookie à mão (teste do professor); o servidor entrar com usuário e senha (travou no captcha, D-011); ler o cookie do arquivo do navegador (descartada: é o cofre de credenciais do navegador).
- **Efeito em decisões anteriores:** muda só a parte da D-012 que dizia "só quando a pessoa clica". O resto vale: leitura apenas, só contas do grupo (NFR-03), sessão só na memória do servidor (NFR-10).
- **Riscos aceitos:** a extensão age sem um clique, então quem a instala precisa saber que ela entrega a sessão ao chatbot local; qualquer programa que escute em `127.0.0.1:8765` receberia o cookie (o servidor só aceita pedidos de extensão, mas a extensão não confere quem responde); a extensão pede as permissões `alarms` e `storage` além das de cookies.
- **Complemento (2026-12-03, Lanna, opção A):** quando o login some (clicar em "Sair" no Espaço Aluno ou fechar o navegador), a extensão avisa o chatbot (`POST /desconectar`) e ele **esquece a sessão**. Fechar só a aba não desconecta, porque o site continua com o login válido. Sem sessão, uma pergunta pessoal recebe "faça o login" com um botão que abre o Espaço Aluno; ao entrar, a extensão entrega a sessão sozinha e a tela avisa "Conectado". Limite da extensão (0.6): se o navegador for fechado sem o cookie ser apagado, o chatbot só esquece quando a extensão acordar e não achar o cookie. **Correção (extensão 0.7, 2026-12-03):** depois do "Sair" o site continuou aceitando o cookie antigo (o chatbot respondeu "conectada" mesmo assim), então o cookie sozinho não prova que a pessoa saiu. A extensão agora abre o `/Painel` com o login do navegador (a cada 30 s e a cada página do Espaço Aluno carregada); se o site manda para a tela de login, ela avisa o chatbot, que esquece a sessão. **Segunda correção (extensão 0.11):** medido com a conta da Lanna, o `/Painel` continua abrindo logado (com a sessão do navegador e com a do Python) depois do "Sair"; o Sair só leva à tela de login e não invalida a sessão no servidor. Por isso a extensão passou a reconhecer o **ato de sair** (a aba cair em `/Sistema/Acesso/Login`, `/Logout` ou na raiz), a mandar o chatbot esquecer a sessão e a **não reentregar** até uma página logada carregar de novo. **Botão Desconectar (2026-12-03, pedido da Lanna):** como a extensão não conseguiu perceber o Sair (o Edge não entregou eventos de aba nem o script da página registrou nada), a tela do chatbot ganhou um botão **Desconectar**, que apaga a sessão da memória na hora e recusa a mesma sessão (só a impressão digital dela) até a pessoa clicar em "Abrir o Espaço Aluno" para entrar de novo. Outra conta (outro cookie) passa sem bloqueio. Consequência: o cookie antigo segue válido no site até expirar, e quem o tiver poderia usá-lo; por isso o chatbot o apaga da memória.
- **Decidido por:** Lanna · **Data:** 2026-12-03 · **Confirmada pela Lanna em 2026-12-04**, incluindo o botão Desconectar e o atalho "Abrir o Espaço Aluno", que ela testou e funcionaram (a conta dela; as outras três ainda não)
- **Situação:** decided
- **Para testar:** T-010, em `docs/test-plan.md` (agora sem clicar em Conectar).

## D-014 · O chatbot usa o modelo de busca ajustado

- **Decisão:** o modelo de embeddings **ajustado** (02-02) passa a ser o padrão da busca nos documentos, com limite de semelhança 0,25. O modelo pronto (`multilingual-e5-small`, limite 0,86) continua disponível com `BUSCA_MODELO=pronto`, e é usado sozinho, com um aviso, se os arquivos do ajustado não existirem no computador.
- **Motivo:** na medição de 2026-12-04 (03-02) o modelo pronto deixou 7 das 14 perguntas gerais sem resposta (disse "não encontrei" onde o artigo existe) e a precisão ficou em 60%, abaixo da meta de 80% (NFR-07). Nas rodadas com o ajustado foram 11 de 14 gerais, o que com as 6 pessoais dá 17 de 20 (85%). O ajustado também deixa mais trechos chegarem à Groq, que decide se eles respondem.
- **Alternativas:** manter o modelo pronto como padrão (mais simples e com limite de semelhança mais seguro, mas não atinge a meta); decidir só depois de o grupo revisar as perguntas de busca.
- **Efeito em decisões anteriores:** completa a D-006 (a busca usa ONNX + numpy, não FAISS). Os arquivos do modelo ajustado ficam fora do Git, então cada computador precisa deles (`models/e5-small-ajustado/onnx/` e `data/indices/trechos_e5small_ajustado.npz`).
- **Riscos aceitos:** o limite de 0,25 foi escolhido olhando o teste, então o número de 85% é otimista; a honestidade depende de a Groq obedecer à instrução de dizer "não sei" (10 de 10 até agora).
- **Decidido por:** Lanna · **Data:** 2026-12-04 · o grupo ainda não confirmou
- **Situação:** decided
- **Para testar:** 03-02: repetir as 14 gerais e as 10 de honestidade com o ajustado como padrão.
