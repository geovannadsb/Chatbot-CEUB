# Login e leitura do Espaço Aluno

**Fase:** 1 · Provas e base · **Frente:** A · Espaço Aluno · **Situação:** em andamento

## O que faz

Uma extensão do navegador e um script em Python (D-012): o integrante entra no navegador comum no Espaço Aluno (ea.ceub.br (antes ea.uniceub.br)) com a conta de um integrante do grupo, chega ao `/Painel`, abre a página de uma disciplina e mostra os campos de faltas e professor extraídos da página. Também anota o que o login exige (captcha, verificação em dois passos) e por quanto tempo a sessão dura.

## O que não faz

- Não lê notas, horários, calendário nem falta agendada (02-04).
- Não guarda senha nem cookie em lugar nenhum: usuário e senha são digitados direto na página do CEUB, no navegador comum.
- Não faz nenhuma ação no Espaço Aluno, só abre páginas (NFR-04).
- Não faz parte do servidor ainda (01-04 e 03-01).

## Pronta quando

- [x] Entra com a conta de um integrante pela extensão, sem copiar cookie à mão e sem o código ler o que foi digitado.
- [ ] Anota se há captcha ou verificação em dois passos e quanto tempo a sessão dura.
- [ ] Mostra, de uma disciplina real, o número de faltas, o percentual e o professor.
- [ ] Navega a partir do `/Painel`, sem usar endereços copiados com parâmetros codificados.
- [ ] Nenhuma senha ou cookie aparece em arquivo, repositório, saída do terminal ou log.
- [ ] O resultado (deu certo, deu certo com ressalvas, não dá) está escrito para o grupo decidir o rumo da frente.

## Vem de

FR-03, FR-05, FR-10, NFR-04, NFR-05, D-012, D-007 e T-010.

## Como testar

Primeiro passo (só a sessão; faltas e professor ainda não são lidos):

1. Em `edge://extensions` (ou `chrome://extensions`), ligue o Modo do desenvolvedor e carregue a pasta `espaco_aluno/extensao`.
2. Na raiz: `python espaco_aluno/testar_extensao.py`. Ele espera até 10 minutos.
3. Clique no ícone da extensão, em "Abrir o Espaço Aluno", e faça o login.
4. Clique no ícone de novo, em "Conectar ao chatbot".
5. Deve aparecer na extensão "Conectado." e no terminal "RESULTADO: o Espaço Aluno aceitou a sessão." O cookie nunca aparece.

Segundo passo (2026-12-03), botão "3. Mapear esta tela" da extensão (versão 0.2, permissões novas `activeTab` e `scripting`):

1. Em `edge://extensions`, clique em recarregar na extensão (ela pede para aceitar as permissões novas).
2. Entre no Espaço Aluno, abra a tela das faltas (e, em outra vez, a do professor), clique no ícone e em "3. Mapear esta tela".
3. Aparece o esqueleto da tela: só as palavras da lista (falta, professor, total…); nomes e matrícula viram "…" e números viram "9". Nada é enviado ou gravado; "Copiar o esqueleto" copia o texto para a pessoa colar na conversa.
4. Com o esqueleto, o agente escreve a leitura de faltas e professor (02-04) sabendo onde cada campo fica. Testado numa página falsa: nome, matrícula e números foram mascarados.

Terceiro passo (2026-12-03), entrega automática (D-013, extensão 0.4): sem clicar em nada, ao entrar no Espaço Aluno, o ícone da extensão mostra `✓` e `testar_extensao.py` imprime "RESULTADO: o Espaço Aluno aceitou a sessão." (testado pela Lanna no Edge: **deu certo**). A primeira versão (0.3) não entregou: a causa não foi achada, porque os erros eram engolidos em silêncio; a 0.4 passou a tentar também quando a página do Espaço Aluno carrega e a cada 30 s, e mostra o estado no ícone e no popup ("Automático: …").

Os arquivos `testar_login.py` e `mapear_pagina.py` são da tentativa anterior (D-011), travada pelo captcha.

### Mapa das telas (2026-12-03, lido pelo agente no Chrome logado pela Lanna, só pelo filtro de estrutura; nenhum dado pessoal foi gravado)

- **Menu** (`ul#side-menu`): "Disciplinas" → `/Academico/Disciplinas/Painel`; "Grade horária curricular" → `/Academico/GradeHorariaCurricular/Painel`.
- **Lista de disciplinas** (`/Academico/Disciplinas/Painel`): `table.table-responsive`, uma `tr` por disciplina (`strong` com "código - nome"; `small` com o período e as datas; `small "faltas"` seguido de `<b>` com o número de faltas; `small "menção"` seguido de `<b>` com a menção). Há filtro por semestre (`ul.folder-list > li > a.load`). Cada linha tem dois botões `a.btn.btn-sm`: um para o detalhe, `/Academico?me=…&ma=…&prd=…` (três parâmetros que vêm da própria página, então a navegação tem de partir da lista e nunca de endereço copiado), e outro para a Sala Online, **`/ead/LoginSSO.php?ra=…&token=…&curso=…`, que carrega um token: o código nunca deve abrir esse link**.
- **Detalhe da disciplina** (`/Academico?me=…`): `h1` "faltas" com `<b>` do número; `div#gauge_faltas` e "faltas %" (percentual); texto "limite … faltas" com o percentual permitido; `table#faltasTable` com as colunas data, horário e situação (cada falta, com abono); "menção final". Blocos: desempenho, faltas, participação, resumo, **colegas de turma**, plano de ensino, plano de aulas, bibliografia.
- **Professor:** aparece no detalhe da disciplina, logo abaixo do título, como "Prof. Nome" (`#page-wrapper h1.text-center > small`). Uma primeira passada concluiu, por erro, que não existia (ver a correção abaixo).
- Faltas por disciplina estão disponíveis em dois lugares (lista e detalhe), então a consulta de faltas é viável.

**CORREÇÃO (2026-12-03): o professor existe.** A Lanna mandou um print: no detalhe da disciplina o nome aparece logo abaixo do título, como "Prof. Nome". A procura anterior falhou por dois erros do agente: (1) o filtro só conhecia a palavra "professor" (agora tem também "prof", o que vale para a extensão e para `mapear_pagina.py`); (2) o detalhe foi mapeado só a partir de `.wrapper-content`, e o título com o professor fica no cabeçalho da página.

- **Onde está:** `#page-wrapper h1.text-center > small`, texto "Prof. " + nome (irmãos: `span.glyphicon`, `b` com o nome da disciplina, `br`). Só aparece no detalhe da disciplina (`/Academico?me=…`), não na lista. Para saber o professor de cada disciplina, o código abre o detalhe de cada uma (a partir dos botões da lista, nunca por endereço copiado).
- A consulta "professor" (FR-05) é possível e entra em 02-04 junto com as faltas. As outras observações desta seção (lista, contatos só de alunos, grade horária) continuam valendo.
- Erro também registrado: numa consulta, o agente imprimiu por engano os primeiros nomes de colegas de turma (nada foi gravado em arquivo).
