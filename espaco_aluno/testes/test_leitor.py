"""Testes da leitura de faltas e professor (02-04). Não usam a internet nem a conta de ninguém.

Rodar na raiz do projeto:  .venv/Scripts/python -m unittest discover -s espaco_aluno/testes -v
"""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import leitor  # noqa: E402

LISTA = (AQUI / "lista.html").read_text(encoding="utf-8")
DETALHE = (AQUI / "detalhe.html").read_text(encoding="utf-8")
LOGIN = (AQUI / "login.html").read_text(encoding="utf-8")
SESSAO = "A" * 24


def falso_baixar(paginas):
    chamadas = []

    def baixar(sessao, caminho):
        chamadas.append(caminho)
        for prefixo, html in paginas.items():
            if caminho.startswith(prefixo):
                return html
        raise AssertionError(f"caminho inesperado: {caminho}")
    baixar.chamadas = chamadas
    return baixar


class Lista(unittest.TestCase):
    def test_le_nome_e_faltas_sem_o_codigo_da_turma(self):
        d = leitor.ler_lista(LISTA)
        self.assertEqual([x.nome for x in d],
                         ["Cálculo Diferencial e Integral I", "Banco de Dados II", "Análise e Projeto de Sistemas"])
        self.assertEqual([x.faltas for x in d], [4, 15, 0])

    def test_o_detalhe_nunca_e_o_link_da_sala_online(self):
        for x in leitor.ler_lista(LISTA):
            self.assertTrue(x._detalhe.startswith("/Academico?"))
            self.assertNotIn("token", x._detalhe.lower())
            self.assertNotIn("loginsso", x._detalhe.lower())

    def test_o_repr_nao_mostra_o_endereco_com_codigos(self):
        self.assertNotIn("prd=", repr(leitor.ler_lista(LISTA)[0]))

    def test_funciona_sem_tbody(self):
        sem = LISTA.replace("<tbody>", "").replace("</tbody>", "")
        self.assertEqual([x.faltas for x in leitor.ler_lista(sem)], [4, 15, 0])

    def test_erro_traz_diagnostico_sem_dados(self):
        with self.assertRaises(leitor.NaoConseguiLer) as e:
            leitor.ler_lista("<html><head><title>Outra tela</title></head><body></body></html>")
        self.assertIn("Outra tela", str(e.exception))
        self.assertIn("tabelas 0", str(e.exception))

    def test_layout_diferente_nao_inventa(self):
        with self.assertRaises(leitor.NaoConseguiLer):
            leitor.ler_lista("<html><body><p>nada</p></body></html>")


class Detalhe(unittest.TestCase):
    def test_le_professor_faltas_e_limite(self):
        d = leitor.ler_detalhe(DETALHE)
        self.assertEqual(d["professor"], "Fulana de Tal Exemplo")
        self.assertEqual(d["faltas"], 15)
        self.assertEqual((d["limite_pct"], d["limite_faltas"]), (25.0, 15))
        self.assertEqual(d["nome"], "Banco de Dados II")

    def test_sem_professor_devolve_none(self):
        d = leitor.ler_detalhe(DETALHE.replace("<small>Prof. Fulana de Tal Exemplo</small>", ""))
        self.assertIsNone(d["professor"])

    def test_pagina_errada_nao_inventa(self):
        with self.assertRaises(leitor.NaoConseguiLer):
            leitor.ler_detalhe("<html><body><h2>outra tela</h2></body></html>")

    def test_percentual_calculado_pelo_limite(self):
        self.assertEqual(leitor._percentual(15, 25.0, 15), 25.0)
        self.assertEqual(leitor._percentual(4, 25.0, 15), 6.7)
        self.assertIsNone(leitor._percentual(4, None, 15))
        self.assertIsNone(leitor._percentual(4, 25.0, 0))


class Achar(unittest.TestCase):
    def setUp(self):
        self.d = leitor.ler_lista(LISTA)

    def nomes(self, pergunta):
        return [x.nome for x in leitor.achar(self.d, pergunta)]

    def test_sem_acento_e_em_qualquer_ordem(self):
        self.assertEqual(self.nomes("quantas faltas eu tenho em calculo?"), ["Cálculo Diferencial e Integral I"])
        self.assertEqual(self.nomes("faltas de banco de dados"), ["Banco de Dados II"])
        self.assertEqual(self.nomes("quem da aula de analise e projeto de sistemas"), ["Análise e Projeto de Sistemas"])

    def test_nenhuma_disciplina_citada(self):
        self.assertEqual(self.nomes("quantas faltas eu tenho?"), [])
        self.assertEqual(self.nomes("e em historia da arte?"), [])


