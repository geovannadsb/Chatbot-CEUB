"""Teste da janela de login do Espaço Aluno (tarefa 01-01, D-011, T-009).

Rodar na raiz do projeto:
    python espaco_aluno/testar_login.py              abre a janela para você entrar
    python espaco_aluno/testar_login.py --conferir   só olha a página, sem login

Regras (NFR-04, NFR-05, NFR-10):
- o código não lê nada do que é digitado na janela;
- o cookie de sessão fica só na memória: nunca é impresso nem gravado;
- nenhum endereço completo, conteúdo de página ou dado do aluno é impresso;
- só abre páginas, não envia nada.
"""

import sys
import time
from urllib.parse import urlsplit

from playwright.sync_api import Error, sync_playwright

INICIO = "https://ea.ceub.br/"
PAINEL = "https://ea.ceub.br/Painel"
HOST = "ea.ceub.br"
ESPERA_MAXIMA = 300  # segundos para a pessoa fazer o login


def resumo(url: str) -> str:
    """Só o servidor e o primeiro trecho do caminho: o resto pode identificar alguém."""
    partes = urlsplit(url)
    primeiro = partes.path.strip("/").split("/")[0]
    return f"{partes.hostname}/{primeiro}"


def no_painel(url: str) -> bool:
    partes = urlsplit(url)
    return partes.hostname == HOST and partes.path.lower().startswith("/painel")


def abrir_navegador(p, escondido: bool):
    """Usa o Edge ou o Chrome já instalados: não baixa outro navegador."""
    for canal in ("msedge", "chrome"):
        try:
            return p.chromium.launch(channel=canal, headless=escondido)
        except Error:
            continue
    raise SystemExit("Não encontrei o Edge nem o Chrome neste computador.")


def conferir(p) -> None:
    navegador = abrir_navegador(p, escondido=True)
    pagina = navegador.new_page()
    pagina.goto(INICIO, wait_until="networkidle", timeout=60000)
    print("Página final:", resumo(pagina.url))
    print("Campos de senha:", pagina.locator("input[type=password]").count())
    captcha = pagina.locator(
        "iframe[src*='captcha'], iframe[src*='challenges.cloudflare'], "
        ".g-recaptcha, .h-captcha, .cf-turnstile, script[src*='recaptcha']"
    ).count()
    print("Sinais de captcha:", captcha)
    navegador.close()


def testar(p) -> None:
    navegador = abrir_navegador(p, escondido=False)
    contexto = navegador.new_context()  # perfil temporário, nada fica no disco
    pagina = contexto.new_page()
    pagina.goto(INICIO, timeout=60000)
    print("Faça o login na janela que abriu. Espero até 5 minutos.")

    limite = time.time() + ESPERA_MAXIMA
    while not any(no_painel(aba.url) for aba in contexto.pages):
        if not contexto.pages:
            raise SystemExit("A janela foi fechada antes de chegar ao Painel.")
        if time.time() > limite:
            print("Última página:", resumo(contexto.pages[-1].url))
            raise SystemExit("Não chegou ao Painel a tempo.")
        contexto.pages[0].wait_for_timeout(500)
    print("Chegou ao Painel.")

    sessao = contexto.storage_state()  # sem caminho: fica só na memória
    nomes = sorted(c["name"] for c in sessao["cookies"] if c["domain"].endswith("ceub.br"))
    print("Cookies do CEUB (só os nomes):", ", ".join(nomes))
    navegador.close()

    # A sessão continua valendo com a janela fechada?
    pedidos = p.request.new_context(storage_state=sessao)
    resposta = pedidos.get(PAINEL, timeout=60000)
    vale = resposta.ok and no_painel(resposta.url)
    print("Janela fechada. Pedido ao Painel:", resposta.status, resumo(resposta.url))
    print("RESULTADO:", "a sessão continua valendo." if vale else "a sessão NÃO foi aceita.")
    pedidos.dispose()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        with sync_playwright() as p:
            conferir(p) if "--conferir" in sys.argv else testar(p)
    except Error as erro:
        # A mensagem completa pode trazer endereços da sessão: mostra só o tipo.
        raise SystemExit(f"Falhou no navegador ({type(erro).__name__}).")
