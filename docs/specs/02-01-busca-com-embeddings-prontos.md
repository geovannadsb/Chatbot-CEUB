# Busca com embeddings prontos

**Fase:** 2 · Busca, treino e consultas · **Frente:** B · Documentos · **Situação:** feita, falta o grupo conferir as perguntas de `documentos/perguntas_busca.csv`

## O que faz

Gera os vetores dos trechos com um modelo de embeddings pronto (`multilingual-e5-small`), guarda os vetores em um índice em arquivo (numpy, não FAISS: ver "Mudança de rota") e, dada uma pergunta, devolve os trechos mais parecidos com o documento e a página de origem. Define um limite de semelhança abaixo do qual a busca diz que não achou nada. Esta é a linha de base: os números daqui serão comparados com os do modelo ajustado (02-02).

## O que não faz

- Não ajusta o modelo (02-02).
- Não escreve a resposta; só devolve os trechos.
- Não classifica o tipo da pergunta (02-03).

## Mudança de rota (2026-12-02)

O Controle Inteligente de Aplicativos do Windows (ligado no computador da Lanna) bloqueia as DLLs do PyTorch e do FAISS. Por isso, nesta tarefa o modelo roda em **ONNX** (`onnxruntime`) e a busca é um produto escalar em **numpy**. Com 137 trechos o resultado é o mesmo de um índice FAISS exato. Consequências: (1) a 02-02 treina no Kaggle/Colab, onde o PyTorch funciona, e precisa **exportar o modelo ajustado para ONNX** para a busca local usá-lo; (2) se a demonstração rodar no computador do Erick, o FAISS pode voltar sem mudar a interface (`Busca.buscar`). D-006 cita FAISS: o grupo deve confirmar essa troca.

## Pronta quando

- [x] O índice é gerado a partir dos trechos de 01-02 e salvo em arquivo. `data/indices/trechos_e5small.npz` (o Git ignora; gere com `--construir`, ~45 s).
- [x] Uma pergunta devolve os 5 trechos mais parecidos, cada um com documento e página.
- [x] O limite de semelhança foi escolhido olhando exemplos de perguntas com e sem resposta nos documentos, e o valor e o motivo estão anotados. **Limite 0,86.** Com 22 perguntas com resposta, a melhor semelhança vai de 0,854 a 0,909; com 10 sem resposta, vai de 0,776 a 0,859. Em 0,86 a busca barra as 10 sem resposta e deixa passar 20 das 22 com resposta. **Frágil:** as duas faixas se sobrepõem um pouco (0,854 a 0,859), então não existe limite que separe tudo e o limite foi escolhido nas mesmas perguntas em que foi medido, então o número real tende a ser pior. O modelo pronto dá semelhanças muito juntas (0,78 a 0,91). O ajuste da 02-02 deve abrir essa folga; refazer o limite depois dele.
- [x] Os resultados com o modelo pronto foram guardados como linha de base: quantas vezes o trecho certo aparece entre os 5 primeiros, em um conjunto de perguntas conferidas à mão. **Linha de base (modelo pronto, 22 perguntas): trecho certo em 1º lugar em 15 (68%) e entre os 5 primeiros em 19 (86%).** (A primeira versão das perguntas dava 14 e 64%; depois 18 perguntas foram revisadas e reescritas, uma delas estava errada, então só vale a medida nova.) As que ficam fora dos 5 primeiros: "O que acontece se eu não renovar a matrícula?", "Se eu trancar, esse tempo conta no prazo máximo para me formar?" e a pergunta sobre quanto uma matéria de outra faculdade precisa ser parecida (as respostas estão em trechos longos da resolução de jubilamento e do aproveitamento de estudos). As perguntas estão em `documentos/perguntas_busca.csv` (o acerto é "algum dos 5 trechos contém o texto esperado, no documento esperado"). **18 delas foram revisadas em 2026-12-02 (9 por erro ou por copiar o texto do documento, e mais 9 para soarem como um aluno perguntando). Entre as 9 primeiras: (a 17 dizia "criança de 1 ano", mas o prazo de 90 dias vale só para adoção ou guarda judicial; a Lanna pediu trocá-la por uma pergunta sobre gravidez, que o regime domiciliar prevê a partir do 8º mês, por até 90 dias). Escritas pelo agente a partir dos próprios documentos; o grupo ainda precisa conferir e, na 02-02, separar treino e teste: estas 22 devem ficar só como teste.**
- [x] O tempo de busca por pergunta foi medido em CPU. Mediana de 8 ms e máximo de 11 ms por pergunta (32 perguntas, depois de aquecer o modelo). Gerar o índice dos 137 trechos leva ~45 s, uma vez.

## Vem de

FR-02, FR-11, FR-12, NFR-09, D-002 e D-006.

## Como testar

1. `pip install -r documentos/requirements.txt` e `python documentos/busca.py --baixar` (baixa ~470 MB para `models/`, uma vez).
2. `python documentos/busca.py --construir` gera o índice.
3. `python documentos/busca.py "Qual o prazo para entregar o comunicado de atestado médico?"` deve mostrar "ACHOU conteúdo" e, em 1º, `comunicado-atestado-medico.pdf` pág. 1. Uma pergunta como "Quem ganhou a Copa de 2022?" deve mostrar "SEM CONTEÚDO SUFICIENTE".
4. `python documentos/avaliar_busca.py` repete a medição: 15/22 em 1º, 19/22 entre os 5, 10/10 sem resposta barradas, 20/22 com resposta que passam.

Depende de: 01-02.
