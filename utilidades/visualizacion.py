"""Visualizador interactivo de grafos de GraphLab TC.

Mantiene la API existente: figura_grafo(grafo) -> plotly.graph_objects.Figure.
La última traza de toda figura contiene los nodos (compatibilidad con
explorador.py). Funciones nuevas:

    figura_recorrido(...)  estado de un paso de BFS/DFS y ruta final.
    figura_cobertura(...)  selección de Vertex Cover, aristas sin cubrir
                           y conjunto independiente complementario.
"""

import math

import networkx as nx
import plotly.graph_objects as go


# Paleta (coincide con estilos/explorador.css)
ARISTA = "#6F8DBA"
NODO = "#3E7BE0"
BORDE_NODO = "#A5CEFF"
CIAN = "#22D3EE"
NARANJA = "#FB923C"
VIOLETA = "#A78BFA"
ROJO = "#F87171"
TEXTO = "#FFFFFF"
TEXTO_OSCURO = "#04121F"
TRANSPARENTE = "rgba(0,0,0,0)"
FUENTE = "JetBrains Mono, Consolas, monospace"


def _posiciones(grafo, distribucion):
    """Calcula posiciones estables y legibles, sin alterar el grafo recibido."""
    total = grafo.number_of_nodes()
    if total == 0:
        return {}
    if total == 1:
        return {next(iter(grafo.nodes)): (0.0, 0.0)}

    if distribucion == "auto":
        distribucion = "jerarquica" if nx.is_directed_acyclic_graph(grafo) and total <= 28 else "organica"

    if distribucion == "jerarquica":
        if nx.is_directed_acyclic_graph(grafo):
            niveles = [sorted(nivel, key=str) for nivel in nx.topological_generations(grafo)]
            numero_niveles = len(niveles)
            posiciones = {}
            for indice, nivel in enumerate(niveles):
                x = -1.13 + 2.26 * indice / max(1, numero_niveles - 1)
                for fila, nodo in enumerate(nivel):
                    # Se distribuyen los nodos del mismo nivel sin amontonarlos.
                    y = 0.0 if len(nivel) == 1 else 0.98 - 1.96 * fila / (len(nivel) - 1)
                    posiciones[nodo] = (x, y)
            return posiciones
        distribucion = "organica"  # Los grafos con ciclos no tienen orden topológico.

    if distribucion == "circular":
        lista = sorted(grafo.nodes, key=str)
        return {
            nodo: (1.0 * math.cos(2 * math.pi * i / total),
                   1.0 * math.sin(2 * math.pi * i / total))
            for i, nodo in enumerate(lista)
        }

    if distribucion not in {"organica", "auto"}:
        raise ValueError("Distribución no admitida. Usa auto, jerarquica, organica o circular.")

    # Semilla fija: la distribución no salta al cambiar de página.
    pos = nx.spring_layout(grafo, seed=42, iterations=140, k=1.3 / math.sqrt(total))
    return {n: (float(p[0]), float(p[1])) for n, p in pos.items()}


