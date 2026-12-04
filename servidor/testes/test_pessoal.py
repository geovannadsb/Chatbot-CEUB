"""Testa a rota pessoal (faltas/professor) do fluxo com dados simulados: sem rede, sem Groq."""
import sys
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from servidor import conexao, fluxo  # noqa: E402
from espaco_aluno import leitor  # noqa: E402

BASE = {"tipo": "faltas", "confianca": 1.0, "fontes": [], "usou_groq": False, "modelo": None, "aviso": ""}
DADOS = {"citada": True, "disciplinas": [
    {"disciplina": "Banco de Dados II", "faltas": 4, "limite_faltas": 15, "percentual": 6.7, "restantes": 11,
     "professor": "Maria Souza"}]}


class Pessoal(unittest.TestCase):
    def setUp(self):
        conexao.esquecer()

    def test_sem_sessao_pede_para_conectar(self):
        r = fluxo._responder_pessoal("faltas", "quantas faltas tenho?", dict(BASE))
        self.assertEqual(r["resposta"], fluxo.MSG_CONECTAR)
        self.assertEqual(r["acao"], "entrar")
        self.assertFalse(r["usou_groq"])

    def test_pergunta_sobre_outra_pessoa_e_barrada_sem_ler_nada(self):
        conexao.guardar("A" * 24)
        with mock.patch.object(leitor, "consultar_faltas") as c:
            r = fluxo._responder_pessoal("faltas", "quantas faltas minha colega tem?", dict(BASE))
        c.assert_not_called()
        self.assertEqual(r["resposta"], fluxo.MSG_OUTRA_PESSOA)

    def test_sessao_expirada_esquece_e_avisa(self):
        conexao.guardar("A" * 24)
        with mock.patch.object(leitor, "consultar_faltas", side_effect=leitor.SessaoExpirada):
            r = fluxo._responder_pessoal("faltas", "quantas faltas tenho?", dict(BASE))
        self.assertEqual(r["resposta"], fluxo.MSG_EXPIROU)
        self.assertFalse(conexao.conectado())

    def test_questionario_pendente(self):
        conexao.guardar("A" * 24)
        with mock.patch.object(leitor, "consultar_faltas", side_effect=leitor.PendenciaNoEspacoAluno):
            r = fluxo._responder_pessoal("faltas", "quantas faltas tenho?", dict(BASE))
        self.assertEqual(r["resposta"], fluxo.MSG_QUESTIONARIO)

    def test_groq_recebe_so_os_campos_necessarios(self):
        conexao.guardar("A" * 24)
        with mock.patch.object(leitor, "consultar_faltas", return_value=DADOS), \
             mock.patch.object(fluxo, "responder_com_dados", return_value=("Você tem 4 faltas.", "m")) as g:
            r = fluxo._responder_pessoal("faltas", "quantas faltas tenho?", dict(BASE))
        enviado = g.call_args[0][1]
        self.assertIn("4 faltas", enviado)
        self.assertNotIn("Maria", enviado)  # professor não vai numa pergunta de faltas
        self.assertTrue(r["usou_groq"])

    def test_numero_trocado_pela_groq_cai_no_texto_fixo(self):
        conexao.guardar("A" * 24)
        with mock.patch.object(leitor, "consultar_faltas", return_value=DADOS), \
             mock.patch.object(fluxo, "responder_com_dados", return_value=("Você tem 9 faltas.", "m")):
            r = fluxo._responder_pessoal("faltas", "quantas faltas tenho?", dict(BASE))
        self.assertIn("4 faltas", r["resposta"])
        self.assertNotIn("9 faltas", r["resposta"])

    def test_professor_sem_disciplina_lista_todos(self):
        conexao.guardar("A" * 24)
        todos = {"citada": False, "disciplinas": [
            {"disciplina": "Big Data", "professor": "Ana Lima"},
            {"disciplina": "Inteligência Artificial", "professor": "Nikson Ferreira"}]}
        with mock.patch.object(leitor, "consultar_professor", return_value=todos) as c,              mock.patch.object(fluxo, "responder_com_dados", return_value=("Big Data: Ana Lima; IA: Nikson Ferreira.", "m")) as g:
            r = fluxo._responder_pessoal("professor", "liste os professores de todas as minhas disciplinas", dict(BASE))
        self.assertTrue(c.call_args.kwargs["todas_se_nao_citada"])
        self.assertIn("Ana Lima", g.call_args[0][1])
        self.assertIn("Nikson", r["resposta"])

    def test_risco_de_reprovar_informa_a_situacao_de_cada_disciplina(self):
        todos = {"citada": False, "disciplinas": [
            {"disciplina": "A", "faltas": 15, "limite_faltas": 15, "percentual": 25.0, "restantes": 0},
            {"disciplina": "B", "faltas": 13, "limite_faltas": 15, "percentual": 21.7, "restantes": 2},
            {"disciplina": "C", "faltas": 0, "limite_faltas": 15, "percentual": 0.0, "restantes": 15}]}
        txt = fluxo._descrever("faltas", todos)
        self.assertIn("situação: no limite", txt)
        self.assertIn("situação: perto do limite", txt)
        self.assertIn("1 no limite", txt)
        self.assertTrue(fluxo._confere("faltas", todos, "A está no limite (15 faltas) e B tem 2 sobrando."))
        self.assertFalse(fluxo._confere("faltas", todos, "A tem 14 faltas."))

    def test_presenca_vinda_da_porcentagem_e_aceita_mas_numero_inventado_nao(self):
        d = {"citada": True, "disciplinas": [
            {"disciplina": "IA", "faltas": 15, "limite_faltas": 15, "percentual": 25.0, "restantes": 0}]}
        self.assertTrue(fluxo._confere("faltas", d, "Sua presença é de 75%, com 15 faltas."))
        self.assertTrue(fluxo._confere("faltas", d, "Você tem 15 faltas, 25,0% da carga."))
        self.assertFalse(fluxo._confere("faltas", d, "Sua presença é de 80%."))

    def test_extensao_avisa_que_o_login_acabou_e_a_sessao_e_esquecida(self):
        import json, urllib.error, urllib.request
        conexao.ENDERECO = ("127.0.0.1", 8799)  # porta própria: não colide com um servidor aberto
        self.assertTrue(conexao.iniciar())
        conexao.guardar("A" * 24)
        pedido = lambda origem: urllib.request.Request(
            "http://127.0.0.1:8799/desconectar", b"", {"Origin": origem} if origem else {}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as e:   # um site comum não consegue
            urllib.request.urlopen(pedido(None))
        self.assertEqual(e.exception.code, 403)
        self.assertTrue(conexao.conectado())
        urllib.request.urlopen(pedido("chrome-extension://abc"))
        self.assertFalse(conexao.conectado())

    def test_pergunta_de_status_nao_vira_pergunta_de_faltas(self):
        for p in ("eu estou conectada no espaço aluno?", "to logado no espaco aluno?", "vc esta conectado?"):
            self.assertTrue(fluxo._pergunta_de_status(p), p)
        for p in ("quantas faltas eu tenho?", "quem é o professor de cálculo?", "qual o prazo de matrícula?"):
            self.assertFalse(fluxo._pergunta_de_status(p), p)

    def test_status_sem_sessao_diz_que_nao_e_oferece_entrar(self):
        r = fluxo._responder_status(dict(BASE))
        self.assertTrue(r["resposta"].startswith("Não"))
        self.assertEqual(r["acao"], "entrar")

    def test_status_com_sessao_que_o_site_recusa_esquece(self):
        conexao.guardar("A" * 24)
        with mock.patch("espaco_aluno.sessao.sessao_vale", return_value=False):
            r = fluxo._responder_status(dict(BASE))
        self.assertTrue(r["resposta"].startswith("Não"))
        self.assertFalse(conexao.conectado())

    def test_status_com_sessao_valida(self):
        conexao.guardar("A" * 24)
        with mock.patch("espaco_aluno.sessao.sessao_vale", return_value=True):
            r = fluxo._responder_status(dict(BASE))
        self.assertTrue(r["resposta"].startswith("Sim"))
        self.assertFalse(r["usou_groq"])

    def test_desconectar_manual_recusa_a_mesma_sessao_ate_liberar(self):
        conexao.guardar("A" * 24)
        conexao.desconectar_manual()
        self.assertFalse(conexao.conectado())
        self.assertTrue(conexao.bloqueada("A" * 24))
        self.assertFalse(conexao.bloqueada("B" * 24))  # outra sessão (outra conta) passa
        conexao.liberar()
        self.assertFalse(conexao.bloqueada("A" * 24))

    def test_sessao_errada_nao_entra(self):
        with mock.patch("servidor.conexao.sessao_vale", return_value=False):
            self.assertFalse(conexao.conectado())


if __name__ == "__main__":
    unittest.main()
