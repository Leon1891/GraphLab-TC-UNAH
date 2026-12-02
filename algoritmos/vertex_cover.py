import time
from itertools import combinations


MAX_VERTICES_BUSQUEDA = 16


def _obtener_grafo_no_dirigido(grafo):
    """
    Valida el grafo y convierte sus aristas dirigidas
    en aristas no dirigidas únicas.
    """

    if not isinstance(grafo, dict):
        raise ValueError("El grafo debe ser un diccionario.")

    vertices = grafo.get("vertices")
    aristas = grafo.get("aristas")

    if not isinstance(vertices, list) or not isinstance(aristas, list):
        raise ValueError("La estructura del grafo no es válida.")

    # Validar nombres de los vértices
    if any(not isinstance(v, str) or not v.strip() for v in vertices):
        raise ValueError("Los vértices deben ser nombres válidos.")

    # Validar que no existan vértices repetidos
    if len(vertices) != len(set(vertices)):
        raise ValueError("No se permiten vértices duplicados.")

    adyacentes = set()

    # Validar y normalizar las aristas
    for arista in aristas:

        if (
            not isinstance(arista, (list, tuple))
            or len(arista) != 2
            or arista[0] not in vertices
            or arista[1] not in vertices
        ):
            raise ValueError("El grafo contiene una arista inválida.")

        a, b = arista

        # Convertir la arista en no dirigida
        # y eliminar duplicados
        adyacentes.add(tuple(sorted((a, b))))

    return sorted(vertices), sorted(adyacentes)


def verificar_cobertura(grafo, seleccion, k=None) -> bool:
    """
    Verifica si una selección de vértices cubre todas las aristas.

    Una arista está cubierta cuando al menos uno de sus
    extremos pertenece a la selección.

    Si se proporciona k, la selección no puede superar
    esa cantidad de vértices.
    """

    vertices, aristas = _obtener_grafo_no_dirigido(grafo)

    if not isinstance(seleccion, list):
        raise ValueError("La selección debe ser una lista.")

    # Comprobar que los vértices seleccionados existen
    if any(v not in vertices for v in seleccion):
        raise ValueError("La selección contiene vértices inexistentes.")

    # No permitir vértices repetidos
    if len(seleccion) != len(set(seleccion)):
        return False

    # Validar K si fue proporcionado
    if k is not None:

        if not isinstance(k, int) or isinstance(k, bool) or k < 0:
            raise ValueError("K debe ser un entero no negativo.")

        if len(seleccion) > k:
            return False

    seleccionados = set(seleccion)

    # Comprobar que todas las aristas estén cubiertas
    return all(
        a in seleccionados or b in seleccionados
        for a, b in aristas
    )


def resolver_vertex_cover(grafo: dict, k: int) -> dict:
    """
    Busca una cobertura de vértices de tamaño máximo K.

    Utiliza búsqueda exhaustiva mediante combinaciones.

    Busca primero las coberturas más pequeñas para encontrar
    una solución mínima dentro del límite K.

    La búsqueda exacta admite como máximo 16 vértices.
    """

    vertices, aristas = _obtener_grafo_no_dirigido(grafo)

    # Validar K
    if not isinstance(k, int) or isinstance(k, bool) or k < 0:
        raise ValueError("K debe ser un entero no negativo.")

    # Limitar el tamaño del grafo
    if len(vertices) > MAX_VERTICES_BUSQUEDA:
        raise ValueError(
            f"La búsqueda exacta admite como máximo "
            f"{MAX_VERTICES_BUSQUEDA} vértices."
        )

    limite = min(k, len(vertices))

    inicio = time.perf_counter()
    revisadas = 0

    # Probar coberturas desde tamaño 0 hasta K
    for cantidad in range(limite + 1):

        # Generar todas las combinaciones posibles
        for candidatos in combinations(vertices, cantidad):

            revisadas += 1
            seleccion = set(candidatos)

            # Comprobar si todas las aristas están cubiertas
            cubre_todo = all(
                a in seleccion or b in seleccion
                for a, b in aristas
            )

            if cubre_todo:
                return {
                    "existe": True,
                    "cobertura": list(candidatos),
                    "combinaciones_revisadas": revisadas,
                    "tiempo": time.perf_counter() - inicio,
                }

    # No se encontró ninguna cobertura dentro del límite K
    return {
        "existe": False,
        "cobertura": [],
        "combinaciones_revisadas": revisadas,
        "tiempo": time.perf_counter() - inicio,
    }


def aristas_sin_cubrir(grafo, seleccion):
    """Devuelve las aristas (no dirigidas) que la selección no cubre."""

    _, aristas = _obtener_grafo_no_dirigido(grafo)
    elegidos = set(seleccion)

    return [
        (a, b) for a, b in aristas
        if a not in elegidos and b not in elegidos
    ]


def resolver_vertex_cover_ramificacion(grafo: dict, k: int) -> dict:
    """
    Decide si existe una cobertura de tamaño <= k ramificando sobre
    una arista sin cubrir: al menos uno de sus extremos debe estar en
    la cobertura. Costo O(2^k * E). No garantiza que la cobertura
    devuelta sea mínima.
    """

    _, aristas = _obtener_grafo_no_dirigido(grafo)

    if not isinstance(k, int) or isinstance(k, bool) or k < 0:
        raise ValueError("K debe ser un entero no negativo.")

    llamadas = 0

    def explorar(seleccion, restante):
        nonlocal llamadas
        llamadas += 1

        pendiente = next(
            (
                (a, b) for a, b in aristas
                if a not in seleccion and b not in seleccion
            ),
            None,
        )

        if pendiente is None:
            return sorted(seleccion)

        if restante == 0:
            return None

        for vertice in pendiente:
            resultado = explorar(seleccion | {vertice}, restante - 1)
            if resultado is not None:
                return resultado

        return None

    cobertura = explorar(frozenset(), k)

    return {
        "existe": cobertura is not None,
        "cobertura": cobertura or [],
        "llamadas": llamadas,
    }


def es_conjunto_independiente(grafo, conjunto):
    """True si ninguna arista une dos vértices del conjunto."""

    _, aristas = _obtener_grafo_no_dirigido(grafo)
    elegidos = set(conjunto)

    return not any(a in elegidos and b in elegidos for a, b in aristas)


def conjunto_independiente_complementario(grafo, cobertura):
    """
    Reducción: S es una cobertura de vértices si y solo si V \\ S es un
    conjunto independiente. Dada una cobertura S devuelve V \\ S.
    """

    vertices, _ = _obtener_grafo_no_dirigido(grafo)

    if not verificar_cobertura(grafo, list(cobertura)):
        raise ValueError("La selección no es una cobertura de vértices.")

    elegidos = set(cobertura)
    return [v for v in vertices if v not in elegidos]