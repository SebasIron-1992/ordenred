"""Estadística de los experimentos: media, desviación e intervalos de confianza del 95 %. Dueño: rol 7.

Solo stdlib (`math`). La stdlib no trae la t de Student, así que su función de distribución se calcula con
la beta incompleta regularizada (fracción continua de Lentz) y el cuantil se obtiene por bisección.

- `intervalo_t`: para la media de una métrica sobre varias semillas (≥ 5 por escenario).
  IC = x̄ ± t_{1−α/2, n−1} · s / √n.
- `intervalo_wilson`: para una proporción (aciertos / órdenes) cuando el escenario es determinista y no
  tiene sentido repetirlo con semillas (E1).
- `resumir`: agrupa filas por factores y resume cada métrica en formato largo (una fila por métrica).
"""
from __future__ import annotations

import math
from collections.abc import Iterable

_EPS = 3e-16
_MIN = 1e-300


def _fraccion_continua_beta(a: float, b: float, x: float) -> float:
    """Fracción continua de la beta incompleta (método de Lentz modificado)."""
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > _MIN else _MIN)
    h = d
    for m in range(1, 500):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)), -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > _MIN else _MIN)
            c = 1.0 + aa / c
            c = c if abs(c) > _MIN else _MIN
            delta = d * c
            h *= delta
        if abs(delta - 1.0) < _EPS:
            break
    return h


def beta_incompleta(a: float, b: float, x: float) -> float:
    """I_x(a, b), beta incompleta regularizada, para a, b > 0 y 0 ≤ x ≤ 1."""
    if not (a > 0 and b > 0):
        raise ValueError("a y b deben ser > 0")
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _fraccion_continua_beta(a, b, x) / a
    return 1.0 - bt * _fraccion_continua_beta(b, a, 1.0 - x) / b


def t_cdf(t: float, gl: float) -> float:
    """P(T ≤ t) para T ~ t de Student con `gl` grados de libertad."""
    if gl <= 0:
        raise ValueError("los grados de libertad deben ser > 0")
    cola = 0.5 * beta_incompleta(gl / 2.0, 0.5, gl / (gl + t * t))
    return 1.0 - cola if t >= 0 else cola


def t_critico(gl: float, confianza: float = 0.95) -> float:
    """t_{(1+confianza)/2, gl}: el cuantil bilateral de la t de Student (bisección sobre `t_cdf`)."""
    if not (0 < confianza < 1):
        raise ValueError("la confianza debe estar en (0, 1)")
    p = (1.0 + confianza) / 2.0
    bajo, alto = 0.0, 1.0
    while t_cdf(alto, gl) < p:
        alto *= 2.0
    for _ in range(200):
        medio = (bajo + alto) / 2.0
        if t_cdf(medio, gl) < p:
            bajo = medio
        else:
            alto = medio
    return (bajo + alto) / 2.0


def _validos(valores: Iterable[float | None]) -> list[float]:
    return [float(v) for v in valores if v is not None and not (isinstance(v, float) and math.isnan(v))]


def intervalo_t(valores: Iterable[float | None], confianza: float = 0.95) -> dict:
    """Media, desviación muestral e IC de la media. Ignora None y nan (cuenta solo los válidos).

    Con un solo valor el IC queda en nan; si todos los valores son iguales, el IC tiene ancho 0.
    """
    xs = _validos(valores)
    n = len(xs)
    if n == 0:
        return {"n": 0, "media": math.nan, "desv": math.nan, "ic_inf": math.nan, "ic_sup": math.nan}
    media = math.fsum(xs) / n
    if n == 1:
        return {"n": 1, "media": media, "desv": math.nan, "ic_inf": math.nan, "ic_sup": math.nan}
    desv = math.sqrt(math.fsum((x - media) ** 2 for x in xs) / (n - 1))
    semi = t_critico(n - 1, confianza) * desv / math.sqrt(n)
    return {"n": n, "media": media, "desv": desv, "ic_inf": media - semi, "ic_sup": media + semi}


def intervalo_wilson(aciertos: int, n: int, confianza: float = 0.95) -> dict:
    """Proporción e intervalo de Wilson (se comporta bien cerca de 0 y de 1, a diferencia del de Wald)."""
    if n <= 0:
        return {"n": 0, "media": math.nan, "desv": math.nan, "ic_inf": math.nan, "ic_sup": math.nan}
    if not (0 <= aciertos <= n):
        raise ValueError("los aciertos deben estar entre 0 y n")
    z = _cuantil_normal((1.0 + confianza) / 2.0)
    p = aciertos / n
    den = 1.0 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    semi = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    # En los extremos el límite es exactamente 0 o 1; la resta en coma flotante deja residuos de 1e-17
    inf = 0.0 if aciertos == 0 else max(0.0, centro - semi)
    sup = 1.0 if aciertos == n else min(1.0, centro + semi)
    return {"n": n, "media": p, "desv": math.sqrt(p * (1 - p)), "ic_inf": inf, "ic_sup": sup}


def _cuantil_normal(p: float) -> float:
    """Cuantil de la normal estándar por bisección sobre la función de distribución (math.erf)."""
    bajo, alto = -40.0, 40.0
    for _ in range(200):
        medio = (bajo + alto) / 2.0
        if 0.5 * (1.0 + math.erf(medio / math.sqrt(2.0))) < p:
            bajo = medio
        else:
            alto = medio
    return (bajo + alto) / 2.0


RESERVADAS = frozenset({"metrica", "n", "media", "desv", "ic_inf", "ic_sup"})


def resumir(filas: list[dict], por: list[str], metricas: list[str], confianza: float = 0.95) -> list[dict]:
    """Agrupa `filas` por las columnas `por` y resume cada métrica con `intervalo_t`.

    Devuelve una fila por (grupo, métrica): las columnas de `por`, "metrica", "n", "media", "desv",
    "ic_inf" e "ic_sup". Los grupos salen en el orden en que aparecen por primera vez.
    """
    choques = set(por) & RESERVADAS
    if choques:
        raise ValueError(f"las columnas de grupo {sorted(choques)} chocan con las del resumen; renómbrelas")
    grupos: dict[tuple, list[dict]] = {}
    for f in filas:
        grupos.setdefault(tuple(f.get(c) for c in por), []).append(f)
    salida = []
    for clave, miembros in grupos.items():
        for m in metricas:
            valores = [_a_numero(f.get(m)) for f in miembros]
            salida.append({**dict(zip(por, clave)), "metrica": m, **intervalo_t(valores, confianza)})
    return salida


def _a_numero(v) -> float | None:
    """Convierte lo que venga de un CSV o de una fila ("0.5", 1, True, "", None) a float o None."""
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, str) and v.strip().lower() in ("true", "false"):
        return 1.0 if v.strip().lower() == "true" else 0.0
    try:
        return float(v)
    except (TypeError, ValueError):
        return None
