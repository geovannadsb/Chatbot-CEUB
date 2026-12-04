"""Teste da leitura de faltas e professor com a sua conta (tarefa 02-04). Só leitura.

Rodar na raiz do projeto, com a extensão instalada (versão 0.5):
    .venv/Scripts/python espaco_aluno/testar_leitura.py

1. Espera a extensão entregar a sessão (é só entrar no Espaço Aluno no Edge; 10 minutos).
2. Lê as faltas de cada disciplina e o professor de cada uma.
3. Mostra o resultado AQUI NO TERMINAL, para você conferir com a tela. Nada é gravado em arquivo.

O percentual é calculado pelo limite (o medidor da página é desenhado por JavaScript):
confira se ele bate com o medidor "Faltas %" da tela da disciplina.
"""

import sys
import time

try:
    import leitor
except ModuleNotFoundError as e:  # python sem o BeautifulSoup: use o do ambiente do projeto
    raise SystemExit(f"Falta o módulo {e.name}. Rode com o python do projeto: .venv/Scripts/python espaco_aluno\testar_leitura.py")
import testar_extensao as ext
from http.server import HTTPServer

sys.stdout.reconfigure(encoding="utf-8")


def esperar_sessao() -> str | None:
    servidor = HTTPServer(ext.ENDERECO, ext.Receptor)
    servidor.timeout = 1
    print("Esperando a extensão (até 10 minutos): entre no Espaço Aluno no Edge. Ctrl+C para sair.")
    limite = time.time() + ext.ESPERA_MAXIMA
    try:
        while not ext.aceita and time.time() < limite:
            servidor.handle_request()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
    return ext.sessao_aceita


def main() -> int:
    sessao = esperar_sessao()
    if not sessao:
        print("Não recebi uma sessão válida.")
        return 1
    try:
        nomes = leitor.nomes_das_disciplinas(sessao)
        print(f"\n{len(nomes)} disciplina(s) na lista. Lendo faltas e professor de cada uma...\n")
        for nome in nomes:
            f = leitor.consultar_faltas(sessao, nome)["disciplinas"]
            p = leitor.consultar_professor(sessao, nome)["disciplinas"]
            for fi, pi in zip(f, p):
                print(f"- {fi['disciplina']}: {fi['faltas']} falta(s); limite {fi['limite_faltas']} faltas; "
                      f"percentual {fi['percentual']}%; restam {fi['restantes']}; professor: {pi['professor']}")
    except leitor.SessaoExpirada:
        print("RESULTADO: a sessão expirou. Entre de novo no Espaço Aluno.")
        return 1
    except leitor.PendenciaNoEspacoAluno:
        print("RESULTADO: o Espaço Aluno está pedindo para você responder um questionário (Avaliar ou "
              "Responder depois) e, enquanto isso não for feito, não abre as outras telas. Faça isso no "
              "Espaço Aluno, no Edge, e rode este teste de novo.")
        return 1
    except leitor.NaoConseguiLer as e:
        print(f"RESULTADO: não consegui ler ({e}).")
        return 1
    print("\nConfira os números com a tela do Espaço Aluno (faltas, medidor %, professor).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
