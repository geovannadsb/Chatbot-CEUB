# Juntar o fluxo

**Fase:** 3 · Juntar, medir e ensaiar · **Frente:** D · Servidor · **Situação:** em andamento (rotas geral e fora do escopo ligadas; falta a rota pessoal, que espera 01-01 e 02-04)

## O que faz

Liga todas as peças no servidor: o aluno faz login, o classificador decide o tipo da pergunta, a busca ou o leitor do Espaço Aluno trazem o conteúdo, e a Groq escreve a resposta. Pergunta geral responde com a fonte; pergunta pessoal usa só os campos necessários; fora do escopo diz que não tem conteúdo suficiente, sem chamar a Groq. Pergunta que mistura os dois tipos fica para depois da v1 (D-008). Ao fim da conversa, ou ao sair, descarta senha, sessão e dados.

## O que não faz

- Não guarda histórico nem dado de aluno (NFR-10).
- Não executa ações no Espaço Aluno (NFR-04).
- Não é aberto a pessoas de fora do grupo (NFR-03).

## Pronta quando

- [ ] As três rotas funcionam: geral com fonte, pessoal com o Espaço Aluno e fora do escopo sem chamar a Groq.
- [ ] Quando a busca não acha trecho parecido o bastante, a resposta diz que não tem conteúdo suficiente e, quando possível, onde procurar (FR-11).
- [ ] A resposta geral mostra o documento de origem (FR-12), e todas mostram o aviso de que é uma inteligência artificial e o lembrete de conferir no Espaço Aluno ou na secretaria.
- [ ] Sessão expirada avisa e pede novo login (FR-13).
- [ ] Ao sair, a senha, a sessão e os campos lidos deixam de existir no servidor; nada foi para disco nem para log.
- [ ] À Groq vão só a pergunta e os trechos ou campos necessários: conferido olhando o que é enviado (D-007).
- [ ] Tudo roda com um comando só, no computador da demonstração (sem Docker na v1, D-008).

## Vem de

FR-01, FR-02, FR-10 a FR-13, NFR-02 a NFR-06, NFR-10, D-002, D-003, D-005 e D-007.

## Como testar

A escrever na entrega.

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

