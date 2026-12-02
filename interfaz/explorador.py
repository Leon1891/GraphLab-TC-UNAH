"""Pantallas Explorar (BFS/DFS) y Cobertura (Vertex Cover)."""

from html import escape
from pathlib import Path

import streamlit as st

from algoritmos.bfs import bfs
from algoritmos.dfs import dfs
from algoritmos.vertex_cover import (
    aristas_sin_cubrir,
    es_conjunto_independiente,
    resolver_vertex_cover,
    resolver_vertex_cover_ramificacion,
)
from utilidades.ui import aviso_vacio, encabezado, grafo_actual, sanear_claves
from utilidades.visualizacion import figura_cobertura, figura_recorrido

MAX_VERTICES_VERTEX_COVER = 16

METODOS = {
    "El más corto (BFS)": bfs,
    "A fondo (DFS)": dfs,
}


def firma_grafo(grafo):
    """Genera una firma para detectar cambios en el grafo."""

    return (
        tuple(grafo["vertices"]),
        tuple(tuple(arista) for arista in grafo["aristas"]),
    )


def cargar_estilos():
    """Carga los estilos externos de la aplicación."""

    ruta_css = (
        Path(__file__).resolve().parent.parent
        / "estilos"
        / "explorador.css"
    )

    with open(ruta_css, encoding="utf-8") as archivo:
        st.html(f"<style>{archivo.read()}</style>")


def _leyenda(elementos):
    """Leyenda con puntos de color. elementos: [(color, texto), ...]."""

    items = "".join(
        f'<span class="gl-legend-item"><span class="gl-dot" '
        f'style="background:{color}"></span>{escape(texto)}</span>'
        for color, texto in elementos
    )
    st.html(f'<div class="gl-legend">{items}</div>')


def _mostrar_respuesta(resultado):
    """Tarjeta grande con la respuesta de alcanzabilidad."""

    if resultado["alcanzable"]:
        ruta = resultado["ruta"]
        texto_ruta = escape(" → ".join(ruta))
        conexiones = len(ruta) - 1
        visitados = len(resultado["visitados"])
        st.html(
            '<div class="gl-result">'
            '<div class="gl-muted">✅ SÍ HAY CAMINO</div>'
            f'<div class="gl-route">{texto_ruta}</div>'
            f'<div class="gl-muted">{conexiones} conexiones · '
            f'{visitados} vértices visitados</div>'
            '</div>'
        )
    else:
        st.html(
            '<div class="gl-result" style="border-left-color:#FB923C">'
            '<div class="gl-muted">❌ NO HAY CAMINO</div>'
            '<div class="gl-route">No se puede llegar con esas flechas</div>'
            '<div class="gl-muted">Recuerda que la dirección importa.</div>'
            '</div>'
        )


