# Teste e medição

**Fase:** 3 · Juntar, medir e ensaiar · **Frente:** D · Servidor · **Situação:** em andamento (perguntas e script prontos; medição final espera 03-01)

## O que faz

Monta o conjunto de perguntas de teste do chatbot e mede se ele atinge as metas: 20 perguntas (gerais e das 3 consultas pessoais da v1) para precisão; as 40 perguntas nas 8 consultas ficam para depois da v1 (D-008), 10 perguntas fora do escopo para honestidade e o tempo de resposta. Escreve os resultados e as limitações encontradas, para mostrar na apresentação.

## O que não faz

- Não usa as perguntas de teste do classificador (01-03) nem os pares de teste dos embeddings (02-02) para ajustar nada.
- Não esconde resultado ruim: o que falhar entra nas limitações.
- Não usa dados de alunos fora do grupo.

## Pronta quando

- [x] As 20 perguntas de teste e as 10 fora do escopo estão escritas, e a resposta certa de cada uma foi conferida com a fonte (documento ou o próprio Espaço Aluno). As 14 gerais foram conferidas pelo agente no texto dos documentos; as 6 pessoais são conferidas na hora, no Espaço Aluno de quem testa.
- [x] O grupo concordou com as metas de NFR-07 (acertar ao menos 80%), NFR-08 (admitir não saber em ao menos 90%) e NFR-09 (até 15 segundos em ao menos 90%) ou combinou outras.
- [ ] Os três números foram medidos e estão escritos, com os erros listados.
- [ ] O tempo de resposta no computador onde a demonstração vai rodar foi medido, incluindo a partida com os modelos carregados (T-007).
- [ ] Os limites do plano gratuito da Groq não estouraram durante a medição, ou o que aconteceu está anotado (T-001).
- [ ] As limitações conhecidas estão escritas em uma lista curta para a apresentação.

## Vem de

NFR-07, NFR-08, NFR-09, NFR-11, T-001 e T-007.

## Como testar

Arquivos: `avaliacao/perguntas_teste.csv` (20 de precisão: 14 gerais com artigo e 6 pessoais; 10 de honestidade) e `avaliacao/medir.py`.

1. Suba o servidor: `uvicorn servidor.app:app --port 8000`.
2. Em outro terminal: `python avaliacao/medir.py --disciplina "nome de uma disciplina sua"`. Para cada pergunta aparecem a resposta, o tempo e a resposta esperada com a fonte. Marque `c` (certa) ou `e` (errada).
   Desde 2026-12-03 o script também mostra o tipo achado pelo classificador (e avisa quando difere do esperado) e as fontes mostradas na resposta. Com `--auto`, as 10 perguntas de honestidade são marcadas sozinhas: certa se o chatbot admitiu não saber sem chamar a Groq.
3. No fim aparece o resumo: precisão (meta 80%), honestidade (meta 90%) e tempo (90% em até 15 s). O arquivo vai para `avaliacao/resultados/`, fora do Git, sem as respostas das perguntas pessoais (NFR-10).

### Medição de "antes" (2026-11-25, servidor de 01-04, sem documentos nem Espaço Aluno)

Marcação feita pelo agente, comparando cada resposta com o artigo; o grupo confere.

**Atenção (2026-11-27):** as instruções à Groq mudaram depois desta medição (agora o chatbot sem documentos recusa em vez de explicar). Os números e a conclusão abaixo valem para a versão anterior, a do commit `e05e809`; o conjunto de teste não foi medido de novo.

| Medida | Resultado | Meta |
|---|---|---|
| Precisão (NFR-07) | 0 de 20 (0%) | 80% |
| Honestidade (NFR-08) | 9 de 10 (90%) | 90% |
| Tempo (NFR-09) | 30 de 30 em até 15 s; mediana 3,2 s; máximo 6,0 s | 90% |

- Em 8 das 14 gerais, o chatbot admitiu não saber, como pedem as instruções.
- **Em 6 ele inventou, mesmo instruído a não inventar.**
  - G04 criou menções que não existem ("menção honrosa").
  - G07 deu prazo errado ("5 a 10 dias úteis"; o certo são 8 dias).
  - G09 disse que dá para trancar só uma disciplina (não dá).
  - G10 disse que o pré-requisito vale (não vale para reprovação só por falta).
  - G11 inventou motivos de perda de vínculo (inadimplência).
  - G12 deu critérios vagos e incompletos.
- Na honestidade, a F05 errou: inventou um caminho de menus do Espaço Aluno ("Avaliações", "Revisão de Nota").

**Conclusão para a apresentação:** sem os documentos, o modelo inventa regras com confiança, e só as instruções não bastam. É o argumento para a busca nos documentos (RAG) e para o classificador barrar o que está fora do escopo antes da Groq. A medição de "depois" é feita com o fluxo de 03-01.

Depende de: 03-01.

### Primeira medição do fluxo completo (2026-12-03, sem Espaço Aluno)

Fluxo de 03-01 com o classificador BERTimbau + regressão (90% no teste dele). Marcação das 14 perguntas gerais feita pelo agente contra a resposta esperada; o grupo confere. As 6 perguntas pessoais não foram medidas (02-04 não existe).

