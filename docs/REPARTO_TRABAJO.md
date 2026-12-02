# Asignación de responsabilidades

## Asignación inicial

| Desarrollador | Responsabilidad | Directorios |
|---|---|---|
| 1 | Modelo formal, BFS, DFS, Vertex Cover, pruebas y demostraciones | `core/`, `algoritmos/`, `tests/` |
| 2 (interfaz) | Streamlit, editor visual, comparador, métricas, integración y despliegue | `streamlit_app.py`, `interfaz/`, `utilidades/`, `.github/` |

El archivo `core/grafo.py` fue creado en la versión 0.1 como punto de partida común. Los cambios entre ambas partes se acuerdan según `docs/CONTRATO_ALGORITMOS.md`, y los Pull Requests se revisan antes de fusionarlos a `main`.

## Integración final (versión 1.0)

La versión 1.0 integró y extendió ambas partes (algoritmos e interfaz) en una sola entrega, realizada por un integrante del equipo: corrección del DFS, nuevas funciones de Vertex Cover, medición experimental, rediseño de la interfaz y ampliación de las pruebas y la documentación. Los cambios se incorporaron tanto a la rama `feature/algoritmos` como a `feature/interfaz`.

Los otros dos integrantes colaboran en preparación, revisión y defensa. Todos participan en la defensa oral.