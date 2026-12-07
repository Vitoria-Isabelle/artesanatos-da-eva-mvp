import unittest
from app import calcular_saldo, verificar_estoque_baixo

class TestRegrasAtelie(unittest.TestCase):
    def test_calculo_saldo_restante(self):
        self.assertEqual(calcular_saldo(90.0, 45.0), 45.0)
        self.assertEqual(calcular_saldo(100.0, 100.0), 0.0)

    def test_alerta_estoque_baixo(self):
        self.assertTrue(verificar_estoque_baixo(1, 2))
        self.assertTrue(verificar_estoque_baixo(2, 2))
        self.assertFalse(verificar_estoque_baixo(5, 2))

if __name__ == "__main__":
    unittest.main()
