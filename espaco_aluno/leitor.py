"""Tarefa 02-04: lê faltas e professor no Espaço Aluno (só leitura, NFR-04).

Uso, com a sessão que a extensão entregou (D-012, D-013):

    from espaco_aluno.leitor import consultar_faltas, consultar_professor
    consultar_faltas(sessao, "quantas faltas eu tenho em cálculo?")
    consultar_professor(sessao, "quem dá aula de banco de dados?")

Cada consulta devolve só os campos necessários (D-007): nome da disciplina,
faltas, limite, percentual e, no caso do professor, o nome dele. Nunca a
matrícula, o nome do aluno, a menção, o motivo de abonos nem os códigos dos
endereços.

Regras (NFR-05, NFR-10):
- a sessão e os dados ficam só na memória: nada é gravado, impresso nem registrado;
- só abre páginas de ea.ceub.br por HTTPS e só segue links do próprio detalhe da
  disciplina; nunca o botão da Sala Online (que carrega um token), nem redirecionamento
  para outro lugar;
- quando a sessão expirou, levanta SessaoExpirada; quando a página não tem o que se
  espera (layout mudou), levanta NaoConseguiLer: nunca inventa um valor.
"""

import re
import unicodedata
from dataclasses import dataclass, field
from http.cookiejar import Cookie, CookieJar
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener

from bs4 import BeautifulSoup

HOST = "ea.ceub.br"
LISTA = "/Academico/Disciplinas/Painel"
FORMATO_SESSAO = re.compile(r"[A-Za-z0-9]{16,128}")
MAXIMO_DE_DETALHES = 3  # disciplinas lidas por pergunta (cada uma é uma página)
MAXIMO_TODAS = 10       # quando a pergunta é sobre todas as disciplinas (uma página cada)


class SessaoExpirada(Exception):
    """O Espaço Aluno pediu login de novo: a pessoa precisa entrar outra vez."""


class PendenciaNoEspacoAluno(Exception):
    """O Espaço Aluno exige que a pessoa resolva uma pendência (por exemplo, um questionário de
    avaliação) antes de abrir as outras telas: ele manda tudo de volta para o painel. Só a pessoa
    pode resolver isso no próprio site (Avaliar ou Responder depois); o chatbot nunca clica."""


class NaoConseguiLer(Exception):
    """A página não tem o formato esperado (o Espaço Aluno mudou ou a tela é outra)."""


# ---------------------------------------------------------------- download