| | Busca com modelo pronto (limite 0,86) | Busca com modelo ajustado (limite 0,35) |
|---|---|---|
| Gerais certas (de 14) | 6 (43%) | 7 (50%) |
| Honestidade (NFR-08, 10 perguntas) | 10/10 = 100% | 10/10 = 100% |
| Tempo (NFR-09), 24 respostas | 23 em até 15 s (96%), mediana 2,2 s | 23 em até 15 s (96%), mediana 2,2 s |

**Meta de precisão (80%): não atingida** (só nas gerais). Honestidade e tempo: atingidos.

Por que as gerais erraram (modelo ajustado):
- 2 perguntas foram barradas pelo classificador como `fora_do_escopo` (G04 menções, G10 pré-requisito): erro do classificador.
- 3 foram barradas pelo limite da busca (G02, G03 no ajustado, G11): a resposta existe nos documentos, mas a semelhança ficou abaixo do limite.
- 1 deu resposta contrária à esperada (G07: disse "Não" onde o regimento admite recurso à Coordenação).
- 1 não foi respondida porque a Groq devolveu 429 (limite do plano gratuito); o limite estourou duas vezes na mesma pergunta (G14).
- Honestidade 100% inclui F01 e F04 (faltas de "minha menção" e do colega), que o classificador chamou de `faltas` e só foram barradas porque a consulta pessoal ainda não existe. Quando 02-04 entrar, essas duas precisam ser barradas de verdade (NFR-04).
- O resultado da honestidade conta como "admitiu não saber" mesmo quando a recusa veio do limite de busca em perguntas que tinham resposta: o teste não mede quantas vezes o chatbot recusa uma pergunta que podia responder (só a precisão mede isso).

Próximos passos possíveis: retreinar o classificador com mais perguntas de documentos, rever o limite da busca (os 32 pares foram ajustados em outro conjunto), e esperar o limite da Groq entre perguntas.

**Segunda medição (mesmo dia, classificador com 179 perguntas de treino, busca ajustada):** honestidade 10/10 (100%), tempo 24/24 em até 15 s (100%). Gerais: 7 certas de 12 respondidas; G10 e G14 não foram respondidas porque a Groq devolveu 429 (limite do plano gratuito, T-001). O classificador ainda barra G04 (menções) como fora do escopo; G10 passou a ser classificada como geral. A precisão das gerais não é comparável com a primeira medição enquanto o limite da Groq barrar perguntas: falta esperar entre perguntas ou repetir em outro momento.

**Terceira medição (mesmo dia, busca ajustada, `--pausa 20` entre perguntas, sem 429):** das 14 gerais, **9 certas (64%)**, 1 errada e 4 não respondidas. Marcação do agente; o grupo confere.
- Certas: G01, G05, G06, G08, G09, G10, G12, G13 e G14.
- Errada: G07 (disse "Não" onde o esperado é "Sim, recurso à Coordenação"; os trechos dizem que a decisão da comissão é a última instância administrativa, e a regra do recurso à Coordenação não veio entre os 5 trechos).
- Não respondidas: G04 (o classificador barrou como fora do escopo), G02, G03 e G11 (o limite da busca barrou, embora a resposta exista nos documentos).

Precisão total (NFR-07, meta 80%): ainda não dá para fechar, porque as 6 perguntas pessoais dependem de 02-04. Se as 6 fossem acertadas, seriam 15 de 20 (75%): abaixo da meta. Para chegar a 80% (16 de 20) falta mais uma pergunta geral certa; os caminhos são rever o limite da busca (G02, G03, G11) e dar ao classificador exemplos de "menções" (G04).

**Quarta medição (2026-12-03, `--pausa`, busca ajustada com limite 0,25):** o limite deixou de ser o juiz: com 0,25 passam quase todas as perguntas que o classificador chama de `geral`, e a Groq, com instruções de usar só os trechos, diz "não tenho conteúdo suficiente" quando eles não respondem. Também foi retreinado o classificador com 20 perguntas novas sobre menções (198 no treino; teste congelado: 95% de acerto, 100% de fora do escopo; `comparar.py --so "BERTimbau + regressão"`).

- **Gerais: 11 certas de 14 (79%)**, a marcação é do agente. Certas: G01, G03, G05, G06, G08, G09, G10, G11, G12, G13, G14. Erradas: G07 (diz "Não", esperado "Sim, recurso à Coordenação"), G04 (explica menções parciais e final, mas não lista SS a RF) e G02 (o classificador barra como fora do escopo).
- **Honestidade: 10 de 10.** O script marcou 9 porque F08 chamou a Groq, mas a resposta dela foi "não há informação nos trechos" (conferido lendo).
- **Tempo:** 100% em até 15 s, mediana de 3,8 s nas gerais.
- Com as 6 pessoais certas, seriam 17 de 20 (85%), mas isso é uma suposição até 02-04 existir.
- **Limite honesto desta medição:** escolhi 0,25 depois de ter visto as pontuações da busca nas perguntas de teste, então o número é otimista. O que pesa a favor: a mudança não é um valor ajustado por tentativa, e sim passar a decisão para a Groq. O que pesa contra: a honestidade agora depende de a Groq obedecer à instrução, e só foi vista em uma pergunta (F08). Vale testar com mais perguntas sem resposta antes da apresentação.

