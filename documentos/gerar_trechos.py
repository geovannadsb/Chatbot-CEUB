"""Tarefa 01-02: converte os PDFs públicos em trechos (documento + página).

Uso (na raiz do projeto):
    python documentos/gerar_trechos.py

Lê os PDFs de `documentos/`, tira cabeçalhos/rodapés repetidos e o sumário,
quebra o texto em trechos e grava `documentos/trechos.jsonl` (um trecho por linha).
Os PDFs escaneados (sem texto) usam os textos de OCR conferidos em `documentos/ocr/`.
Só documentos públicos; nenhum dado pessoal.
"""
import json
import re
import sys
from pathlib import Path

import pdfplumber

PASTA = Path(__file__).parent
SAIDA = PASTA / "trechos.jsonl"

# Tamanho dos trechos, em letras. ~1000 letras = um artigo curto ou parte de um
# artigo longo (cerca de 150 palavras): cabe uma regra inteira sem misturar assuntos.
ALVO = 1000
MAXIMO = 1400
MINIMO = 300

# Linhas que só atrapalham a busca (rodapé de página, data da capa).
LIXO = re.compile(r"^(P[áa]g\. ?\d+|MAIO 2026|\d+)$", re.I)
# Onde um novo bloco de regra começa.
INICIO_BLOCO = re.compile(r"^(Art\.|CAP[ÍI]TULO|T[ÍI]TULO|Se[çc][ãa]o|ANEXO)\b", re.I)


def texto_da_pagina(pagina):
    """Texto corrido da página; tabelas são lidas linha a linha ("coluna | coluna").

    x_tolerance=1,5 evita palavras coladas (o padrão 3 colava "modalidadespresencial...").
    """
    tabelas = pagina.find_tables()
    if not tabelas:
        return pagina.extract_text(x_tolerance=1.5) or ""
    fora = pagina
    for t in tabelas:
        caixa = t.bbox
        fora = fora.filter(lambda o, c=caixa: not (
            o["object_type"] == "char" and c[0] <= (o["x0"] + o["x1"]) / 2 <= c[2]
            and c[1] <= (o["top"] + o["bottom"]) / 2 <= c[3]))
    partes = [fora.extract_text(x_tolerance=1.5) or ""]
    for t in tabelas:
        for linha in t.extract(x_tolerance=1.5):
            celulas = [" ".join((c or "").split()) for c in linha]
            if any(celulas):
                partes.append(" | ".join(c for c in celulas if c))
    return "\n".join(partes)


def linhas_do_ocr(caminho):
    """Para PDFs escaneados: lê os textos de `documentos/ocr/<nome>-pNN.txt`.

    Esses textos vieram do OCR do Windows (pt-BR) e foram conferidos e corrigidos
    à mão contra as imagens (tarefa 01-02). Devolve [(pagina, linha)].
    """
    saida = []
    for arq in sorted((PASTA / "ocr").glob(f"{caminho.stem}-p*.txt")):
        n = int(arq.stem.rsplit("-p", 1)[1])
        for linha in arq.read_text(encoding="utf-8").splitlines():
            linha = linha.strip()
            if linha:
                saida.append((n, linha))
    return saida


def linhas_do_pdf(caminho):
    """Devolve [(pagina, linha)] sem lixo e sem as páginas de sumário."""
    saida = []
    with pdfplumber.open(caminho) as pdf:
        for n, pagina in enumerate(pdf.pages, start=1):
            texto = texto_da_pagina(pagina)
            if re.match(r"\s*SUM[ÁA]RIO", texto):
                continue
            for linha in texto.splitlines():
                linha = linha.strip()
                if linha and not LIXO.match(linha):
                    saida.append((n, linha))
    return saida or linhas_do_ocr(caminho)


def blocos(linhas):
    """Agrupa linhas em blocos que começam em Art./Capítulo/etc. Devolve [(pagina, texto)]."""
    lista, atual, pag = [], [], None
    for n, linha in linhas:
        if INICIO_BLOCO.match(linha) and atual:
            lista.append((pag, " ".join(atual)))
            atual, pag = [], None
        if pag is None:
            pag = n
        atual.append(linha)
    if atual:
        lista.append((pag, " ".join(atual)))
    return lista


def cortar(texto):
    """Quebra um bloco longo em pedaços de até MAXIMO, preferindo fim de frase."""
    partes = []
    while len(texto) > MAXIMO:
        corte = max(texto.rfind(". ", 0, MAXIMO), texto.rfind("; ", 0, MAXIMO))
        if corte < MINIMO:
            corte = texto.rfind(" ", 0, MAXIMO)
        partes.append(texto[: corte + 1].strip())
        texto = texto[corte + 1 :].strip()
    if texto:
        partes.append(texto)
    return partes


def trechos_do_documento(caminho):
    saida, acum, pag = [], "", None
    for p, texto in blocos(linhas_do_pdf(caminho)):
        for parte in cortar(texto):
            # junta blocos pequenos até chegar perto do alvo
            if acum and len(acum) + len(parte) + 1 > MAXIMO or (acum and len(acum) >= ALVO):
                saida.append((pag, acum))
                acum, pag = "", None
            if pag is None:
                pag = p
            acum = f"{acum} {parte}".strip()
    if acum:
        if saida and len(acum) < MINIMO:  # sobra curta: gruda no trecho anterior
            saida[-1] = (saida[-1][0], f"{saida[-1][1]} {acum}")
        else:
            saida.append((pag, acum))
    return saida


def main():
    total, sem_texto = 0, []
    with open(SAIDA, "w", encoding="utf-8") as f:
        for pdf in sorted(PASTA.glob("*.pdf")):
            lista = trechos_do_documento(pdf)
            if not lista:
                sem_texto.append(pdf.name)
                continue
            for i, (pag, texto) in enumerate(lista, start=1):
                f.write(json.dumps(
                    {"id": f"{pdf.stem}-{i:03d}", "documento": pdf.name, "pagina": pag, "texto": texto},
                    ensure_ascii=False) + "\n")
            tam = [len(t) for _, t in lista]
            print(f"{pdf.name}: {len(lista)} trechos (min {min(tam)}, max {max(tam)}, média {sum(tam)//len(tam)})")
            total += len(lista)
    print(f"Total: {total} trechos em {SAIDA.name}")
    if sem_texto:
        print("Sem texto extraível (escaneados, precisam de OCR):", ", ".join(sem_texto))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
