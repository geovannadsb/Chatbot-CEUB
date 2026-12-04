// D-013: entrega a sessão do Espaço Aluno ao chatbot deste computador sozinha, sem botão.
// O cookie só vai para 127.0.0.1 (este computador), nunca é mostrado, registrado nem
// guardado: o que fica na memória do navegador é só uma "impressão digital" (hash) dele,
// para não reenviar a mesma sessão, e uma frase com o estado da última tentativa.
const ESPACO_ALUNO = "https://ea.ceub.br/";
const CHATBOT = "http://127.0.0.1:8765/conectar";
const NOME = "ASP.NET_SessionId";

async function impressao(valor) {
  const bytes = new TextEncoder().encode(valor);
  const hash = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(hash)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// Mostra o estado no ícone (✓ conectado, ! problema, … esperando) e guarda a frase para o popup.
async function estado(sigla, cor, frase) {
  await chrome.storage.session.set({ frase: `${new Date().toLocaleTimeString("pt-BR")} · ${frase}` });
  await chrome.action.setBadgeText({ text: sigla });
  await chrome.action.setBadgeBackgroundColor({ color: cor });
}

let ocupado = false;

async function entregar(motivo) {
  if (ocupado) return;
  ocupado = true;
  try {
    const cookie = await chrome.cookies.get({ url: ESPACO_ALUNO, name: NOME });
    if (!cookie) return await estado("…", "#888888", "esperando você entrar no Espaço Aluno");
    const marca = await impressao(cookie.value);
    const { entregue } = await chrome.storage.session.get("entregue");
    if (entregue === marca) return await estado("✓", "#2e7d32", "conectado (sessão já entregue)");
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
    if (resposta.ok) {
      await chrome.storage.session.set({ entregue: marca });
      return await estado("✓", "#2e7d32", "conectado");
    }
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
chrome.cookies.onChanged.addListener(({ cookie, removed }) => {
  if (!removed && cookie.name === NOME && cookie.domain.endsWith("ea.ceub.br")) entregar("cookie");
});
chrome.tabs.onUpdated.addListener((_id, info, aba) => {
  if (info.status === "complete" && aba.url && aba.url.startsWith(ESPACO_ALUNO)) entregar("página");
});
chrome.alarms.create("entregar", { periodInMinutes: 0.5 });
chrome.alarms.onAlarm.addListener((a) => { if (a.name === "entregar") entregar("relógio"); });
chrome.runtime.onStartup.addListener(() => entregar("início"));
chrome.runtime.onInstalled.addListener(() => entregar("instalação"));
entregar("carga");  // sempre que o service worker acorda