class Consultas(unittest.TestCase):
    def setUp(self):
        self.original = leitor._baixar
        leitor._baixar = falso_baixar({"/Academico/Disciplinas": LISTA, "/Academico?": DETALHE})

    def tearDown(self):
        leitor._baixar = self.original

    def test_faltas_de_uma_disciplina(self):
        r = leitor.consultar_faltas(SESSAO, "quantas faltas tenho em banco de dados?")
        self.assertTrue(r["citada"])
        self.assertEqual(r["disciplinas"], [{"disciplina": "Banco de Dados II", "faltas": 15,
                                             "limite_faltas": 15, "percentual": 25.0, "restantes": 0}])

    def test_sem_disciplina_devolve_o_resumo_so_com_nome_e_faltas(self):
        r = leitor.consultar_faltas(SESSAO, "quantas faltas eu tenho?")
        self.assertFalse(r["citada"])
        self.assertEqual(r["disciplinas"][0], {"disciplina": "Cálculo Diferencial e Integral I", "faltas": 4})
        self.assertEqual(set(r["disciplinas"][0]), {"disciplina", "faltas"})

    def test_professor(self):
        r = leitor.consultar_professor(SESSAO, "quem da aula de banco de dados")
        self.assertEqual(r["disciplinas"], [{"disciplina": "Banco de Dados II", "professor": "Fulana de Tal Exemplo"}])

    def test_professor_sem_disciplina_so_lista_os_nomes(self):
        r = leitor.consultar_professor(SESSAO, "quem e meu professor?")
        self.assertFalse(r["citada"])
        self.assertTrue(all(set(x) == {"disciplina"} for x in r["disciplinas"]))

    def test_todas_as_disciplinas_trazem_limite_e_restantes(self):
        r = leitor.consultar_faltas(SESSAO, "estou perto de reprovar?", todas_se_nao_citada=True)
        self.assertFalse(r["citada"])
        self.assertGreater(len(r["disciplinas"]), 1)
        self.assertTrue(all({"faltas", "limite_faltas", "restantes"} <= set(x) for x in r["disciplinas"]))

    def test_todos_os_professores(self):
        r = leitor.consultar_professor(SESSAO, "liste os professores de todas as minhas disciplinas", todas_se_nao_citada=True)
        self.assertFalse(r["citada"])
        self.assertGreater(len(r["disciplinas"]), 1)
        self.assertTrue(all(set(x) == {"disciplina", "professor"} for x in r["disciplinas"]))
        self.assertTrue(all("loginsso" not in x.lower() for x in leitor._baixar.chamadas))

    def test_so_a_lista_e_o_detalhe_da_citada_sao_abertos(self):
        leitor.consultar_professor(SESSAO, "professor de banco de dados")
        c = leitor._baixar.chamadas
        self.assertEqual(len(c), 2)
        self.assertTrue(all("loginsso" not in x.lower() for x in c))

    def test_resultado_nao_tem_matricula_nem_mencao(self):
        r = str(leitor.consultar_faltas(SESSAO, "faltas em banco de dados"))
        for proibido in ("MM", "prd=", "token", "Menção"):
            self.assertNotIn(proibido, r)


class Rede(unittest.TestCase):
    def setUp(self):
        self.original = leitor._pedir

    def tearDown(self):
        leitor._pedir = self.original

    def test_cai_no_painel_tenta_de_novo_e_acerta(self):
        respostas = [("<html><title>Início</title><div id='side-menu'></div></html>", "/Painel"),
                     (LISTA, "/Academico/Disciplinas/Painel")]
        chamadas = []
        leitor._pedir = lambda s, c: (chamadas.append(c), respostas.pop(0))[1]
        html = leitor._baixar(SESSAO, "/Academico/Disciplinas/Painel")
        self.assertEqual(html, LISTA)
        self.assertEqual(len(chamadas), 2)

    def test_questionario_pendente_vira_aviso_claro(self):
        painel = ("<html><title>Início</title><div id='side-menu'></div><div class='modal-centro'>Questionários "
                  "<button>Avaliar</button><button>Responder depois</button></div></html>")
        leitor._pedir = lambda s, c: (painel, "/Painel")
        with self.assertRaises(leitor.PendenciaNoEspacoAluno):
            leitor._baixar(SESSAO, "/Academico/Disciplinas/Painel")

    def test_nao_insiste_para_sempre(self):
        chamadas = []
        leitor._pedir = lambda s, c: (chamadas.append(c), ("<html></html>", "/Painel"))[1]
        leitor._baixar(SESSAO, "/Academico/Disciplinas/Painel")
        self.assertEqual(len(chamadas), 2)

    def test_pedido_com_query_compara_so_o_caminho(self):
        leitor._pedir = lambda s, c: (DETALHE, "/Academico")
        self.assertEqual(leitor._baixar(SESSAO, "/Academico?me=1&ma=2&prd=3"), DETALHE)

    def test_jarra_de_cookies_comeca_so_com_a_sessao(self):
        ab = leitor._abridor(SESSAO)
        jarra = [h for h in ab.handlers if hasattr(h, "cookiejar")][0].cookiejar
        self.assertEqual([c.name for c in jarra], ["ASP.NET_SessionId"])


class Sessao(unittest.TestCase):
    def test_sessao_com_formato_invalido_e_expirada(self):
        with self.assertRaises(leitor.SessaoExpirada):
            leitor._baixar("curta", "/Academico/Disciplinas/Painel")

    def test_tela_de_login_e_sessao_expirada(self):
        self.assertTrue(leitor._pede_login(LOGIN))
        self.assertFalse(leitor._pede_login(LISTA))


if __name__ == "__main__":
    unittest.main()
