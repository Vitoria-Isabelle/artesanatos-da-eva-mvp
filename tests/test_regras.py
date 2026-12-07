import os
import unittest
import database
from app import app, calcular_saldo, verificar_estoque_baixo

class TestSistemaAtelie(unittest.TestCase):
    def setUp(self):
        database.DB_NAME = "test_atelie.db"
        database.init_db()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        if os.path.exists("test_atelie.db"):
            os.remove("test_atelie.db")

    # Testes Unitários
    def test_calculo_saldo_restante(self):
        self.assertEqual(calcular_saldo(90.0, 45.0), 45.0)
        self.assertEqual(calcular_saldo(100.0, 100.0), 0.0)
        self.assertEqual(calcular_saldo(50.0, 80.0), 0.0)

    def test_alerta_estoque_baixo(self):
        self.assertTrue(verificar_estoque_baixo(1, 2))
        self.assertTrue(verificar_estoque_baixo(2, 2))
        self.assertFalse(verificar_estoque_baixo(5, 2))

    # Testes de Integração (Banco SQLite + Rotas Flask)
    def test_criacao_banco_e_usuario_padrao(self):
        conn = database.get_connection()
        user = conn.execute("SELECT * FROM Usuario WHERE login = ?", ("eva",)).fetchone()
        conn.close()
        self.assertIsNotNone(user)
        self.assertNotEqual(user["senha_hash"], "atelie2026")

    def test_protecao_rotas_sem_login(self):
        resposta = self.client.get("/")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])

    def test_login_e_cadastro_encomenda(self):
        self.client.post("/login", data={"login": "eva", "senha": "atelie2026"})
        resp = self.client.post("/encomenda/nova", data={
            "nome_cliente": "Dona Marta",
            "descricao_peca": "Toalha bordada",
            "especificacoes": "Branca com flores",
            "data_entrega": "2026-12-12",
            "valor_total": "90.00",
            "sinal_pago": "45.00"
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Dona Marta", resp.data)

if __name__ == "__main__":
    unittest.main()
