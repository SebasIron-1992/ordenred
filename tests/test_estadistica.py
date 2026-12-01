"""Pruebas de experimentos/estadistica.py. Dueño: rol 7."""
import importlib.util
import math
import unittest

from tests import RAIZ

_spec = importlib.util.spec_from_file_location("estadistica", RAIZ / "experimentos" / "estadistica.py")
est = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(est)


class TestTStudent(unittest.TestCase):
    def test_cuantiles_de_tabla(self):
        # Valores de cualquier tabla de la t de Student (bilateral, 95 % salvo indicación)
        for gl, conf, esperado in [(1, 0.95, 12.7062), (2, 0.95, 4.3027), (4, 0.95, 2.7764), (9, 0.95, 2.2622),
                                   (29, 0.95, 2.0452), (4, 0.99, 4.6041), (10, 0.90, 1.8125)]:
            with self.subTest(gl=gl, conf=conf):
                self.assertAlmostEqual(est.t_critico(gl, conf), esperado, places=3)

    def test_tiende_a_la_normal(self):
        self.assertAlmostEqual(est.t_critico(100000), 1.95996, places=3)

    def test_cdf_simetrica(self):
        for gl in (1, 3, 8.5):
            for t in (0.3, 1.0, 2.5):
                self.assertAlmostEqual(est.t_cdf(t, gl) + est.t_cdf(-t, gl), 1.0, places=12)
        self.assertEqual(est.t_cdf(0.0, 5), 0.5)

    def test_cdf_gl_1_es_cauchy(self):
        for t in (-2.0, 0.5, 3.0):
            self.assertAlmostEqual(est.t_cdf(t, 1), 0.5 + math.atan(t) / math.pi, places=12)

    def test_beta_incompleta(self):
        self.assertEqual(est.beta_incompleta(2, 3, 0.0), 0.0)
        self.assertEqual(est.beta_incompleta(2, 3, 1.0), 1.0)
        # I_x(1, 1) = x;  I_x(a, 1) = x^a
        self.assertAlmostEqual(est.beta_incompleta(1, 1, 0.37), 0.37, places=12)
        self.assertAlmostEqual(est.beta_incompleta(3, 1, 0.6), 0.6 ** 3, places=12)
        with self.assertRaises(ValueError):
            est.beta_incompleta(0, 1, 0.5)

    def test_argumentos_invalidos(self):
        with self.assertRaises(ValueError):
            est.t_critico(4, 1.0)
        with self.assertRaises(ValueError):
            est.t_cdf(1.0, 0)


class TestIntervalos(unittest.TestCase):
    def test_ejercicio_de_la_guia(self):
        # informe/sustentacion/07_resultados.md, parte A
        r = est.intervalo_t([0.82, 0.85, 0.80, 0.86, 0.84])
        self.assertEqual(r["n"], 5)
        self.assertAlmostEqual(r["media"], 0.834)
        self.assertAlmostEqual(r["desv"], math.sqrt(0.00058))
        self.assertAlmostEqual(r["ic_inf"], 0.8041, places=4)
        self.assertAlmostEqual(r["ic_sup"], 0.8639, places=4)

    def test_ignora_none_y_nan(self):
        r = est.intervalo_t([1.0, None, 3.0, math.nan])
        self.assertEqual(r["n"], 2)
        self.assertEqual(r["media"], 2.0)

    def test_casos_degenerados(self):
        self.assertEqual(est.intervalo_t([])["n"], 0)
        self.assertTrue(math.isnan(est.intervalo_t([])["media"]))
        uno = est.intervalo_t([0.7])
        self.assertEqual(uno["media"], 0.7)
        self.assertTrue(math.isnan(uno["ic_inf"]))
        iguales = est.intervalo_t([0.5] * 4)
        self.assertEqual((iguales["ic_inf"], iguales["ic_sup"]), (0.5, 0.5))

    def test_wilson_ejercicio_de_la_guia(self):
        r = est.intervalo_wilson(45, 50)
        self.assertAlmostEqual(r["media"], 0.9)
        self.assertAlmostEqual(r["ic_inf"], 0.7864, places=4)
        self.assertAlmostEqual(r["ic_sup"], 0.9565, places=4)

    def test_wilson_en_los_extremos(self):
        todo = est.intervalo_wilson(20, 20)
        self.assertEqual(todo["ic_sup"], 1.0)
        self.assertLess(todo["ic_inf"], 1.0)  # a diferencia de Wald, no colapsa a ancho 0
        nada = est.intervalo_wilson(0, 20)
        self.assertEqual(nada["ic_inf"], 0.0)
        self.assertGreater(nada["ic_sup"], 0.0)
        self.assertEqual(est.intervalo_wilson(0, 0)["n"], 0)
        with self.assertRaises(ValueError):
            est.intervalo_wilson(5, 4)

    def test_cuantil_normal(self):
        self.assertAlmostEqual(est._cuantil_normal(0.975), 1.959964, places=5)
        self.assertAlmostEqual(est._cuantil_normal(0.5), 0.0, places=9)


class TestResumir(unittest.TestCase):
    def test_formato_largo_y_orden_de_grupos(self):
        filas = [{"modelo": m, "semilla": s, "exactitud": str(0.5 + 0.1 * s), "ok": s % 2 == 0}
                 for m in ("rl", "nb") for s in range(3)]
        res = est.resumir(filas, ["modelo"], ["exactitud", "ok"])
        self.assertEqual([(f["modelo"], f["metrica"]) for f in res],
                         [("rl", "exactitud"), ("rl", "ok"), ("nb", "exactitud"), ("nb", "ok")])
        self.assertAlmostEqual(res[0]["media"], 0.6)
        self.assertAlmostEqual(res[1]["media"], 2 / 3)  # True/False cuentan como 1/0

    def test_columnas_reservadas(self):
        with self.assertRaises(ValueError):
            est.resumir([{"n": 4, "t": 1.0}], ["n"], ["t"])

    def test_a_numero(self):
        self.assertEqual([est._a_numero(v) for v in ("0.5", 2, True, "False", "", None, "nan", "abc")][:6],
                         [0.5, 2.0, 1.0, 0.0, None, None])
        self.assertTrue(math.isnan(est._a_numero("nan")))
        self.assertIsNone(est._a_numero("abc"))


if __name__ == "__main__":
    unittest.main()
