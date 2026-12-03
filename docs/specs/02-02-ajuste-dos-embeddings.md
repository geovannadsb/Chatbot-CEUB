# Ajuste dos embeddings

**Fase:** 2 · Busca, treino e consultas · **Frente:** B · Documentos · **Situação:** feita, falta a conferência dos pares pelo grupo e a decisão de qual modelo usar no chatbot

## O que faz

Ajusta o modelo de embeddings com pares de pergunta e trecho dos documentos do UniCEUB, no Kaggle ou no Colab gratuitos, com sentence-transformers. Mede quantas vezes o trecho certo aparece entre os primeiros resultados antes e depois do ajuste e refaz o índice com o modelo ajustado.

## O que não faz

- Não ajusta o modelo de linguagem da Groq (não é possível no plano gratuito).
- Não usa dado real de aluno em nenhum momento do treino (NFR-10).
- Não promete melhora: se o ajuste não melhorar a busca, esse resultado é registrado como está e discutido na apresentação.

## Pronta quando

- [x] Os pares de pergunta e trecho foram escritos e cobrem os principais documentos. **644 pares em `documentos/pares_treino.csv`**, sobre 79 dos 137 trechos e todos os 8 documentos (eram 670; ver "Revisão" abaixo). Cada trecho tem várias formas de perguntar: a pergunta base, uma informal, uma só com palavras-chave, uma formal e uma sem acento, minúscula e abreviada ("vc", "pq"). Escritos pelo agente em 2026-12-02; o grupo ainda precisa conferir. Cada par traz uma frase (`confere`) que o trecho precisa conter, e um script conferiu todos. Os 57 trechos sem par são, em sua maioria, organização interna (conselhos, reitoria, patrimônio), formulários em branco e trechos usados só no teste; ficam de fora de propósito. **Revisão (2026-12-03, pelo agente, a pedido da Lanna, já que o grupo não tem como conferir 670 linhas):** (1) um script confere que a frase de resposta está no trecho, em todos os pares; (2) as 5 formulações de cada um dos 134 grupos são coerentes entre si (nenhuma troca de linha); (3) li os 31 pares mais difíceis (trecho certo depois do 20º lugar no modelo pronto): todos estavam bem rotulados, exceto o do reingresso depois de cancelamento, que apontava para um trecho de uma frase só e passou para `regimento-geral-2026-049`; (4) 26 linhas quase repetiam uma pergunta de teste com a mesma resposta e foram removidas, para o teste continuar honesto. Limite: as 134 perguntas-base e as formulações foram escritas pelo mesmo agente, então refletem o jeito dele de perguntar. **O modelo em `models/e5-small-ajustado/` foi treinado com a versão anterior (670 pares, antes da limpeza); falta retreinar com os 644 e refazer a medição (o Colab travou na tentativa).**
- [x] Os pares de teste foram separados antes do treino e não entram nele. **O teste são as 32 perguntas de `documentos/perguntas_busca.csv`** (22 com resposta); `treinar_embeddings.py` para com erro se alguma delas aparecer no treino. Atenção: treino e teste usam os mesmos trechos (o chatbot sempre busca nos mesmos 137), só as perguntas são diferentes. O teste mede se o modelo aprendeu a achar esses trechos com perguntas novas, não se serve para documentos que nunca viu; isso entra na apresentação como limite.
- [x] O treino rodou até o fim em GPU gratuita (Colab, Tesla T4, 2026-12-03). **32 segundos** de treino, 4 épocas, 670 pares; mais ~2 min de instalação e carga. Cota do Colab: não consumiu aviso de limite. Resultados em `documentos/resultados_treino.json`. A primeira rodada falhou só na exportação ONNX (o transformers 5 não aceita os argumentos posicionais); o script foi corrigido e a segunda rodada deu o mesmo resultado (semente fixa).
- [x] Há uma tabela antes e depois do ajuste, com o mesmo conjunto de teste (T-004), 22 perguntas com resposta:

| | 1º lugar | entre os 5 primeiros |
|---|---|---|
| Modelo pronto | 15/22 (68%) | 19/22 (86%) |
| Modelo ajustado | 13/22 (59%) | **22/22 (100%)** |

  O ajuste melhorou o "entre os 5" (3 perguntas a mais) e piorou o "1º lugar" (2 a menos). Para o chatbot, que manda vários trechos à Groq, o "entre os 5" é o número que mais importa. A semelhança mudou de escala (com resposta: 0,15 a 0,64; sem resposta: 0,20 a 0,34), então o limite 0,86 não vale mais e precisa ser recalibrado.
- [x] O modelo ajustado está salvo (`models/e5-small-ajustado/onnx/`, local, gitignorado; baixado do Colab em 2026-12-03) e o índice foi gerado de novo com ele (`BUSCA_MODELO=ajustado python documentos/busca.py --construir`, 20 s). Medido no computador, dá o mesmo resultado do Colab (13/22 e 22/22). **O limite "sem conteúdo suficiente" foi recalibrado para 0,35** (só com `BUSCA_MODELO=ajustado`): barra as 10 perguntas sem resposta (a maior chega a 0,343) e deixa passar 18 das 22 com resposta (as 4 que ficam de fora têm semelhança de 0,154 a 0,331). Para comparar: o modelo pronto com limite 0,86 deixa passar 20 das 22 e barra 10 de 10. O limite foi escolhido com as mesmas 32 perguntas do teste, então é otimista.
- [x] O script de treino está no repositório, sem chaves nem senhas: `documentos/treinar_embeddings.py` (sentence-transformers, perda MultipleNegativesRankingLoss, 4 épocas, taxa 2e-5, lote 16, semente 42; exporta o modelo para ONNX e confere que o ONNX dá o mesmo vetor). **Ainda não foi rodado**: aqui o PyTorch é bloqueado pelo Windows. A parte de dados e a medição foram testadas com o modelo ONNX e dão os mesmos 15/22 e 19/22 do `avaliar_busca.py`.

## Vem de

NFR-12, D-002, D-004, T-004 e T-006.

## Como testar

**Rodar o treino (uma pessoa do grupo, uma vez):**

1. No Kaggle (ou Colab), crie um notebook com GPU ligada e envie estes 4 arquivos de `documentos/` para a mesma pasta: `treinar_embeddings.py`, `trechos.jsonl`, `pares_treino.csv`, `perguntas_busca.csv`.
2. Rode `pip install -q sentence-transformers onnx onnxscript` e depois `python treinar_embeddings.py --pasta . --saida saida`.
3. Deve imprimir "ANTES" e "DEPOIS" e uma tabela 1º lugar / entre os 5. Baixe a pasta `saida/` e copie `saida/e5-small-ajustado` para `models/` do projeto, e `saida/resultados_treino.json` para `documentos/`.
4. Na raiz do projeto: `BUSCA_MODELO=ajustado python documentos/busca.py --construir` e depois `BUSCA_MODELO=ajustado python documentos/avaliar_busca.py`. Compare com `python documentos/avaliar_busca.py` (modelo pronto) e escolha um novo limite.

Se o "depois" não for melhor que o "antes", o resultado é registrado como está (ver "O que não faz").

Depende de: 02-01.
