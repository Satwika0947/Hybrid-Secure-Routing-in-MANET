# Project Documentation — Hybrid Secure Routing in MANET

**Live Application:** https://hybrid-secure-routing-manet.onrender.com/  
**Source Repository:** https://github.com/Satwika0947/Hybrid-Secure-Routing-in-MANET  
**Author / GitHub:** [Satwika0947](https://github.com/Satwika0947)

---

## 1. Abstract

Mobile Ad Hoc Networks (MANETs) enable wireless devices to communicate without fixed infrastructure or centralized routers. Because nodes move freely, rely on limited battery energy, and operate in open environments, routing protocols face two major challenges: **maintaining efficient multi-hop paths** and **protecting data from malicious nodes**.

This project implements a **Hybrid Secure Routing Framework** in Python with an interactive Streamlit dashboard. At each simulation step, the framework groups nodes into energy-based clusters, filters out malicious and depleted nodes from the routing graph, discovers multiple candidate paths using Breadth-First Search (BFS), prioritizes cluster-assisted paths over direct routes, and selects the optimal secure path using a GSO-inspired multi-factor scoring function. Performance is evaluated through Packet Delivery Ratio (PDR), end-to-end delay, energy consumption, and security distribution charts.

---

## 2. Problem Statement & Objectives

### Problem Statement
Traditional shortest-path routing in MANETs does not inherently account for compromised nodes or residual battery levels. Routing through malicious nodes causes packet loss and security breaches, while repeatedly using low-energy nodes causes premature network partitioning.

### Objectives
1. Build a modular MANET simulation framework in Python representing node coordinates, residual energy, roles, and malicious status.
2. Organize trusted nodes into clusters with energy-based Cluster Head (CH) election and Gateway (GW) identification.
3. Exclude malicious and dead nodes from route discovery to ensure secure multi-hop forwarding.
4. Combine cluster-based routing with direct fallback routing (`hybrid_route`).
5. Rank secure candidate paths using a weighted optimization score covering distance, hop count, average node energy, and trust.
6. Provide an accessible web interface for configuring parameters, uploading custom CSV topologies, and visualizing network metrics.

---

## 3. System Architecture & Workflow

```mermaid
flowchart TD
    A["Input: Random Nodes or CSV Upload"] --> B["Simulation Loop (simulate.py)"]
    B --> C["Energy-Based Clustering (clustering.py)"]
    C --> D["Pick Random Trusted Source & Destination"]
    D --> E["Security Filter: Exclude Malicious & Dead Nodes (security.py)"]
    E --> F["Build Trusted Adjacency Graph & BFS Paths (routing.py)"]
    F --> G{"Cluster-Based Paths Available?"}
    G -- Yes --> H["Select Candidate Paths via CH / GW (hybrid-cluster)"]
    G -- No --> I["Fallback to Direct Paths (hybrid-direct)"]
    H --> J["GSO-Inspired Scoring & Best Path Selection (gsa.py)"]
    I --> J
    J --> K{"Valid Secure Route Found?"}
    K -- Yes --> L["Transmit Packets & Drain Node Energy (-0.5/node)"]
    K -- No --> M["Record Packet Drop & Penalty Delay"]
    L --> N["Record Step Metrics (metrics.py)"]
    M --> N
    N --> O["Streamlit Dashboard Visualizations (app.py)"]
```

---

## 4. Module-by-Module Technical Reference

All simulation and interface modules reside inside `MANET_Project/`.

### 4.1 `node.py` — Node Model & Data Loading
- **`Node(node_id, x, y, energy=100.0, malicious=False)`**
  - Attributes: `id`, `x`, `y`, `energy` (`0–100`), `role` (`"member"`, `"cluster_head"`, `"gateway"`), `malicious` (`bool`), `cluster_id`.
  - Methods:
    - `consume_energy(amount=0.5)`: deducts energy, floored at `0.0`.
    - `is_alive()`: returns `self.energy > 0`.
    - `distance_to(other)`: Euclidean distance between two nodes.
- **`generate_nodes(num_nodes, area_size=500, malicious_ratio=0.1)`**
  - Randomly places nodes inside a `500 × 500` coordinate plane with initial energy sampled uniformly from `[60.0, 100.0]`.
  - Assigns at least `1` malicious node (`max(1, int(num_nodes * malicious_ratio))`).
- **`load_nodes_from_csv(filepath)`**
  - Reads CSV rows with columns `id`, `x`, `y`, `energy` (optional, defaults to `100`), and `malicious` (optional, case-insensitive string `"true"`).

### 4.2 `clustering.py` — Energy-Based Clustering
- **`form_clusters(nodes, comm_range)`**
  1. Resets all node roles to `"member"` and `cluster_id` to `None`.
  2. Builds a symmetric neighbor map for pairs with distance `<= comm_range`.
  3. **Cluster Head (CH) election:** A trusted, alive node becomes a CH if it has no neighbors or its energy is `>=` the maximum energy of its neighbors.
  4. **Member assignment:** Non-CH nodes attach to the nearest CH within `comm_range`.
  5. **Gateway (GW) marking:** Any `"member"` node connected to neighbors belonging to **2 or more distinct clusters** is promoted to `"gateway"`.

### 4.3 `security.py` — Malicious Node Detection & Filtering
- **`detect_malicious(nodes)`**: returns IDs of nodes where `n.malicious` is `True`.
- **`filter_trusted(nodes)`**: returns only non-malicious, alive nodes (`not n.malicious and n.is_alive()`).
- **`is_path_secure(path, nodes_by_id)`**: verifies every node ID in a candidate path is non-malicious.
- **`security_report(nodes)`**: returns a summary dictionary with `total_nodes`, `trusted_nodes`, `malicious_nodes`, `malicious_ids`, and `network_secure`.

### 4.4 `gsa.py` — GSO-Inspired Hybrid Path Scoring
> Note: The file is named `gsa.py` (historically referencing Gravitational Search Algorithm), and its implementation performs a lightweight GSO-inspired multi-factor scoring pass over candidate paths.

- **`score_path(path, nodes_by_id)`**
  - Rejects paths with length `< 2`, any malicious node, or any dead node by returning `float('inf')`.
  - Computes total Euclidean distance (`total_dist`), hop count (`hops = len(path) - 1`), average energy (`avg_energy`), and `trust_score = 1.0` (guaranteed since insecure nodes are already filtered out).
  - Lower score is better:

$$\text{score} = 0.5 \cdot \text{total\_dist} + 2.0 \cdot \text{hops} - 0.4 \cdot \text{avg\_energy} - 5.0 \cdot \text{trust\_score}$$

- **`gso_best_path(candidate_paths, nodes_by_id)`**: evaluates all candidate paths and returns the one with the lowest score, or `None` if no secure path exists.

### 4.5 `routing.py` — Hybrid Route Discovery
- **`build_graph(nodes, comm_range)`**: constructs an undirected adjacency list containing only trusted, alive nodes (`filter_trusted`). Edges connect node pairs within `comm_range`.
- **`bfs_paths(graph, src, dst, max_paths=6)`**: runs BFS to find up to 6 simple candidate paths from `src` to `dst`.
- **`hybrid_route(nodes, comm_range, src_id, dst_id)`**:
  1. **Security layer:** builds a trusted-only graph; returns `(None, "no_route")` if either endpoint is excluded.
  2. **Path discovery:** collects up to 6 candidate paths via BFS and re-checks them with `is_path_secure`.
  3. **Hybrid selection:** prefers paths passing through at least one intermediate `"cluster_head"` or `"gateway"` node (`"hybrid-cluster"`). If none exist, falls back to any secure path (`"hybrid-direct"`).
  4. **Optimization:** picks the best path using `gso_best_path`.

### 4.6 `simulate.py` — Simulation Engine
- **`run_simulation(nodes, comm_range, steps=30)`**
  - Counts malicious nodes upfront (`results["malicious_detected"]`).
  - Repeats for `steps` rounds:
    1. Re-runs `form_clusters(nodes, comm_range)` to reflect updated energy levels.
    2. Samples 2 distinct trusted, alive nodes (`src_id`, `dst_id`). If fewer than 2 remain, logs `delivered=0`, `dropped=1`, `delay=0`, `energy=0`.
    3. Calls `hybrid_route(nodes, comm_range, src_id, dst_id)`. If no route is found, logs `delivered=0`, `dropped=1`, random delay in `[5, 10]` ms, and `energy=0`.
    4. Drains `0.5` energy from every node along the chosen path.
    5. Logs step metrics:
       - `delivered = random.randint(8, 15)`
       - `dropped = random.randint(0, 3)`
       - `delay = round(hop_count * random.uniform(1.5, 3.0), 2)` ms
       - `energy = round(hop_count * 0.5, 2)`
       - `routing_method = method` (last successful route method)

### 4.7 `metrics.py` — Performance Evaluation
- **`compute_pdr(delivered, dropped)`**: calculates Packet Delivery Ratio rounded to 4 decimal places:

$$\text{PDR} = \frac{\text{delivered}}{\text{delivered} + \text{dropped}}$$

- **`summarise(results)`**: aggregates totals and averages across all steps into a dictionary with keys:
  - `total_delivered`
  - `total_dropped`
  - `pdr`
  - `avg_delay_ms`
  - `avg_energy_per_step`
  - `malicious_detected`
  - `routing_method`

### 4.8 `app.py` — Streamlit Web Interface
- Configures page layout (`wide`), loads custom warm-neutral CSS with `.streamlit/config.toml`.
- Sidebar controls:
  - `Number of Nodes`: slider `10–100` (default `30`)
  - `Communication Range`: slider `50–300` (default `120`)
  - `Simulation Steps`: slider `10–100` (default `40`)
  - `Malicious Node Ratio %`: slider `5–30` (default `10`)
  - Optional CSV file uploader (`Load from CSV`)
  - `Run Simulation` primary action button
- Renders 5 KPI cards, 5 analysis tabs (**Network Map**, **Performance**, **Delay Analysis**, **Energy**, **Security**), and a **Full Summary** table (values cast to strings for PyArrow compatibility).

### 4.9 `desktop_app.py` — Desktop Launcher
- Lightweight Tkinter window that spawns `python -m streamlit run app.py --server.headless true` in the background, waits 3 seconds, and opens `http://localhost:8501` in the default browser.

---

## 5. Input Data Format (`sample_nodes.csv`)

Users can upload a custom network topology CSV matching the following schema:

| Column | Type | Required | Description |
|---|---|---|---|
| `id` | Integer | Yes | Unique node identifier |
| `x` | Float | Yes | X coordinate (map displays `0–500`) |
| `y` | Float | Yes | Y coordinate (map displays `0–500`) |
| `energy` | Float | No (default `100`) | Initial node energy (`0–100`) |
| `malicious` | Boolean string | No (default `False`) | `"True"` marks the node as malicious |

Sample rows from `MANET_Project/sample_nodes.csv`:

```csv
id,x,y,energy,malicious
0,50,100,95.0,False
1,150,200,80.0,False
4,450,400,60.0,True
7,400,250,55.0,True
```

The included sample dataset contains 10 nodes (8 trusted, 2 malicious: IDs `4` and `7`).

---

## 6. Installation & Local Usage

### Prerequisites
- Python 3.10 or higher
- `pip`

### Steps
```bash
git clone https://github.com/Satwika0947/Hybrid-Secure-Routing-in-MANET.git
cd Hybrid-Secure-Routing-in-MANET
pip install -r requirements.txt
streamlit run MANET_Project/app.py
```

### Dependencies (`requirements.txt`)
```text
streamlit>=1.50.0
pandas>=2.0.0
matplotlib>=3.7.0
```

### Running on Windows via Batch Script / Desktop App
- Double-click `MANET_Project/run_app.bat` (changes directory to `MANET_Project/` and runs `python -m streamlit run app.py`).
- Or run `python MANET_Project/desktop_app.py` to launch via the Tkinter GUI.

---

## 7. Cloud Deployment (Render)

The application is deployed as a Free Python Web Service on **Render**:

- **Live URL:** https://hybrid-secure-routing-manet.onrender.com/
- **Service Name:** `hybrid-secure-routing-manet`
- **Branch:** `main`
- **Configuration (`render.yaml`):**
  - Build command: `pip install -r requirements.txt`
  - Start command: `streamlit run MANET_Project/app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true --browser.gatherUsageStats false`
- **Theme:** Configured via `.streamlit/config.toml` at the repository root (warm-neutral `#FAF9F6` canvas, `#F2F0EB` sidebar, `#2C5E4F` primary accent).

### Operational Notes
- Render's free tier spins down after inactivity; initial cold requests take approximately 30–60 seconds.
- When deployed from a public Git repository URL on Render, trigger **Manual Deploy → Deploy latest commit** in the Render dashboard after pushing new commits to `main`.

---

## 8. Limitations & Notes on Simulation Results

To accurately interpret outputs during evaluation or academic review:

1. **Randomized packet metrics:** In `simulate.py`, when a valid route is found, packet delivery (`8–15`), packet drop (`0–3`), and per-hop delay (`1.5–3.0` ms) are synthetically sampled rather than generated by a packet-level physical/MAC simulator (such as NS-2/NS-3).
2. **Static topology:** Nodes remain at fixed `(x, y)` coordinates during a simulation run; mobility is not yet modeled.
3. **Static malicious flags:** Attackers are marked upfront rather than identified dynamically via traffic behavior (e.g., blackhole/grayhole dropping detection).
4. **Heuristic scoring:** `gsa.py` implements a GSO-inspired weighted scoring formula over BFS candidate paths (`max_paths=6`), not a full iterative population-based Gravitational Search Algorithm.
5. **Single final routing label:** `summary["routing_method"]` records the method used in the last successful simulation step (`"hybrid-cluster"` or `"hybrid-direct"`).

---

## 9. Future Enhancements

- Add node mobility models (Random Waypoint / Gauss-Markov) and link-breakage handling.
- Introduce dynamic trust scoring based on observed forwarding behavior to detect blackhole and grayhole attacks.
- Replace random packet sampling with queue/interference-aware throughput and delay modeling.
- Implement full iterative metaheuristic optimization (GSA / PSO / ACO) and compare performance against baseline protocols (AODV, DSR, DSDV).
- Track route-method breakdown counts across all steps (`hybrid-cluster` vs. `hybrid-direct` vs. `no_route`).
- Add one-click export for simulation metrics (CSV/JSON) and charts.
