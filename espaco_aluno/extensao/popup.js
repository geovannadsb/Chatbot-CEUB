// D-012: entrega ao chatbot local o cookie de sessão do Espaço Aluno, só quando
// a pessoa clica em Conectar. O cookie não é guardado, mostrado nem registrado,
// e só vai para 127.0.0.1 (este computador).
const ESPACO_ALUNO = "https://ea.ceub.br/";
const CHATBOT = "http://127.0.0.1:8765/conectar";

const situacao = document.getElementById("situacao");
chrome.storage.session.get("frase").then(({ frase }) => {
  document.getElementById("automatico").textContent = "Automático: " + (frase || "ainda sem tentativa");
});

document.getElementById("abrir").addEventListener("click", () => {
  chrome.tabs.create({ url: ESPACO_ALUNO });
});

document.getElementById("conectar").addEventListener("click", async () => {
  situacao.textContent = "Conectando…";
  const cookie = await chrome.cookies.get({ url: ESPACO_ALUNO, name: "ASP.NET_SessionId" });
  if (!cookie) {
    situacao.textContent = "Faça o login no Espaço Aluno primeiro.";
    return;
  }
  try {
    const resposta = await fetch(CHATBOT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sessao: cookie.value }),
    });
    const dados = await resposta.json();
    situacao.textContent = dados.mensagem;
  } catch {
    situacao.textContent = "O chatbot não está aberto neste computador.";
  }
});

// ---- Mapear esta tela (tarefa 01-01) ----
// Mostra só o ESQUELETO da aba aberta: palavras da lista, e nada mais. Todo o resto
// (nomes, disciplinas, matrícula) vira "…" e todo número vira "9". O resultado fica
// só neste popup: nada é gravado nem enviado; quem copia é a pessoa.
const PALAVRAS = [
  "falta", "faltas", "abono", "abonos", "frequência", "presença", "presenças",
  "ausência", "ausências", "prof", "professor", "professora", "professores", "docente",
  "docentes", "disciplina", "disciplinas", "turma", "turmas", "nota", "notas",
  "menção", "aula", "aulas", "total", "percentual", "carga", "horária",
  "limite", "permitido", "situação", "boletim", "painel", "horário", "horários",
  "semestre", "período", "detalhes", "acessar", "consultar",
];
const MAXIMO_DE_LINHAS = 150;

// Roda dentro da página (injetada). Precisa ser autossuficiente.
function esqueletoDaPagina(palavras) {
  const permitidas = new Set(palavras);
  const limpar = (texto) => {
    const partes = texto.trim().split(/\s+/).filter(Boolean).map((p) => {
      const base = p.toLowerCase().replace(/^[^\p{L}]+|[^\p{L}]+$/gu, "");
      if (permitidas.has(base)) return base;
      if (/^[\d.,:%\/-]+$/.test(p)) return p.replace(/\d+/g, "9");
      return "…";
    });
    return partes.join(" ").replace(/…( …)+/g, "…").slice(0, 100);
  };
  const nome = (v) => v.replace(/\d+/g, "9").slice(0, 30);
  const tem = (el) => palavras.some((p) => (el.textContent || "").toLowerCase().includes(p));
  const linhas = [];
  const repetidas = new Map();
  const andar = (el, nivel) => {
    if (["SCRIPT", "STYLE", "NOSCRIPT", "SVG", "HEAD"].includes(el.tagName.toUpperCase())) return;
    let rotulo = el.tagName.toLowerCase();
    if (el.id) rotulo += "#" + nome(el.id);
    for (const c of [...el.classList].slice(0, 3)) rotulo += "." + nome(c);
    const proprio = [...el.childNodes].filter((n) => n.nodeType === 3)
      .map((n) => n.textContent).join(" ");
    const texto = limpar(proprio);
    if (el.tagName === "A" && el.getAttribute("href") && tem(el)) {
      // só os dois primeiros trechos do caminho, sem parâmetros; "javascript:" fica de fora
      let u = null;
      try { u = new URL(el.getAttribute("href"), location.href); } catch (e) {}
      if (u && /^https?:$/.test(u.protocol)) {
        const trechos = u.pathname.split("/").filter(Boolean).slice(0, 2)
          .map((t) => (t.length > 25 || /\d/.test(t)) ? "…" : t);
        rotulo += " -> /" + trechos.join("/");
      }
    }
    const linha = "  ".repeat(Math.min(nivel, 12)) + rotulo + (texto ? ' "' + texto + '"' : "");
    const vezes = (repetidas.get(linha) || 0) + 1;
    repetidas.set(linha, vezes);
    if (vezes <= 3) linhas.push(linha);
    const tabela = el.closest("table");
    if (tem(el) || (tabela && tem(tabela))) {
      for (const filho of el.children) andar(filho, nivel + 1);
    }
  };
  andar(document.body, 0);
  return linhas;
}

const mapa = document.getElementById("mapa");
const copiar = document.getElementById("copiar");

document.getElementById("mapear").addEventListener("click", async () => {
  mapa.hidden = copiar.hidden = true;
  const [aba] = await chrome.tabs.query({ active: true, currentWindow: true });
  let host = "";
  try { host = new URL(aba.url).hostname; } catch (e) {}
  if (host !== "ea.ceub.br") {
    situacao.textContent = "Abra a tela do Espaço Aluno que quer mapear (ea.ceub.br) e clique de novo.";
    return;
  }
  situacao.textContent = "Mapeando…";
  try {
    const quadros = await chrome.scripting.executeScript({
      target: { tabId: aba.id, allFrames: true },
      func: esqueletoDaPagina,
      args: [PALAVRAS],
    });
    const linhas = quadros.flatMap((q) => q.result || []);
    const caminho = new URL(aba.url).pathname.split("/").filter(Boolean).slice(0, 2)
      .map((t) => (t.length > 25 || /\d/.test(t)) ? "…" : t);
    mapa.value = ["TELA: /" + caminho.join("/"), ...linhas.slice(0, MAXIMO_DE_LINHAS)].join("\n")
      + (linhas.length > MAXIMO_DE_LINHAS ? `\n(+${linhas.length - MAXIMO_DE_LINHAS} linhas cortadas)` : "");
    mapa.hidden = copiar.hidden = false;
    situacao.textContent = `Pronto: ${linhas.length} linhas, sem os seus dados. Confira e copie.`;
  } catch {
    situacao.textContent = "Não foi possível ler esta tela.";
  }
});

copiar.addEventListener("click", async () => {
  await navigator.clipboard.writeText(mapa.value);
  situacao.textContent = "Copiado. Cole na conversa com o Claude.";
});
