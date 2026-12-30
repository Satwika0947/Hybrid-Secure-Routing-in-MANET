# Hybrid Secure Routing in MANET

An interactive simulation and visualization framework for **Hybrid Secure Routing in Mobile Ad Hoc Networks (MANETs)**, combining energy-based clustering, malicious node exclusion, and GSO-inspired path optimization.

**Live Demo:** https://hybrid-secure-routing-manet.onrender.com/  
**Full Documentation:** [DOCUMENTATION.md](DOCUMENTATION.md)

---

## Overview

A Mobile Ad Hoc Network (MANET) is an infrastructure-less wireless network where mobile nodes communicate directly or across multi-hop paths without a centralized access point. Because nodes are battery-powered and untrusted nodes can disrupt forwarding, routing needs to balance **security**, **energy efficiency**, **distance**, and **hop count**.

This project implements a Python simulation engine with a Streamlit web interface (and an optional Tkinter desktop launcher) to configure network conditions, run multi-step routing simulations, and inspect performance and security metrics.

## Live Features

- **Interactive Simulation Controls:** Adjust number of nodes (`10–100`), communication range (`50–300`), simulation steps (`10–100`), and malicious node ratio (`5%–30%`).
- **CSV Node Upload:** Load custom topologies with columns `id, x, y, energy, malicious` (sample file provided in `MANET_Project/sample_nodes.csv`).
- **Energy-Based Clustering:** Elects local-maximum Cluster Heads (CH) and identifies Gateway (GW) nodes connecting multiple clusters.
- **Security Filtering:** Detects malicious and dead nodes and excludes them before graph construction and path selection.
- **Hybrid Routing & Optimization:** Discovers candidate paths via BFS, prefers cluster-based routes (`hybrid-cluster`) with direct fallback (`hybrid-direct`), and scores paths using a GSO-inspired formula in `gsa.py`.
- **Visual Analysis Tabs:**
  - **Network Map** — topology scatter plot with links, roles, and malicious nodes
  - **Performance** — delivered vs. dropped packets and PDR per step
  - **Delay Analysis** — end-to-end delay trend and average delay
  - **Energy** — energy consumed per step and remaining node energy histogram
  - **Security** — trusted vs. malicious breakdown, flagged node table, and trust pie chart

## Technologies Used

- **Language:** Python 3
- **Web Interface:** Streamlit (`>=1.50.0`)
- **Data & Plotting:** Pandas (`>=2.0.0`), Matplotlib (`>=3.7.0`)
- **Desktop Launcher (optional):** Tkinter (`desktop_app.py`)
- **Deployment:** Render (Free Web Service)

## Project Structure

```text
Hybrid-Secure-Routing-in-MANET/
├── .streamlit/
│   └── config.toml          # Streamlit theme configuration
├── MANET_Project/
│   ├── app.py               # Streamlit web application
│   ├── desktop_app.py       # Tkinter launcher for the Streamlit app
│   ├── desktop_app.spec     # PyInstaller spec for desktop launcher
│   ├── clustering.py        # Energy-based CH election & gateway assignment
│   ├── gsa.py               # GSO-inspired hybrid path scoring
│   ├── metrics.py           # PDR and summary metric calculations
│   ├── node.py              # Node model, random generator & CSV loader
│   ├── routing.py           # Trusted graph builder, BFS & hybrid routing
│   ├── security.py          # Malicious node detection & filtering
│   ├── simulate.py          # Step-by-step simulation engine
│   ├── sample_nodes.csv     # Sample 10-node topology dataset
│   ├── run_app.bat          # Windows launcher script
│   └── run_app.spec         # PyInstaller spec for launcher
├── DOCUMENTATION.md         # Complete technical & academic documentation
├── README.md                # Project overview and usage guide
├── render.yaml              # Render web service blueprint
└── requirements.txt         # Python dependencies
```

## Module Reference

| File | Description |
|---|---|
| `MANET_Project/app.py` | Main Streamlit dashboard, sidebar controls, charts, and summary tables |
| `MANET_Project/desktop_app.py` | Tkinter GUI that launches the local Streamlit server and opens a browser |
| `MANET_Project/node.py` | `Node` class, random network generator, and CSV topology loader |
| `MANET_Project/clustering.py` | Cluster formation, energy-based Cluster Head election, and Gateway marking |
| `MANET_Project/security.py` | Malicious node detection, trusted node filtering, and security reports |
| `MANET_Project/gsa.py` | GSO-inspired path scoring combining distance, hops, energy, and trust |
| `MANET_Project/routing.py` | Trusted adjacency graph, BFS candidate path search, and hybrid route selection |
| `MANET_Project/simulate.py` | Runs the simulation loop, drains node energy along active routes, and logs metrics |
| `MANET_Project/metrics.py` | Computes Packet Delivery Ratio (PDR) and aggregated simulation summaries |
| `MANET_Project/sample_nodes.csv` | Example 10-node dataset (8 trusted, 2 malicious) for testing CSV uploads |

## How to Run Locally

**1. Clone the repository**

```bash
git clone https://github.com/Satwika0947/Hybrid-Secure-Routing-in-MANET.git
cd Hybrid-Secure-Routing-in-MANET
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Launch the Streamlit web app**

```bash
streamlit run MANET_Project/app.py
```

The app opens at `http://localhost:8501`.

**Alternative (Windows):** Double-click `MANET_Project/run_app.bat`, or launch the Tkinter wrapper with:

```bash
python MANET_Project/desktop_app.py
```

## Deployment (Render)

This project is deployed on Render using `requirements.txt` and `render.yaml`:

- **Live URL:** https://hybrid-secure-routing-manet.onrender.com/
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `streamlit run MANET_Project/app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true --browser.gatherUsageStats false`

> Note: On Render's free tier, the service spins down after inactivity and may take 30–60 seconds to wake up on the first request.

## Applications

- Disaster recovery and emergency response communication
- Tactical and military ad hoc networks
- Infrastructure-less rural or field wireless networks
- Academic study of clustering, trust filtering, and routing optimization

## Future Enhancements

- Implement dynamic node mobility (e.g., Random Waypoint model)
- Add behavioral/reputation-based malicious node detection instead of static flags
- Implement full iterative Gravitational Search Algorithm (GSA) optimization
- Benchmark hybrid routing side-by-side against baseline protocols (e.g., AODV, DSDV)
- Support larger network topologies and exportable CSV/PDF simulation reports

## Author

- **GitHub:** [Satwika0947](https://github.com/Satwika0947)
- **Repository:** [Hybrid-Secure-Routing-in-MANET](https://github.com/Satwika0947/Hybrid-Secure-Routing-in-MANET)