# ======================================================================
#  EXPLORAR
# ======================================================================
def mostrar_explorador():
    encabezado(
        "EXPLORAR",
        "¿Hay",
        "camino?",
        "Elige desde dónde y hasta dónde. La respuesta aparece sola.",
        ["BFS", "DFS", "Paso a paso"],
    )

    grafo = grafo_actual()
    vertices = grafo["vertices"]

    if not vertices:
        aviso_vacio()
        return

    sanear_claves(vertices, "exp_origen", "exp_destino")
    st.session_state.setdefault("exp_origen", vertices[0])
    st.session_state.setdefault("exp_destino", vertices[-1])

    izq, der = st.columns([1, 1.7], gap="large")

    with izq:
        with st.container(border=True):
            c1, c2 = st.columns(2)
            origen = c1.selectbox("Desde", vertices, key="exp_origen")
            destino = c2.selectbox("Hasta", vertices, key="exp_destino")

            predeterminado = list(METODOS)[0]
            metodo = st.segmented_control(
                "Cómo buscarlo",
                list(METODOS),
                default=predeterminado,
                key="exp_metodo",
            ) or predeterminado

            # Se ejecuta siempre: así nunca queda un resultado viejo.
            resultado = METODOS[metodo](grafo, origen, destino)
            _mostrar_respuesta(resultado)

        pasos = resultado["pasos"]

        with st.container(border=True):
            st.markdown("**Míralo paso a paso**")

            huella = abs(hash((firma_grafo(grafo), origen, destino, metodo)))
            paso = st.slider(
                "Paso",
                0,
                len(pasos),
                len(pasos),
                key=f"exp_paso_{huella}",
                label_visibility="collapsed",
            )

            if paso == 0:
                visitados, frontera, actual = set(), set(), None
                st.caption("Antes de empezar.")
            else:
                dato = pasos[paso - 1]
                visitados = set(dato["visitados"])
                frontera = set(dato["frontera"])
                actual = dato["actual"]

                estructura = "Cola" if "BFS" in metodo else "Pila"
                pendientes = ", ".join(dato["frontera"]) or "vacía"
                st.caption(
                    f"Paso {paso} de {len(pasos)}: se visita **{actual}**. "
                    f"{estructura}: {pendientes}."
                )

        with st.expander("Ver detalles técnicos"):
            st.write("**Orden de visita:**", " → ".join(resultado["visitados"]))
            st.markdown(
                "- **BFS:** usa una cola y encuentra la ruta con menos "
                "aristas.\n"
                "- **DFS:** usa una pila; encuentra *una* ruta, no "
                "necesariamente la más corta.\n"
                "- Ambos cuestan **O(V + E)** en tiempo y **O(V)** en espacio."
            )

    with der:
        _leyenda([
            ("#22D3EE", "Visitado"),
            ("#FB923C", "Actual / ruta final"),
            ("#3E7BE0", "Sin visitar"),
        ])
        st.caption("Pulsa «▶ Animar recorrido» sobre el gráfico para ver "
                   "la exploración y el punto viajando por la ruta.")

        ruta_visible = resultado["ruta"] if paso == len(pasos) else []

        figura = figura_recorrido(
            grafo,
            visitados,
            frontera,
            actual,
            ruta_visible,
            origen,
            destino,
            pasos=pasos,
        )

        st.plotly_chart(
            figura,
            width="stretch",
            key="exp_grafico",
            config={"displayModeBar": False},
        )


# ======================================================================
#  COBERTURA
# ======================================================================
def _usar_mejor(cobertura):
    st.session_state.vc_sel = list(cobertura)


def _limpiar_seleccion():
    st.session_state.vc_sel = []


