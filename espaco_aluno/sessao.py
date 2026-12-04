"""Confere uma sessão do Espaço Aluno (tarefa 01-01, D-012). Só leitura.

O cookie fica só na memória (NFR-05, NFR-10): nada aqui o imprime ou grava, e
ele só é enviado para o próprio Espaço Aluno, nem em redirecionamento.
"""

import re
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

HOST = "ea.ceub.br"
PAINEL = f"https://{HOST}/Painel"
FORMATO = re.compile(r"[A-Za-z0-9]{16,128}")


class _SemSeguir(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # cada redirecionamento é conferido em sessao_vale


def sessao_vale(sessao: str) -> bool:
    """True se o Espaço Aluno abre o /Painel com esta sessão."""
    if not FORMATO.fullmatch(sessao):
        return False
    abridor = build_opener(_SemSeguir)
    url = PAINEL
    for _ in range(5):
        partes = urlsplit(url)
        if partes.scheme != "https" or partes.hostname != HOST:
            return False
        pedido = Request(url, headers={"Cookie": f"ASP.NET_SessionId={sessao}",
                                       "User-Agent": "Mozilla/5.0"})
        try:
            with abridor.open(pedido, timeout=30) as resposta:
                return resposta.status == 200 and partes.path.lower().startswith("/painel")
        except HTTPError as erro:
            destino = erro.headers.get("Location")
            if erro.code not in (301, 302, 303, 307) or not destino:
                return False
            url = urljoin(url, destino)
    return False
