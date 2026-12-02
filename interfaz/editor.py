"""Pantalla Armar: crear y conectar vértices de forma sencilla."""

import copy
from html import escape

import streamlit as st

from core.grafo import (
    MAX_VERTICES,
    agregar_arista,
    agregar_vertice,
    eliminar_arista,
    eliminar_vertice,
    exportar_json,
    grafo_ejemplo,
    importar_json,
    nuevo_grafo,
)
from utilidades.ui import chips, encabezado, grafo_actual, sanear_claves
from utilidades.visualizacion import figura_grafo


def _siguiente_nombre(vertices):
    """Primer nombre libre: A, B, C... y luego V27, V28..."""
    for i in range(26):
        nombre = chr(65 + i)
        if nombre not in vertices:
            return nombre
    i = len(vertices) + 1
    while f"V{i}" in vertices:
        i += 1
    return f"V{i}"


def _aplicar(operacion, *args, texto="Listo."):
    """Aplica un cambio al grafo y refresca la pantalla."""
    try:
        operacion(st.session_state.grafo, *args)
    except ValueError as exc:
        st.error(str(exc))
        return
    st.session_state.mensaje = ("success", texto)
    st.rerun()


def _reemplazar(nuevo, texto):
    st.session_state.grafo = nuevo
    st.session_state.confirmar_limpieza = False
    st.session_state.mensaje = ("success", texto)
    st.rerun()


def _agregar_desde_texto(texto_vertices, texto_aristas):
    """Acepta 'F, G' y 'A->B, B->C'. Si algo falla, no cambia nada."""
    copia = copy.deepcopy(st.session_state.grafo)

    try:
        for nombre in (t.strip() for t in texto_vertices.split(",")):
            if nombre:
                agregar_vertice(copia, nombre)

        for trozo in (t.strip() for t in texto_aristas.split(",")):
            if not trozo:
                continue
            partes = [p.strip() for p in trozo.split("->")]
            if len(partes) != 2 or not all(partes):
                raise ValueError(
                    f"«{trozo}» no tiene la forma origen->destino."
                )
            agregar_arista(copia, partes[0], partes[1])

    except ValueError as exc:
        st.error(str(exc))
        return

    _reemplazar(copia, "Elementos agregados.")


def mostrar_editor():
    encabezado(
        "ARMAR",
        "Crea tu",
        "grafo",
        "Agrega vértices, únelos con flechas y míralos al instante.",
        ["Dirigido", f"Hasta {MAX_VERTICES} vértices"],
    )

    grafo = grafo_actual()

    aviso = st.session_state.pop("mensaje", None)
    if aviso:
        st.toast(aviso[1], icon="✅" if aviso[0] == "success" else "⚠️")

    vertices = grafo["vertices"]
    aristas = grafo["aristas"]

    izq, der = st.columns([1, 1.7], gap="large")

    with izq:
        # ---- 1. Vértices ----
        with st.container(border=True):
            st.markdown("**1 · Vértices**")

            a, b = st.columns(2)
            if a.button("＋ Vértice", type="primary",
                        use_container_width=True):
                _aplicar(agregar_vertice, _siguiente_nombre(vertices),
                         texto="Vértice agregado.")
            if b.button("Cargar ejemplo", use_container_width=True):
                _reemplazar(grafo_ejemplo(), "Ejemplo cargado.")

            st.html(chips(vertices))

        # ---- 2. Conexiones ----
        with st.container(border=True):
            st.markdown("**2 · Conexiones**")

            if len(vertices) >= 2:
                sanear_claves(vertices, "arista_origen", "arista_destino")
                st.session_state.setdefault("arista_origen", vertices[0])
                st.session_state.setdefault("arista_destino", vertices[1])

                a, b = st.columns(2)
                origen = a.selectbox("Desde", vertices, key="arista_origen")
                destino = b.selectbox("Hasta", vertices, key="arista_destino")

                if st.button("Conectar →", type="primary",
                             use_container_width=True):
                    _aplicar(agregar_arista, origen, destino,
                             texto=f"Conexión {origen} → {destino} creada.")
            else:
                st.caption("Agrega al menos dos vértices para conectarlos.")

            st.html(chips([f"{u} → {v}" for u, v in aristas]))

        # ---- Opciones extra (escondidas para no abrumar) ----
        with st.expander("Quitar algo"):
            if vertices:
                quitar = st.selectbox("Vértice a quitar", vertices,
                                      key="eliminar_vertice")
                if st.button("Quitar vértice", use_container_width=True):
                    _aplicar(eliminar_vertice, quitar,
                             texto="Vértice quitado.")

            if aristas:
                opciones = {f"{u} → {v}": (u, v) for u, v in aristas}
                eleccion = st.selectbox("Conexión a quitar", list(opciones),
                                        key="eliminar_arista")
                if st.button("Quitar conexión", use_container_width=True):
                    _aplicar(eliminar_arista, *opciones[eleccion],
                             texto="Conexión quitada.")

            if not vertices and not aristas:
                st.caption("No hay nada que quitar.")

        with st.expander("Prefiero escribir"):
            with st.form("form_texto", clear_on_submit=True):
                texto_v = st.text_input("Vértices (separados por coma)",
                                        placeholder="F, G")
                texto_a = st.text_input("Conexiones (separadas por coma)",
                                        placeholder="A->B, B->C")
                enviado = st.form_submit_button("Agregar",
                                                use_container_width=True)
            if enviado:
                _agregar_desde_texto(texto_v, texto_a)

        with st.expander("Guardar o cargar"):
            st.download_button(
                "Descargar grafo (JSON)",
                data=exportar_json(grafo),
                file_name="graphlab_grafo.json",
                mime="application/json",
                use_container_width=True,
            )

            archivo = st.file_uploader("Cargar un grafo JSON", type="json")
            if archivo is not None and st.button("Usar este archivo",
                                                 use_container_width=True):
                try:
                    nuevo = importar_json(archivo.getvalue().decode("utf-8"))
                except (ValueError, UnicodeDecodeError) as exc:
                    st.error(f"No se pudo importar: {exc}")
                else:
                    _reemplazar(nuevo, "Grafo importado correctamente.")

        # ---- Borrar todo (con confirmación) ----
        if st.button("Borrar todo", use_container_width=True):
            st.session_state.confirmar_limpieza = True

        if st.session_state.get("confirmar_limpieza", False):
            st.warning("¿Confirmas que deseas eliminar todo el grafo?")
            c1, c2 = st.columns(2)
            if c1.button("Sí, borrar", type="primary",
                         use_container_width=True):
                _reemplazar(nuevo_grafo(), "El grafo quedó vacío.")
            if c2.button("Cancelar", use_container_width=True):
                st.session_state.confirmar_limpieza = False
                st.rerun()

    with der:
        st.caption(f"{len(vertices)} vértices · {len(aristas)} conexiones")
        if vertices:
            st.plotly_chart(
                figura_grafo(grafo),
                width="stretch",
                key="armar_grafico",
                config={"displayModeBar": False},
            )
        else:
            st.info("El grafo está vacío. Toca «＋ Vértice» o carga el ejemplo.")