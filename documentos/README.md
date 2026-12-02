# Documentos públicos do UniCEUB (entrada da tarefa 01-02)

Baixados em 2026-11-25 da página oficial "Documentos Institucionais" do InfoCentral
(https://www.infocentral.uniceub.br/in%C3%ADcio/documentos-institucionais), que aponta para o Google Drive do UniCEUB.
São documentos públicos: não têm dado de aluno.

| Arquivo | Páginas | Texto extraível (pdfplumber) |
|---|---|---|
| `regimento-geral-2026.pdf` | 45 | sim (~98 mil letras) |
| `atividades-complementares.pdf` | 26 | sim (~31 mil letras) |
| `regime-exercicios-domiciliares.pdf` | 4 | sim (~7,7 mil letras) |
| `normas-tcc.pdf` | 2 | sim (~3,2 mil letras) |
| `aproveitamento-de-estudos.pdf` | 3 | **não: é imagem escaneada** |
| `comunicado-atestado-medico.pdf` | 1 | **não: é imagem escaneada** |
| `jubilamento-e-reingresso.pdf` | 2 | **não: é imagem escaneada** |
| `portaria-08-2017-processos-administrativos.pdf` | 4 | **não: é imagem escaneada** |

Os 4 escaneados (10 páginas) precisam de OCR (ler o texto da imagem) ou ficam fora da v1. Quem decide é a frente B, na tarefa 01-02.

## Resultado da tarefa 01-02 (2026-12-02)

Os 4 escaneados passaram por OCR do Windows (pt-BR) e foram conferidos e corrigidos à mão contra as imagens; os textos estão em `ocr/`. `gerar_trechos.py` gera `trechos.jsonl` (137 trechos) com os 8 documentos. Versão digital dos 4 escaneados não foi achada em fontes oficiais.
