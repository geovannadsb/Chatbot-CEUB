"""Tarefa 02-02: ajusta o multilingual-e5-small com pares pergunta-trecho e exporta para ONNX.

Roda no Kaggle ou no Colab (GPU gratuita), não nesta máquina: aqui o PyTorch é bloqueado
pelo Controle Inteligente de Aplicativos do Windows (ver docs/specs/02-01...).

Uso no Kaggle/Colab (com o repositório clonado ou os 3 arquivos enviados):
    pip install -q sentence-transformers onnx onnxscript
    python documentos/treinar_embeddings.py --pasta documentos --saida saida

Entradas (em --pasta):  trechos.jsonl · pares_treino.csv (treino) · perguntas_busca.csv (SÓ teste)
Saídas  (em --saida):   resultados_treino.json (antes e depois) · e5-small-ajustado/onnx/ (model.onnx + tokenizador)
Sem chaves, senhas nem dado de aluno: só os documentos públicos e as perguntas escritas pelo grupo.
"""
import argparse
import csv
import json
import re
import time
from pathlib import Path

import numpy as np

BASE = "intfloat/multilingual-e5-small"
SEMENTE = 42


def carregar(pasta):
    trechos = [json.loads(l) for l in (pasta / "trechos.jsonl").read_text(encoding="utf-8").splitlines()]
    treino = list(csv.DictReader(open(pasta / "pares_treino.csv", encoding="utf-8")))
    teste = [r for r in csv.DictReader(open(pasta / "perguntas_busca.csv", encoding="utf-8"))]
    # Trava contra vazamento: nenhuma pergunta de teste pode estar no treino.
    repetidas = {r["pergunta"] for r in teste} & {r["pergunta"] for r in treino}
    assert not repetidas, f"perguntas de teste no treino: {repetidas}"
    return trechos, treino, teste


def medir(modelo, trechos, teste):
    """Mesma regra de documentos/avaliar_busca.py: acerto = um dos 5 primeiros contém `deve_conter` (e é do `documento`)."""
    passagens = modelo.encode(["passage: " + t["texto"] for t in trechos], normalize_embeddings=True, batch_size=16)
    com = [r for r in teste if r["tipo"] == "com_resposta"]
    sem = [r for r in teste if r["tipo"] != "com_resposta"]
    q_com = modelo.encode(["query: " + r["pergunta"] for r in com], normalize_embeddings=True)
    q_sem = modelo.encode(["query: " + r["pergunta"] for r in sem], normalize_embeddings=True)
    top1 = top5 = 0
    melhor_com = []
    for r, q in zip(com, q_com):
        s = passagens @ q
        ordem = np.argsort(-s)[:5]
        melhor_com.append(float(s[ordem[0]]))
        ok = [i for i, j in enumerate(ordem)
              if re.search(r["deve_conter"], trechos[j]["texto"], re.I)
              and (not r["documento"] or trechos[j]["documento"] == r["documento"])]
        top1 += bool(ok and ok[0] == 0)
        top5 += bool(ok)
    melhor_sem = [float((passagens @ q).max()) for q in q_sem]
    return {"com_resposta": len(com), "top1": top1, "top5": top5,
            "semelhanca_com": [round(min(melhor_com), 3), round(float(np.mean(melhor_com)), 3), round(max(melhor_com), 3)],
            "semelhanca_sem": [round(min(melhor_sem), 3), round(float(np.mean(melhor_sem)), 3), round(max(melhor_sem), 3)]}


