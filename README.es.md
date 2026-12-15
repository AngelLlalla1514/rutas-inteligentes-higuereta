# Rutas Inteligentes: optimización del transporte urbano

🇬🇧 [Read in English](README.md) 🔗 **Demo en vivo:** https://rutas-inteligentes-higuereta.streamlit.app/

## 📸 Vista previa de la aplicación

| | |
|:---:|:---:|
| ![Mapa interactivo](docs/1_mapa_interactivo.png) | ![Grafo](docs/2_grafo_ruta_optima.png) |
| *Mapa interactivo: ruta óptima N1 → N3 → N4 en verde* | *Grafo: Dijkstra minimiza tiempo, no distancia* |
| ![Iteraciones de Dijkstra](docs/4_iteraciones_dijkstra.png) | ![Tabla de resultados](docs/3_tabla_dijkstra_resultados.png) |
| *Iteraciones de Dijkstra y cola de prioridad (`heapq`)* | *Tiempos mínimos desde el origen a todos los nodos* |
| ![Sin conflicto](docs/5_semaforos_sin_conflicto.png) | ![Con conflicto](docs/6_semaforos_con_conflicto.png) |
| *Simulador booleano: sin conflicto (Cnf = 0)* | *Simulador booleano: conflicto (Cnf = 1)* |

**El Óvalo Higuereta (Santiago de Surco, Lima) es una intersección de alto tráfico; este
proyecto mide y modela cómo reducir el tiempo de viaje.** Con datos de campo, construye un
modelo matemático y computacional que identifica una ruta alternativa más rápida, la cual
ahorra un **20.99 %** del tiempo de viaje al incluir la espera en los semáforos.

Proyecto del curso *Matemática Discreta y Geometría Analítica* (CIIN1300P),
Universidad Privada del Norte (UPN), 2026-I. El código reproduce, paso a paso, los cálculos del
informe técnico.

![Grafo ponderado de las intersecciones](figuras/fig2_grafo_ponderado.png)

## Qué contiene

| Módulo | Qué hace |
|---|---|
| `src/dijkstra.py` | Grafo ponderado, grados, matriz de adyacencia y algoritmo de **Dijkstra** con cola de prioridad (`heapq`), O((V+E) log V) |
| `src/boole.py` | **Álgebra de Boole** del sistema semafórico: tabla de verdad de 8 filas y simplificación `Cnf = (A ∧ B) ∨ (¬B ∧ C)` |
| `src/vectores.py` | **Geometría analítica**: magnitud, ángulos, producto punto, proyección e intersección de rectas |
| `src/analisis.py` | Comparación de rutas y mejora porcentual con y sin espera semafórica |
| `src/prediccion.py` | **Machine learning**: regresión lineal (scikit-learn) que predice la espera semafórica según el flujo vehicular y la integra a Dijkstra |
| `src/figuras.py` | Genera las figuras del informe con Matplotlib |
| `src/visual.py` | Figura dinámica de la ruta para la app web |
| `src/mapa.py` | Mapa interactivo con Folium y OpenStreetMap (capas clara, oscura y satélite) |
| `app.py` | **App web interactiva** con Streamlit |
| `src/datos.py` | Datos de campo: nodos GPS, tiempos, conteo vehicular y encuesta |

##  Descripción de la arquitectura

```mermaid
graph TD
    A["Datos de campo<br/>src/datos.py"] --> B["Dijkstra y Grafo<br/>src/dijkstra.py"]
    A --> C["Álgebra Booleana<br/>src/boole.py"]
    A --> D["Geometría Analítica<br/>src/vectores.py"]
    A --> E["Regresión ML<br/>src/prediccion.py"]
    B --> F["Análisis de Rutas<br/>src/analisis.py"]
    C --> F
    D --> F
    E --> F
    F --> G["Visualización<br/>src/figuras.py, src/mapa.py"]
    G --> H["App Web<br/>app.py + Streamlit"]
```
## Resultados principales

- **Ruta óptima (Dijkstra):** N1 → N3 → N4 tarda **5.0 min** de recorrido, frente a 6.0 min de la ruta actual (N1 → N2 → N4).
- **Mejora:** 16.67 % solo en recorrido; **20.99 %** al incluir la espera semafórica medida (20 s vs. 45 s).
- **Semáforos:** el conflicto vehicular se modela como `Cnf = (A ∧ B) ∨ (¬B ∧ C)`; la sincronización debe garantizar `Cnf = 0`.
- **Geometría:** las dos rutas convergen exactamente en N4 = (800, −50) m. La ruta óptima es más larga en distancia (≈1 186 m frente a ≈830 m) pero más rápida: Dijkstra minimiza el **tiempo**, no la distancia.

