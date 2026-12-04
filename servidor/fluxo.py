"""Tarefa 03-01: liga o classificador, a busca e a Groq.

    from servidor.fluxo import responder_pergunta
    r = responder_pergunta("qual o prazo para pedir revisão de menção?")

Rotas:
- geral: busca nos documentos públicos; achando, a Groq escreve com os trechos e a
  resposta traz as fontes (FR-12); não achando, diz "sem conteúdo suficiente" sem chamar a Groq (FR-11).
- faltas / professor: o leitor (espaco_aluno/leitor.py) lê só os campos necessários com a sessão
  que a extensão entregou (servidor/conexao.py) e a Groq escreve a resposta com eles (D-007). Se
  não há sessão, ela expirou, há questionário pendente ou a leitura falhou, diz isso sem chamar a
  Groq. Se a Groq trocar um número, a resposta é refeita com texto fixo.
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

import re  # noqa: E402
import unicodedata  # noqa: E402

from servidor import conexao  # noqa: E402
from servidor.groq_cliente import responder_com_dados, responder_com_trechos  # noqa: E402

AVISO = ("Quem responde é uma inteligência artificial e ela pode errar. "
         "Confira no Espaço Aluno ou na secretaria.")
ONDE_PROCURAR = "Confira no Espaço Aluno ou na secretaria do UniCEUB."

MSG_SEM_CONTEUDO = "Não encontrei conteúdo suficiente nos documentos públicos para responder a essa pergunta. " + ONDE_PROCURAR
MSG_FORA = ("Essa pergunta está fora do que eu consigo responder: eu só ajudo com regras e documentos "
            "públicos do UniCEUB. " + ONDE_PROCURAR)
MSG_CONECTAR = ("Para responder sobre os seus dados, preciso que você entre no Espaço Aluno. "
                "Clique no botão abaixo, faça o seu login lá e volte aqui: eu aviso quando estiver conectado. "
                "Quando terminar, clique em **Sair** no Espaço Aluno: fechar só a aba não desconecta o "
                "chatbot da sua conta, e isso atrapalha quem for entrar com outra conta neste computador.")
MSG_EXPIROU = "A sua sessão do Espaço Aluno expirou. Entre de novo no Espaço Aluno e tente de novo."
MSG_QUESTIONARIO = ("O Espaço Aluno está pedindo que você responda um questionário (Avaliar ou Responder "
                    "depois) antes de abrir as outras telas. Faça isso no Espaço Aluno e tente de novo.")
MSG_NAO_LI = "Não consegui ler essa informação no Espaço Aluno agora. " + ONDE_PROCURAR
MSG_OUTRA_PESSOA = ("Só consigo consultar os seus próprios dados no Espaço Aluno, não os de outras "
                    "pessoas. " + ONDE_PROCURAR)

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


# ---------------------------------------------------------------- consultas pessoais

_OUTRA_PESSOA = re.compile(r"\b(colegas?|amig[oa]s?|namorad[oa]s?|irma[o]s?|irma|prim[oa]s?|fulan[oa]|ciclan[oa]|"
                           r"dele|dela|deles|delas|outra pessoa|outros alunos|outras pessoas)\b")
_OUTRO_ASSUNTO = re.compile(r"\b(mencao|mencoes|nota|notas|media|medias|horario|horarios|sala|calendario)\b")


def _sem_acento(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def _barrada(tipo: str, pergunta: str) -> str | None:
    """Perguntas pessoais que o chatbot não deve responder com os dados desta conta (NFR-04, NFR-02)."""
    t = _sem_acento(pergunta)
    if _OUTRA_PESSOA.search(t):
        return MSG_OUTRA_PESSOA
    if tipo == "faltas" and _OUTRO_ASSUNTO.search(t) and "falta" not in t:
        return MSG_FORA  # menção, nota, horário... não fazem parte da v1 (D-008)
    return None


_STATUS = re.compile(r"\b(conectad[oa]s?|logad[oa]s?|conexao)\b")
_STATUS_ALVO = re.compile(r"\b(espaco|aluno|ea|voce|vc|chatbot|bot|sessao)\b")


def _pergunta_de_status(pergunta: str) -> bool:
    """"Estou conectada no Espaço Aluno?": é sobre a conexão, não sobre faltas ou professor."""
    t = _sem_acento(pergunta)
    return bool(_STATUS.search(t) and _STATUS_ALVO.search(t))


def _responder_status(base: dict) -> dict:
    """Diz se há uma sessão do Espaço Aluno e se o site ainda a aceita. Sem Groq, sem ler dados."""
    from espaco_aluno.sessao import sessao_vale
    base = {**base, "tipo": "status"}
    sessao = conexao.sessao_atual()
    if not sessao:
        return {**base, "resposta": "Não, ainda não estou conectado ao Espaço Aluno. " + MSG_CONECTAR, "acao": "entrar"}
    try:
        vale = sessao_vale(sessao)
    except OSError:
        return {**base, "resposta": "Tenho uma sessão guardada, mas não consegui confirmar agora com o Espaço Aluno. "
                                    "Tente de novo em instantes."}
    if not vale:
        conexao.esquecer()
        return {**base, "resposta": "Não: a sessão que eu tinha não vale mais. " + MSG_EXPIROU, "acao": "entrar"}
    return {**base, "resposta": "Sim, estou conectado ao Espaço Aluno com o seu login. Ao terminar, clique em "
                                "**Sair** no Espaço Aluno: fechar só a aba não desconecta."}


def _situacao(d: dict) -> str | None:
    """Em que pé a disciplina está em relação ao limite de faltas (o servidor calcula, a Groq só conta)."""
    r = d.get("restantes")
    if r is None:
        return None
    if r < 0:
        return "passou do limite"
    if r == 0:
        return "no limite"
    return "perto do limite" if r <= 3 else "tranquila"


def _num(x) -> str:
    return f"{x:g}" if isinstance(x, float) else str(x)


def _resumo(dados: dict) -> str | None:
    """Contagem pronta para perguntas sobre várias disciplinas ("estou perto de reprovar?")."""
    ds = [d for d in dados["disciplinas"] if d.get("restantes") is not None]
    if len(ds) < 2:
        return None
    acima = sum(_situacao(d) in ("no limite", "passou do limite") for d in ds)
    perto = sum(_situacao(d) == "perto do limite" for d in ds)
    return (f"Resumo: de {len(ds)} disciplinas, {acima} no limite de faltas ou acima dele, "
            f"{perto} perto do limite (restam até 3 faltas).")


def _descrever(tipo: str, dados: dict) -> str:
    """Os campos que vão à Groq (D-007): só estes, um por linha."""
    linhas = []
    for d in dados["disciplinas"]:
        if tipo == "professor":
            linhas.append(f"- {d['disciplina']}: professor(a) {d['professor']}")
            continue
        partes = [f"{d['faltas']} faltas"]
        if d.get("limite_faltas") is not None:
            partes.append(f"limite de {d['limite_faltas']} faltas")
        if d.get("percentual") is not None:
            partes.append(f"{_num(d['percentual'])}% da carga faltada")
            partes.append(f"presença de {_num(round(100 - d['percentual'], 1))}%")
        if d.get("restantes") is not None:
            partes.append(f"restam {d['restantes']} faltas" if d["restantes"] >= 0
                          else f"passou {-d['restantes']} faltas do limite")
        situacao = _situacao(d)
        if situacao:
            partes.append(f"situação: {situacao}")
        linhas.append(f"- {d['disciplina']}: " + "; ".join(partes))
    resumo = _resumo(dados) if tipo == "faltas" else None
    return "\n".join(linhas + ([resumo] if resumo else []))


def _numeros_permitidos(dados: dict) -> set[float]:
    """Todo número que pode aparecer numa resposta: os lidos, a presença e a contagem do resumo."""
    ok: set[float] = set()
    for d in dados["disciplinas"]:
        for chave in ("faltas", "limite_faltas", "percentual", "restantes"):
            v = d.get(chave)
            if v is not None:
                ok.add(abs(float(v)))
        if d.get("percentual") is not None:
            ok.add(round(100 - d["percentual"], 1))
        ok.update(float(n.replace(",", ".")) for n in re.findall(r"\d+", d.get("disciplina", "")))
    ok.update({float(n) for n in re.findall(r"\d+", _resumo(dados) or "")})
    ok.add(float(len(dados["disciplinas"])))
    return ok


def _confere(tipo: str, dados: dict, texto: str) -> bool:
    """A Groq pode trocar um número ou um nome ao reescrever. Professor: os nomes lidos aparecem.
    Faltas: nenhum número do texto pode ser diferente dos lidos (ou da presença e do resumo), e a
    resposta de uma só disciplina cita ao menos um deles."""
    t = _sem_acento(texto)
    if tipo == "professor":
        for d in dados["disciplinas"]:
            nome = _sem_acento(d["professor"]).split()
            if not nome or nome[0] not in t or nome[-1] not in t:
                return False
        return True
    achados = [float(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", t)]
    permitidos = _numeros_permitidos(dados)
    if any(n not in permitidos for n in achados):
        return False
    return bool(achados) or len(dados["disciplinas"]) > 1


def _texto_fixo(tipo: str, dados: dict) -> str:
    """Resposta montada pelo servidor, se a Groq errar um valor. Em linguagem corrida, sem rótulos técnicos."""
    linhas = []
    for d in dados["disciplinas"]:
        if tipo == "professor":
            linhas.append(f"• {d['disciplina']}: {d['professor']}")
            continue
        frase = f"• {d['disciplina']}: {d['faltas']} faltas"
        if d.get("limite_faltas") is not None:
            frase += f" (o limite é {d['limite_faltas']}"
            frase += (f", ainda restam {d['restantes']})" if d["restantes"] > 0
                      else ", você chegou no limite)" if d["restantes"] == 0
                      else f", passou {-d['restantes']} do limite)")
        linhas.append(frase)
    return "\n".join(linhas)


def _responder_pessoal(tipo: str, pergunta: str, base: dict) -> dict:
    from espaco_aluno import leitor
    barrada = _barrada(tipo, pergunta)
    if barrada:
        return {**base, "resposta": barrada}
    sessao = conexao.sessao_atual()
    if not sessao:
        return {**base, "resposta": MSG_CONECTAR, "acao": "entrar"}
    try:
        consulta = leitor.consultar_faltas if tipo == "faltas" else leitor.consultar_professor
        dados = consulta(sessao, pergunta, todas_se_nao_citada=True)
    except leitor.SessaoExpirada:
        conexao.esquecer()
        return {**base, "resposta": MSG_EXPIROU, "acao": "entrar"}
    except leitor.PendenciaNoEspacoAluno:
        return {**base, "resposta": MSG_QUESTIONARIO}
    except leitor.NaoConseguiLer:
        return {**base, "resposta": MSG_NAO_LI}
    if not dados["disciplinas"]:
        return {**base, "resposta": MSG_NAO_LI}
    texto, modelo = responder_com_dados(pergunta, _descrever(tipo, dados))
    if not texto or not _confere(tipo, dados, texto):
        return {**base, "resposta": "Aqui está o que encontrei no seu Espaço Aluno:\n" + _texto_fixo(tipo, dados),
                "usou_groq": True, "modelo": modelo}
    return {**base, "resposta": texto, "usou_groq": True, "modelo": modelo}


def pre_carregar():
    """Carrega a busca e o classificador antes da primeira pergunta."""
    _obter_busca()
    from classificador.classificar import classificar
    classificar("teste")


def responder_pergunta(pergunta: str) -> dict:
    """Devolve {resposta, tipo, fontes, usou_groq, modelo, aviso}."""
    from classificador.classificar import classificar
    tipo, confianca = classificar(pergunta)
    if _pergunta_de_status(pergunta):
        return _responder_status({"tipo": tipo, "confianca": round(confianca, 2), "fontes": [],
                                  "usou_groq": False, "modelo": None, "aviso": AVISO, "acao": None})
    base = {"tipo": tipo, "confianca": round(confianca, 2), "fontes": [], "usou_groq": False,
            "modelo": None, "aviso": AVISO, "acao": None}

    if tipo == "fora_do_escopo":
        return {**base, "resposta": MSG_FORA}
    if tipo in ("faltas", "professor"):
        return _responder_pessoal(tipo, pergunta, base)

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
