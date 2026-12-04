"""Recebe a sessão enviada pela extensão e confere se ela vale (T-010).

Rodar na raiz do projeto:
    python espaco_aluno/testar_extensao.py

Escuta só neste computador (127.0.0.1:8765), aceita pedido só de uma extensão
de navegador e encerra depois da primeira sessão aceita ou em 10 minutos.
Nunca imprime nem grava o cookie.
"""

import json
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

from sessao import sessao_vale

ENDERECO = ("127.0.0.1", 8765)
ESPERA_MAXIMA = 600
aceita = False
sessao_aceita = None  # só na memória, para o teste de leitura (testar_leitura.py)


class Receptor(BaseHTTPRequestHandler):
    def do_POST(self):
        global aceita, sessao_aceita
        # Um site comum não consegue mandar a origem "chrome-extension://".
        if (self.path != "/conectar"
                or self.headers.get("Host") != "127.0.0.1:8765"
                or not self.headers.get("Origin", "").startswith("chrome-extension://")):
            return self._responder(403, "Pedido recusado.")
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= 1000:
                raise ValueError
            sessao = str(json.loads(self.rfile.read(tamanho))["sessao"])
        except (ValueError, KeyError, TypeError):
            return self._responder(400, "Pedido inválido.")
        print("Recebi uma sessão da extensão. Conferindo no Espaço Aluno...")
        try:
            vale = sessao_vale(sessao)
        except OSError:
            return self._responder(502, "Não consegui falar com o Espaço Aluno.")
        if vale:
            aceita = True
            sessao_aceita = sessao
            print("RESULTADO: o Espaço Aluno aceitou a sessão.")
            return self._responder(200, "Conectado.")
        print("RESULTADO: o Espaço Aluno NÃO aceitou a sessão.")
        self._responder(401, "A sessão não vale. Faça o login de novo.")

    def do_GET(self):
        # A extensão pergunta se o chatbot ainda precisa da sessão (não revela nada além disso).
        if self.path != "/estado" or self.headers.get("Host") != "127.0.0.1:8765":
            return self._responder(403, "Pedido recusado.")
        corpo = json.dumps({"conectado": bool(sessao_aceita)}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _responder(self, status: int, mensagem: str):
        corpo = json.dumps({"mensagem": mensagem}).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass  # sem registro de pedidos


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    servidor = HTTPServer(ENDERECO, Receptor)
    servidor.timeout = 1
    print("Esperando a extensão (até 10 minutos). Ctrl+C para sair.")
    limite = time.time() + ESPERA_MAXIMA
    try:
        while not aceita and time.time() < limite:
            servidor.handle_request()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
