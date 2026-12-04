"""Tarefa 02-01: busca nos trechos com embeddings prontos (multilingual-e5-small).

Uso (na raiz do projeto):
    python documentos/busca.py --baixar             # baixa o modelo (uma vez)
    python documentos/busca.py --construir          # gera o índice a partir de documentos/trechos.jsonl
    python documentos/busca.py "qual o prazo para pedir revisão de menção?"

Como o PyTorch e o FAISS são bloqueados nesta máquina pelo Controle Inteligente de Aplicativos
do Windows, o modelo roda em ONNX (onnxruntime) e a busca é um produto escalar em numpy.
Com ~140 trechos isso é instantâneo; o resultado é o mesmo de um índice FAISS exato.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "models" / "e5-small-onnx" / "onnx"
TRECHOS = RAIZ / "documentos" / "trechos.jsonl"
INDICE = RAIZ / "data" / "indices" / "trechos_e5small.npz"
# Tarefa 02-02 e D-014: o padrão é o modelo ajustado (models/e5-small-ajustado/onnx) e o índice dele.
# BUSCA_MODELO=pronto usa o modelo pronto. Se os arquivos do ajustado não existirem neste computador
# (ficam fora do Git) e a pessoa não pediu um modelo, volta ao pronto, avisando.
_AJUSTADO = RAIZ / "models" / "e5-small-ajustado" / "onnx"
_INDICE_AJUSTADO = RAIZ / "data" / "indices" / "trechos_e5small_ajustado.npz"
_ESCOLHA = os.environ.get("BUSCA_MODELO", "ajustado")
if _ESCOLHA == "ajustado" and "BUSCA_MODELO" not in os.environ and not (
        (_AJUSTADO / "model.onnx").exists() and _INDICE_AJUSTADO.exists()):
    print("Aviso: os arquivos do modelo ajustado não estão neste computador; usando o modelo pronto.")
    _ESCOLHA = "pronto"
USA_AJUSTADO = _ESCOLHA == "ajustado"
if USA_AJUSTADO:
    MODELO = _AJUSTADO
    INDICE = _INDICE_AJUSTADO

# Abaixo deste valor de semelhança (cosseno) a busca diz "não achei nada".
# Valor escolhido em `documentos/avaliar_busca.py` (motivo em docs/specs/02-01...).
LIMITE = 0.86
if USA_AJUSTADO:
    # O ajuste mudou a escala da semelhança: sem resposta vai até 0,343; com resposta, 18 de 22 ficam acima de 0,366.
    # 2026-12-03 (03-02): baixado de 0,35 para 0,25. O limite vira só um filtro barato; quem diz "não tenho conteúdo
    # suficiente" quando os trechos não respondem é a Groq (instruções em servidor/groq_cliente.py).
    LIMITE = 0.25
if os.environ.get("BUSCA_LIMITE"):  # para testes: BUSCA_LIMITE=0.25
    LIMITE = float(os.environ["BUSCA_LIMITE"])


class Embeddings:
    """multilingual-e5-small em ONNX. E5 pede o prefixo "query: " ou "passage: "."""

    def __init__(self, pasta=MODELO):
        self.tok = Tokenizer.from_file(str(pasta / "tokenizer.json"))
        self.tok.enable_truncation(max_length=512)
        self.tok.enable_padding(pad_id=1, pad_token="<pad>")
        self.sessao = ort.InferenceSession(str(pasta / "model.onnx"), providers=["CPUExecutionProvider"])
        self.entradas = {i.name for i in self.sessao.get_inputs()}

    def vetores(self, textos, prefixo, lote=16):
        saida = []
        for i in range(0, len(textos), lote):
            enc = self.tok.encode_batch([prefixo + t for t in textos[i:i + lote]])
            ids = np.array([e.ids for e in enc], dtype=np.int64)
            mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
            feed = {"input_ids": ids, "attention_mask": mask}
            if "token_type_ids" in self.entradas:
                feed["token_type_ids"] = np.zeros_like(ids)
            oculto = self.sessao.run(None, feed)[0]
            m = mask[:, :, None].astype(np.float32)
            media = (oculto * m).sum(1) / m.sum(1)          # média sobre os tokens reais
            saida.append(media / np.linalg.norm(media, axis=1, keepdims=True))
        return np.vstack(saida).astype(np.float32)


def baixar_modelo():
    """Baixa o modelo e o tokenizador (ONNX, ~470 MB) para models/, que o Git ignora."""
    from huggingface_hub import hf_hub_download
    for arq in ["onnx/model.onnx", "onnx/tokenizer.json", "onnx/tokenizer_config.json", "onnx/special_tokens_map.json"]:
        hf_hub_download("intfloat/multilingual-e5-small", arq, local_dir=MODELO.parent)


def construir_indice(emb=None):
    emb = emb or Embeddings()
    trechos = [json.loads(l) for l in TRECHOS.read_text(encoding="utf-8").splitlines()]
    vet = emb.vetores([t["texto"] for t in trechos], "passage: ")
    INDICE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(INDICE, vetores=vet, trechos=json.dumps(trechos, ensure_ascii=False))
    return len(trechos)


class Busca:
    def __init__(self, emb=None):
        self.emb = emb or Embeddings()
        dados = np.load(INDICE, allow_pickle=False)
        self.vetores = dados["vetores"]
        self.trechos = json.loads(str(dados["trechos"]))

    def buscar(self, pergunta, k=5, limite=LIMITE):
        """Devolve (achou, resultados). Cada resultado: score, documento, pagina, id, texto."""
        q = self.emb.vetores([pergunta], "query: ")[0]
        scores = self.vetores @ q
        topo = np.argsort(-scores)[:k]
        res = [{"score": float(scores[i]), **self.trechos[i]} for i in topo]
        return bool(res and res[0]["score"] >= limite), res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pergunta", nargs="?")
    ap.add_argument("--baixar", action="store_true", help="baixa o modelo (uma vez só)")
    ap.add_argument("--construir", action="store_true")
    ap.add_argument("-k", type=int, default=5)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.baixar:
        baixar_modelo()
        print("Modelo baixado em", MODELO.relative_to(RAIZ))
    if a.construir:
        t0 = time.time()
        n = construir_indice()
        print(f"Índice com {n} trechos salvo em {INDICE.relative_to(RAIZ)} ({time.time() - t0:.1f}s)")
    if a.pergunta:
        achou, res = Busca().buscar(a.pergunta, a.k)
        print("ACHOU conteúdo" if achou else f"SEM CONTEÚDO SUFICIENTE (melhor semelhança {res[0]['score']:.3f} < {LIMITE})")
        for r in res:
            print(f"\n[{r['score']:.3f}] {r['documento']} · pág. {r['pagina']} ({r['id']})\n  {r['texto'][:220]}...")
    if not (a.baixar or a.construir or a.pergunta):
        ap.print_help()


if __name__ == "__main__":
    main()
