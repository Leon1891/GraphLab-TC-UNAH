"""Pruebas de las correcciones y mejoras (DFS, cobertura, reducción)."""

import pytest

from algoritmos.bfs import bfs
from algoritmos.dfs import dfs
from algoritmos.benchmark import experimento, generar_grafo_aleatorio
from algoritmos.vertex_cover import (
    aristas_sin_cubrir,
    conjunto_independiente_complementario,
    es_conjunto_independiente,
    resolver_vertex_cover,
    resolver_vertex_cover_ramificacion,
)
from utilidades.autopruebas import EJEMPLO, ejecutar_pruebas


def test_ruta_pertenece_al_arbol_dfs():
    g = {"vertices": ["A", "B", "C"],
         "aristas": [["A", "B"], ["A", "C"], ["B", "C"]]}
    assert dfs(g, "A", "C")["ruta"] == ["A", "B", "C"]


def test_dfs_no_garantiza_ruta_mas_corta_pero_bfs_si():
    g = {"vertices": ["A", "B", "C"],
         "aristas": [["A", "B"], ["A", "C"], ["B", "C"]]}
    assert bfs(g, "A", "C")["ruta"] == ["A", "C"]
    assert dfs(g, "A", "C")["ruta"] == ["A", "B", "C"]


def test_sin_registrar_pasos():
    assert bfs(EJEMPLO, "A", "E", registrar_pasos=False)["pasos"] == []
    assert dfs(EJEMPLO, "A", "E", registrar_pasos=False)["pasos"] == []


def test_aristas_sin_cubrir():
    g = {"vertices": ["A", "B", "C"], "aristas": [["A", "B"], ["B", "C"]]}
    assert aristas_sin_cubrir(g, ["A"]) == [("B", "C")]


@pytest.mark.parametrize("k", range(0, 5))
def test_ramificacion_coincide_con_fuerza_bruta(k):
    assert (resolver_vertex_cover_ramificacion(EJEMPLO, k)["existe"]
            == resolver_vertex_cover(EJEMPLO, k)["existe"])


def test_complemento_de_cobertura_es_independiente():
    s = resolver_vertex_cover(EJEMPLO, 3)["cobertura"]
    ind = conjunto_independiente_complementario(EJEMPLO, s)
    assert es_conjunto_independiente(EJEMPLO, ind)
    assert len(s) + len(ind) == len(EJEMPLO["vertices"])


def test_complemento_de_no_cobertura_falla():
    with pytest.raises(ValueError):
        conjunto_independiente_complementario(EJEMPLO, ["A"])


def test_benchmark_reproducible():
    assert generar_grafo_aleatorio(50) == generar_grafo_aleatorio(50)
    filas = experimento((30, 60))
    assert [f["V"] for f in filas] == [30, 60]


def test_autopruebas_todas_aprobadas():
    assert all(r["Resultado"] == "✓" for r in ejecutar_pruebas())