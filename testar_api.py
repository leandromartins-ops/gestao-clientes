"""Testes automatizados da API (execute: python testar_api.py)."""
import os
import tempfile
import unittest

os.environ["CAMINHO_BANCO"] = tempfile.mktemp(suffix=".db")
from api import app  # noqa: E402

CLIENTE = {"nome": "Maria Silva", "email": "maria@exemplo.com",
           "documento": "529.982.247-25", "data_nascimento": "1990-05-10",
           "telefone": "11999990000", "endereco": "Rua A, 10, São Paulo/SP"}


class TesteAPI(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_fluxo_completo(self):
        r = self.c.post("/api/clientes", json=CLIENTE)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json["status"], "Ativo")
        id_ = r.json["id"]

        self.assertEqual(self.c.post("/api/clientes", json=CLIENTE).status_code, 409)
        self.assertEqual(len(self.c.get("/api/clientes").json), 1)
        self.assertEqual(self.c.get(f"/api/clientes/{id_}").status_code, 200)

        r = self.c.put(f"/api/clientes/{id_}",
                       json={**CLIENTE, "nome": "Maria Souza", "status": "Inadimplente"})
        self.assertEqual(r.json["nome"], "Maria Souza")
        self.assertEqual(r.json["status"], "Inadimplente")

        r = self.c.put(f"/api/clientes/{id_}", json={**CLIENTE, "telefone": 123})
        self.assertEqual(r.status_code, 400)

        r = self.c.put(f"/api/clientes/{id_}", json={**CLIENTE, "documento": "111.444.777-35"})
        self.assertEqual(r.status_code, 400)

        self.assertEqual(self.c.delete(f"/api/clientes/{id_}").status_code, 200)
        self.assertEqual(self.c.get("/api/clientes").json, [])
        self.assertEqual(len(self.c.get("/api/clientes?incluir_excluidos=true").json), 1)

    def test_validacoes(self):
        r = self.c.post("/api/clientes", json={**CLIENTE, "email": "x", "documento": "123"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.c.get("/api/clientes/999").status_code, 404)

    def test_rejeita_campos_com_tipo_invalido(self):
        for campo, valor in {"nome": 123, "email": [], "documento": 52998224725,
                             "data_nascimento": True, "telefone": {},
                             "endereco": 0, "status": []}.items():
            with self.subTest(campo=campo):
                resposta = self.c.post("/api/clientes", json={**CLIENTE, campo: valor})
                self.assertEqual(resposta.status_code, 400)
                self.assertTrue(resposta.is_json)

    def test_rejeita_documento_com_letras(self):
        resposta = self.c.post("/api/clientes", json={**CLIENTE, "documento": "A52998224725"})
        self.assertEqual(resposta.status_code, 400)


if __name__ == "__main__":
    unittest.main()
