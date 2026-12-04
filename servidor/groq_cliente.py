"""Chamada à Groq (AI-01, D-001). Só escreve a resposta.

Variáveis de ambiente:
- GROQ_API_KEY (obrigatória): nunca em arquivo do projeto (NFR-05).
- GROQ_MODELO (opcional): o modelo escolhido em T-002.
"""

import os
import re

from groq import APIStatusError, Groq, RateLimitError

MODELO_PADRAO = "openai/gpt-oss-120b"  # escolhido em T-002 (2026-11-25)

INSTRUCOES = (
    "Você é o assistente de dúvidas dos alunos do UniCEUB (CEUB), em Brasília. "
    "Responda sempre em português do Brasil, de forma curta e clara. "
    "Você SÓ trata de assuntos da vida acadêmica no UniCEUB: regras e normas da "
    "faculdade, frequência e faltas, professores, matrícula, avaliações e "
    "processos acadêmicos. Para qualquer outro assunto (receitas, esportes, "
    "notícias, tarefas escolares, programação, conversa casual etc.), não "
    "responda ao conteúdo: diga em uma frase que só ajuda com dúvidas sobre o "
    "UniCEUB e convide o aluno a perguntar sobre isso. "
    "Você só responde e orienta; nunca diz que executou ações no Espaço Aluno. "
    "Nesta versão você ainda NÃO tem acesso aos documentos oficiais da "
    "instituição nem ao Espaço Aluno do aluno. Por isso, você não sabe nenhuma "
    "regra, prazo, valor, critério, procedimento, caminho de menu, nome de "
    "professor nem dado de aluno do UniCEUB. Para qualquer pergunta sobre a vida "
    "acadêmica, responda somente que não tem conteúdo suficiente para responder "
    "e que o aluno confira no Espaço Aluno ou na secretaria, em no máximo duas "
    "frases. Não explique como a regra costuma funcionar, nem aqui nem em outras "
    "faculdades, e não dê suposições, exemplos, listas ou passos, mesmo com "
    "ressalvas."
)


def _limpar(texto: str) -> str:
    """Tira marcadores de citação como 【1】 ou 【1†fonte】, que a tela não entende."""
    texto = re.sub(r"\s*【[^】]*】", "", texto)
    return texto.strip()


class ErroGroq(Exception):
    def __init__(self, status: int, mensagem: str):
        self.status, self.mensagem = status, mensagem


def modelo_atual() -> str:
    return os.environ.get("GROQ_MODELO", MODELO_PADRAO)


def _chave() -> str | None:
    """Lê GROQ_API_KEY do ambiente; no Windows, também das variáveis de
    usuário (setx), para funcionar em terminais abertos antes do setx."""
    chave = os.environ.get("GROQ_API_KEY")
    if not chave and os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                chave, _ = winreg.QueryValueEx(k, "GROQ_API_KEY")
        except OSError:
            chave = None
    return chave or None


def _cliente() -> Groq:
    chave = _chave()
    if not chave:
        raise ErroGroq(503, "A chave da Groq não está configurada no servidor (GROQ_API_KEY).")
    return Groq(api_key=chave, max_retries=1, timeout=30)


def responder(pergunta: str, modelo: str | None = None) -> tuple[str, str]:
    modelo = modelo or modelo_atual()
    cliente = _cliente()  # fora do try: sem chave, o erro 503 sai com a mensagem certa
    try:
        r = cliente.chat.completions.create(
            model=modelo,
            messages=[{"role": "system", "content": INSTRUCOES},
                      {"role": "user", "content": pergunta}],
            temperature=0.2,
            max_tokens=600,
        )
    except RateLimitError:
        raise ErroGroq(429, "Limite do plano gratuito da Groq atingido. Tente de novo em instantes.")
    except APIStatusError as e:
        raise ErroGroq(502, f"A Groq recusou o pedido (código {e.status_code}).")
    except Exception as e:  # rede, tempo esgotado
        raise ErroGroq(502, f"Não foi possível falar com a Groq ({type(e).__name__}).")
    return _limpar(r.choices[0].message.content or ""), modelo


