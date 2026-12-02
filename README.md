# GraphLab TC — UNAH

**Proyecto #6 de ISC-312: Teoría de la Computación**

Explorador de grafos, alcanzabilidad y problemas de decisión.

GraphLab TC es una aplicación educativa desarrollada en Python y Streamlit que permite crear, visualizar y explorar grafos dirigidos, estudiar la alcanzabilidad mediante BFS y DFS, comparar algoritmos de recorrido y resolver instancias pequeñas del problema Vertex Cover.

## Estado actual

**Versión 1.0.0**

El proyecto cuenta con las siguientes funcionalidades implementadas:

- Panel de inicio con resumen del grafo, accesos rápidos y grafos de ejemplo.
- Editor de grafos dirigidos (**Armar**): vértices con un toque, conexiones, importación y exportación JSON.
- Validación de las operaciones realizadas sobre los grafos.
- Exploración mediante BFS y DFS (**Explorar**): la respuesta aparece sola, con recorrido paso a paso y animación.
- Identificación de alcanzabilidad y recuperación de rutas.
- Problema Vertex Cover (**Cobertura**): mejor cobertura automática, verificación de una selección propia, búsqueda por ramificación y reducción a conjunto independiente.
- Medición experimental del costo O(V + E) de BFS y DFS (**Medir**).
- Casos de prueba ejecutados en vivo desde la aplicación (**Pruebas**).
- Pruebas automatizadas con Pytest.

**Resultado de pruebas registrado:** 61 pruebas aprobadas, sin fallos, en la ejecución realizada el 1 de diciembre de 2026.

## Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lenguaje principal |
| Streamlit | Interfaz interactiva |
| NetworkX | Apoyo en el manejo de grafos |
| Plotly | Visualización interactiva |
| Pytest | Pruebas automatizadas |
| JSON | Almacenamiento e intercambio de grafos |
| Git y GitHub | Control de versiones |

## Requisitos

- Python 3.11 o superior.
- Git instalado.
- Visual Studio Code o cualquier editor compatible.
- Conexión a Internet para instalar las dependencias.

## Ejecutar en Windows (PowerShell en VS Code)

Clonar el repositorio y acceder a la carpeta del proyecto.

Crear el entorno virtual:

```powershell
py -3 -m venv .venv
```

Instalar las dependencias:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Iniciar la aplicación:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Abrir la dirección local indicada en la terminal, normalmente:

`http://localhost:8501`

## Ejecutar pruebas

Para ejecutar la suite de pruebas automatizadas:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Funcionalidades principales

### 1. Inicio

Muestra un resumen del grafo actual (vértices, aristas y densidad), accesos rápidos a cada herramienta y cuatro grafos de ejemplo que se cargan con un toque.

### 2. Armar (editor de grafos)

Permite crear y modificar grafos dirigidos: el botón **＋ Vértice** asigna el siguiente nombre disponible, las conexiones se crean eligiendo origen y destino, y los elementos creados se muestran como etiquetas. También permite escribir vértices y conexiones (`A->B, B->C`), importar y exportar grafos en JSON y borrar todo con confirmación.

### 3. Explorar (BFS y DFS)

Implementa dos algoritmos fundamentales de recorrido:

- **BFS:** explora los vértices por niveles y encuentra rutas con el menor número de aristas en grafos no ponderados.
- **DFS:** explora una rama del grafo en profundidad antes de continuar con otras alternativas. Un vértice se marca como visitado al extraerlo de la pila, por lo que la ruta devuelta pertenece al árbol de DFS.

El resultado se calcula automáticamente al elegir origen, destino y método. Un deslizador permite revisar la exploración paso a paso y un botón anima el recorrido y la ruta final.

### 4. Cobertura (Vertex Cover)

Permite estudiar el problema de cobertura de vértices en grafos no dirigidos:

- Calcula automáticamente la mejor cobertura (búsqueda exacta, hasta 16 vértices).
- Verifica en tiempo real una selección propuesta por el usuario y señala las aristas que quedan sin cubrir.
- Compara la búsqueda por fuerza bruta con una búsqueda por ramificación (O(2^k · E)).
- Muestra la reducción: S es una cobertura si y solo si V \ S es un conjunto independiente.

### 5. Medir

Mide el tiempo de BFS y DFS en grafos aleatorios de distintos tamaños (semilla fija, mediana de 15 repeticiones) y lo grafica contra V + E para contrastarlo con la cota teórica O(V + E).

### 6. Pruebas

Ejecuta en vivo 15 casos de prueba y muestra el resultado esperado frente al obtenido.

## Estructura del proyecto

```text
GraphLab-TC-UNAH/
│
├── .streamlit/
│   └── config.toml
│
├── algoritmos/
│   ├── bfs.py
│   ├── dfs.py
│   ├── vertex_cover.py
│   └── benchmark.py
│
├── core/
│   └── grafo.py
│
├── docs/
│
├── ejemplos/
│   └── grafo_ejemplo.json
│
├── estilos/
│   └── explorador.css
│
├── interfaz/
│   ├── inicio.py
│   ├── editor.py
│   ├── explorador.py
│   ├── comparacion.py
│   └── pruebas.py
│
├── tests/
│   ├── test_bfs.py
│   ├── test_dfs.py
│   ├── test_grafo.py
│   ├── test_vertex_cover.py
│   └── test_mejoras.py
│
├── utilidades/
│   ├── ui.py
│   ├── visualizacion.py
│   └── autopruebas.py
│
├── streamlit_app.py
└── requirements.txt
```

## Documentación académica

El proyecto incluye documentación relacionada con los fundamentos de Teoría de la Computación, la arquitectura del sistema y las pruebas.

Entre los temas abordados se encuentran:

- Conjuntos, alfabetos, cadenas y lenguajes formales.
- Relaciones y funciones.
- Autómatas finitos deterministas y no deterministas.
- Expresiones regulares y lema del bombeo.
- Gramáticas libres de contexto y autómatas de pila.
- Máquinas de Turing y tesis de Church-Turing.
- Decidibilidad e indecidibilidad.
- Reducibilidad de problemas.
- Clases de complejidad P, NP, NP-completo, PSPACE, L y NL.
- Análisis de algoritmos y complejidad computacional.

También se documentan los casos de prueba y los resultados obtenidos durante la verificación del sistema.

## Despliegue web

La aplicación puede desplegarse utilizando Streamlit Community Cloud.

Pasos generales:

1. Acceder a [Streamlit Community Cloud](https://share.streamlit.io/).
2. Iniciar sesión con GitHub.
3. Seleccionar el repositorio `GraphLab-TC-UNAH`.
4. Seleccionar la rama que contiene la versión integrada del proyecto.
5. Indicar `streamlit_app.py` como archivo principal.
6. Configurar las dependencias si es necesario.
7. Iniciar el despliegue.

## Objetivo académico

GraphLab TC busca facilitar el aprendizaje práctico de los conceptos relacionados con grafos, alcanzabilidad y problemas de decisión.

Mediante la implementación y visualización de algoritmos, permite relacionar los fundamentos matemáticos de la Teoría de la Computación con su aplicación en el desarrollo de software.