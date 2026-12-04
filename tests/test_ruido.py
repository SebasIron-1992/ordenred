"""Pruebas unitarias para datos/ruido.py. Dueño: rol 5."""
from __future__ import annotations

import random
import unittest

from datos.ruido import agregar_ruido


class TestRuido(unittest.TestCase):
    def test_validacion_parametros(self):
        rng = random.Random(2026)
        with self.assertRaises(ValueError):
            agregar_ruido("bloquea ssh", -0.1, rng)
        with self.assertRaises(ValueError):
            agregar_ruido("bloquea ssh", 1.1, rng)
        with self.assertRaises(TypeError):
            agregar_ruido(123, 0.1, rng)  # type: ignore[arg-type]

    def test_tasa_cero_no_cambia_nada(self):
        texto = "bloquea el ssh desde 10.0.0.0/8 hacia 192.168.1.10 por el puerto 22 en eth0"
        self.assertEqual(agregar_ruido(texto, 0.0, random.Random(2026)), texto)
        self.assertEqual(agregar_ruido("", 0.5, random.Random(2026)), "")

    def test_reproducible_con_semilla(self):
        texto = "permite el trafico http desde la red de invitados hacia el servidor web"
        a = agregar_ruido(texto, 0.2, random.Random(42))
        b = agregar_ruido(texto, 0.2, random.Random(42))
        self.assertEqual(a, b)
        self.assertNotEqual(a, texto)

    def test_no_altera_entidades_de_red(self):
        texto = "bloquea ssh desde 10.0.0.0/8 hacia 192.168.1.10 puerto 22 rango 1000-2000 en eth0.100 y Gi0/1"
        protegidos = ("10.0.0.0/8", "192.168.1.10", "22", "1000-2000", "eth0.100", "Gi0/1")
        for semilla in range(20):
            ruidoso = agregar_ruido(texto, 1.0, random.Random(semilla))
            for entidad in protegidos:
                with self.subTest(semilla=semilla, entidad=entidad):
                    self.assertIn(entidad, ruidoso)

    def test_mayor_tasa_produce_mas_cambios(self):
        texto = "bloquea el trafico de conexiones hacia el servidor de administracion"
        rng_bajo = random.Random(2026)
        rng_alto = random.Random(2026)
        cambios_bajos = sum(agregar_ruido(texto, 0.05, rng_bajo) != texto for _ in range(100))
        cambios_altos = sum(agregar_ruido(texto, 0.30, rng_alto) != texto for _ in range(100))
        self.assertGreaterEqual(cambios_altos, cambios_bajos)


if __name__ == "__main__":
    unittest.main()
