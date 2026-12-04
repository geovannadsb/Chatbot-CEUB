"""Teste: lista as disciplinas matriculadas na Sala Online (Moodle). Só leitura.

O cookie MoodleSession e o sesskey são pedidos na hora e não ficam em arquivo.
"""

from getpass import getpass
from html import unescape

import requests

BASE_URL = "https://salaonline.ceub.br"
METODO = "core_course_get_enrolled_courses_by_timeline_classification"


def listar_disciplinas(moodle_session: str, sesskey: str) -> list[dict]:
    resposta = requests.post(
        f"{BASE_URL}/lib/ajax/service.php",
        params={"sesskey": sesskey, "info": METODO},
        cookies={"MoodleSession": moodle_session},
        headers={
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest",
        },
        # json= já serializa o corpo e define o Content-Type
        json=[
            {
                "index": 0,
                "methodname": METODO,
                "args": {
                    "offset": 0,
                    "limit": 24,
                    "classification": "all",
                    "sort": "fullname",
                    "customfieldname": "",
                    "customfieldvalue": "",
                },
            }
        ],
        timeout=15,
    )
    # Sem raise_for_status(): a mensagem de erro dele inclui a URL com o sesskey
    if not resposta.ok:
        raise RuntimeError(f"HTTP {resposta.status_code}")

    corpo = resposta.json()
    # O Moodle responde 200 mesmo com erro (ex.: sessão expirada)
    resultado = corpo[0] if isinstance(corpo, list) else corpo
    if resultado.get("error"):
        excecao = resultado.get("exception") or resultado
        raise RuntimeError(f"Moodle recusou: {excecao.get('errorcode')}")

    return resultado["data"]["courses"]


if __name__ == "__main__":
    disciplinas = listar_disciplinas(
        moodle_session=getpass("Cookie MoodleSession: ").strip(),
        sesskey=getpass("sesskey: ").strip(),
    )
    print(f"{len(disciplinas)} disciplina(s):")
    for disciplina in disciplinas:
        print("-", unescape(disciplina["fullname"]))