class _SemSeguir(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # cada redirecionamento é conferido em _baixar


_ABRIDORES: dict = {}   # um abridor (com seus cookies) por sessão, só na memória
_cadeia: list = []      # caminhos percorridos na última leitura, para o diagnóstico (sem códigos)


def _abridor(sessao: str):
    """Abridor que guarda os cookies que o Espaço Aluno devolver durante a conversa. O navegador
    faz isso sozinho; sem isso o site pode mandar de volta ao painel. Nada vai para disco."""
    if sessao not in _ABRIDORES:
        if len(_ABRIDORES) >= 4:
            _ABRIDORES.pop(next(iter(_ABRIDORES)))
        jarra = CookieJar()
        jarra.set_cookie(Cookie(0, "ASP.NET_SessionId", sessao, None, False, HOST, True, False,
                                "/", True, True, None, True, None, None, {}))
        _ABRIDORES[sessao] = build_opener(_SemSeguir, HTTPCookieProcessor(jarra))
    return _ABRIDORES[sessao]


def _pedir(sessao: str, caminho: str) -> tuple[str, str]:
    """Abre uma página, seguindo só redirecionamentos dentro do Espaço Aluno.
    Devolve (html, caminho final, sem parâmetros)."""
    abridor = _abridor(sessao)
    url = f"https://{HOST}{caminho}"
    for _ in range(5):
        partes = urlsplit(url)
        if partes.scheme != "https" or partes.hostname != HOST:
            raise NaoConseguiLer("o Espaço Aluno mandou para outro endereço")
        if "loginsso" in partes.path.lower():
            raise NaoConseguiLer("endereço da Sala Online recusado")
        pedido = Request(url, headers={"User-Agent": "Mozilla/5.0",
                                       "Accept": "text/html,application/xhtml+xml",
                                       "Accept-Language": "pt-BR,pt;q=0.9"})
        try:
            with abridor.open(pedido, timeout=30) as r:
                _cadeia.append(f"{r.status} {partes.path}")
                return r.read().decode("utf-8", errors="replace"), partes.path
        except HTTPError as e:
            _cadeia.append(f"{e.code} {partes.path}")
            destino = e.headers.get("Location")
            if e.code in (301, 302, 303, 307) and destino:
                url = urljoin(url, destino)
                if "/acesso/login" in urlsplit(url).path.lower():
                    raise SessaoExpirada()
                continue
            raise NaoConseguiLer(f"o Espaço Aluno respondeu {e.code}")
        except OSError:
            raise NaoConseguiLer("não consegui falar com o Espaço Aluno")
    raise NaoConseguiLer("redirecionamentos demais")


def _baixar(sessao: str, caminho: str) -> str:
    """Devolve o HTML de uma página do Espaço Aluno. `caminho` começa com '/'.

    Se o site mandar para outra tela (o painel) em vez da pedida, tenta de novo uma vez,
    agora com os cookies que ele devolveu."""
    if not FORMATO_SESSAO.fullmatch(sessao or ""):
        raise SessaoExpirada()
    _cadeia.clear()
    pedido = urlsplit(caminho).path.lower()
    html = ""
    for _ in range(2):
        html, final = _pedir(sessao, caminho)
        if _pede_login(html):
            raise SessaoExpirada()
        if final.lower() == pedido:
            return html
    if _tem_pendencia(html):
        raise PendenciaNoEspacoAluno()
    return html  # quem chamou confere se é a tela certa e explica se não for


def _tem_pendencia(html: str) -> bool:
    """O painel traz uma janela de questionário com os botões "Avaliar" e "Responder depois"."""
    return bool(re.search(r"Responder\s+depois", html, re.I)) and bool(re.search(r"Question", html, re.I))


def _pede_login(html: str) -> bool:
    soup = BeautifulSoup(html, "html.parser")
    return bool(soup.select_one('input[type="password"]')) and not soup.select_one("#side-menu")


# ---------------------------------------------------------------- leitura das páginas

@dataclass
class Disciplina:
    nome: str
    faltas: int | None
    _detalhe: str = field(default="", repr=False)  # caminho com códigos: nunca sai do módulo


def diagnostico(html: str) -> str:
    """Resumo seguro de uma página (sem dados da pessoa), para explicar por que a leitura falhou."""
    soup = BeautifulSoup(html, "html.parser")
    titulo = " ".join((soup.title.get_text() if soup.title else "").split())[:50]
    return (f"{len(html)} bytes; título '{titulo}'; tabelas {len(soup.select('table'))}; "
            f"table-responsive {len(soup.select('table.table-responsive'))}; linhas {len(soup.select('tr'))}; "
            f"menu {bool(soup.select_one('#side-menu'))}; senha {bool(soup.select_one('input[type=password]'))}; "
            f"caminho: {' > '.join(_cadeia) or '-'}")


def _texto(el) -> str:
    return " ".join(el.get_text(" ").split())


def _numero(texto: str) -> int | None:
    m = re.search(r"\d+", texto)
    return int(m.group()) if m else None


def ler_lista(html: str) -> list[Disciplina]:
    """Lê a tela /Academico/Disciplinas/Painel: nome e faltas de cada disciplina."""
    soup = BeautifulSoup(html, "html.parser")
    # sem exigir <tbody>: o HTML cru pode não trazer, e o navegador o cria sozinho
    linhas = soup.select("table.table-responsive tr")
    if not linhas:
        raise NaoConseguiLer("a lista de disciplinas não tem o formato esperado (" + diagnostico(html) + ")")
    saida = []
    for tr in linhas:
        forte = tr.select_one("strong")
        if not forte:
            continue
        titulo = _texto(forte)
        nome = re.sub(r" - [A-Z0-9]{1,3}$", "", titulo)  # tira o código da turma ("... - AB")
        # o número de faltas vem em um <small>Faltas: <b>N</b></small>
        faltas = None
        for s in tr.select("small"):
            b = s.find("b")
            if b and re.match(r"^\s*faltas\s*:", s.get_text(), re.I):
                faltas = _numero(b.get_text())
                break
        detalhe = ""
        for a in tr.select("a.btn[href]"):
            href = a["href"]
            if href.startswith("/Academico?") and "loginsso" not in href.lower():
                detalhe = href
                break
        saida.append(Disciplina(nome=nome, faltas=faltas, _detalhe=detalhe))
    if not saida:
        raise NaoConseguiLer("nenhuma disciplina encontrada (" + diagnostico(html) + ")")
    return saida


def ler_detalhe(html: str) -> dict:
    """Lê a tela de uma disciplina: professor, faltas e limite. Campos que faltam ficam None."""
    soup = BeautifulSoup(html, "html.parser")
    titulo = soup.select_one("h1.text-center")
    if not titulo:
        raise NaoConseguiLer("a tela da disciplina não tem o formato esperado (" + diagnostico(html) + ")")
    nome = titulo.find("b")
    prof = titulo.find("small")
    professor = None
    if prof:
        t = _texto(prof)
        m = re.match(r"^\s*prof(?:essor(?:a)?)?\.?\s+(.+)$", t, re.I)
        professor = m.group(1).strip() if m else None
    faltas = None
    for h in soup.select("h1"):
        if re.match(r"^\s*faltas\s*:", h.get_text(), re.I) and h.find("b"):
            faltas = _numero(h.find("b").get_text())
            break
    limite_pct = limite_faltas = None
    for s in soup.select("small"):
        t = _texto(s)
        if re.search(r"limite", t, re.I) and re.search(r"faltas", t, re.I):
            p = re.search(r"(\d+(?:[.,]\d+)?)\s*%", t)
            n = re.search(r"\((\d+)\s*faltas?\)", t, re.I)
            if p:
                limite_pct = float(p.group(1).replace(",", "."))
            if n:
                limite_faltas = int(n.group(1))
            break
    return {"nome": _texto(nome) if nome else None, "professor": professor, "faltas": faltas,
            "limite_pct": limite_pct, "limite_faltas": limite_faltas}


def _percentual(faltas, limite_pct, limite_faltas):
    """O medidor de % da página é desenhado por JavaScript e não vem no HTML; calcula-se
    pelo limite: o limite_pct% da carga equivale a limite_faltas faltas."""
    if None in (faltas, limite_pct, limite_faltas) or limite_faltas <= 0:
        return None
    return round(faltas * limite_pct / limite_faltas, 1)


# ---------------------------------------------------------------- achar a disciplina da pergunta

_PARADAS = {"de", "da", "do", "das", "dos", "e", "em", "na", "no", "a", "o", "para", "por", "com",
            "eu", "meu", "minha", "tenho", "quantas", "quantos", "faltas", "falta", "quem", "da", "aula",
            "professor", "professora", "prof", "qual", "quais", "que", "me", "ai", "pra", "pro", "dar", "da"}


def _normalizar(texto: str) -> str:
    sem = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sem if unicodedata.category(c) != "Mn")


