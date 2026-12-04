"""Servidor do chatbot (tarefa 01-04).

Subir:  uvicorn servidor.app:app --port 8000   (na raiz do projeto)
Abrir:  http://localhost:8000

Tarefa 03-01: o classificador decide o tipo, a busca traz os trechos e a Groq
escreve a resposta (servidor/fluxo.py). A rota pessoal (Espaço Aluno) ainda não
está ligada. O modelo de embeddings ajustado (02-02) é o padrão (D-014); BUSCA_MODELO=pronto usa o outro.

Regras (NFR-05, NFR-10, D-007):
- a chave vem só da variável de ambiente GROQ_API_KEY;
- nenhum texto de pergunta ou resposta vai para disco ou log;
- não há histórico: cada pergunta é respondida sozinha.
"""

import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from servidor import conexao
from servidor.fluxo import pre_carregar, responder_pergunta
from servidor.groq_cliente import ErroGroq, _chave

AQUI = Path(__file__).resolve().parent
app = FastAPI(title="Chatbot UniCEUB", docs_url=None, redoc_url=None)


@app.on_event("startup")
def carregar_modelos():
    if not conexao.iniciar():
        print("Aviso: a porta 8765 está em uso (teste da extensão aberto?); o Espaço Aluno não vai conectar.")
    try:
        pre_carregar()  # evita a espera longa na primeira pergunta
    except FileNotFoundError as e:
        print("Aviso:", e)
app.mount("/static", StaticFiles(directory=AQUI / "static"), name="static")


class Pergunta(BaseModel):
    pergunta: str = Field(min_length=1, max_length=1000)


class Fonte(BaseModel):
    documento: str
    pagina: int | None


class Resposta(BaseModel):
    resposta: str
    tipo: str
    fontes: list[Fonte]
    usou_groq: bool
    modelo: str | None
    aviso: str
    acao: str | None = None
    segundos: float


@app.get("/")
def tela():
    return FileResponse(AQUI / "static" / "index.html")


@app.get("/api/saude")
def saude():
    return {"ok": True, "chave_groq": bool(_chave()), "espaco_aluno": conexao.conectado(), "extensao": conexao.relato()}


@app.post("/api/desconectar")
def desconectar():
    """Botão "Desconectar" da tela: o chatbot esquece a sessão do Espaço Aluno."""
    conexao.desconectar_manual()
    return {"ok": True}


@app.post("/api/reconectar")
def reconectar():
    """A pessoa vai entrar de novo no Espaço Aluno: volta a aceitar a sessão do navegador."""
    conexao.liberar()
    return {"ok": True}


@app.post("/api/perguntar", response_model=Resposta)
def perguntar(dados: Pergunta):
    inicio = time.perf_counter()
    try:
        r = responder_pergunta(dados.pergunta.strip())
    except ErroGroq as e:
        # A mensagem de erro nunca contém o texto da pergunta.
        raise HTTPException(status_code=e.status, detail=e.mensagem)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=f"Falta um arquivo do servidor: {e.filename or 'modelo'}")
    r.pop("confianca", None)
    return Resposta(**r, segundos=round(time.perf_counter() - inicio, 2))