def mostrar_vertex_cover():
    encabezado(
        "COBERTURA",
        "Elige los vértices",
        "clave",
        "Una cobertura es un grupo de vértices que toca todas las "
        "conexiones. Ya te mostramos la mejor; prueba la tuya.",
        ["NP-completo", f"Hasta {MAX_VERTICES_VERTEX_COVER} vértices"],
    )

    grafo = grafo_actual()
    vertices = grafo["vertices"]

    if not vertices:
        aviso_vacio()
        return

    if len(vertices) > MAX_VERTICES_VERTEX_COVER:
        st.error(
            f"La búsqueda exacta admite hasta "
            f"{MAX_VERTICES_VERTEX_COVER} vértices; este grafo tiene "
            f"{len(vertices)}."
        )
        return

    # La mejor cobertura se calcula una vez por grafo.
    firma = firma_grafo(grafo)
    cache = st.session_state.get("vc_cache")

    if not cache or cache["firma"] != firma:
        mejor = resolver_vertex_cover(grafo, len(vertices))
        cache = {"firma": firma, "mejor": mejor}
        st.session_state.vc_cache = cache
        st.session_state.vc_sel = list(mejor["cobertura"])
        st.session_state.vc_k = len(mejor["cobertura"])

    mejor = cache["mejor"]
    minimo = len(mejor["cobertura"])

    # Streamlit borra el estado de los widgets que no se dibujan en una
    # ejecución (por ejemplo, al visitar otra página), así que se
    # restablece aquí si hace falta.
    if "vc_sel" not in st.session_state:
        st.session_state.vc_sel = list(mejor["cobertura"])
    if "vc_k" not in st.session_state:
        st.session_state.vc_k = minimo

    izq, der = st.columns([1, 1.7], gap="large")

    with izq:
        with st.container(border=True):
            st.markdown("**Tu selección**")

            seleccion = st.multiselect(
                "Vértices elegidos",
                vertices,
                key="vc_sel",
                label_visibility="collapsed",
                placeholder="Elige los vértices",
            )

            b1, b2 = st.columns(2)
            b1.button(
                "Mostrar la mejor",
                on_click=_usar_mejor,
                args=(mejor["cobertura"],),
                use_container_width=True,
            )
            b2.button(
                "Limpiar",
                on_click=_limpiar_seleccion,
                use_container_width=True,
            )

            k = int(st.number_input(
                "Máximo de vértices permitido (K)",
                min_value=0,
                max_value=len(vertices),
                step=1,
                key="vc_k",
            ))

            sin_cubrir = aristas_sin_cubrir(grafo, seleccion)

            if sin_cubrir:
                st.error(
                    "Deja sin cubrir: "
                    + ", ".join(f"{a}–{b}" for a, b in sin_cubrir)
                )
            elif len(seleccion) > k:
                st.warning(
                    f"Cubre todo, pero usa {len(seleccion)} vértices "
                    f"y el máximo es {k}."
                )
            else:
                st.success("¡Es una cobertura válida!")

            if k >= minimo:
                st.info(
                    f"Con K = {k} sí existe una cobertura "
                    f"(la mejor usa {minimo})."
                )
            else:
                st.info(
                    f"Con K = {k} no existe ninguna cobertura: "
                    f"se necesitan al menos {minimo}."
                )

        with st.container(border=True):
            resaltar = st.toggle(
                "Resaltar los vértices que no elegí",
                key="vc_ind",
            )

            if seleccion:
                restantes = [v for v in vertices if v not in seleccion]
                es_independiente = es_conjunto_independiente(grafo, restantes)
                lista = ", ".join(restantes) or "ninguno"

                st.caption(
                    f"Los que no elegiste: {lista}. "
                    + (
                        "Ninguno está conectado con otro de ellos: "
                        "¡es una cobertura!"
                        if es_independiente
                        else "Algunos están conectados entre sí: "
                             "aún no es cobertura."
                    )
                )

        with st.expander("Ver detalles técnicos"):
            ramificacion = resolver_vertex_cover_ramificacion(grafo, k)
            aristas_unicas = len({tuple(sorted(a)) for a in grafo["aristas"]})

            m1, m2 = st.columns(2)
            m1.metric("Aristas que revisa verificar", aristas_unicas)
            m2.metric("Combinaciones al buscar",
                      mejor["combinaciones_revisadas"])
            m3, m4 = st.columns(2)
            m3.metric("Llamadas por ramificación", ramificacion["llamadas"])
            m4.metric("Tiempo de búsqueda",
                      f"{mejor['tiempo'] * 1000:.2f} ms")

            st.caption(
                "Verificar una solución es rápido; encontrarla puede "
                "requerir revisar muchísimas combinaciones. Esa diferencia "
                "es el corazón de NP. Las aristas se tratan como no "
                "dirigidas."
            )

    with der:
        _leyenda([
            ("#A78BFA", "En la cobertura"),
            ("#F87171", "Arista sin cubrir"),
            ("#3E7BE0", "Otros vértices"),
        ])

        figura = figura_cobertura(
            grafo,
            seleccion,
            sin_cubrir,
            mostrar_independientes=resaltar,
        )

        st.plotly_chart(
            figura,
            width="stretch",
            key="vc_grafico",
            config={"displayModeBar": False},
        )