def _arista(figura, origen, destino, posiciones, es_bidireccional):
    """Dibuja una flecha cuyo extremo no queda oculto dentro del nodo."""
    x0, y0 = posiciones[origen]
    x1, y1 = posiciones[destino]
    dx, dy = x1 - x0, y1 - y0
    distancia = math.hypot(dx, dy)
    if distancia < 1e-6:
        return

    ux, uy = dx / distancia, dy / distancia
    # Ajuste pequeño para no tapar el borde de los círculos.
    margen = min(0.135, distancia * 0.23)
    inicio = (x0 + ux * margen, y0 + uy * margen)
    fin = (x1 - ux * margen, y1 - uy * margen)

    if es_bidireccional:
        # Las direcciones opuestas siguen curvas distintas.
        normal_x, normal_y = -uy, ux
        curvatura = min(0.18, distancia * 0.17)
        control = ((inicio[0] + fin[0]) / 2 + normal_x * curvatura,
                   (inicio[1] + fin[1]) / 2 + normal_y * curvatura)
        puntos = []
        for i in range(17):
            t = i / 16
            x = (1 - t) ** 2 * inicio[0] + 2 * (1 - t) * t * control[0] + t * t * fin[0]
            y = (1 - t) ** 2 * inicio[1] + 2 * (1 - t) * t * control[1] + t * t * fin[1]
            puntos.append((x, y))
        figura.add_trace(go.Scatter(
            x=[p[0] for p in puntos], y=[p[1] for p in puntos],
            mode="lines", line=dict(color=ARISTA, width=2.1),
            hoverinfo="skip", showlegend=False,
        ))
        # Flecha corta tangente a la curva, evitando una segunda línea recta.
        inicio_flecha = puntos[-3]
    else:
        inicio_flecha = inicio

    figura.add_annotation(
        x=fin[0], y=fin[1], ax=inicio_flecha[0], ay=inicio_flecha[1],
        xref="x", yref="y", axref="x", ayref="y",
        showarrow=True, text="", arrowhead=2, arrowsize=1.35,
        arrowwidth=2.1, arrowcolor=ARISTA,
    )


def _linea_simple(figura, a, b, posiciones):
    """Arista sin dirección (para Vertex Cover)."""
    (x0, y0), (x1, y1) = posiciones[a], posiciones[b]
    figura.add_trace(go.Scatter(
        x=[x0, x1], y=[y0, y1], mode="lines",
        line=dict(color=ARISTA, width=2.2),
        hoverinfo="skip", showlegend=False,
    ))


def _red(grafo):
    red = nx.DiGraph()
    red.add_nodes_from(grafo["vertices"])
    red.add_edges_from(tuple(arista) for arista in grafo["aristas"])
    return red


def figura_grafo(grafo, distribucion="auto", dirigido=True):
    """Devuelve el grafo en Plotly. No altera vértices ni aristas.

    distribucion: 'auto' | 'jerarquica' | 'organica' | 'circular'.
    dirigido=False dibuja las aristas sin flecha (útil en Vertex Cover).
    La última traza contiene los nodos, por compatibilidad con explorador.py.
    """
    red = _red(grafo)
    posiciones = _posiciones(red, distribucion)
    figura = go.Figure()

    # Cuadrícula fina: guía visual, sin competir con las conexiones.
    for coordenada in (-1.0, -0.5, 0.0, 0.5, 1.0):
        figura.add_shape(type="line", x0=coordenada, x1=coordenada,
                         y0=-1.27, y1=1.27,
                         line=dict(color="rgba(115,147,187,0.055)", width=1),
                         layer="below")
        figura.add_shape(type="line", x0=-1.31, x1=1.31,
                         y0=coordenada, y1=coordenada,
                         line=dict(color="rgba(115,147,187,0.055)", width=1),
                         layer="below")

    if dirigido:
        for origen, destino in red.edges:
            _arista(figura, origen, destino, posiciones, red.has_edge(destino, origen))
    else:
        for a, b in sorted({tuple(sorted(e, key=str)) for e in red.edges}):
            _linea_simple(figura, a, b, posiciones)

    nodos = list(red.nodes)
    if nodos:
        xs = [posiciones[n][0] for n in nodos]
        ys = [posiciones[n][1] for n in nodos]
        # Doble aureola de luz. La última traza seguirá siendo la de los nodos.
        for tamano, opacidad in ((86, 0.07), (66, 0.13)):
            figura.add_trace(go.Scatter(
                x=xs, y=ys, mode="markers",
                marker=dict(size=tamano, color=f"rgba(61,144,255,{opacidad})"),
                hoverinfo="skip", showlegend=False,
            ))
        figura.add_trace(go.Scatter(
            x=xs, y=ys, mode="markers+text",
            text=nodos, textposition="middle center",
            textfont=dict(color=TEXTO, size=15, family=FUENTE),
            marker=dict(size=46, color=NODO,
                        line=dict(width=3, color=BORDE_NODO)),
            customdata=[[red.in_degree(n), red.out_degree(n)] for n in nodos],
            hovertemplate=("<b>Vértice %{text}</b><br>Entrantes: %{customdata[0]}"
                           "<br>Salientes: %{customdata[1]}<extra></extra>"),
            showlegend=False,
        ))

    figura.update_layout(
        template="plotly_dark", height=520,
        paper_bgcolor=TRANSPARENTE, plot_bgcolor=TRANSPARENTE,
        margin=dict(l=14, r=14, t=20, b=14),
        font=dict(color="#ECF5FF"),
        hoverlabel=dict(bgcolor="#1B3353", font_color="#FFFFFF", bordercolor="#41658C"),
        xaxis=dict(visible=False, range=[-1.38, 1.38], fixedrange=False),
        yaxis=dict(visible=False, range=[-1.39, 1.39], scaleanchor="x", scaleratio=1,
                   fixedrange=False),
        showlegend=False,
    )
    return figura


