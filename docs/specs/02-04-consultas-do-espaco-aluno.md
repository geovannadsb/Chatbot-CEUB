# Consultas do Espaço Aluno

**Fase:** 2 · Busca, treino e consultas · **Frente:** A · Espaço Aluno · **Situação:** em andamento (leitor escrito e testado com moldes; falta o teste com contas reais e a ligação ao servidor em 03-01)

## O que faz

Transforma o script de 01-01 em um módulo com uma função por consulta, cada uma devolvendo só os campos que a pergunta precisa. Na v1: faltas por matéria e professor da matéria (a falta agendada saiu pela D-009). Notas, horários, calendário acadêmico e caminho para abrir um processo ficam para depois da v1 (D-008, `docs/next-steps.md`). Detecta quando a sessão expirou.

## O que não faz

- Não faz nenhuma ação no Espaço Aluno, só abre páginas (NFR-04).
- Não lê nem envia o motivo de abonos de falta, nome nem matrícula (D-007).
- Não guarda dados: os campos vivem só na memória durante a conversa (NFR-10).
- Não é usado por alunos de fora do grupo (NFR-03).

## Pronta quando

- [x] Cada consulta (faltas e professor) devolve só os campos necessários: disciplina, faltas, limite, percentual, restantes e o nome do professor. Testado com moldes (18 testes). Falta conferir com contas reais.
- [ ] Uma conta do grupo vê só os próprios dados: testado com as quatro contas (NFR-02).
- [x] Quando a sessão expira, o módulo levanta `SessaoExpirada`, que o servidor pode mostrar ao aluno (FR-13). Testado com o molde da tela de login.
- [x] Quando o layout muda ou um campo não aparece, levanta `NaoConseguiLer` em vez de inventar um valor (testado).
- [x] Nada é gravado em disco, em log nem em arquivo do projeto: o leitor só devolve dados; os moldes de teste têm textos inventados (NFR-05, NFR-10).

## Vem de

FR-03 a FR-10, FR-13, NFR-02, NFR-04, NFR-05, NFR-10, D-003 e D-007.

## Como testar

Arquivos: `espaco_aluno/leitor.py` (a leitura), `espaco_aluno/testes/` (moldes das telas e 18 testes) e `espaco_aluno/testar_leitura.py` (teste com a sua conta).

1. Testes sem conta: `.venv/Scripts/python -m unittest discover -s espaco_aluno/testes -v`. Devem passar os 18.
2. Com a sua conta: instale a extensão 0.4 no Edge, rode `python espaco_aluno/testar_leitura.py` e entre no Espaço Aluno (sem clicar na extensão). O terminal mostra, por disciplina, as faltas, o limite, o percentual, quantas faltas restam e o professor. **Confira com a tela:** as faltas, o professor e o percentual (o medidor "Faltas %" da disciplina).
3. Nada é gravado: o resultado aparece só no terminal.

Como a leitura funciona (descoberto em 2026-12-03, no mapa das telas de 01-01):
- A lista `/Academico/Disciplinas/Painel` dá o nome (a parte antes de " - XX", o código da turma) e as faltas (`<small>Faltas: <b>N</b></small>`).
- O detalhe de cada disciplina (aberto a partir do botão da lista, nunca por endereço copiado; o botão da Sala Online, com token, nunca é aberto) dá o professor (`h1.text-center > small`, "Prof. Nome"), as faltas (`h1 "Faltas: N"`) e o limite (`small "O limite de faltas é de 25% (15 faltas)"`).
- O medidor de percentual é desenhado por JavaScript e não vem no HTML. O percentual é calculado: faltas × limite% ÷ limite em faltas. **Suposição a confirmar com conta real:** que o número entre parênteses seja o total de faltas do limite (ex.: 15 faltas = 25% da carga). Se o percentual calculado não bater com o medidor da tela, essa leitura está errada.
- A disciplina da pergunta é achada pelas palavras do nome (sem acento): "faltas em cálculo" acha "Cálculo Diferencial e Integral I". Se o nome tem poucas palavras em comum (por exemplo a sigla "IA" para "Inteligência Artificial"), não acha e o chatbot pergunta de qual disciplina se trata. Se duas disciplinas empatam, a consulta devolve as duas (até 3).

Depende de: 01-01. Se 01-01 mostrar que não dá para entrar no Espaço Aluno, o grupo decide o que fazer com esta tarefa antes de começá-la.

### Descoberta no primeiro teste com conta real (2026-12-03)

- O leitor recebia o painel ("Início") em vez da lista de disciplinas: `302 /Academico/Disciplinas/Painel > 200 /Painel`, também no Chrome, e em **todas** as telas (currículo, grade, calendário). Causa: o painel mostra a janela **"Questionários · 2º Semestre/2026"** (botões "Avaliar" e "Responder depois"), e enquanto ela não é respondida ou adiada o Espaço Aluno redireciona as outras telas para o painel.
- O leitor agora levanta `PendenciaNoEspacoAluno` nesse caso (reconhece o texto "Responder depois" no HTML do painel), e o servidor pode dizer à pessoa o que fazer. O chatbot **nunca** clica em "Avaliar" nem "Responder depois": só a pessoa resolve, no próprio Espaço Aluno (NFR-04).
- Consequência para a demonstração: antes de mostrar as consultas pessoais, confira no Espaço Aluno que não há questionário pendente.
- Antes dessa descoberta, tentei guardar os cookies que o site devolve e repetir o pedido: isso não era a causa, mas ficou (o navegador faz o mesmo).

**Teste com conta real (2026-12-03, Lanna):** depois de resolver o questionário pendente no Espaço Aluno, `testar_leitura.py` leu as disciplinas, as faltas e o professor ("deu certo", dito pela Lanna). Ainda **não confirmado**: se o percentual calculado bate com o medidor "Faltas %" da tela (suposição sobre o número entre parênteses do limite) e se o professor e as faltas de todas as disciplinas conferem. Só foi testada a conta da Lanna; faltam as outras três contas do grupo (NFR-02).

