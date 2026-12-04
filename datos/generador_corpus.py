"""Generador del corpus sintético y del treebank. Dueño: rol 5.

Estrategia (no circular): se muestrea primero una FormaLogica y luego se realiza en texto
construyendo al mismo tiempo el árbol de oro con la gramática. Las reglas de oro salen de
`a_iptables` / `a_acl_cisco` aplicadas a la forma lógica de oro.

Uso previsto:
    PYTHONPATH=src python datos/generador_corpus.py --n 5000 --semilla 2026 --salida datos/
    → datos/train.jsonl (70 %), dev.jsonl (15 %), test.jsonl (15 %)
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import random

from ordenred.corpus import guardar_jsonl, validar_registro


def generar(n: int, semilla: int, ruta_gramatica: str, ruta_objetos: str) -> list[dict]:
    """Devuelve n registros que cumplen C5 (validar con ordenred.corpus.validar_registro)."""
    raise NotImplementedError(
        "Rol 5 · generador de corpus: pendiente de gramatica/reglas.pcfg (rol 1) "
        "y objetos.json + generador_reglas.py (rol 2)"
    )


def dividir(
    registros: list[dict],
    semilla: int = 2026,
) -> tuple[list[dict], list[dict], list[dict]]:
    """Divide `registros` en (train 70 %, dev 15 %, test 15 %) de forma reproducible.

    Estratifica por `intencion` cuando el campo existe para mantener proporciones
    balanceadas en las tres particiones sin mutar la lista de entrada.
    """
    if not isinstance(registros, list):
        raise TypeError(f"registros debe ser list, no {type(registros).__name__}")
    if not registros:
        return [], [], []

    rng = random.Random(semilla)
    grupos: dict[str, list[dict]] = defaultdict(list)
    for r in registros:
        clave = str(r.get("intencion", ""))
        grupos[clave].append(r)

    train: list[dict] = []
    dev: list[dict] = []
    test: list[dict] = []

    for clave in sorted(grupos):
        bloque = list(grupos[clave])
        rng.shuffle(bloque)
        total = len(bloque)
        n_train = int(round(total * 0.70))
        n_dev = int(round(total * 0.15))
        if n_train + n_dev > total:
            n_dev = max(0, total - n_train)
        train.extend(bloque[:n_train])
        dev.extend(bloque[n_train : n_train + n_dev])
        test.extend(bloque[n_train + n_dev :])

    rng.shuffle(train)
    rng.shuffle(dev)
    rng.shuffle(test)
    return train, dev, test


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Genera el corpus sintético de OrdenRed (contrato C5).")
    parser.add_argument("--n", type=int, default=5000, help="Número total de registros a generar.")
    parser.add_argument("--semilla", type=int, default=2026, help="Semilla para reproducibilidad.")
    parser.add_argument(
        "--gramatica",
        default="src/ordenred/gramatica/reglas.pcfg",
        help="Ruta a la gramática PCFG.",
    )
    parser.add_argument(
        "--objetos",
        default="src/ordenred/gramatica/objetos.json",
        help="Ruta a la tabla de objetos de red.",
    )
    parser.add_argument("--salida", default="datos", help="Directorio donde escribir train/dev/test.jsonl.")
    args = parser.parse_args(argv)

    registros = generar(args.n, args.semilla, args.gramatica, args.objetos)
    for r in registros:
        errores = validar_registro(r)
        if errores:
            raise ValueError(f"Registro inválido {r.get('id')!r}: {errores}")

    train, dev, test = dividir(registros, semilla=args.semilla)
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    guardar_jsonl(train, salida / "train.jsonl")
    guardar_jsonl(dev, salida / "dev.jsonl")
    guardar_jsonl(test, salida / "test.jsonl")
    print(f"Generados {len(registros)} registros → train={len(train)}, dev={len(dev)}, test={len(test)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
