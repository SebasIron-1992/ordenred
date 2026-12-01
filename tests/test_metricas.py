"""Pruebas de experimentos/metricas.py (comparación de un Resultado con el oro, E1). Dueño: rol 7."""
import copy
import importlib.util
import sys
import unittest

from tests import FIXTURES, RAIZ
from ordenred.arbol import a_corchetes, desde_corchetes
from ordenred.corpus import cargar_jsonl
from ordenred.pipeline import Resultado
from ordenred.semantica import FormaLogica

sys.path.insert(0, str(RAIZ / "experimentos"))
_spec = importlib.util.spec_from_file_location("metricas", RAIZ / "experimentos" / "metricas.py")
metricas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(metricas)

MINI = cargar_jsonl(FIXTURES / "mini_corpus.jsonl")


def resultado_de_oro(r: dict) -> Resultado:
    """El Resultado que daría un pipeline perfecto para el registro r."""
    return Resultado(
        texto=r["orden"],
        intencion=r["intencion"],
        arboles=[desde_corchetes(r["arbol"])] if r.get("arbol") else [],
        formas_logicas=[FormaLogica.desde_dict(d) for d in r["formas_logicas"]],
        iptables=list(r["iptables"]),
        acl=list(r["acl"]),
        tiempos_ms={"cyk": 1.5, "total": 2.0},
    )


class TestComparar(unittest.TestCase):
    def test_serializacion_de_arbol_estable(self):
        for r in MINI:
            self.assertEqual(a_corchetes(desde_corchetes(r["arbol"])), r["arbol"])

    def test_pipeline_perfecto(self):
        for r in MINI:
            with self.subTest(id=r["id"]):
                m = metricas.comparar(resultado_de_oro(r), r)
                for nivel in ("intencion_ok", "arbol_ok", "formas_logicas_ok", "iptables_ok", "acl_ok"):
                    self.assertIs(m[nivel], True, nivel)
                self.assertFalse(m["sin_analisis"])
                self.assertEqual(m["n_arboles"], 1)
                self.assertEqual(m["tiempo_ms"], 3.5)

    def test_cada_nivel_falla_por_separado(self):
        r = MINI[0]
        casos = {
            "intencion_ok": lambda res: setattr(res, "intencion", "LISTAR" if r["intencion"] != "LISTAR" else "BLOQUEAR"),
            "iptables_ok": lambda res: res.iptables.append("iptables -A INPUT -j ACCEPT"),
            "acl_ok": lambda res: setattr(res, "acl", list(reversed(res.acl)) + ["access-list 101 permit ip any any"]),
            "formas_logicas_ok": lambda res: setattr(res, "formas_logicas", res.formas_logicas[:-1]),
        }
        for nivel, dañar in casos.items():
            with self.subTest(nivel=nivel):
                res = resultado_de_oro(r)
                dañar(res)
                m = metricas.comparar(res, r)
                self.assertIs(m[nivel], False)
                otros = {"intencion_ok", "iptables_ok", "acl_ok", "formas_logicas_ok"} - {nivel}
                self.assertTrue(all(m[o] for o in otros))

    def test_arbol_distinto(self):
        r = next(x for x in MINI if x.get("ambigua")) if any(x.get("ambigua") for x in MINI) else MINI[0]
        otro = next(x for x in MINI if x["arbol"] != r["arbol"])
        res = resultado_de_oro(r)
        res.arboles = [desde_corchetes(otro["arbol"])]
        self.assertIs(metricas.comparar(res, r)["arbol_ok"], False)

    def test_formas_logicas_sin_orden_y_con_valores_por_omision(self):
        r = copy.deepcopy(MINI[0])
        r["formas_logicas"] = [{"accion": "BLOQUEAR", "protocolo": "tcp", "puerto_destino": [22, 22]},
                               {"accion": "BLOQUEAR"}]
        res = resultado_de_oro(r)
        res.formas_logicas = [FormaLogica("BLOQUEAR", protocolo="any"),
                              FormaLogica("BLOQUEAR", protocolo="tcp", puerto_destino=(22, 22))]
        self.assertIs(metricas.comparar(res, r)["formas_logicas_ok"], True)

    def test_sin_arbol_de_oro_y_sin_analisis(self):
        r = copy.deepcopy(MINI[0])
        r["arbol"] = None
        res = resultado_de_oro(MINI[0])
        res.arboles = []
        m = metricas.comparar(res, r)
        self.assertIsNone(m["arbol_ok"])
        self.assertTrue(m["sin_analisis"])
        self.assertIsNone(metricas.comparar(Resultado(texto="x"), r)["tiempo_ms"])

    def test_sin_analisis_con_arbol_de_oro(self):
        res = resultado_de_oro(MINI[0])
        res.arboles = []
        self.assertIs(metricas.comparar(res, MINI[0])["arbol_ok"], False)


if __name__ == "__main__":
    unittest.main()
