"""App web interactiva — Rutas Inteligentes (Óvalo Higuereta, Lima).

Ejecutar:  streamlit run app.py
"""
import math

import pandas as pd
import streamlit as st

from src import analisis, boole
from src.datos import ARISTAS, CONTEO, ENCUESTA, EXPERIMENTO, NODOS
from src.dijkstra import construir_grafo, dijkstra, reconstruir_camino
from src.mapa import crear_mapa
from src.visual import figura_ruta

try:
    from streamlit_folium import st_folium
except ImportError:  # la app funciona sin el mapa si falta la librería
    st_folium = None


def tema_actual():
    """Tema activo del usuario ('claro' u 'oscuro'), según el menú de Streamlit o su sistema."""
    try:
        return "oscuro" if st.context.theme.type == "dark" else "claro"
    except Exception:
        return "claro"


st.set_page_config(page_title="Rutas Inteligentes — Óvalo Higuereta", page_icon="🚦",
                   layout="wide")

st.title("🚦 Rutas Inteligentes: optimización del transporte urbano")
st.caption("Óvalo Higuereta, Santiago de Surco (Lima) · Teoría de grafos, Dijkstra, "
           "álgebra de Boole y vectores · Proyecto UPN 2026-I")

# ----------------------------------------------------------------- barra lateral
nombres = {n: f"{n} · {d['nombre']}" for n, d in NODOS.items()}
st.sidebar.header("1. Elige la ruta")
origen = st.sidebar.selectbox("Origen", list(NODOS), index=0, format_func=nombres.get)
destino = st.sidebar.selectbox("Destino", list(NODOS), index=3, format_func=nombres.get)

st.sidebar.header("2. Apariencia del mapa")
estilo_mapa = st.sidebar.selectbox("Estilo del mapa", ["Automático (según el tema)", "Claro",
                                                       "Oscuro", "Satélite"])
st.sidebar.caption("Para el modo oscuro de toda la app: menú ⋮ (arriba a la derecha) → "
                   "Settings → Theme.")

st.sidebar.header("3. Ajusta los tiempos (min)")
st.sidebar.caption("Simula congestión: cambia el tiempo de un tramo y mira si la ruta óptima cambia.")
PESOS_ESTUDIO = {f"w_{u}_{v}": float(w) for u, v, w in ARISTAS}
for clave, w in PESOS_ESTUDIO.items():
    st.session_state.setdefault(clave, w)
if st.sidebar.button("Restablecer valores del estudio"):
    st.session_state.update(PESOS_ESTUDIO)
aristas = []
for u, v, _ in ARISTAS:
    peso = st.sidebar.slider(f"{u} ↔ {v}", 0.5, 12.0, step=0.5, key=f"w_{u}_{v}")
    aristas.append((u, v, peso))

# ----------------------------------------------------------------- cálculo
grafo = construir_grafo(aristas)
dist, pred, pasos = dijkstra(grafo, origen)

tema = tema_actual()
if estilo_mapa.startswith("Automático"):
    estilo_mapa = "Oscuro" if tema == "oscuro" else "Claro"

tab_ruta, tab_mapa, tab_it, tab_sem, tab_datos = st.tabs(
    ["🗺️ Ruta óptima", "🌍 Mapa interactivo", "🔢 Iteraciones de Dijkstra",
     "🚥 Semáforos (Boole)", "📊 Datos de campo"])

with tab_ruta:
    if origen == destino:
        st.info("Elige un origen y un destino distintos.")
    else:
        camino = reconstruir_camino(pred, origen, destino)
        izq, der = st.columns([3, 2])
        with izq:
            st.pyplot(figura_ruta(aristas, camino, origen, destino, tema))
        with der:
            st.metric("Tiempo mínimo", f"{dist[destino]:g} min")
            st.markdown("**Ruta óptima:** " + " → ".join(camino))
            # comparación con la otra ruta de referencia del estudio (solo N1 → N4)
            if (origen, destino) == ("N1", "N4"):
                actual = sum(w for u, v, w in aristas
                             if frozenset((u, v)) in ({frozenset(("N1", "N2")),
                                                       frozenset(("N2", "N4"))}))
                ahorro = actual - dist[destino]
                st.metric("Ruta actual (N1→N2→N4)", f"{actual:g} min",
                          delta=f"{-ahorro:g} min con la ruta óptima", delta_color="inverse")
                if ahorro <= 0:
                    st.warning("Con estos tiempos la ruta por N2 ya no es más lenta: "
                               "la ruta óptima coincide con la actual o es igual de rápida.")
            st.caption("Dijkstra minimiza el **tiempo**, no la distancia: la ruta ganadora "
                       "puede ser más larga en metros y aun así más rápida.")
        st.subheader("Tiempo mínimo desde el origen a todos los nodos")
        st.dataframe(pd.DataFrame({"Nodo": [nombres[n] for n in NODOS],
                                   "Tiempo mínimo (min)": [dist[n] for n in NODOS]}),
                     hide_index=True, width="stretch")

