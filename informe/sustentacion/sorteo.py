"""Sorteo reproducible de ejercicios para los simulacros de sustentación. Dueño: rol 7.

    python3 informe/sustentacion/sorteo.py --semilla 20261205 --por-persona 1

A cada integrante le tocan ejercicios que **no** preparó él mismo, sin repetir dentro de la misma persona
y repartiendo los ejercicios lo más parejo posible entre el grupo.
"""
from __future__ import annotations

import argparse
import random

INTEGRANTES = {
    1: "Sergio Nicolas Siabatto Cleves",
    2: "Jose Sebastian Alarcon Bravo",
    3: "Juan Sebastián Umaña Camacho",
    4: "Mateo Herrera Muñoz",
    5: "Alejandro Argüello Muñoz",
    6: "Edwin Felipe Pinilla Peralta",
    7: "Angel Humberto Olivera Pinzón",
}

# (número, ejercicio, rol que lo prepara), igual que la tabla de README.md
EJERCICIOS = [
    (1, "Tokenizar una orden y marcar <UNK>", 5),
    (2, "Bigramas + Laplace + interpolación", 3),
    (3, "Corrección por canal ruidoso", 3),
    (4, "Naive Bayes con tabla de conteos", 4),
    (5, "Tabla de Viterbi 3 × 3", 4),
    (6, "Tabla CYK de 4 palabras", 1),
    (7, "Dos árboles de una orden ambigua", 1),
    (8, "Árbol → forma lógica → iptables y ACL", 2),
    (9, "Diagrama de componentes y secuencia", 6),
    (10, "Intervalos de confianza y explicar una figura", 7),
]


def sortear(semilla: int, por_persona: int) -> dict[int, list[tuple[int, str, int]]]:
    rng = random.Random(semilla)
    usos = {e[0]: 0 for e in EJERCICIOS}
    asignacion = {}
    roles = list(INTEGRANTES)
    rng.shuffle(roles)  # el orden de turno también es aleatorio, para no favorecer a nadie en los empates
    for rol in roles:
        candidatos = [e for e in EJERCICIOS if e[2] != rol]
        elegidos = []
        for _ in range(por_persona):
            libres = [e for e in candidatos if e not in elegidos]
            menos_usado = min(usos[e[0]] for e in libres)
            e = rng.choice([e for e in libres if usos[e[0]] == menos_usado])
            elegidos.append(e)
            usos[e[0]] += 1
        asignacion[rol] = elegidos
    return dict(sorted(asignacion.items()))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--semilla", type=int, required=True, help="anúnciela antes de correr el sorteo")
    p.add_argument("--por-persona", type=int, default=1)
    a = p.parse_args()
    for rol, ejercicios in sortear(a.semilla, a.por_persona).items():
        lista = "; ".join(f"#{n} {nombre} (prepara rol {r})" for n, nombre, r in ejercicios)
        print(f"Rol {rol} · {INTEGRANTES[rol]}: {lista}")


if __name__ == "__main__":
    main()
