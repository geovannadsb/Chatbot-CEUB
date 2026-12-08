# Juntar o fluxo

**Fase:** 3 · Juntar, medir e ensaiar · **Frente:** D · Servidor · **Situação:** conferida em 2026-12-07 por Geovanna, falta revisão do grupo (limitações no "Como testar", item 7)

## O que faz

Liga todas as peças no servidor: o aluno faz login, o classificador decide o tipo da pergunta, a busca ou o leitor do Espaço Aluno trazem o conteúdo, e a Groq escreve a resposta. Pergunta geral responde com a fonte; pergunta pessoal usa só os campos necessários; fora do escopo diz que não tem conteúdo suficiente, sem chamar a Groq. Pergunta que mistura os dois tipos fica para depois da v1 (D-008). Ao fim da conversa, ou ao sair, descarta senha, sessão e dados.

## O que não faz

- Não guarda histórico nem dado de aluno (NFR-10).
- Não executa ações no Espaço Aluno (NFR-04).
- Não é aberto a pessoas de fora do grupo (NFR-03).

## Pronta quando

- [x] As três rotas funcionam: geral com fonte, pessoal com o Espaço Aluno e fora do escopo sem chamar a Groq.
- [x] Quando a busca não acha trecho parecido o bastante, a resposta diz que não tem conteúdo suficiente e, quando possível, onde procurar (FR-11).
- [x] A resposta geral mostra o documento de origem (FR-12), e todas mostram o aviso de que é uma inteligência artificial e o lembrete de conferir no Espaço Aluno ou na secretaria.
- [x] Sessão expirada avisa e pede novo login (FR-13).
- [x] Ao sair, a senha, a sessão e os campos lidos deixam de existir no servidor; nada foi para disco nem para log.
- [x] À Groq vão só a pergunta e os trechos ou campos necessários: conferido olhando o que é enviado (D-007).
- [x] Tudo roda com um comando só, no computador da demonstração (sem Docker na v1, D-008).

## Vem de

FR-01, FR-02, FR-10 a FR-13, NFR-02 a NFR-06, NFR-10, D-002, D-003, D-005 e D-007.

## Como testar

Roteiro conferido em 2026-12-07, em um computador Windows com Git Bash e VS Code, Python 3.12. Redigido com apoio de IA (Claude) e conferido na prática por Geovanna.

### 1. Preparar o ambiente (uma vez)

Na raiz do projeto:

1. `py -3.12 -m venv .venv` e depois `source .venv/Scripts/activate` (no PowerShell: `.venv\Scripts\Activate.ps1`). O Python 3.14 não é recomendado: as bibliotecas de IA podem não ter versão para ele.
2. `pip install -r servidor/requirements.txt -r documentos/requirements.txt -r classificador/requirements.txt beautifulsoup4 scikit-learn joblib`. O `beautifulsoup4` e o `scikit-learn` não estão listados em nenhum arquivo de requisitos, mas o leitor do Espaço Aluno e o classificador usam (pendência para o grupo).
3. Chave da Groq, guardada fora do projeto: `setx GROQ_API_KEY "sua-chave"` (a chave nunca vai para arquivo do projeto, NFR-05).
4. Modelo de busca e índice: `python documentos/busca.py --baixar` e `python documentos/busca.py --construir`. Sem a pasta `models/e5-small-ajustado/` (fora do Git), o aviso "usando o modelo pronto" aparece e a busca usa o modelo básico.
5. Classificador: `python classificador/comparar.py --so "BERTimbau + regressão"` (cerca de 10 minutos, baixa cerca de 420 MB). Esperado: acerto de 95% no teste congelado e 100% de fora do escopo reconhecido.

### 2. Subir (um comando só)

`uvicorn servidor.app:app --port 8000` e abrir http://localhost:8000. O mesmo comando liga o servidor, o classificador, a busca e o receptor da extensão (porta 8765, só neste computador).

Conferência: http://localhost:8000/api/saude deve mostrar `"chave_groq": true`.

### 3. Perguntas sem conta

- Geral: "Qual o prazo para pedir revisão de menção?" Esperado: resposta com os trechos usados, documento e página, e o aviso de que é uma inteligência artificial.
- Fora do escopo: "Qual a receita de bolo de cenoura?" Esperado: recusa fixa, sem chamar a Groq (menos de 1 s).
- Pessoal sem conexão: "Quantas faltas eu tenho?" Esperado: pede para entrar no Espaço Aluno, com o botão.

### 4. Com a conta real do Espaço Aluno

1. Em `edge://extensions` (ou `chrome://extensions`), ligar o Modo do desenvolvedor e carregar a pasta `espaco_aluno/extensao`.
2. No chatbot, clicar em "Abrir o Espaço Aluno", entrar no site real e deixar a aba aberta. O ícone da extensão mostra ✓ e `/api/saude` passa a mostrar `"espaco_aluno": true`.
3. Perguntar "Quantas faltas eu tenho em cada matéria?", "Quem são os meus professores?" e "Estou perto de reprovar por faltas?". Conferir cada resposta com a tela do Espaço Aluno.
4. Desconectar: clicar em "Desconectar" na tela do chatbot e perguntar de novo. Esperado: o chatbot pede para conectar outra vez.

### 5. Testes automáticos (sem rede e sem conta)

- `python -m unittest discover -s servidor/testes -v`
- `python -m unittest discover -s espaco_aluno/testes -v`

Esperado: `OK` no final de cada um.

### 6. Registro da conferência de 2026-12-07

Sem dados pessoais (NFR-10).