def exportar_onnx(modelo, destino):
    """Exporta o transformer (sem a pooling: a média e a normalização ficam em documentos/busca.py)."""
    import torch
    destino.mkdir(parents=True, exist_ok=True)
    class Envoltorio(torch.nn.Module):
        """Chama o transformer só com input_ids e attention_mask (nomeados): o transformers 5 não aceita o jeito posicional no export."""
        def __init__(self, m):
            super().__init__()
            self.m = m

        def forward(self, input_ids, attention_mask):
            return self.m(input_ids=input_ids, attention_mask=attention_mask, return_dict=False)[0]

    transf = Envoltorio(modelo[0].auto_model.eval().cpu()).eval()
    tok = modelo.tokenizer
    ex = tok(["query: exemplo de pergunta"], return_tensors="pt", padding=True)
    torch.onnx.export(
        transf, (ex["input_ids"], ex["attention_mask"]), str(destino / "model.onnx"),
        input_names=["input_ids", "attention_mask"], output_names=["last_hidden_state"],
        dynamic_axes={"input_ids": {0: "lote", 1: "tamanho"}, "attention_mask": {0: "lote", 1: "tamanho"},
                      "last_hidden_state": {0: "lote", 1: "tamanho"}},
        opset_version=17, dynamo=False)
    tok.save_pretrained(destino)  # grava tokenizer.json, tokenizer_config.json, special_tokens_map.json
    # Confere que o ONNX dá o mesmo vetor que o modelo em PyTorch.
    import onnxruntime as ort
    sessao = ort.InferenceSession(str(destino / "model.onnx"), providers=["CPUExecutionProvider"])
    enc = tok(["query: Quanto tempo posso trancar a matrícula?"], return_tensors="np", padding=True)
    oculto = sessao.run(None, {"input_ids": enc["input_ids"].astype(np.int64),
                               "attention_mask": enc["attention_mask"].astype(np.int64)})[0]
    m = enc["attention_mask"][:, :, None].astype(np.float32)
    v_onnx = (oculto * m).sum(1) / m.sum(1)
    v_onnx /= np.linalg.norm(v_onnx, axis=1, keepdims=True)
    v_torch = modelo.encode(["query: Quanto tempo posso trancar a matrícula?"], normalize_embeddings=True)
    diferenca = float(np.abs(v_onnx - v_torch).max())
    assert diferenca < 1e-3, f"ONNX difere do PyTorch em {diferenca}"
    return diferenca


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", default="documentos")
    ap.add_argument("--saida", default="saida")
    ap.add_argument("--epocas", type=int, default=4)
    ap.add_argument("--taxa", type=float, default=2e-5)
    ap.add_argument("--lote", type=int, default=16)
    a = ap.parse_args()

    import torch
    from datasets import Dataset
    from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, SentenceTransformerTrainingArguments
    from sentence_transformers.losses import MultipleNegativesRankingLoss
    from sentence_transformers.training_args import BatchSamplers

    torch.manual_seed(SEMENTE)
    pasta, saida = Path(a.pasta), Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    trechos, treino, teste = carregar(pasta)
    por_id = {t["id"]: t["texto"] for t in trechos}
    print(f"{len(treino)} pares de treino · {len(teste)} perguntas de teste · {len(trechos)} trechos")

    modelo = SentenceTransformer(BASE)
    antes = medir(modelo, trechos, teste)
    print("ANTES ", antes)

    dados = Dataset.from_dict({"anchor": ["query: " + r["pergunta"] for r in treino],
                               "positive": ["passage: " + por_id[r["trecho_id"]] for r in treino]})
    args = SentenceTransformerTrainingArguments(
        output_dir=str(saida / "treino"), num_train_epochs=a.epocas, per_device_train_batch_size=a.lote,
        learning_rate=a.taxa, warmup_ratio=0.1, seed=SEMENTE, save_strategy="no", logging_steps=5,
        fp16=torch.cuda.is_available(), report_to="none",
        batch_sampler=BatchSamplers.NO_DUPLICATES)  # evita o mesmo trecho duas vezes no lote (falso negativo)
    t0 = time.time()
    SentenceTransformerTrainer(model=modelo, args=args, train_dataset=dados,
                               loss=MultipleNegativesRankingLoss(modelo)).train()
    segundos = time.time() - t0
    depois = medir(modelo, trechos, teste)
    print("DEPOIS", depois, f"· treino: {segundos:.0f}s")

    destino = saida / "e5-small-ajustado" / "onnx"
    diferenca = exportar_onnx(modelo, destino)
    resultado = {"modelo_base": BASE, "pares_treino": len(treino), "epocas": a.epocas, "taxa": a.taxa, "lote": a.lote,
                 "segundos_de_treino": round(segundos), "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "nenhuma",
                 "antes": antes, "depois": depois, "diferenca_onnx_vs_torch": diferenca}
    (saida / "resultados_treino.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
    n = antes["com_resposta"]
    print(f"\n          1º lugar      entre os 5\nantes     {antes['top1']}/{n}          {antes['top5']}/{n}\ndepois    {depois['top1']}/{n}          {depois['top5']}/{n}")
    print("Baixe a pasta", saida, "e copie e5-small-ajustado/ para models/ no projeto.")


if __name__ == "__main__":
    main()