def _estilo_nodos(red, visitados, frontera, actual, origen, destino):
    """Colores, bordes, anchos y color de texto de cada nodo."""
    colores, bordes, anchos, textos = [], [], [], []
    for nodo in red.nodes:
        color, borde, ancho, texto = NODO, BORDE_NODO, 3, TEXTO
        if nodo in visitados:
            color, texto = CIAN, TEXTO_OSCURO
        if nodo in frontera:
            borde, ancho = NARANJA, 5
        if nodo == actual:
            color, borde, texto = NARANJA, "#FFD2A8", TEXTO_OSCURO
        if nodo == origen:
            borde, ancho = CIAN, 6
        if nodo == destino:
            borde, ancho = NARANJA, 6
        colores.append(color)
        bordes.append(borde)
        anchos.append(ancho)
        textos.append(texto)
    return colores, bordes, anchos, textos


def _agregar_animacion(figura, red, posiciones, pasos, ruta, origen, destino):
    """Botones Animar/Reiniciar: reproduce los pasos y mueve un punto
    por la ruta final. La animación ocurre en el navegador."""
    indice_nodos = len(figura.data) - 1
    indice_viajero = indice_nodos + 1

    figura.add_trace(go.Scatter(
        x=[], y=[], mode="markers",
        marker=dict(size=15, color="#FFFFFF",
                    line=dict(width=4, color=NARANJA)),
        hoverinfo="skip", showlegend=False,
    ))

    def estado(visitados, frontera, actual):
        c, b, w, t = _estilo_nodos(red, visitados, frontera, actual,
                                   origen, destino)
        return go.Scatter(
            marker=dict(color=c, line=dict(color=b, width=w)),
            textfont=dict(color=t),
        )

    frames = [go.Frame(
        name="inicio",
        traces=[indice_nodos, indice_viajero],
        data=[estado(set(), set(), None), go.Scatter(x=[], y=[])],
    )]

    for i, dato in enumerate(pasos, 1):
        datos = estado(set(dato["visitados"]), set(dato["frontera"]),
                       dato["actual"])
        for r in range(4):            # cada paso dura 4 cuadros
            frames.append(go.Frame(name=f"p{i}_{r}",
                                   traces=[indice_nodos], data=[datos]))

    if len(ruta) >= 2:                # el punto viaja por la ruta final
        recorrido = [posiciones[ruta[0]]]
        for a, b in zip(ruta, ruta[1:]):
            (x0, y0), (x1, y1) = posiciones[a], posiciones[b]
            for k in range(1, 7):
                t = k / 6
                recorrido.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        for j, (x, y) in enumerate(recorrido):
            frames.append(go.Frame(name=f"v{j}", traces=[indice_viajero],
                                   data=[go.Scatter(x=[x], y=[y])]))

    figura.frames = frames

    reproducir = dict(frame=dict(duration=150, redraw=True),
                      transition=dict(duration=0),
                      fromcurrent=False, mode="immediate")
    reiniciar = dict(frame=dict(duration=0, redraw=True),
                     transition=dict(duration=0), mode="immediate")

    figura.update_layout(
        margin=dict(l=14, r=14, t=50, b=14),
        updatemenus=[dict(
            type="buttons", direction="left", showactive=False,
            x=0.0, y=1.0, xanchor="left", yanchor="bottom",
            bgcolor="#1B3353", bordercolor="#41658C",
            font=dict(color="#ECF5FF", size=12),
            pad=dict(t=4, r=6, l=6, b=4),
            buttons=[
                dict(label="▶ Animar recorrido", method="animate",
                     args=[None, reproducir]),
                dict(label="↺ Reiniciar", method="animate",
                     args=[["inicio"], reiniciar]),
            ],
        )],
    )


