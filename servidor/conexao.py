"""Recebe a sessão do Espaço Aluno que a extensão entrega (D-012, D-013) e a guarda só na memória.

Escuta só neste computador (127.0.0.1:8765). A extensão faz dois pedidos:
- GET /estado: "o chatbot está conectado?" (devolve só sim ou não);
- POST /desconectar: a extensão avisa que o login acabou (Sair ou navegador fechado); a sessão é esquecida;
- POST /conectar com a sessão: só vale se vier de uma extensão de navegador (um site comum não
  consegue mandar essa origem) e se o Espaço Aluno aceitar a sessão.

O cookie nunca é impresso, gravado nem registrado (NFR-05, NFR-10). Só uma pessoa por vez: uma
sessão nova substitui a anterior. Quando o leitor descobre que a sessão expirou, `esquecer()` a
apaga, e a extensão entrega de novo no próximo minuto.
"""

import hashlib
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from espaco_aluno.sessao import sessao_vale  # noqa: E402

ENDERECO = ("127.0.0.1", 8765)
_trava = threading.Lock()
_sessao: str | None = None
_relato = ""  # última frase de estado da extensão (só texto de diagnóstico, nunca a sessão)


def relato() -> str:
    with _trava:
        return _relato


def sessao_atual() -> str | None:
    with _trava:
        return _sessao


# Depois de "Desconectar" na tela, a mesma sessão não é aceita de novo (a extensão a reentregaria em
# 30 s, pois o Espaço Aluno continua válido depois do Sair). Só guardamos a impressão digital dela.
_bloqueio: str | None = None


def _digital(sessao: str) -> str:
    return hashlib.sha256(sessao.encode()).hexdigest()


def desconectar_manual() -> None:
    """Botão "Desconectar" da tela: esquece a sessão e recusa essa mesma sessão até liberar()."""
    global _sessao, _bloqueio
    with _trava:
        if _sessao:
            _bloqueio = _digital(_sessao)
        _sessao = None


def liberar() -> None:
    """A pessoa pediu para entrar de novo: volta a aceitar a sessão do navegador."""
    global _bloqueio
    with _trava:
        _bloqueio = None


def bloqueada(sessao: str) -> bool:
    with _trava:
        return _bloqueio is not None and _bloqueio == _digital(sessao)


def conectado() -> bool:
    return sessao_atual() is not None


def guardar(sessao: str) -> None:
    global _sessao
    with _trava:
        _sessao = sessao


def esquecer() -> None:
    global _sessao
    with _trava:
        _sessao = None


class _Servidor(HTTPServer):
    allow_reuse_address = False  # no Windows, True deixaria dois servidores na mesma porta sem aviso


class _Receptor(BaseHTTPRequestHandler):
    def _responder(self, status: int, dados: dict):
        corpo = json.dumps(dados).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _host_certo(self) -> bool:
        return self.headers.get("Host") == f"{ENDERECO[0]}:{ENDERECO[1]}"

    def do_GET(self):
        if self.path != "/estado" or not self._host_certo():
            return self._responder(403, {"mensagem": "Pedido recusado."})
        self._responder(200, {"conectado": conectado()})

    def do_POST(self):
        origem_ok = self.headers.get("Origin", "").startswith("chrome-extension://")
        if self.path == "/relatorio":
            global _relato
            if not self._host_certo() or not origem_ok:
                return self._responder(403, {"mensagem": "Pedido recusado."})
            try:
                tamanho = int(self.headers.get("Content-Length", "0"))
                frase = str(json.loads(self.rfile.read(min(max(tamanho, 0), 600)))["frase"])
            except (ValueError, KeyError, TypeError):
                return self._responder(400, {"mensagem": "Pedido inválido."})
            with _trava:
                _relato = frase[:300]
            return self._responder(200, {"mensagem": "ok"})
        if self.path == "/desconectar":
            if not self._host_certo() or not origem_ok:
                return self._responder(403, {"mensagem": "Pedido recusado."})
            esquecer()
            return self._responder(200, {"mensagem": "Sessão esquecida."})
        if (self.path != "/conectar" or not self._host_certo()
                or not self.headers.get("Origin", "").startswith("chrome-extension://")):
            return self._responder(403, {"mensagem": "Pedido recusado."})
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= 1000:
                raise ValueError
            sessao = str(json.loads(self.rfile.read(tamanho))["sessao"])
        except (ValueError, KeyError, TypeError):
            return self._responder(400, {"mensagem": "Pedido inválido."})
        try:
            vale = sessao_vale(sessao)
        except OSError:
            return self._responder(502, {"mensagem": "Não consegui falar com o Espaço Aluno."})
        if not vale:
            return self._responder(401, {"mensagem": "A sessão não vale. Faça o login de novo."})
        if bloqueada(sessao):
            return self._responder(409, {"mensagem": "Você desconectou o chatbot; peça para entrar de novo."})
        guardar(sessao)
        self._responder(200, {"mensagem": "Conectado."})

    def log_message(self, *args):
        pass  # sem registro de pedidos


_servidor: HTTPServer | None = None


def iniciar() -> bool:
    """Liga o receptor em segundo plano. Devolve False se a porta já estiver em uso."""
    global _servidor
    if _servidor is not None:
        return True
    try:
        _servidor = _Servidor(ENDERECO, _Receptor)
    except OSError:
        return False
    threading.Thread(target=_servidor.serve_forever, daemon=True).start()
    return True