with tab_mapa:
    if origen == destino:
        st.info("Elige un origen y un destino distintos para ver la ruta en el mapa.")
    elif st_folium is None:
        st.warning("Instala `streamlit-folium` para ver el mapa: pip install streamlit-folium")
    else:
        camino_mapa = reconstruir_camino(pred, origen, destino)
        st.markdown(f"**Ruta óptima:** {' → '.join(camino_mapa)} · **{dist[destino]:g} min**")
        st_folium(crear_mapa(aristas, camino_mapa, origen, destino, dist, estilo_mapa),
                  height=520, use_container_width=True, returned_objects=[])
        st.caption("Pasa el cursor sobre un tramo para ver su tiempo y haz clic en un nodo "
                   "para ver el tiempo mínimo desde el origen. Usa el botón de capas del mapa "
                   "para cambiar entre claro, oscuro y satélite.")

with tab_it:
    st.write("Cada fila muestra las distancias después de visitar un nodo "
             "(∞ = aún no alcanzado).")
    filas = []
    for i, (nodo, d) in enumerate(pasos, start=1):
        fila = {"Iteración": i, "Nodo visitado": nodo}
        fila.update({f"d({n})": ("∞" if math.isinf(d[n]) else f"{d[n]:g}") for n in NODOS})
        filas.append(fila)
    st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch")
    st.code("while cola:\n    d_u, u = heapq.heappop(cola)\n    ...\n"
            "    for v, peso in grafo[u].items():\n"
            "        if d_u + peso < dist[v]:\n            dist[v] = d_u + peso", language="python")

with tab_sem:
    st.write("Activa o desactiva cada semáforo y comprueba si hay **conflicto**: "
             "`Cnf = (A ∧ B) ∨ (¬B ∧ C)`")
    c1, c2, c3 = st.columns(3)
    a = c1.toggle("A · Norte-Sur en verde", value=True)
    b = c2.toggle("B · Este-Oeste en verde", value=False)
    c = c3.toggle("C · Giro a la izquierda en verde", value=False)
    causa = boole.CAUSAS[(int(a), int(b), int(c))]
    if boole.conflicto_simplificado(a, b, c):
        st.error(f"⚠️ CONFLICTO — {causa}")
    else:
        st.success(f"✅ Sin conflicto — {causa}")
    tabla = pd.DataFrame(
        [{"A (N-S)": x, "B (E-O)": y, "C (giro)": z, "¿Conflicto?": "SÍ" if k else "NO",
          "Causa": t} for x, y, z, k, t in boole.tabla_verdad()])
    st.dataframe(tabla, hide_index=True, width="stretch")

with tab_datos:
    st.subheader("Conteo vehicular (30 min en hora punta)")
    conteo = pd.DataFrame(CONTEO).T.rename(columns={"autos": "Autos", "buses": "Buses/micros",
                                                    "motos": "Motos lineales"})
    st.bar_chart(conteo[["Autos", "Buses/micros", "Motos lineales"]])
    res = analisis.comparar_rutas(EXPERIMENTO)
    m1, m2, m3 = st.columns(3)
    m1.metric("Mejora solo en recorrido", f"{res['mejora_recorrido']:.2f} %")
    m2.metric("Mejora con espera semafórica", f"{res['mejora_total']:.2f} %")
    m3.metric("Tiempo total actual → óptima",
              f"{res['total_actual']:.2f} → {res['total_optima']:.2f} min")
    st.subheader("Encuesta de validación (n = 10)")
    enc = pd.DataFrame({f"P{k}": dict(zip(["Sí", "No", "Tal vez"], v[1]))
                        for k, v in ENCUESTA.items()}).T
    st.bar_chart(enc)
    st.caption("Estudio piloto: mediciones de un solo día (miércoles, 7:30–8:00 a. m.).")

st.divider()
st.caption("Código y pruebas en el repositorio del proyecto · Hecho con Python, "
           "Streamlit y Matplotlib.")
