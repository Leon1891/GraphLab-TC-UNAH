"""Pantalla de inicio: resumen, accesos rápidos y ejemplos."""

import streamlit as st

from core.grafo import agregar_arista, agregar_vertice, nuevo_grafo
from utilidades.ui import encabezado, grafo_actual, ir, tarjeta
from utilidades.visualizacion import figura_grafo

PRESETS = {
    "Clásico": ("5 vértices con rutas alternas", "ABCDE", "A-B A-D B-C C-E D-E"),
    "Con ciclo": ("Mira cómo termina el recorrido", "ABCD", "A-B B-C C-A C-D"),
    "Estrella": ("Ideal para Cobertura", "ABCDE", "A-B A-C A-D A-E"),
    "Atajo": ("BFS va directo, DFS da la vuelta", "ABC", "A-B A-C B-C"),
}

ACCIONES = [
    ("armar", "✎", "Armar", "Crea y conecta vértices"),
    ("explorar", "➜", "Explorar", "¿Hay camino de A a B?"),
    ("cobertura", "⬡", "Cobertura", "Los vértices clave"),
    ("pruebas", "✓", "Pruebas", "15 casos en vivo"),
]


def _crear(vertices, aristas):
    grafo = nuevo_grafo()
    for vertice in vertices:
        agregar_vertice(grafo, vertice)
    for arista in aristas.split():
        origen, destino = arista.split("-")
        agregar_arista(grafo, origen, destino)
    return grafo


def _cargar_preset(nombre):
    _, vertices, aristas = PRESETS[nombre]
    st.session_state.grafo = _crear(vertices, aristas)
    st.session_state.mensaje = ("success", f"Se cargó el ejemplo «{nombre}».")


def mostrar_inicio():
    encabezado(
        "PANEL PRINCIPAL",
        "Explora tus",
        "grafos",
        "Elige por dónde quieres empezar.",
        ["Alcanzabilidad", "Cobertura de vértices", "Complejidad"],
    )

    aviso = st.session_state.pop("mensaje", None)
    if aviso:
        st.toast(aviso[1], icon="✅")

    grafo = grafo_actual()
    n = len(grafo["vertices"])
    m = len(grafo["aristas"])
    densidad = round(100 * m / (n * (n - 1))) if n > 1 else 0

    metricas = [
        ("VÉRTICES", n, "Nodos del grafo"),
        ("ARISTAS", m, "Conexiones dirigidas"),
        ("DENSIDAD", f"{densidad}%", "De las posibles"),
        ("ESTADO", "Listo" if n else "Vacío",
         "Ya puedes explorar" if n else "Carga un ejemplo"),
    ]
    for columna, datos in zip(st.columns(4), metricas):
        with columna:
            tarjeta(*datos)

    izq, der = st.columns([1.2, 1], gap="large")

    with izq:
        st.markdown("### ¿Qué quieres hacer?")
        a, b = st.columns(2)
        for i, (clave, icono, nombre, descripcion) in enumerate(ACCIONES):
            with (a if i % 2 == 0 else b):
                with st.container(border=True):
                    st.markdown(f"**{icono} {nombre}**")
                    st.caption(descripcion)
                    st.button(
                        "Abrir",
                        key=f"ir_{clave}",
                        on_click=ir,
                        args=(clave,),
                        use_container_width=True,
                    )

        st.markdown("### Grafos de ejemplo")
        a, b = st.columns(2)
        for i, (nombre, (descripcion, _, _)) in enumerate(PRESETS.items()):
            with (a if i % 2 == 0 else b):
                with st.container(border=True):
                    st.markdown(f"**{nombre}**")
                    st.caption(descripcion)
                    st.button(
                        "Cargar",
                        key=f"preset_{nombre}",
                        on_click=_cargar_preset,
                        args=(nombre,),
                        use_container_width=True,
                    )

    with der:
        st.markdown("### Tu grafo")
        if n:
            st.plotly_chart(
                figura_grafo(grafo),
                width="stretch",
                key="inicio_grafico",
                config={"displayModeBar": False},
            )
        else:
            st.info("El grafo está vacío. Carga un ejemplo o ve a Armar.")

        st.markdown("### Cómo empezar")
        st.markdown(
            "1. Elige un ejemplo o crea vértices en **Armar**.\n"
            "2. Conéctalos con flechas.\n"
            "3. En **Explorar** elige de dónde a dónde y mira el camino."
        )