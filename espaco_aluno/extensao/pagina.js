// Roda dentro das páginas do Espaço Aluno (ea.ceub.br) e avisa a extensão se a pessoa entrou ou saiu.
// Não lê nada da conta: só vê se a página tem o menu lateral (logada) ou um campo de senha (tela de
// login) e se o botão "Sair" foi clicado. Nenhum texto da página sai daqui.
function sinal(tipo) {
  try { chrome.runtime.sendMessage({ tipo }); } catch { /* extensão recarregada: ignora */ }
}

document.addEventListener("click", (e) => {
  const a = e.target && e.target.closest ? e.target.closest("a") : null;
  if (a && (a.classList.contains("btn-logout-ea") || /\/acesso\/logout/i.test(a.getAttribute("href") || ""))) {
    sinal("saiu");
  }
}, true);

if (document.querySelector("#side-menu")) sinal("logada");
else if (document.querySelector('input[type="password"]')) sinal("login");
