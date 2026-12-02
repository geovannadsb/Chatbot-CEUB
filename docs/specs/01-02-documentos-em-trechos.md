# Documentos em trechos

**Fase:** 1 · Provas e base · **Frente:** B · Documentos · **Situação:** feita, falta só a conferência do Erick

## O que faz

Converte os PDFs públicos do UniCEUB (regulamentos, regras, informativos) em texto com pdfplumber e quebra o texto em trechos. Cada trecho guarda de qual documento e de qual página veio. O resultado fica em um arquivo local, pronto para a busca.

## O que não faz

- Não gera embeddings nem índice (02-01).
- Não inclui nenhum dado pessoal: só documentos públicos.
- Não baixa documentos sozinho da internet; os PDFs são os que a Lanna enviar.

## Pronta quando

- [x] Todos os PDFs enviados foram convertidos em texto. 4 pelo pdfplumber (regimento, atividades complementares, exercícios domiciliares, normas de TCC) e 4 escaneados por OCR do Windows em português (aproveitamento de estudos, atestado médico, jubilamento e reingresso, portaria 08/2017). O Tesseract não pôde ser baixado nesta rede. Não foi achada versão digital dos 4 escaneados em fontes oficiais.
- [x] Cada trecho tem o nome do documento e a página.
- [x] O tamanho dos trechos foi escolhido e anotado com o motivo (trechos curtos demais perdem contexto, longos demais misturam assuntos). Alvo de ~1000 letras, máximo 1400: cabe um artigo curto ou parte de um longo sem misturar assuntos. O corte vem antes nos começos de Art./Capítulo/Título/Seção e, nos longos, em fim de frase. Resultado: 137 trechos, média de ~1100 letras.
- [ ] Uma amostra de trechos foi conferida à mão: o texto sai sem lixo (cabeçalhos repetidos, tabelas quebradas); o que não saiu bem está anotado. **Conferida pelo agente; a segunda conferência (amostra de trechos em `documentos/trechos.jsonl`) ficou com o Erick.** Os 4 escaneados (10 páginas) foram conferidos página por página contra a imagem: números, prazos e percentuais batem (ex.: 8 anos e 4 anos no aproveitamento, 70%, 50%, 25% de ausências, 8 dias úteis, 15º dia letivo). O OCR errava os símbolos "º" e "§" e a ordem de algumas linhas; foram corrigidos à mão nos textos de `documentos/ocr/`. O calendário de março/2017 da portaria virou uma frase. Corrigido: rodapé "Pág. N" e "MAIO 2026" removidos, sumário pulado, palavras coladas (ajuste `x_tolerance=1,5`). Limites conhecidos: a tabela do Anexo 1 de atividades complementares sai linha a linha com `|` e as células mescladas ficam fora de ordem; 3 trechos são curtos (títulos de capítulo, de 50 a 134 letras).
- [x] Os PDFs e o arquivo de trechos estão na pasta do projeto, sem nada pessoal. `documentos/trechos.jsonl`.

## Vem de

FR-02, FR-12, D-002 e D-006.

## Como testar

1. Na raiz do projeto: `pip install -r documentos/requirements.txt` e depois `python documentos/gerar_trechos.py`.
2. Deve imprimir os trechos por documento (hoje: 137 no total). Os 4 escaneados entram a partir de `documentos/ocr/`.
3. Abra `documentos/trechos.jsonl`: cada linha tem `id`, `documento`, `pagina` e `texto`.

Depende de: a Lanna enviar os PDFs.
