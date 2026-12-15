# Smart Routes: Urban Transport Optimization

🇪🇸 [Leer en español](README.es.md) · 🇷🇺 [Краткое описание на русском](#краткое-описание-на-русском) 🔗 **Live demo:** https://rutas-inteligentes-higuereta.streamlit.app/

## 📸 Application Preview

| | |
|:---:|:---:|
| ![Interactive map](docs/1_mapa_interactivo.png) | ![Graph](docs/2_grafo_ruta_optima.png) |
| *Interactive map: optimal route N1 → N3 → N4 in green* | *Graph: Dijkstra minimizes time, not distance* |
| ![Dijkstra iterations](docs/4_iteraciones_dijkstra.png) | ![Results table](docs/3_tabla_dijkstra_resultados.png) |
| *Dijkstra iterations and priority queue (`heapq`)* | *Minimum times from origin to all nodes* |
| ![No conflict](docs/5_semaforos_sin_conflicto.png) | ![Conflict](docs/6_semaforos_con_conflicto.png) |
| *Boolean traffic light simulator: no conflict (Cnf = 0)* | *Boolean traffic light simulator: conflict (Cnf = 1)* |

**The Óvalo Higuereta (Santiago de Surco, Lima) is a high-traffic intersection; this project
measures and models how to reduce travel time there.** Using field data, it builds a
mathematical and computational model that identifies a faster alternative route, which saves
**20.99 %** of travel time once traffic-light waiting is included.

Course project for *Discrete Mathematics and Analytic Geometry* (CIIN1300P),
Universidad Privada del Norte (UPN), 2026-I. The code reproduces, step by step, the
calculations of the technical report.

![Weighted graph of the intersections](figuras/fig2_grafo_ponderado.png)

## What is inside

| Module | What it does |
|---|---|
| `src/dijkstra.py` | Weighted graph, degrees, adjacency matrix and **Dijkstra's algorithm** with a priority queue (`heapq`), O((V+E) log V) |
| `src/boole.py` | **Boolean algebra** of the traffic-light system: 8-row truth table and simplification `Cnf = (A ∧ B) ∨ (¬B ∧ C)` |
| `src/vectores.py` | **Analytic geometry**: magnitude, angles, dot product, projection and line intersection |
| `src/analisis.py` | Route comparison and percentage improvement, with and without traffic-light waiting |
| `src/prediccion.py` | **Machine learning**: linear regression (scikit-learn) that predicts waiting time from traffic flow and feeds it into Dijkstra |
| `src/figuras.py` | Generates the report figures with Matplotlib |
| `src/visual.py` | Dynamic route figure for the web app |
| `src/mapa.py` | Interactive map with Folium and OpenStreetMap (light, dark and satellite layers) |
| `app.py` | **Interactive web app** built with Streamlit |
| `src/datos.py` | Field data: GPS nodes, travel times, vehicle counts and survey |

## Architecture Overview

```mermaid
graph TD
    A["Field Data<br/>src/datos.py"] --> B["Dijkstra & Graph<br/>src/dijkstra.py"]
    A --> C["Boolean Algebra<br/>src/boole.py"]
    A --> D["Analytic Geometry<br/>src/vectores.py"]
    A --> E["ML Regression<br/>src/prediccion.py"]
    B --> F["Route Analysis<br/>src/analisis.py"]
    C --> F
    D --> F
    E --> F
    F --> G["Visualization<br/>src/figuras.py, src/mapa.py"]
    G --> H["Web App<br/>app.py + Streamlit"]
```
## Main results

- **Optimal route (Dijkstra):** N1 → N3 → N4 takes **5.0 min** of driving, versus 6.0 min for the current route (N1 → N2 → N4).
- **Improvement:** 16.67 % on driving time alone; **20.99 %** once the measured traffic-light waiting is included (20 s vs. 45 s).
- **Traffic lights:** the vehicle conflict is modeled as `Cnf = (A ∧ B) ∨ (¬B ∧ C)`; synchronization must guarantee `Cnf = 0`.
- **Geometry:** both routes converge exactly at N4 = (800, −50) m. The optimal route is longer in distance (≈1,186 m vs. ≈830 m) but faster, because Dijkstra minimizes **time**, not distance.

![Optimal route](figuras/fig5_ruta_optima.png)

## Interactive web app

```bash
streamlit run app.py             # or: python -m streamlit run app.py
```

You can choose the origin and destination, change the travel time of each segment with sliders
(to simulate congestion), see the highlighted optimal route, the Dijkstra iterations, a
traffic-light simulator with the Boolean expression, and the field data.

- **Interactive map:** the nodes on a real map (GPS coordinates), with the optimal route in green, times on each segment, and light, dark and satellite layers.
- **Dark mode:** the app follows the user's theme (⋮ menu → Settings → Theme, or the system preference); the chart and the map adapt automatically.

## Machine learning: waiting time and route robustness

Using the field data (traffic flow and measured waiting time at the 5 nodes), a **simple linear
regression** is fitted with scikit-learn:

`waiting time (s) = 0.096 · flow (vehicles / 30 min) + 4.6`  →  **R² = 0.93**, mean error under
*Leave-One-Out* cross-validation ≈ **4.3 s**.

![Flow vs. waiting time regression](figuras/fig8_regresion_espera.png)

The predicted waiting time is added to the weight of each edge, and Dijkstra is run again under
different demand scenarios (×0.8 to ×2.0). Here the total time **includes traffic-light waiting**,
which is why it is higher than the 5.0 min of driving time reported above:

| Demand | Optimal route N1 → N4 | Time (driving + traffic lights) |
|---|---|---|
| ×0.8 | N1 → N3 → N4 | 6.04 min |
| ×1.0 | N1 → N3 → N4 | 6.26 min |
| ×1.5 | N1 → N3 → N4 | 6.82 min |
| ×2.0 | N1 → N3 → N4 | 7.37 min |

**Conclusion:** the alternative route N1 → N3 → N4 remains the best even if demand doubles, so
the model's recommendation is robust.

**Limits (an honest model):** there are only 5 observations from a single Wednesday, so the
regression is a pilot estimate and should not be extrapolated outside 192–445 vehicles. With
more measurement days or OSMnx data, the model could be improved (for example, with a Random
Forest).

## How to run it

```bash
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py                   # prints results and generates the figures in figuras/
python main.py --sin-figuras     # prints results only
python -m pytest -q              # runs the 13 automated tests
streamlit run app.py             # opens the interactive web app in your browser
```

If your system says `streamlit` is not recognized (common on Windows), use
`python -m streamlit run app.py` instead.

## ✅ Tests and Quality Assurance

- **13 automated tests** (`pytest`) covering:
  - Dijkstra's algorithm and shortest path distances
  - Traffic light boolean algebra (8-row truth table)
  - Linear regression for waiting times (R² = 0.93)
  - Route comparison and percentage improvement
- **Modular code**: clean separation in `src/`, `tests/`, `app.py`, `main.py`
- **MIT License** and reproducible environment (`requirements.txt`)

## Limitations and future work

- The graph has only 5 nodes, and the data come from a single Wednesday, 7:30–8:00 a.m. (pilot study).
- Next steps: expand the graph to 15 or more nodes with **OSMnx / NetworkX**, repeat the measurements on several days, and calibrate the weights with dynamic traffic data.

## Author

**Angel Gabriel Llalla Espinoza** — Universidad Privada del Norte (UPN), Faculty of Engineering.
GitHub: [AngelLlalla1514](https://github.com/AngelLlalla1514)

Released under the [MIT License](LICENSE).

---

## Краткое описание на русском

🔗 **Демо онлайн:** https://rutas-inteligentes-higuereta.streamlit.app/

**Умные маршруты: оптимизация городского транспорта.** Математическая и компьютерная модель
для сокращения времени поездки на площади Овало Игерета (Лима, Перу). Используются алгоритм
Дейкстры, булева алгебра светофоров, аналитическая геометрия и линейная регрессия
(машинное обучение) на реальных данных полевого исследования.

**Результат:** альтернативный маршрут N1 → N3 → N4 сокращает время в пути на **20,99 %** с учётом
ожидания на светофорах. Модель устойчива: маршрут остаётся лучшим даже при удвоении потока
транспорта. Ограничение: данные собраны за одно утро (пилотное исследование из 5 узлов).