def figura_recorrido(grafo, visitados, frontera, actual, ruta,
                     origen=None, destino=None, distribucion="auto",
                     pasos=None):
    """Grafo con el estado de un paso de BFS/DFS.

    visitados, frontera: conjuntos de vértices.   actual: vértice o None.
    ruta: lista de vértices (vacía hasta el último paso).
    pasos: si se entrega la lista de pasos del algoritmo, la figura
    incluye el botón "Animar recorrido".
    Colores: cian = visitado, naranja = actual, borde naranja = frontera.
    """
    figura = figura_grafo(grafo, distribucion)
    if not figura.data:
        return figura

    red = _red(grafo)
    posiciones = _posiciones(red, distribucion)

    colores, bordes, anchos, textos = _estilo_nodos(
        red, visitados, frontera, actual, origen, destino
    )

    nodos = figura.data[-1]          # la última traza son los nodos
    nodos.marker.color = colores
    nodos.marker.line.color = bordes
    nodos.marker.line.width = anchos
    nodos.textfont.color = textos

    for a, b in zip(ruta, ruta[1:]):  # ruta final resaltada
        x0, y0 = posiciones[a]
        x1, y1 = posiciones[b]
        figura.add_annotation(
            x=x1, y=y1, ax=x0, ay=y0,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, text="", arrowhead=2, arrowsize=1.4,
            arrowwidth=4.5, arrowcolor=NARANJA,
            standoff=26, startstandoff=26,
        )

    if pasos:
        _agregar_animacion(figura, red, posiciones, pasos, ruta,
                           origen, destino)

    return figura


def figura_cobertura(grafo, seleccion, sin_cubrir=(),
                     mostrar_independientes=False, distribucion="auto"):
    """Grafo no dirigido con una selección de Vertex Cover.

    seleccion: vértices elegidos (violeta).
    sin_cubrir: aristas (a, b) que la selección no cubre (rojo).
    mostrar_independientes: resalta V \\ S con borde cian.
    """
    figura = figura_grafo(grafo, distribucion, dirigido=False)
    if not figura.data:
        return figura

    red = _red(grafo)
    posiciones = _posiciones(red, distribucion)
    elegidos = set(seleccion)

    for a, b in sin_cubrir:           # líneas rojas bajo los nodos
        (x0, y0), (x1, y1) = posiciones[a], posiciones[b]
        figura.add_shape(type="line", x0=x0, y0=y0, x1=x1, y1=y1,
                         line=dict(color=ROJO, width=5), layer="below")

    colores, bordes, anchos, textos = [], [], [], []
    for nodo in red.nodes:
        color, borde, ancho, texto = NODO, BORDE_NODO, 3, TEXTO
        if nodo in elegidos:
            color, borde, texto = VIOLETA, "#DDD2FF", TEXTO_OSCURO
        elif mostrar_independientes and elegidos:
            borde, ancho = CIAN, 6
        colores.append(color)
        bordes.append(borde)
        anchos.append(ancho)
        textos.append(texto)

    nodos = figura.data[-1]
    nodos.marker.color = colores
    nodos.marker.line.color = bordes
    nodos.marker.line.width = anchos
    nodos.textfont.color = textos
    return figura