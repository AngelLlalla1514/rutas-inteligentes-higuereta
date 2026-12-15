"""Mapa interactivo (Folium + OpenStreetMap) con los nodos y la ruta óptima."""
import folium

from .datos import NODOS

VERDE, VERDE_OSC, ROJO, AZUL, GRIS = "#2E9E4F", "#1B5E20", "#C00000", "#4472C4", "#808080"

# Mapa base: OpenStreetMap (no requiere clave de API). El modo oscuro reutiliza esas mismas
# teselas aplicando un filtro CSS (invertir + rotar el tono), así no depende de terceros.
ESTILOS = ("Claro", "Oscuro", "Satélite")
_OSM = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
_OSM_ATTR = "© OpenStreetMap contributors"
_CSS_OSCURO = ("<style>.tiles-oscuros{filter:invert(1) hue-rotate(180deg) "
               "brightness(0.95) contrast(0.9) saturate(0.7);}</style>")
_ESRI = ("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/"
         "MapServer/tile/{z}/{y}/{x}")


def crear_mapa(aristas, camino, origen, destino, dist, estilo="Claro"):
    """Devuelve un folium.Map con aristas (peso en el tooltip), nodos y la ruta óptima.

    estilo: "Claro", "Oscuro" o "Satélite" (capa inicial; las tres se pueden
    cambiar desde el control de capas del propio mapa).
    """
    lat = sum(d["lat"] for d in NODOS.values()) / len(NODOS)
    lon = sum(d["lon"] for d in NODOS.values()) / len(NODOS)
    mapa = folium.Map(location=[lat, lon], zoom_start=16, tiles=None, control_scale=True)

    mapa.get_root().header.add_child(folium.Element(_CSS_OSCURO))
    orden = [estilo] + [e for e in ESTILOS if e != estilo]
    for nombre in orden:
        visible = nombre == estilo
        if nombre == "Satélite":
            folium.TileLayer(tiles=_ESRI, attr="Esri, Maxar, Earthstar Geographics",
                             name="Satélite", show=visible).add_to(mapa)
        else:
            folium.TileLayer(tiles=_OSM, attr=_OSM_ATTR, name=nombre, show=visible,
                             max_zoom=19,
                             class_name="tiles-oscuros" if nombre == "Oscuro" else "").add_to(mapa)

    en_camino = {frozenset(par) for par in zip(camino, camino[1:])}
    capa_aristas = folium.FeatureGroup(name="Tramos (tiempo en min)").add_to(mapa)
    for u, v, w in aristas:
        optima = frozenset((u, v)) in en_camino
        folium.PolyLine(
            [(NODOS[u]["lat"], NODOS[u]["lon"]), (NODOS[v]["lat"], NODOS[v]["lon"])],
            color=VERDE if optima else GRIS, weight=7 if optima else 3,
            opacity=0.95 if optima else 0.7,
            tooltip=f"{u} ↔ {v}: {w:g} min" + (" · ruta óptima" if optima else ""),
        ).add_to(capa_aristas)

    capa_nodos = folium.FeatureGroup(name="Nodos").add_to(mapa)
    for n, d in NODOS.items():
        color = ROJO if n == origen else VERDE_OSC if n == destino else (
            AZUL if n in camino else GRIS)
        tiempo = dist.get(n)
        texto = f"<b>{n}</b> · {d['nombre']}<br>Tiempo mínimo desde {origen}: {tiempo:g} min"
        folium.CircleMarker(
            [d["lat"], d["lon"]], radius=11, color="white", weight=2, fill=True,
            fill_color=color, fill_opacity=1, tooltip=f"{n} · {d['nombre']}",
            popup=folium.Popup(texto, max_width=260),
        ).add_to(capa_nodos)
        folium.Marker(
            [d["lat"], d["lon"]],
            icon=folium.DivIcon(html=f'<div style="font:700 11px Arial;color:white;'
                                     f'width:22px;text-align:center;margin:-8px 0 0 -11px">{n[1]}</div>'),
        ).add_to(capa_nodos)

    folium.LayerControl(collapsed=True).add_to(mapa)
    lats = [d["lat"] for d in NODOS.values()]
    lons = [d["lon"] for d in NODOS.values()]
    mapa.fit_bounds([[min(lats), min(lons)], [max(lats), max(lons)]], padding=(30, 30))
    return mapa
