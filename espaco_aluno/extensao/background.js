// D-013: entrega a sessão do Espaço Aluno ao chatbot deste computador sozinha, sem botão.
// O cookie só vai para 127.0.0.1 (este computador), nunca é mostrado, registrado nem
// guardado: o que fica na memória do navegador é só uma frase com o estado da última tentativa.
const ESPACO_ALUNO = "https://ea.ceub.br/";
const CHATBOT = "http://127.0.0.1:8765/conectar";
const DESCONECTAR = "http://127.0.0.1:8765/desconectar";
const NOME = "ASP.NET_SessionId";

// Mostra o estado no ícone (✓ conectado, ! problema, … esperando) e guarda a frase para o popup.
async function estado(sigla, cor, frase) {
  // Relata a frase ao chatbot (só texto de estado, sem dados da conta), para diagnóstico sem popup.
  const { historico = [] } = await chrome.storage.session.get("historico");
  fetch(CHATBOT.replace("/conectar", "/relatorio"), { method: "POST", body: JSON.stringify({ frase: `v${chrome.runtime.getManifest().version} · ${new Date().toLocaleTimeString("pt-BR")} · ${frase} · abas abertas: ${ultimasAbas} · eventos: ${historico.join(" | ") || "nenhum"}` }) }).catch(() => {});
  await chrome.storage.session.set({ frase: `${new Date().toLocaleTimeString("pt-BR")} · ${frase}` });
  await chrome.action.setBadgeText({ text: sigla });
  await chrome.action.setBadgeBackgroundColor({ color: cor });
}


let ocupado = false;
let ultimasAbas = "-";

// Histórico curto de eventos de aba do Espaço Aluno (hora, estado, caminho sem parâmetros), só para diagnóstico.
async function anotar(texto) {
  const { historico = [] } = await chrome.storage.session.get("historico");
  historico.push(`${new Date().toLocaleTimeString("pt-BR")} ${texto}`);
  await chrome.storage.session.set({ historico: historico.slice(-8) });
}

// O "Sair" do Espaço Aluno leva à tela de login, mas o site continua aceitando a sessão antiga (medido:
// o /Painel abre normalmente depois do Sair). Então o ato de sair é visto pela aba: ao cair na tela de
// login ou de logout, marca "saiu", manda o chatbot esquecer a sessão e NÃO entrega de novo até a pessoa
// entrar outra vez (uma página logada carregar). O marcador fica só na memória do navegador.
const TELAS_DE_SAIDA = ["/acesso/logout", "/acesso/login"];

async function saiu() {
  return !!(await chrome.storage.session.get("saiu")).saiu;
}

// Olha as abas abertas do Espaço Aluno (só o caminho, sem parâmetros). Não depende de eventos.
async function abasEspacoAluno() {
  try {
    const abas = await chrome.tabs.query({ url: "https://ea.ceub.br/*" });
    return abas.filter((a) => a.url).map((a) => new URL(a.url).pathname);
  } catch {
    return null;
  }
}

function ehTelaDeSaida(url) {
  const caminho = new URL(url).pathname.toLowerCase();
  return caminho === "/" || TELAS_DE_SAIDA.some((t) => caminho.includes(t));
}

// O cookie antigo continua sendo aceito pelo site depois do "Sair", então só ele não prova nada.
// A prova é o que o navegador vê: abre o /Painel com o login do navegador (só lê o tipo da resposta);
// se o site manda para a tela de login, a pessoa saiu. true = logado, false = saiu, null = sem rede.
let ultimoVisto = "";  // o que a última conferência viu (só tipo, status e dois sim/não; nada da conta)

