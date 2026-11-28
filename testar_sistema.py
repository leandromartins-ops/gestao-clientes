"""Testes automatizados do sistema (execute: python testar_sistema.py)."""
import os
import tempfile
import unittest

os.environ["CAMINHO_BANCO"] = tempfile.mktemp(suffix=".db")
from app import app  # noqa: E402
from validacoes import cnpj_valido, cpf_valido, email_valido  # noqa: E402

DADOS = {"nome": "Maria Silva", "email": "maria@exemplo.com",
         "documento": "529.982.247-25", "data_nascimento": "1990-05-10"}


class TesteSistema(unittest.TestCase):
    def test_validacoes(self):
        self.assertTrue(cpf_valido("529.982.247-25"))
        self.assertFalse(cpf_valido("111.111.111-11"))
        self.assertTrue(cnpj_valido("11.222.333/0001-81"))
        self.assertTrue(email_valido("a@b.com"))
        self.assertFalse(email_valido("a@b"))

    def test_cadastro_duplicidade_e_exclusao(self):
        c = app.test_client()
        r = c.post("/clientes/novo", data=DADOS, follow_redirects=True)
        self.assertIn("cadastrado com sucesso", r.text)
        r = c.post("/clientes/novo", data=DADOS, follow_redirects=True)
        self.assertIn("Já existe", r.text)
        r = c.post("/clientes/1/excluir", follow_redirects=True)
        self.assertNotIn("Maria Silva", r.text)


if __name__ == "__main__":
    unittest.main()