![Ruta óptima](figuras/fig5_ruta_optima.png)

## App web interactiva

```bash
streamlit run app.py             # o: python -m streamlit run app.py
```

Permite elegir origen y destino, cambiar el tiempo de cada tramo con sliders (para simular
congestión), ver la ruta óptima resaltada, las iteraciones de Dijkstra, un simulador de
semáforos con la expresión booleana y los datos de campo.

- **Mapa interactivo:** los nodos sobre un mapa real (coordenadas GPS), con la ruta óptima en verde, tiempos en cada tramo y capas clara, oscura y satélite.
- **Modo oscuro:** la app sigue el tema del usuario (menú ⋮ → Settings → Theme, o la preferencia de su sistema); el gráfico y el mapa se adaptan solos.

## Machine learning: espera semafórica y robustez de la ruta

Con los datos de campo (flujo vehicular y espera medida en los 5 nodos) se ajusta una
**regresión lineal simple** con scikit-learn:

`espera (s) = 0.096 · flujo (veh/30 min) + 4.6`  →  **R² = 0.93**, error medio con
validación cruzada *Leave-One-Out* ≈ **4.3 s**.

![Regresión flujo vs. espera](figuras/fig8_regresion_espera.png)

La espera predicha se suma al peso de cada arista y se vuelve a ejecutar Dijkstra bajo distintos
escenarios de demanda (×0.8 a ×2.0). Aquí el tiempo total **incluye la espera en los semáforos**,
por eso es mayor que los 5.0 min de recorrido indicados arriba:

| Demanda | Ruta óptima N1 → N4 | Tiempo (recorrido + semáforos) |
|---|---|---|
| ×0.8 | N1 → N3 → N4 | 6.04 min |
| ×1.0 | N1 → N3 → N4 | 6.26 min |
| ×1.5 | N1 → N3 → N4 | 6.82 min |
| ×2.0 | N1 → N3 → N4 | 7.37 min |

**Conclusión:** la ruta alternativa N1 → N3 → N4 sigue siendo la mejor aun si la demanda se
duplica, así que la recomendación del modelo es robusta.

**Límites (honestidad del modelo):** solo hay 5 observaciones de un único miércoles; la regresión
es una estimación piloto y no debe extrapolarse fuera de 192–445 vehículos. Con más días de
medición o datos de OSMnx, el modelo podría mejorarse (por ejemplo, con Random Forest).

## Cómo ejecutarlo

```bash
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py                   # imprime resultados y genera las figuras en figuras/
python main.py --sin-figuras     # solo imprime resultados
python -m pytest -q              # ejecuta las 13 pruebas automáticas
streamlit run app.py             # abre la app web interactiva en el navegador
```

Si tu sistema dice que `streamlit` no se reconoce (frecuente en Windows), usa
`python -m streamlit run app.py`.

## ✅ Evidencia de tests y calidad

- **13 pruebas automatizadas** (`pytest`) que validan:
  - El algoritmo de Dijkstra y las distancias mínimas
  - El álgebra booleana de los semáforos (8 filas de la tabla de verdad)
  - La regresión lineal de tiempos de espera (R² = 0.93)
  - La comparación de rutas y el cálculo de mejora porcentual
- **Código modular**: separación clara en `src/`, `tests/`, `app.py` y `main.py`
- **Licencia MIT** y entorno reproducible (`requirements.txt`)

## Limitaciones y trabajo futuro

- El grafo tiene solo 5 nodos y los datos corresponden a un único miércoles de 7:30 a 8:00 a. m. (estudio piloto).
- Próximos pasos: ampliar el grafo a 15 o más nodos con **OSMnx / NetworkX**, repetir las mediciones en varios días y calibrar los pesos con datos de tráfico dinámicos.

## Autor

**Angel Gabriel Llalla Espinoza** — Universidad Privada del Norte (UPN), Facultad de Ingeniería.
GitHub: [AngelLlalla1514](https://github.com/AngelLlalla1514)

Publicado bajo la [licencia MIT](LICENSE).
