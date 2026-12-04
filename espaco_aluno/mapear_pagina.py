"""Mostra o esqueleto de uma página do Espaço Aluno, sem os dados (tarefa 01-01).

Rodar na raiz do projeto:
    python espaco_aluno/mapear_pagina.py

Faça o login na janela, navegue até a tela com as faltas e o professor de uma
disciplina e aperte Enter no terminal. Repita para outras telas; "s" sai.

Só aparecem no resultado as palavras da lista PALAVRAS. Todo o resto (nomes,
disciplinas, matrícula) vira "…", e todo número vira "9". Nada é gravado.
Só você clica: o programa não abre nem envia nada sozinho.
"""

import sys

from playwright.sync_api import Error, sync_playwright

from testar_login import INICIO, abrir_navegador, no_painel, resumo

PALAVRAS = [
    "falta", "faltas", "abono", "abonos", "frequência", "presença", "presenças",
    "ausência", "ausências", "prof", "professor", "professora", "professores", "docente",
    "docentes", "disciplina", "disciplinas", "turma", "turmas", "nota", "notas",
    "menção", "aula", "aulas", "total", "percentual", "carga", "horária",
    "limite", "permitido", "situação", "boletim", "painel", "horário", "horários",
    "semestre", "período", "detalhes", "acessar", "consultar",
]

# Roda dentro da página e devolve só o esqueleto: o texto é filtrado ali mesmo.
ESQUELETO = r"""
(palavras) => {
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
      // só os dois primeiros trechos do caminho, sem parâmetros; links
      // "javascript:" e outros ficam de fora, porque podem trazer dados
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
    if (vezes <= 3) linhas.push(linha);  // corta listas longas
    // só desce onde há assunto; numa tabela do assunto, mostra também as
    // células de dados (mascaradas), para saber onde os valores ficam
    const tabela = el.closest("table");
    if (tem(el) || (tabela && tem(tabela))) {
      for (const filho of el.children) andar(filho, nivel + 1);
    }
  };
  andar(document.body, 0);
  return linhas;
}
"""

MAXIMO_DE_LINHAS = 150


def esqueleto(quadro) -> list[str]:
    return quadro.evaluate(ESQUELETO, PALAVRAS)


def main() -> None:
    with sync_playwright() as p:
        navegador = abrir_navegador(p, escondido=False)
        contexto = navegador.new_context()  # perfil temporário
        contexto.new_page().goto(INICIO, timeout=60000)
        print("Faça o login na janela. Depois vá até a tela com faltas e professor.")
        while True:
            if input("\nAperte Enter para mapear a tela aberta (ou 's' para sair): ").strip().lower() == "s":
                break
            if not contexto.pages:
                print("A janela foi fechada.")
                break
            aba = contexto.pages[-1]
            aba.wait_for_load_state()
            print("TELA:", resumo(aba.url), "(Painel)" if no_painel(aba.url) else "")
            linhas = []
            for quadro in aba.frames:
                try:
                    linhas += esqueleto(quadro)
                except Error:
                    linhas.append("(um quadro da página não pôde ser lido)")
            print("\n".join(linhas[:MAXIMO_DE_LINHAS]))
            if len(linhas) > MAXIMO_DE_LINHAS:
                print(f"(+{len(linhas) - MAXIMO_DE_LINHAS} linhas cortadas)")
        navegador.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except Error as erro:
        raise SystemExit(f"Falhou no navegador ({type(erro).__name__}).")
