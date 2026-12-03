"""Mede a busca (02-01): acerto no top-5 e semelhança de perguntas com e sem resposta.

Uso: python documentos/avaliar_busca.py [--limite 0.80]
Com o modelo ajustado (02-02): BUSCA_MODELO=ajustado python documentos/avaliar_busca.py
Um acerto = algum dos 5 primeiros trechos contém o texto `deve_conter` (e é do `documento`, se informado).
"""
import argparse
import csv
import re
import sys
import time

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from busca import LIMITE, Busca, RAIZ  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=float, default=LIMITE)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    linhas = list(csv.DictReader(open(RAIZ / "documentos" / "perguntas_busca.csv", encoding="utf-8")))
    b = Busca()
    b.buscar("aquecimento")                                  # a primeira chamada é mais lenta
    com, sem, tempos = [], [], []
    for l in linhas:
        t0 = time.perf_counter()
        _, res = b.buscar(l["pergunta"], k=5, limite=a.limite)
        tempos.append(time.perf_counter() - t0)
        if l["tipo"] == "com_resposta":
            ok = [i for i, r in enumerate(res)
                  if re.search(l["deve_conter"], r["texto"], re.I)
                  and (not l["documento"] or r["documento"] == l["documento"])]
            com.append((l, res, ok[0] + 1 if ok else None))
        else:
            sem.append((l, res))

    n = len(com)
    top1 = sum(1 for _, _, p in com if p == 1)
    top5 = sum(1 for _, _, p in com if p)
    print(f"PERGUNTAS COM RESPOSTA ({n})")
    print(f"  trecho certo em 1º lugar: {top1}/{n} ({100*top1/n:.0f}%)")
    print(f"  trecho certo entre os 5:  {top5}/{n} ({100*top5/n:.0f}%)")
    for l, res, p in com:
        if p != 1:
            print(f"   - {'FORA do top-5' if not p else f'{p}º lugar'}: {l['pergunta']}")
    melhores_com = [r[0]["score"] for _, r, _ in com]
    melhores_sem = [r[0]["score"] for _, r in sem]
    print(f"\nMELHOR SEMELHANÇA POR PERGUNTA")
    print(f"  com resposta: mín {min(melhores_com):.3f} · média {sum(melhores_com)/n:.3f} · máx {max(melhores_com):.3f}")
    print(f"  sem resposta: mín {min(melhores_sem):.3f} · média {sum(melhores_sem)/len(sem):.3f} · máx {max(melhores_sem):.3f}")
    print(f"\nLIMITE {a.limite:.2f}")
    com_ok = sum(1 for s in melhores_com if s >= a.limite)
    sem_ok = sum(1 for s in melhores_sem if s < a.limite)
    print(f"  perguntas com resposta que passam: {com_ok}/{n}")
    print(f"  perguntas sem resposta barradas:   {sem_ok}/{len(sem)}")
    for l, r in sem:
        print(f"   {'barrada' if r[0]['score'] < a.limite else 'PASSOU '} {r[0]['score']:.3f}  {l['pergunta']}")
    print("\nVARREDURA DO LIMITE (com resposta que passam / sem resposta barradas)")
    for lim in ([0.20, 0.25, 0.30, 0.32, 0.34, 0.35, 0.36, 0.38, 0.40, 0.45] if LIMITE < 0.5 else [0.76, 0.78, 0.80, 0.82, 0.84, 0.86, 0.88, 0.90, 0.92, 0.94]):
        print(f"  {lim:.2f}: {sum(1 for s in melhores_com if s >= lim)}/{n} · {sum(1 for s in melhores_sem if s < lim)}/{len(sem)}")
    tempos.sort()
    print(f"\nTEMPO DE BUSCA POR PERGUNTA (CPU, {len(tempos)} perguntas): mediana {1000*tempos[len(tempos)//2]:.0f} ms · máx {1000*tempos[-1]:.0f} ms")


if __name__ == "__main__":
    main()
