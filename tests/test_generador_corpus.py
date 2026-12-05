"""Pruebas unitarias para datos/generador_corpus.py (división reproducible 70/15/15). Dueño: rol 5."""
from __future__ import annotations

import unittest

from datos.generador_corpus import dividir


class TestDividirCorpus(unittest.TestCase):
    def test_vacio(self):
        self.assertEqual(dividir([]), ([], [], []))

    def test_proporciones_estratificadas_y_sin_fugas(self):
        registros = [
            {"id": f"r-{i:04d}", "intencion": "BLOQUEAR" if i < 100 else "PERMITIR"}
            for i in range(200)
        ]
        copia = list(registros)
        train, dev, test = dividir(registros, semilla=2026)

        # No muta entrada
        self.assertEqual(registros, copia)
        # Conserva todos los elementos sin duplicados
        ids_train = {r["id"] for r in train}
        ids_dev = {r["id"] for r in dev}
        ids_test = {r["id"] for r in test}
        self.assertEqual(len(train), 140)
        self.assertEqual(len(dev), 30)
        self.assertEqual(len(test), 30)
        self.assertFalse(ids_train & ids_dev)
        self.assertFalse(ids_train & ids_test)
        self.assertFalse(ids_dev & ids_test)
        self.assertEqual(len(ids_train | ids_dev | ids_test), 200)

        # Estratificación exacta (70/15/15 por intención)
        for intencion in ("BLOQUEAR", "PERMITIR"):
            self.assertEqual(sum(r["intencion"] == intencion for r in train), 70)
            self.assertEqual(sum(r["intencion"] == intencion for r in dev), 15)
            self.assertEqual(sum(r["intencion"] == intencion for r in test), 15)

    def test_reproducible_con_semilla(self):
        registros = [{"id": f"r-{i}", "intencion": "BLOQUEAR"} for i in range(50)]
        a = dividir(registros, semilla=2026)
        b = dividir(registros, semilla=2026)
        c = dividir(registros, semilla=999)
        self.assertEqual(a, b)
        self.assertNotEqual([r["id"] for r in a[0]], [r["id"] for r in c[0]])


if __name__ == "__main__":
    unittest.main()
