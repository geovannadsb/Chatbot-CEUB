// D-013: entrega a sessão do Espaço Aluno ao chatbot deste computador sozinha, sem botão.
// O cookie só vai para 127.0.0.1 (este computador), nunca é mostrado, registrado nem
// guardado: o que fica na memória do navegador é só uma frase com o estado da última tentativa.
const ESPACO_ALUNO = "https://ea.ceub.br/";
const CHATBOT = "http://127.0.0.1:8765/conectar";
const DESCONECTAR = "http://127.0.0.1:8765/desconectar";
const NOME = "ASP.NET_SessionId";

// Mostra o estado no ícone (✓ conectado, ! problema, … esperando) e guarda a frase para o popup.
async function estado(sigla, cor, frase) {
  await chrome.storage.session.set({ frase: `${new Date().toLocaleTimeString("pt-BR")} · ${frase}` });
  await chrome.action.setBadgeText({ text: sigla });
  await chrome.action.setBadgeBackgroundColor({ color: cor });
}

let ocupado = false;

// Opção A (D-013): quando o login some (Sair ou navegador fechado), o chatbot esquece a sessão.
async function desconectar() {
  try { await fetch(DESCONECTAR, { method: "POST" }); } catch { /* chatbot fechado: nada a esquecer */ }
}

// forcar = true quando o cookie acabou de mudar (login novo): entrega de qualquer jeito.
async function entregar(motivo, forcar = false) {
  if (ocupado) return;
  ocupado = true;
  try {
    const cookie = await chrome.cookies.get({ url: ESPACO_ALUNO, name: NOME });
    if (!cookie) {
      await desconectar();
      return await estado("…", "#888888", "esperando você entrar no Espaço Aluno");
    }
    if (!forcar) {
      // O chatbot pode ter sido fechado e aberto de novo: pergunta se ele ainda precisa da sessão.
      try {
        const r = await fetch(CHATBOT.replace("/conectar", "/estado"));
        const { conectado } = await r.json();
        if (conectado) return await estado("✓", "#2e7d32", "conectado");
      } catch {
        return await estado("!", "#c62828", "o chatbot não está aberto neste computador");
      }
    }
    let resposta;
    try {
      resposta = await fetch(CHATBOT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sessao: cookie.value }),
      });
    } catch {
      return await estado("!", "#c62828", "o chatbot não está aberto neste computador");
    }
    if (resposta.ok) return await estado("✓", "#2e7d32", "conectado");
    // 401: a sessão ainda é a de antes do login; tenta de novo na próxima vez.
    await estado("…", "#888888", `o chatbot recusou (${resposta.status}); faça o login e aguarde`);
  } catch (erro) {
    await estado("!", "#c62828", `erro: ${erro && erro.name}`);
  } finally {
    ocupado = false;
  }
}

// Vários gatilhos, para não depender de um só: login novo, página do Espaço Aluno
// carregada, relógio (a cada 30 s) e abertura do navegador ou da extensão.
chrome.cookies.onChanged.addListener(({ cookie, removed, cause }) => {
  if (removed && cause !== "overwrite" && cookie.name === NOME && cookie.domain.endsWith("ea.ceub.br")) desconectar();
  if (!removed && cookie.name === NOME && cookie.domain.endsWith("ea.ceub.br")) entregar("cookie", true);
});
chrome.tabs.onUpdated.addListener((_id, info, aba) => {
  if (info.status === "complete" && aba.url && aba.url.startsWith(ESPACO_ALUNO)) entregar("página");
});
chrome.alarms.create("entregar", { periodInMinutes: 0.5 });
chrome.alarms.onAlarm.addListener((a) => { if (a.name === "entregar") entregar("relógio"); });
chrome.runtime.onStartup.addListener(() => entregar("início"));
chrome.runtime.onInstalled.addListener(() => entregar("instalação"));
entregar("carga");  // sempre que o service worker acorda
