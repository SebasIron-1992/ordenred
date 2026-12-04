"""Inyección de errores tipográficos controlados (para el corrector y E2). Dueño: rol 5.

Operaciones de canal ruidoso (AIMA §24.1.4, p. 881): sustitución por tecla vecina
(teclado QWERTY español), omisión, inserción y transposición. No altera IP, CIDR,
números, rangos de puertos ni interfaces de red.
"""
from __future__ import annotations

import random
import re

from ordenred.tokenizador import normalizar, tokenizar

# Vecinos en distribución de teclado QWERTY español (incluyendo «ñ»).
VECINOS_QWERTY: dict[str, str] = {
    "q": "wa",
    "w": "qesa",
    "e": "wrds",
    "r": "etfd",
    "t": "rygf",
    "y": "tuhg",
    "u": "yijh",
    "i": "uokj",
    "o": "iplk",
    "p": "oñl",
    "a": "qwsz",
    "s": "awedxz",
    "d": "serfcx",
    "f": "drtgvc",
    "g": "ftyhbv",
    "h": "gyujnb",
    "j": "huikmn",
    "k": "jiolm",
    "l": "kopñ",
    "ñ": "pl",
    "z": "asx",
    "x": "zsdc",
    "c": "xdfv",
    "v": "cfgb",
    "b": "vghn",
    "n": "bhjm",
    "m": "njk",
}

_RE_PIEZAS = re.compile(r"(\s+)")
_RE_BORDES = re.compile(r"^([^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]*)([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)([^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]*)$")
_TIPOS_PROTEGIDOS = frozenset({"IP", "CIDR", "NUM", "RANGO", "IFAZ"})


def _tecla_vecina(ch: str, rng: random.Random) -> str:
    """Devuelve una tecla vecina en QWERTY español conservando mayúscula si aplica."""
    base = normalizar(ch)
    candidatos = VECINOS_QWERTY.get(base, "aeiou")
    elegida = rng.choice(candidatos)
    return elegida.upper() if ch.isupper() else elegida


def _es_protegido(pieza: str) -> bool:
    """True si la pieza contiene alguna entidad de red que no debe alterarse."""
    toks = tokenizar(pieza)
    if not toks:
        return True
    return any(t.tipo in _TIPOS_PROTEGIDOS for t in toks)


def _alterar_palabra(palabra: str, tasa: float, rng: random.Random) -> str:
    """Aplica errores tipográficos a una palabra alfabética con probabilidad `tasa` por carácter."""
    chars = list(palabra)
    resultado: list[str] = []
    i = 0
    while i < len(chars):
        if rng.random() >= tasa:
            resultado.append(chars[i])
            i += 1
            continue

        ops = ["sustitucion", "insercion"]
        if len(chars) > 1 and (len(resultado) + (len(chars) - i - 1)) >= 1:
            ops.append("omision")
        if i + 1 < len(chars) and chars[i].lower() != chars[i + 1].lower():
            ops.append("transposicion")

        op = rng.choice(ops)
        if op == "sustitucion":
            resultado.append(_tecla_vecina(chars[i], rng))
            i += 1
        elif op == "omision":
            i += 1
        elif op == "insercion":
            vecina = _tecla_vecina(chars[i], rng)
            if rng.random() < 0.5:
                resultado.append(vecina)
                resultado.append(chars[i])
            else:
                resultado.append(chars[i])
                resultado.append(vecina)
            i += 1
        else:  # transposicion
            resultado.append(chars[i + 1])
            resultado.append(chars[i])
            i += 2

    return "".join(resultado)


def agregar_ruido(texto: str, tasa: float, rng: random.Random) -> str:
    """Altera aproximadamente `tasa` de los caracteres alterables (0.0 ≤ tasa ≤ 1.0).

    No modifica direcciones IP, bloques CIDR, números, rangos de puertos ni interfaces.
    Es completamente reproducible para una misma semilla de `rng`.
    """
    if not isinstance(texto, str):
        raise TypeError(f"texto debe ser str, no {type(texto).__name__}")
    if not (0.0 <= tasa <= 1.0):
        raise ValueError(f"tasa debe estar en [0.0, 1.0], se recibió {tasa!r}")
    if tasa == 0.0 or not texto:
        return texto

    salida: list[str] = []
    for pieza in _RE_PIEZAS.split(texto):
        if not pieza or pieza.isspace() or _es_protegido(pieza):
            salida.append(pieza)
            continue
        m = _RE_BORDES.match(pieza)
        if m is None:
            salida.append(pieza)
            continue
        prefijo, palabra, sufijo = m.groups()
        salida.append(f"{prefijo}{_alterar_palabra(palabra, tasa, rng)}{sufijo}")

    return "".join(salida)