INSTRUCOES_DOCUMENTOS = (
    "Você é o assistente de dúvidas dos alunos do UniCEUB (CEUB), em Brasília. "
    "Responda em português do Brasil, de forma curta e clara, usando SOMENTE os "
    "trechos de documentos oficiais enviados na mensagem. Não use conhecimento "
    "de fora deles e não invente prazos, números, nomes ou passos. Se os trechos "
    "não responderem à pergunta, diga que não tem conteúdo suficiente e que o "
    "aluno confira no Espaço Aluno ou na secretaria. Quando responder, cite o "
    "documento de onde veio a informação. Você só responde e orienta; nunca diz "
    "que executou ações no Espaço Aluno."
)


def responder_com_trechos(pergunta: str, trechos: list[dict], modelo: str | None = None) -> tuple[str, str]:
    """Escreve a resposta a partir dos trechos achados pela busca (FR-12).

    À Groq vão só a pergunta e os trechos públicos (D-007)."""
    modelo = modelo or modelo_atual()
    cliente = _cliente()
    contexto = "\n\n".join(
        f"[{i}] Documento: {t['documento']}, página {t['pagina']}\n{t['texto']}"
        for i, t in enumerate(trechos, start=1))
    try:
        r = cliente.chat.completions.create(
            model=modelo,
            messages=[{"role": "system", "content": INSTRUCOES_DOCUMENTOS},
                      {"role": "user", "content": f"Trechos dos documentos:\n\n{contexto}\n\nPergunta do aluno: {pergunta}"}],
            temperature=0.2,
            max_tokens=700,
        )
    except RateLimitError:
        raise ErroGroq(429, "Limite do plano gratuito da Groq atingido. Tente de novo em instantes.")
    except APIStatusError as e:
        raise ErroGroq(502, f"A Groq recusou o pedido (código {e.status_code}).")
    except Exception as e:
        raise ErroGroq(502, f"Não foi possível falar com a Groq ({type(e).__name__}).")
    return _limpar(r.choices[0].message.content or ""), modelo


INSTRUCOES_DADOS = (
    "Você é o assistente de dúvidas dos alunos do UniCEUB (CEUB), em Brasília. "
    "Converse como um colega prestativo: português do Brasil, tom simples e amigável, falando "
    "direto com o aluno (\"você\"), sem rótulos técnicos nem repetir a pergunta. Responda só ao que foi "
    "perguntado, em 1 a 3 frases (se pedirem uma lista de disciplinas ou professores, uma linha por "
    "item). Use SOMENTE os dados do aluno enviados na mensagem: cite os nomes e os números exatamente "
    "como estão nos dados, sem arredondar, sem inventar e sem calcular outros valores (a situação de "
    "cada disciplina e o resumo já vêm prontos nos dados). Em perguntas de risco (\"estou perto de "
    "reprovar?\"), diga em linguagem natural quais disciplinas estão no limite, passaram dele ou estão "
    "perto, e quantas faltas ainda restam nelas; as demais, resuma em uma frase. Se o aluno estiver no "
    "limite, avise com cuidado que mais uma falta pode reprovar. Não mencione menções, notas, horários "
    "nem nada que não esteja nos dados. Se os dados não respondem à pergunta, diga em uma frase que não "
    "tem essa informação e que o aluno confira no Espaço Aluno. Você só informa e orienta; nunca diz "
    "que executou uma ação no Espaço Aluno."
)


def responder_com_dados(pergunta: str, dados: str, modelo: str | None = None) -> tuple[str, str]:
    """Escreve a resposta de uma pergunta pessoal (faltas ou professor) a partir dos campos lidos.

    `dados` já vem pronto e mínimo (D-007): disciplina, faltas, limite, percentual e, se for o caso,
    o professor. Nunca matrícula, menção, motivo de abono nem cookie."""
    modelo = modelo or modelo_atual()
    cliente = _cliente()
    try:
        r = cliente.chat.completions.create(
            model=modelo,
            messages=[{"role": "system", "content": INSTRUCOES_DADOS},
                      {"role": "user", "content": f"Dados do aluno (do Espaço Aluno):\n{dados}\n\nPergunta do aluno: {pergunta}"}],
            temperature=0.1,
            max_tokens=400,
        )
    except RateLimitError:
        raise ErroGroq(429, "Limite do plano gratuito da Groq atingido. Tente de novo em instantes.")
    except APIStatusError as e:
        raise ErroGroq(502, f"A Groq recusou o pedido (código {e.status_code}).")
    except Exception as e:
        raise ErroGroq(502, f"Não foi possível falar com a Groq ({type(e).__name__}).")
    return _limpar(r.choices[0].message.content or ""), modelo