async function navegadorLogado() {
  try {
    const r = await fetch(ESPACO_ALUNO + "Painel", { credentials: "include", redirect: "manual", cache: "no-store" });
    if (r.type === "opaqueredirect" || r.status !== 200) {
      ultimoVisto = `Painel: ${r.type} ${r.status} (mandou para outra tela)`;
      return false;
    }
    const html = await r.text();  // tela de login sem redirecionamento: tem campo de senha e não tem o menu
    const senha = /type=["']password["']/i.test(html), menu = /side-menu/.test(html);
    // Segundo sinal: quem está logado costuma ser mandado da tela de login para o painel.
    let login = "?";
    try {
      const l = await fetch(ESPACO_ALUNO + "Sistema/Acesso/Login", { credentials: "include", redirect: "manual", cache: "no-store" });
      login = `${l.type} ${l.status}`;
    } catch { /* sem resposta */ }
    ultimoVisto = `Painel: ${r.type} ${r.status}, campo de senha ${senha ? "sim" : "não"}, menu ${menu ? "sim" : "não"}; tela de login: ${login}`;
    return !(senha && !menu);
  } catch {
    ultimoVisto = "Painel: sem resposta";
    return null;
  }
}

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
    // Quem está na tela de login/logout saiu; quem está numa página logada entrou.
    const caminhos = await abasEspacoAluno();
    if (caminhos && caminhos.length) {
      const logadas = caminhos.filter((c) => !ehTelaDeSaida("https://ea.ceub.br" + c));
      await chrome.storage.session.set({ saiu: logadas.length === 0 });
      ultimasAbas = `${caminhos.length} aba(s): ${caminhos.join(" ")}`;
    } else {
      ultimasAbas = caminhos ? "nenhuma aba do Espaço Aluno" : "sem acesso às abas";
    }
    if (await saiu()) {
      await desconectar();
      return await estado("…", "#888888", "você saiu do Espaço Aluno; entre de novo para conectar o chatbot");
    }
    if ((await navegadorLogado()) === false) {
      await desconectar();
      return await estado("…", "#888888", `você saiu do Espaço Aluno; o chatbot esqueceu a sessão (${ultimoVisto})`);
    }
    if (!forcar) {
      // O chatbot pode ter sido fechado e aberto de novo: pergunta se ele ainda precisa da sessão.
      try {
        const r = await fetch(CHATBOT.replace("/conectar", "/estado"));
        const { conectado } = await r.json();
        if (conectado) return await estado("✓", "#2e7d32", `conectado (${ultimoVisto})`);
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
    if (resposta.ok) return await estado("✓", "#2e7d32", `conectado (${ultimoVisto})`);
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
chrome.tabs.onUpdated.addListener(async (_id, info, aba) => {
  if (aba.url && aba.url.startsWith(ESPACO_ALUNO) && (info.status || info.url)) {
    await anotar(`${info.status || "url"} ${new URL(aba.url).pathname}`);
  }
  if (info.status !== "complete" || !aba.url || !aba.url.startsWith(ESPACO_ALUNO)) return;
  if (ehTelaDeSaida(aba.url)) {
    await chrome.storage.session.set({ saiu: true });
    await desconectar();
    return await estado("…", "#888888", "você saiu do Espaço Aluno; o chatbot esqueceu a sessão");
  }
  await chrome.storage.session.set({ saiu: false });  // página logada carregou: a pessoa entrou
  entregar("página");
});
// O script das páginas (pagina.js) avisa quando a pessoa clica em Sair, cai na tela de login ou abre
// uma página logada. É mais confiável que os eventos de aba, que o Edge não entregou (medido: histórico vazio).
chrome.runtime.onMessage.addListener((msg, remetente) => {
  if (remetente.id !== chrome.runtime.id || !msg) return;
  (async () => {
    await anotar(`página: ${msg.tipo}`);
    if (msg.tipo === "saiu" || msg.tipo === "login") {
      await chrome.storage.session.set({ saiu: true });
      await desconectar();
      await estado("…", "#888888", "você saiu do Espaço Aluno; o chatbot esqueceu a sessão");
    } else if (msg.tipo === "logada") {
      await chrome.storage.session.set({ saiu: false });
      entregar("página");
    }
  })();
});
chrome.alarms.create("entregar", { periodInMinutes: 0.5 });
chrome.alarms.onAlarm.addListener((a) => { if (a.name === "entregar") entregar("relógio"); });
chrome.runtime.onStartup.addListener(() => entregar("início"));
chrome.runtime.onInstalled.addListener(() => entregar("instalação"));
entregar("carga");  // sempre que o service worker acorda
