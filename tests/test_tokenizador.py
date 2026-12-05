"""Pruebas unitarias para M1 · Tokenizador (contrato C1). Dueño: rol 5."""
from __future__ import annotations

import unittest

from ordenred.corpus import cargar_jsonl
from ordenred.tokenizador import Token, normalizar, tokenizar
from tests import FIXTURES


class TestTokenizadorBasico(unittest.TestCase):
    def test_vacio_y_espacios(self):
        self.assertEqual(tokenizar(""), [])
        self.assertEqual(tokenizar("   \t\n  "), [])
        self.assertEqual(tokenizar("..., ¡! ¿?"), [])

    def test_error_tipo_entrada(self):
        with self.assertRaises(TypeError):
            tokenizar(None)  # type: ignore[arg-type]

    def test_normalizacion_tildes_mayusculas_y_enie(self):
        self.assertEqual(normalizar("Bloqueá Tráfico Administración"), "bloquea trafico administracion")
        self.assertEqual(normalizar("Señal PINGÜINO"), "señal pinguino")

        toks = tokenizar("¡Bloqueá el tráfico de Administración!")
        self.assertEqual([t.forma for t in toks], ["bloquea", "el", "trafico", "de", "administracion"])
        self.assertEqual(toks[0].texto, "Bloqueá")
        self.assertTrue(all(t.tipo == "PALABRA" for t in toks))

    def test_contracciones_al_y_del(self):
        toks = tokenizar("Bloquea el acceso al servidor del laboratorio")
        self.assertEqual(
            [t.forma for t in toks],
            ["bloquea", "el", "acceso", "a", "el", "servidor", "de", "el", "laboratorio"],
        )
        self.assertTrue(all(t.tipo == "PALABRA" for t in toks))

        toks_mayus = tokenizar("Al servidor Del piso")
        self.assertEqual([t.texto for t in toks_mayus], ["A", "el", "servidor", "De", "el", "piso"])
        self.assertEqual([t.forma for t in toks_mayus], ["a", "el", "servidor", "de", "el", "piso"])


class TestEntidadesDeRed(unittest.TestCase):
    def test_ip_valida_e_invalida(self):
        toks = tokenizar("permite desde 10.0.0.5 hacia 192.168.1.255.")
        self.assertEqual(toks[2], Token("10.0.0.5", "10.0.0.5", "IP"))
        self.assertEqual(toks[2].terminal, "<IP>")
        self.assertEqual(toks[4], Token("192.168.1.255", "192.168.1.255", "IP"))

        # Casos borde inválidos: no deben clasificarse como IP
        for malo in ("10.0.0.256", "999.1.1.1", "10.0.0", "10.0.0.1.2", "01.0.0.1"):
            with self.subTest(malo=malo):
                t = tokenizar(malo)[0]
                self.assertEqual(t.tipo, "PALABRA")

    def test_cidr_valido_e_invalido(self):
        for valido in ("10.0.0.0/8", "192.168.50.0/24", "0.0.0.0/0", "172.16.0.1/32"):
            with self.subTest(valido=valido):
                t = tokenizar(valido)[0]
                self.assertEqual(t.tipo, "CIDR")
                self.assertEqual(t.terminal, "<CIDR>")

        # Casos borde inválidos: /33, octeto 256, prefijo negativo
        for malo in ("10.0.0.0/33", "10.0.0.256/24", "10.0.0.0/", "10.0.0.0/99"):
            with self.subTest(malo=malo):
                t = tokenizar(malo)[0]
                self.assertEqual(t.tipo, "PALABRA")

    def test_rango_puertos(self):
        for valido in ("1000-2000", "1000:2000", "80-443", "22-22", "1:65535"):
            with self.subTest(valido=valido):
                t = tokenizar(valido)[0]
                self.assertEqual(t.tipo, "RANGO")
                self.assertEqual(t.terminal, "<RANGO>")

        # Invertido o fuera de rango de puertos (> 65535)
        for malo in ("2000-1000", "1-70000"):
            with self.subTest(malo=malo):
                t = tokenizar(malo)[0]
                self.assertEqual(t.tipo, "PALABRA")

    def test_interfaces_linux_y_cisco(self):
        for ifaz in ("eth0", "eth0.100", "wlan1", "enp3s0", "ens33", "tun0", "br0", "Gi0/1", "Fa0/0", "GigabitEthernet0/1"):
            with self.subTest(ifaz=ifaz):
                t = tokenizar(f"bloquea en {ifaz}")[-1]
                self.assertEqual(t.tipo, "IFAZ")
                self.assertEqual(t.texto, ifaz)
                self.assertEqual(t.terminal, "<IFAZ>")

        # La palabra española «lo» no debe confundirse con interfaz loopback
        t_lo = tokenizar("bloquea lo que venga")[1]
        self.assertEqual(t_lo.tipo, "PALABRA")

    def test_numeros(self):
        toks = tokenizar("por el puerto 22 y 443")
        self.assertEqual(toks[3], Token("22", "22", "NUM"))
        self.assertEqual(toks[3].terminal, "<NUM>")
        self.assertEqual(toks[5], Token("443", "443", "NUM"))


class TestCoherenciaConFixtures(unittest.TestCase):
    def test_mini_corpus_coincide_exactamente(self):
        corpus = cargar_jsonl(FIXTURES / "mini_corpus.jsonl")
        for r in corpus:
            with self.subTest(id=r["id"]):
                toks = tokenizar(r["orden"])
                self.assertEqual([t.forma for t in toks], r["tokens"])

    def test_puntuacion_intermedia(self):
        toks = tokenizar("permite http,ssh desde 10.0.0.0/8;")
        self.assertEqual([t.forma for t in toks], ["permite", "http", "ssh", "desde", "10.0.0.0/8"])
        self.assertEqual(toks[-1].tipo, "CIDR")


if __name__ == "__main__":
    unittest.main()