- Geral, fora do escopo e pessoal (faltas e professor): funcionaram com conta real. Respostas que usam a Groq levaram de 8 a 13 segundos; as respostas fixas, menos de 1 segundo.
- Citações da resposta geral conferidas no texto dos trechos: as três existem.
- Código conferido: à Groq vão só a pergunta e os campos de D-007; a sessão fica só na memória; não há gravação em arquivo nem registro da sessão ou dos dados lidos.
- O botão "Desconectar" esquece a sessão e recusa a mesma sessão até pedir para entrar de novo.
- Testes automáticos: 16 do servidor e 27 do leitor, todos `OK`.

### 7. Limitações vistas neste teste

- Clicar em "Sair" no próprio Espaço Aluno nem sempre desconectou o chatbot (reproduzido no teste; causa não investigada, pode ter relação com a senha salva no navegador). O Espaço Aluno continua aceitando a sessão antiga depois do "Sair". Use o botão "Desconectar" da tela, ou pare o servidor.
- "Quantas faltas eu tenho?" não devolve um total: o servidor passa só a lista por disciplina e a Groq não soma. "Em cada matéria" funciona.
- A resposta sobre prazos pode dizer "8 dias" sem lembrar que a Portaria 08/2017 conta em dias úteis (segunda a sábado).
- O modelo de busca ajustado fica fora do Git; sem ele a busca cai no modelo básico, que acerta menos.


---

**Situação em 2026-12-03:** `servidor/fluxo.py` liga classificador, busca e Groq; `servidor/app.py` e a tela usam o fluxo.

- Pergunta geral: busca (modelo ajustado, limite 0,25, padrão desde a D-014; `BUSCA_MODELO=pronto` troca pelo pronto, limite 0,86), Groq escreve só com os trechos e a tela mostra documento e página (testado com 2 perguntas: revisão de menção e aproveitamento de estágio).
- Sem trecho parecido o bastante: "não encontrei conteúdo suficiente", sem chamar a Groq (testado: pergunta sobre bandejão).
- Fora do escopo: resposta fixa, sem Groq. Faltas e professor: aviso de que a consulta pessoal ainda não está ligada, sem Groq.
- **Problema:** o `models/classificador.joblib` não existia neste PC, então treinei o TF-IDF (`treinar.py`) só para testar. Ele manda quase toda pergunta sobre documentos para `fora_do_escopo` (confiança baixa). O escolhido na D-010 é o BERTimbau + regressão (`comparar.py`, ~10 min, baixa ~420 MB). Sem ele o fluxo geral quase não é usado.
- Como testar: `.venv/Scripts/python -m uvicorn servidor.app:app --port 8000`, abrir http://localhost:8000 e perguntar "Qual o prazo para pedir revisão de menção?". Deve responder com a fonte.

Depende de: 01-04, 02-01, 02-03 e 02-04. A tarefa 02-02 pode entrar depois, trocando o índice pelo do modelo ajustado.

## Rota pessoal ligada (2026-12-03)

Decisão da Lanna (2026-12-03): a **Groq escreve** a resposta das perguntas pessoais, só com os campos necessários (D-007). Texto fixo ficou como reserva.

- `servidor/conexao.py`: receptor em 127.0.0.1:8765 (`GET /estado`, `POST /conectar`) que guarda a sessão só na memória; sobe junto com o servidor.
- `servidor/fluxo.py` (`_responder_pessoal`): sem sessão → pede para conectar; pergunta sobre outra pessoa (colega, ele/ela...) → recusa sem ler nada; sessão expirada → esquece a sessão e avisa; questionário pendente → avisa; falha de leitura → "não consegui ler".
- A Groq recebe só disciplina, faltas, limite, percentual, restantes (faltas) ou disciplina e professor (professor). Se ela trocar um número ou o nome, a resposta vira o texto fixo com os dados lidos.
- Testes sem rede: `.venv/Scripts/python -m unittest discover -s servidor/testes -v` (8 testes) e `-s espaco_aluno/testes` (25).

### Como testar com a conta real
1. `.venv/Scripts/python -m uvicorn servidor.app:app` (extensão 0.5 no Edge, Espaço Aluno aberto e sem questionário pendente).
2. Abra http://localhost:8000, espere ~30 s e pergunte "quantas faltas tenho em <disciplina>?" e "quem é o professor de <disciplina>?". Deve vir a resposta com os números da tela.
3. Pergunte "quantas faltas minha colega tem?": deve recusar.

### Desconectar e pedir login (D-013, opção A)
- Extensão 0.6: ao perder o cookie (Sair ou navegador fechado) chama `POST /desconectar`; o servidor esquece a sessão.
- Sem sessão (ou sessão expirada), a pergunta pessoal volta com `acao: "entrar"`: a tela mostra o botão "Abrir o Espaço Aluno" e, quando a extensão entrega a sessão, escreve "Conectado ao Espaço Aluno. Pode repetir a sua pergunta." (consulta `/api/saude` a cada 2 s, por até 3 minutos).
- O receptor recusa subir se a porta 8765 já estiver em uso (antes, no Windows, dois servidores podiam dividir a porta sem aviso).
- Como testar: recarregue a extensão no Edge (agora 0.6), suba o servidor, pergunte faltas (funciona), clique em "Sair" no Espaço Aluno, pergunte de novo: deve pedir o login com o botão; entre e a tela avisa que conectou.
- **Aviso ao usuário (pedido da Lanna):** como fechar só a aba não desconecta, e entrar com outra conta no mesmo computador pode misturar dados, o aviso "clique em **Sair** no Espaço Aluno" aparece (1) na mensagem que pede o login, (2) na mensagem "Conectado", (3) no aviso de privacidade e (4) numa linha fixa na tela enquanto o chatbot estiver conectado.

