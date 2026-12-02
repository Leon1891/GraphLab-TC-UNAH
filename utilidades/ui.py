"""Componentes visuales y utilidades de interfaz de GraphLab TC."""

from html import escape

import streamlit as st

from core.grafo import grafo_ejemplo


# Páginas de la aplicación (clave interna -> texto del menú)
NAV = {
    "inicio": "⌂  Inicio",
    "armar": "✎  Armar",
    "explorar": "➜  Explorar",
    "cobertura": "⬡  Cobertura",
    "medir": "◔  Medir",
    "pruebas": "✓  Pruebas",
    "acerca": "ⓘ  Acerca",
}


def ir(clave):
    """Callback para botones: cambia de página."""
    st.session_state.pagina = NAV[clave]


def grafo_actual():
    """Devuelve el grafo de la sesión (crea el de ejemplo si no existe)."""
    if "grafo" not in st.session_state:
        st.session_state.grafo = grafo_ejemplo()
    return st.session_state.grafo


def aviso_vacio():
    """Mensaje amable cuando todavía no hay grafo."""
    st.info("Primero arma un grafo o elige un ejemplo para empezar.")
    st.button(
        "Ir a Armar",
        type="primary",
        on_click=ir,
        args=("armar",),
        key="ir_armar_vacio",
    )


def sanear_claves(opciones, *claves):
    """Quita de la sesión los valores de selectores que ya no existen.

    Evita errores cuando se elimina un vértice que estaba seleccionado.
    """
    for clave in claves:
        if clave in st.session_state and st.session_state[clave] not in opciones:
            del st.session_state[clave]


def encabezado(kicker, titulo, acento="", subtitulo="", insignias=()):
    """Tarjeta de encabezado de página (clases .gl-hero del CSS)."""
    acento_html = f" <span>{escape(acento)}</span>" if acento else ""
    insignias_html = "".join(
        f'<span class="gl-badge">{escape(texto)}</span>' for texto in insignias
    )
    st.html(f"""
    <div class="gl-hero">
        <div class="gl-kicker">{escape(kicker)}</div>
        <div class="gl-title">{escape(titulo)}{acento_html}</div>
        <div class="gl-subtitle">{escape(subtitulo)}</div>
        <div class="gl-badges">{insignias_html}</div>
    </div>
    """)


def marca_lateral(nombre, detalle):
    """Logo y nombre para la barra lateral."""
    st.html(f"""
    <div class="gl-brand">
        <div class="gl-logo">🕸️</div>
        <div>
            <div class="gl-brand-name">{escape(nombre)}</div>
            <div class="gl-brand-sub">{escape(detalle)}</div>
        </div>
    </div>
    """)


def tarjeta(titulo, valor, detalle):
    """Tarjeta de métrica con número grande."""
    st.html(f"""
    <div class="gl-card">
        <div class="gl-card-label">{escape(str(titulo))}</div>
        <div class="gl-card-number">{escape(str(valor))}</div>
        <div class="gl-card-note">{escape(str(detalle))}</div>
    </div>
    """)


def chips(valores):
    """HTML con una fila de 'chips' de solo lectura."""
    if not valores:
        return '<div class="gl-muted">Todavía no hay elementos.</div>'
    cuerpo = "".join(
        f'<span class="gl-chip">{escape(str(v))}</span>' for v in valores
    )
    return f'<div class="gl-chips">{cuerpo}</div>'