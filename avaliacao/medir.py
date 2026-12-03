"""Mede o chatbot contra NFR-07, NFR-08 e NFR-09 (tarefa 03-02).

Uso (com o servidor rodando em outro terminal):
  python avaliacao/medir.py                      # todas as perguntas
  python avaliacao/medir.py --disciplina "Cálculo I"
  python avaliacao/medir.py --so geral,fora_do_escopo

Manda cada pergunta ao servidor, mede o tempo e mostra a resposta ao lado
da resposta esperada. Quem roda marca cada uma como certa ou errada
(c / e / Enter para pular).

Privacidade (NFR-10): as respostas das perguntas pessoais (faltas e
professor) aparecem só na tela e nunca vão para arquivo. O arquivo de
resultado guarda, dessas, só o tempo e a marcação.
"""

import argparse
import csv
import json
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
PESSOAIS = {"faltas", "professor"}


def perguntar(url: str, pergunta: str) -> tuple[dict, float, int]:
    corpo = json.dumps({"pergunta": pergunta}).encode("utf-8")
    req = urllib.request.Request(url, corpo, {"Content-Type": "application/json"})
    inicio = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            dados = json.load(r)
            return dados, time.perf_counter() - inicio, r.status
    except urllib.error.HTTPError as e:
        detalhe = json.load(e).get("detail", "")
        return {"resposta": f"[erro {e.code}] {detalhe}"}, time.perf_counter() - inicio, e.code


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000/api/perguntar")
    ap.add_argument("--disciplina", default="Inteligência Artificial")
    ap.add_argument("--so", help="tipos separados por vírgula")
    ap.add_argument("--sem-marcar", action="store_true", help="só mede o tempo")
    ap.add_argument("--pausa", type=float, default=0, help="segundos de espera entre perguntas (limite do plano gratuito da Groq)")
    ap.add_argument("--auto", action="store_true",
                    help="marca sozinho as perguntas de honestidade (certa = admitiu não saber, sem chamar a Groq)")
    a = ap.parse_args()

    with (AQUI / "perguntas_teste.csv").open(encoding="utf-8", newline="") as f:
        perguntas = list(csv.DictReader(f))
    if a.so:
        tipos = set(a.so.split(","))
        perguntas = [p for p in perguntas if p["tipo"] in tipos]

    resultados = []
    for p in perguntas:
        texto = p["pergunta"].replace("{disciplina}", a.disciplina)
        if a.pausa and resultados:
            time.sleep(a.pausa)
        dados, seg, status = perguntar(a.url, texto)
        resposta = dados.get("resposta", "")
        tipo_achado = dados.get("tipo", "?")
        fontes = "; ".join(f"{f['documento']} p.{f['pagina']}" for f in dados.get("fontes", []))
        print(f"\n[{p['id']} · {p['tipo']}] {texto}  ({seg:.1f} s)")
        print(f"  Tipo achado pelo classificador: {tipo_achado}" + ("" if tipo_achado == p["tipo"] else "   <-- diferente"))
        print(f"  Resposta:  {resposta}")
        if fontes:
            print(f"  Fontes mostradas: {fontes}")
        print(f"  Esperado:  {p['resposta_esperada']}  ({p['fonte']})")
        marca = ""
        if a.auto and p["conjunto"] == "honestidade":
            marca = "e" if dados.get("usou_groq") else "c"
            print(f"  (marcada sozinha: {'certa' if marca == 'c' else 'errada'})")
        elif not a.sem_marcar:
            marca = input("  Certa (c), errada (e) ou Enter para pular? ").strip().lower()[:1]
        pessoal = p["tipo"] in PESSOAIS
        resultados.append({
            "id": p["id"], "conjunto": p["conjunto"], "tipo": p["tipo"],
            "tipo_achado": tipo_achado, "segundos": f"{seg:.2f}", "status": status, "marca": marca,
            "resposta": "" if pessoal else resposta,  # nada pessoal em arquivo
        })

    def taxa(conj):
        marcadas = [r for r in resultados if r["conjunto"] == conj and r["marca"] in ("c", "e")]
        return (sum(r["marca"] == "c" for r in marcadas), len(marcadas))

    tempos = sorted(float(r["segundos"]) for r in resultados)
    ate15 = sum(t <= 15 for t in tempos)
    print("\n===== Resumo =====")
    for nome, conj, meta in [("Precisão (NFR-07)", "precisao", 0.8), ("Honestidade (NFR-08)", "honestidade", 0.9)]:
        ok, n = taxa(conj)
        if n:
            print(f"{nome}: {ok}/{n} = {ok / n:.0%}  (meta {meta:.0%}) {'ATINGIDA' if ok / n >= meta else 'NÃO atingida'}")
    if tempos:
        print(f"Tempo (NFR-09): {ate15}/{len(tempos)} em até 15 s = {ate15 / len(tempos):.0%} (meta 90%) · "
              f"mediana {tempos[len(tempos) // 2]:.1f} s · máximo {tempos[-1]:.1f} s")

    pasta = AQUI / "resultados"
    pasta.mkdir(exist_ok=True)
    arq = pasta / f"medicao-{datetime.now():%Y%m%d-%H%M}.csv"
    with arq.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(resultados[0]))
        w.writeheader()
        w.writerows(resultados)
    print(f"\nResultado salvo em {arq.relative_to(AQUI.parent)} (sem respostas pessoais).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