def _palavras(texto: str) -> set[str]:
    return {p for p in re.findall(r"[a-z0-9]+", _normalizar(texto)) if len(p) > 2 and p not in _PARADAS}


def achar(disciplinas: list[Disciplina], pergunta: str) -> list[Disciplina]:
    """Disciplinas que a pergunta cita (as de maior coincidência de palavras do nome).
    Lista vazia se nenhuma foi citada."""
    quero = _palavras(pergunta)
    pontos = [(len(_palavras(d.nome) & quero), d) for d in disciplinas]
    melhor = max((p for p, _ in pontos), default=0)
    if melhor == 0:
        return []
    return [d for p, d in pontos if p == melhor][:MAXIMO_DE_DETALHES]


# ---------------------------------------------------------------- consultas

def _detalhe_de(sessao: str, d: Disciplina) -> dict:
    if not d._detalhe:
        raise NaoConseguiLer("a disciplina não tem tela de detalhe")
    return ler_detalhe(_baixar(sessao, d._detalhe))


def nomes_das_disciplinas(sessao: str) -> list[str]:
    return [d.nome for d in ler_lista(_baixar(sessao, LISTA))]


def _faltas_de(sessao: str, d: Disciplina) -> dict:
    det = _detalhe_de(sessao, d)
    faltas = det["faltas"] if det["faltas"] is not None else d.faltas
    if faltas is None:
        raise NaoConseguiLer("não encontrei o número de faltas")
    lf = det["limite_faltas"]
    return {"disciplina": d.nome, "faltas": faltas, "limite_faltas": lf,
            "percentual": _percentual(faltas, det["limite_pct"], lf),
            "restantes": None if lf is None else lf - faltas}


