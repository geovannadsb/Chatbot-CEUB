"""Tarefa 03-01: liga o classificador, a busca e a Groq.

    from servidor.fluxo import responder_pergunta
    r = responder_pergunta("qual o prazo para pedir revisão de menção?")

Rotas:
- geral: busca nos documentos públicos; achando, a Groq escreve com os trechos e a
  resposta traz as fontes (FR-12); não achando, diz "sem conteúdo suficiente" sem chamar a Groq (FR-11).
- faltas / professor: precisam do Espaço Aluno (02-04, ainda não feito); por enquanto
  avisam que a consulta pessoal ainda não está ligada, sem chamar a Groq.
- fora_do_escopo: resposta fixa, sem chamar a Groq (NFR-08).

Nada do texto da pergunta ou da resposta é gravado em disco ou log (NFR-10).
"""

import os
import sys
import threading
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
for pasta in (RAIZ, RAIZ / "documentos"):
    if str(pasta) not in sys.path:
        sys.path.insert(0, str(pasta))

from servidor.groq_cliente import responder_com_trechos  # noqa: E402

AVISO = ("Quem responde é uma inteligência artificial e ela pode errar. "
         "Confira no Espaço Aluno ou na secretaria.")
ONDE_PROCURAR = "Confira no Espaço Aluno ou na secretaria do UniCEUB."

MSG_SEM_CONTEUDO = "Não encontrei conteúdo suficiente nos documentos públicos para responder a essa pergunta. " + ONDE_PROCURAR
MSG_FORA = ("Essa pergunta está fora do que eu consigo responder: eu só ajudo com regras e documentos "
            "públicos do UniCEUB. " + ONDE_PROCURAR)
MSG_PESSOAL = ("Essa é uma consulta sobre os seus dados no Espaço Aluno, que ainda não está ligada "
               "nesta versão. " + ONDE_PROCURAR)

_trava = threading.Lock()
_busca = None


def _obter_busca():
    """Carrega o modelo de busca uma vez (leva alguns segundos)."""
    global _busca
    with _trava:
        if _busca is None:
            from busca import Busca
            _busca = Busca()
        return _busca


def _limite():
    import busca
    return busca.LIMITE


def pre_carregar():
    """Carrega a busca e o classificador antes da primeira pergunta."""
    _obter_busca()
    from classificador.classificar import classificar
    classificar("teste")


def responder_pergunta(pergunta: str) -> dict:
    """Devolve {resposta, tipo, fontes, usou_groq, modelo, aviso}."""
    from classificador.classificar import classificar
    tipo, confianca = classificar(pergunta)
    base = {"tipo": tipo, "confianca": round(confianca, 2), "fontes": [], "usou_groq": False,
            "modelo": None, "aviso": AVISO}

    if tipo == "fora_do_escopo":
        return {**base, "resposta": MSG_FORA}
    if tipo in ("faltas", "professor"):
        return {**base, "resposta": MSG_PESSOAL}

    achou, trechos = _obter_busca().buscar(pergunta, k=5, limite=_limite())
    if not achou:
        return {**base, "resposta": MSG_SEM_CONTEUDO}
    texto, modelo = responder_com_trechos(pergunta, trechos)
    fontes, vistos = [], set()
    for t in trechos:
        chave = (t["documento"], t["pagina"])
        if chave not in vistos:
            vistos.add(chave)
            fontes.append({"documento": t["documento"], "pagina": t["pagina"]})
    return {**base, "resposta": texto, "fontes": fontes, "usou_groq": True, "modelo": modelo}
