"""Casos de prueba que la pantalla 'Pruebas' ejecuta en vivo."""

from algoritmos.bfs import bfs
from algoritmos.dfs import dfs
from algoritmos.vertex_cover import (
    aristas_sin_cubrir,
    conjunto_independiente_complementario,
    es_conjunto_independiente,
    resolver_vertex_cover,
    resolver_vertex_cover_ramificacion,
    verificar_cobertura,
)


def _g(vertices, aristas):
    """Atajo: _g('ABC', 'A-B B-C') -> grafo con esas aristas."""
    return {
        "vertices": list(vertices),
        "aristas": [x.split("-") for x in aristas.split()],
    }


EJEMPLO = _g("ABCDE", "A-B A-D B-C C-E D-E")
TRIANGULO = _g("ABC", "A-B B-C A-C")
ESTRELLA = _g("ABCD", "A-B A-C A-D")


def _ruta(algoritmo, grafo, origen, destino):
    return "".join(algoritmo(grafo, origen, destino)["ruta"])


def _reduccion_ok():
    cobertura = resolver_vertex_cover(EJEMPLO, 3)["cobertura"]
    independiente = conjunto_independiente_complementario(EJEMPLO, cobertura)
    return es_conjunto_independiente(EJEMPLO, independiente)


CASOS = [
    ("BFS: ruta A→E",
     lambda: _ruta(bfs, EJEMPLO, "A", "E"), "ADE"),
    ("DFS: ruta A→E",
     lambda: _ruta(dfs, EJEMPLO, "A", "E"), "ABCE"),
    ("DFS sigue el árbol de DFS (corrección)",
     lambda: _ruta(dfs, _g("ABC", "A-B A-C B-C"), "A", "C"), "ABC"),
    ("BFS da la ruta más corta",
     lambda: _ruta(bfs, _g("ABC", "A-B A-C B-C"), "A", "C"), "AC"),
    ("Sin ruta: la dirección importa",
     lambda: bfs(_g("AB", "A-B"), "B", "A")["alcanzable"], False),
    ("Origen igual a destino",
     lambda: _ruta(dfs, EJEMPLO, "C", "C"), "C"),
    ("Grafo con ciclo: termina",
     lambda: _ruta(dfs, _g("ABC", "A-B B-A B-C"), "A", "C"), "ABC"),
    ("Cobertura: triángulo, K=1, no existe",
     lambda: resolver_vertex_cover(TRIANGULO, 1)["existe"], False),
    ("Cobertura: triángulo, K=2, tamaño",
     lambda: len(resolver_vertex_cover(TRIANGULO, 2)["cobertura"]), 2),
    ("Cobertura: estrella, K=1, centro",
     lambda: "".join(resolver_vertex_cover(ESTRELLA, 1)["cobertura"]), "A"),
    ("Cobertura: sin aristas, K=0",
     lambda: len(resolver_vertex_cover(_g("AB", ""), 0)["cobertura"]), 0),
    ("Verificador: arista sin cubrir",
     lambda: ",".join(
         "".join(e) for e in aristas_sin_cubrir(_g("ABC", "A-B B-C"), ["A"])
     ), "BC"),
    ("Verificador: rechaza K excedido",
     lambda: verificar_cobertura(TRIANGULO, ["A", "B", "C"], 2), False),
    ("Ramificación coincide con fuerza bruta",
     lambda: all(
         resolver_vertex_cover_ramificacion(EJEMPLO, k)["existe"]
         == resolver_vertex_cover(EJEMPLO, k)["existe"]
         for k in range(5)
     ), True),
    ("Reducción: V∖S es independiente", _reduccion_ok, True),
]


def ejecutar_pruebas():
    """Ejecuta todos los casos. Devuelve una lista de diccionarios."""

    resultados = []

    for nombre, funcion, esperado in CASOS:
        try:
            obtenido = funcion()
        except Exception as exc:  # una prueba fallida no debe romper la app
            obtenido = f"error: {exc}"

        resultados.append({
            "Caso": nombre,
            "Esperado": str(esperado),
            "Obtenido": str(obtenido),
            "Resultado": "✓" if obtenido == esperado else "✗",
        })

    return resultados