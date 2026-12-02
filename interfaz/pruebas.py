"""Pantalla de pruebas: ejecuta los casos y muestra esperado vs. obtenido."""

import streamlit as st

from utilidades.autopruebas import ejecutar_pruebas
from utilidades.ui import encabezado


def mostrar_pruebas():
    encabezado(
        "PRUEBAS",
        "Todo lo que la app",
        "comprueba por ti",
        "Cada caso compara el resultado esperado con el obtenido.",
        ["En vivo", "BFS · DFS · Cobertura"],
    )

    resultados = ejecutar_pruebas()
    aprobadas = sum(1 for r in resultados if r["Resultado"] == "✓")

    st.metric("Pruebas aprobadas", f"{aprobadas} de {len(resultados)}")

    if aprobadas == len(resultados):
        st.success("Todo funciona como se espera.")
    else:
        st.error("Hay pruebas que no pasaron. Revisa la columna Resultado.")

    st.dataframe(resultados, hide_index=True, width="stretch")