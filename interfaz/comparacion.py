"""Pantalla Medir: costo experimental de BFS y DFS."""

import pandas as pd
import streamlit as st

from algoritmos.benchmark import experimento
from utilidades.ui import encabezado


def mostrar_comparacion():
    encabezado(
        "MEDIR",
        "¿Qué tan",
        "rápido es?",
        "Comprueba que BFS y DFS crecen en línea recta con el tamaño "
        "del grafo: O(V + E).",
        ["O(V + E)", "Semilla fija", "Mediana de 15"],
    )

    with st.container(border=True):
        st.markdown("**Medición por tamaños**")
        st.caption(
            "Grafos aleatorios con E = 3V y semilla fija (reproducible). "
            "No se registran pasos, para medir solo el recorrido."
        )

        if st.button("Ejecutar medición", type="primary",
                     use_container_width=True):
            with st.spinner("Midiendo..."):
                st.session_state.medicion = experimento()

        filas = st.session_state.get("medicion")

        if filas:
            tabla = pd.DataFrame(filas).set_index("V+E")
            st.line_chart(tabla[["BFS (ms)", "DFS (ms)"]])
            st.dataframe(tabla, width="stretch")
            st.caption(
                "Si las curvas son rectas contra V + E, el resultado "
                "respalda el análisis teórico O(V + E)."
            )
        else:
            st.info("Pulsa «Ejecutar medición» para ver la gráfica.")

    st.markdown("### Análisis teórico")

    st.table({
        "Característica": [
            "Estrategia",
            "Estructura auxiliar",
            "Complejidad temporal",
            "Complejidad espacial",
            "¿Garantiza la ruta más corta?",
        ],
        "BFS": [
            "Explora por niveles.",
            "Cola (FIFO).",
            "O(V + E)",
            "O(V)",
            "Sí, en grafos no ponderados.",
        ],
        "DFS": [
            "Profundiza antes de retroceder.",
            "Pila o recursión.",
            "O(V + E)",
            "O(V)",
            "No.",
        ],
    })

    st.markdown("""
    - **Tiempo:** cada vértice y cada arista se procesan una vez, por eso
      ambos son O(V + E).
    - **Espacio:** necesitan O(V) para los visitados y la cola o pila.
    - **Tiempos medidos:** dependen del equipo; lo importante es la forma
      de la curva, no el valor exacto.
    """)