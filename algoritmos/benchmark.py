"""Medición reproducible de BFS y DFS por tamaño de grafo."""

import random
import statistics
import time

from algoritmos.bfs import bfs
from algoritmos.dfs import dfs


def generar_grafo_aleatorio(n, factor=3, semilla=7):
    """Grafo dirigido con n vértices y ~factor*n aristas, más un vértice
    aislado 'meta' para forzar el recorrido completo."""

    rng = random.Random(semilla)
    vertices = [f"v{i}" for i in range(n)]
    objetivo = min(factor * n, n * (n - 1))
    aristas = set()

    while len(aristas) < objetivo:
        a, b = rng.sample(vertices, 2)
        aristas.add((a, b))

    return {
        "vertices": vertices + ["meta"],
        "aristas": [list(e) for e in sorted(aristas)],
    }


def medir(algoritmo, grafo, repeticiones=15):
    """Mediana del tiempo en milisegundos, sin registrar pasos."""

    tiempos = []

    for _ in range(repeticiones):
        t0 = time.perf_counter()
        algoritmo(grafo, "v0", "meta", registrar_pasos=False)
        tiempos.append((time.perf_counter() - t0) * 1000)

    return statistics.median(tiempos)


def experimento(tamanios=(200, 400, 800, 1600, 3200)):
    """Devuelve una fila por tamaño con el tiempo de BFS y DFS."""

    filas = []

    for n in tamanios:
        grafo = generar_grafo_aleatorio(n)
        e = len(grafo["aristas"])

        filas.append({
            "V": n,
            "E": e,
            "V+E": n + e,
            "BFS (ms)": round(medir(bfs, grafo), 4),
            "DFS (ms)": round(medir(dfs, grafo), 4),
        })

    return filas