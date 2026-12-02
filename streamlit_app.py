"""Punto de entrada principal de GraphLab TC."""

import streamlit as st

from core.grafo import grafo_ejemplo
from interfaz.comparacion import mostrar_comparacion
from interfaz.editor import mostrar_editor
from interfaz.explorador import (
    cargar_estilos,
    mostrar_explorador,
    mostrar_vertex_cover,
)
from interfaz.inicio import mostrar_inicio
from interfaz.pruebas import mostrar_pruebas
from utilidades.ui import NAV, marca_lateral

VERSION = "1.0.0"

st.set_page_config(
    page_title="GraphLab TC | UNAH",
    page_icon="🕸️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Estilos globales: una sola vez para todas las páginas.
cargar_estilos()

# Estado inicial
st.session_state.setdefault("pagina", NAV["inicio"])
if "grafo" not in st.session_state:
    st.session_state.grafo = grafo_ejemplo()


def mostrar_acerca():
    st.title("Acerca de GraphLab TC")

    st.markdown("""
    ### Explorador de grafos, alcanzabilidad y problemas de decisión

    **GraphLab TC** es una aplicación educativa desarrollada para la
    asignatura Teoría de la Computación de la Universidad Nacional
    Autónoma de Honduras (UNAH).

    ### Qué puedes hacer

    - **Armar:** crear y conectar vértices, importar y exportar grafos.
    - **Explorar:** saber si existe un camino con BFS o DFS, paso a paso.
    - **Cobertura:** encontrar y verificar coberturas de vértices
      (problema NP-completo) y ver la reducción a conjunto independiente.
    - **Medir:** comprobar experimentalmente el costo O(V + E).
    - **Pruebas:** casos de prueba ejecutados en vivo.

    ### Tecnologías

    Python · Streamlit · NetworkX · Plotly · Pytest
    """)

    st.divider()
    st.caption("GraphLab TC · Proyecto universitario · UNAH · 2026")


PAGINAS = {
    NAV["inicio"]: mostrar_inicio,
    NAV["armar"]: mostrar_editor,
    NAV["explorar"]: mostrar_explorador,
    NAV["cobertura"]: mostrar_vertex_cover,
    NAV["medir"]: mostrar_comparacion,
    NAV["pruebas"]: mostrar_pruebas,
    NAV["acerca"]: mostrar_acerca,
}

def _ir_a(etiqueta):
    st.session_state.pagina = etiqueta


with st.sidebar:
    marca_lateral("GraphLab TC", "ISC-312 · Teoría de la Computación")

    for etiqueta in PAGINAS:
        st.button(
            etiqueta,
            key=f"nav_{etiqueta}",
            type="primary" if st.session_state.pagina == etiqueta else "secondary",
            on_click=_ir_a,
            args=(etiqueta,),
            use_container_width=True,
        )

    st.divider()
    st.caption(f"Versión {VERSION} · UNAH")

PAGINAS[st.session_state.pagina]()