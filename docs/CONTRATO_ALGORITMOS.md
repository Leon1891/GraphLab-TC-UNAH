# Contrato de integración entre algoritmos e interfaz

Este documento define cómo se comunican la parte de algoritmos (`algoritmos/`, `core/`)
con la interfaz (`interfaz/`, `utilidades/`). Mientras ambos respeten este contrato,
cada parte puede modificarse sin romper a la otra.

## Representación común

El grafo dirigido es un diccionario sin pesos:

```python
{
    "vertices": ["A", "B", "C"],
    "aristas": [["A", "B"], ["B", "C"]]
}
```

Los algoritmos no modifican los datos de entrada. El editor exporta e importa JSON con esta forma.

## Recorridos: BFS y DFS

```python
# algoritmos/bfs.py
bfs(grafo: dict, origen: str, destino: str, registrar_pasos: bool = True) -> dict

# algoritmos/dfs.py
dfs(grafo: dict, origen: str, destino: str, registrar_pasos: bool = True) -> dict
```

Ambas devuelven:

```python
{
    "alcanzable": True,
    "ruta": ["A", "B", "C"],
    "visitados": ["A", "B", "C"],
    "pasos": [
        {"actual": "A", "frontera": ["B"], "visitados": ["A"]},
        {"actual": "B", "frontera": ["C"], "visitados": ["A", "B"]},
        {"actual": "C", "frontera": [], "visitados": ["A", "B", "C"]}
    ]
}
```

Reglas:

* `ruta = []` si no hay camino; `ruta = [origen]` cuando origen = destino.
* `visitados` contiene cada vértice procesado una sola vez.
* `pasos` permite reproducir visualmente la exploración. Con `registrar_pasos=False` se devuelve `[]`; se usa al medir tiempos para no incluir el costo de copiar listas en cada paso.
* Los vecinos se recorren en orden alfabético para obtener resultados deterministas.
* Se valida que origen y destino existan (`ValueError` en caso contrario).
* **BFS** marca un vértice como descubierto al encolarlo y devuelve la ruta con menos aristas.
* **DFS** marca un vértice como visitado **al sacarlo de la pila**; la ruta devuelta pertenece al árbol de DFS y no se garantiza que sea la más corta.

## Problema de decisión: Vertex Cover

```python
# algoritmos/vertex_cover.py
resolver_vertex_cover(grafo: dict, k: int) -> dict
verificar_cobertura(grafo: dict, seleccion: list[str], k: int | None = None) -> bool
aristas_sin_cubrir(grafo: dict, seleccion: list[str]) -> list[tuple[str, str]]
resolver_vertex_cover_ramificacion(grafo: dict, k: int) -> dict
es_conjunto_independiente(grafo: dict, conjunto: list[str]) -> bool
conjunto_independiente_complementario(grafo: dict, cobertura: list[str]) -> list[str]
```

La representación de la interfaz es dirigida. Para Vertex Cover se ignora la orientación y se fusionan las aristas duplicadas.

`resolver_vertex_cover` devuelve:

```python
{
    "existe": True,                    # bool
    "cobertura": ["A", "C"],           # vacía si no existe
    "combinaciones_revisadas": 7,      # trabajo de la búsqueda exacta
    "tiempo": 0.0004                   # segundos
}
```

`resolver_vertex_cover_ramificacion` devuelve `{"existe": bool, "cobertura": list[str], "llamadas": int}`. Responde lo mismo que la búsqueda exacta respecto a la existencia, pero la cobertura devuelta no es necesariamente mínima.

`conjunto_independiente_complementario` implementa la reducción: S es una cobertura si y solo si V \ S es un conjunto independiente. Lanza `ValueError` si la selección no es una cobertura.

El máximo de la búsqueda exacta es de 16 vértices (`MAX_VERTICES_BUSQUEDA`).

## Medición

```python
# algoritmos/benchmark.py
generar_grafo_aleatorio(n: int, factor: int = 3, semilla: int = 7) -> dict
medir(algoritmo, grafo: dict, repeticiones: int = 15) -> float   # milisegundos
experimento(tamanios: tuple = (200, 400, 800, 1600, 3200)) -> list[dict]
```

## Aceptación

Pruebas de ruta directa, inexistencia, origen = destino, ciclos, BFS mínimo en número de aristas, DFS válida y perteneciente a su árbol, coberturas correctas e incorrectas, verificación de selecciones propias, equivalencia entre búsqueda exacta y por ramificación, y reducción a conjunto independiente.