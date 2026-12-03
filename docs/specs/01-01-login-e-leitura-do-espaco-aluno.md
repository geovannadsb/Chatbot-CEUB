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

Os arquivos `testar_login.py` e `mapear_pagina.py` são da tentativa anterior (D-011), travada pelo captcha.