def consultar_faltas(sessao: str, pergunta: str = "", todas_se_nao_citada: bool = False) -> dict:
    """Faltas da disciplina citada na pergunta; sem disciplina citada, o resumo de todas
    (só o número de faltas, ou com limite e percentual de cada uma se todas_se_nao_citada).

    Devolve {"disciplinas": [{"disciplina", "faltas", "limite_faltas", "percentual", "restantes"}],
             "citada": bool}. Só os campos necessários."""
    todas = ler_lista(_baixar(sessao, LISTA))
    citadas = achar(todas, pergunta) if pergunta else []
    if not citadas:
        if todas_se_nao_citada:  # "estou perto de reprovar?": precisa do limite de cada disciplina
            return {"citada": False, "disciplinas": [_faltas_de(sessao, d) for d in todas[:MAXIMO_TODAS]]}
        return {"citada": False,
                "disciplinas": [{"disciplina": d.nome, "faltas": d.faltas} for d in todas]}
    return {"citada": True, "disciplinas": [_faltas_de(sessao, d) for d in citadas]}


def consultar_professor(sessao: str, pergunta: str = "", todas_se_nao_citada: bool = False) -> dict:
    """Professor da disciplina citada. Devolve {"disciplinas": [{"disciplina", "professor"}], "citada": bool}.
    Sem disciplina citada, devolve só os nomes das disciplinas, para perguntar de qual se trata."""
    todas = ler_lista(_baixar(sessao, LISTA))
    citadas = achar(todas, pergunta) if pergunta else []
    if not citadas and todas_se_nao_citada:  # "liste os professores de todas as minhas disciplinas"
        saida = []
        for d in todas[:MAXIMO_TODAS]:
            det = _detalhe_de(sessao, d)
            if det["professor"]:
                saida.append({"disciplina": d.nome, "professor": det["professor"]})
        if not saida:
            raise NaoConseguiLer("não encontrei o nome de nenhum professor")
        return {"citada": False, "disciplinas": saida}
    if not citadas:
        return {"citada": False, "disciplinas": [{"disciplina": d.nome} for d in todas]}
    saida = []
    for d in citadas:
        det = _detalhe_de(sessao, d)
        if not det["professor"]:
            raise NaoConseguiLer("não encontrei o nome do professor")
        saida.append({"disciplina": d.nome, "professor": det["professor"]})
    return {"citada": True, "disciplinas": saida}
