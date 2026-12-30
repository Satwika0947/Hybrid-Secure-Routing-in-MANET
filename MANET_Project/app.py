# -*- coding: utf-8 -*-
# app.py — Streamlit UI for Hybrid Secure Routing in MANET

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from node     import generate_nodes, load_nodes_from_csv
from simulate import run_simulation
from metrics  import summarise

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Hybrid Secure Routing in MANET",
    page_icon="📡",
    layout="wide",
)

# ── Custom CSS — Simple, readable academic style ──────────────────────────────
st.markdown("""
<style>
    .stApp {
        background-color: #FAF9F6;
        color: #222222;
        font-family: "Segoe UI", system-ui, -apple-system, Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    .block-container {
        padding-top: 4.5rem;
        padding-bottom: 2.5rem;
        max-width: 1140px;
    }

    /* Highlighted, clean project title header */
    .page-header {
        background-color: #F1F6F3;
        border: 1px solid #C8D7D0;
        border-left: 6px solid #2C5E4F;
        border-radius: 6px;
        padding: 1.35rem 1.65rem;
        margin-bottom: 1.5rem;
    }
    div[data-testid="stMarkdownContainer"] .page-header h1.main-title,
    .page-header h1.main-title {
        font-size: 2.3rem !important;
        font-weight: 700 !important;
        color: #1A3D32 !important;
        margin: 0 0 0.45rem 0 !important;
        padding: 0 !important;
        line-height: 1.2 !important;
        letter-spacing: -0.02em !important;
    }
    .page-header h1 a,
    .page-header [data-testid="stHeaderActionElements"] {
        display: none !important;
    }
    div[data-testid="stMarkdownContainer"] .page-header p.sub-title,
    .page-header p.sub-title {
        font-size: 1.02rem !important;
        color: #42544C !important;
        margin: 0 !important;
        padding: 0 !important;
        font-weight: 400 !important;
        line-height: 1.4 !important;
    }

    /* Section headings */
    div[data-testid="stMarkdownContainer"] p.section-hdr,
    .section-hdr {
        font-size: 1.25rem !important;
        font-weight: 600 !important;
        color: #1F1F1D !important;
        margin: 1.2rem 0 0.75rem 0 !important;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #F2F0EB;
        border-right: 1px solid #DDD8CE;
    }
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #1F1F1D !important;
        font-size: 1.05rem;
        font-weight: 600;
    }
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] label {
        color: #333330 !important;
        font-size: 0.9rem;
    }

    /* Flat metric boxes — normal case so labels stay readable */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #DCD8CE;
        border-radius: 4px;
        padding: 0.85rem 0.9rem;
    }
    div[data-testid="stMetric"] label {
        color: #5A5952 !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        white-space: normal !important;
        line-height: 1.25 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #1F1F1D !important;
        font-size: 1.45rem !important;
        font-weight: 600 !important;
        font-variant-numeric: tabular-nums;
    }

    /* Primary button — flat solid forest green */
    div.stButton > button[kind="primary"] {
        background-color: #2C5E4F;
        color: #FFFFFF;
        border: 1px solid #2C5E4F;
        border-radius: 4px;
        padding: 0.5rem 0.9rem;
        font-weight: 500;
        font-size: 0.92rem;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #224A3E;
        border-color: #224A3E;
    }

    /* Plain underline tabs */
    button[data-baseweb="tab"] {
        color: #5A5952 !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
        padding: 0.5rem 0.8rem !important;
    }
    button[data-baseweb="tab"]:hover {
        color: #1F1F1D !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #2C5E4F !important;
        font-weight: 600 !important;
        border-bottom: 2px solid #2C5E4F !important;
    }
    div[data-baseweb="tab-highlight"] {
        background-color: #2C5E4F !important;
    }

    /* Clean light-bordered tables */
    div[data-testid="stTable"] table,
    .stMarkdown table {
        background-color: #FFFFFF;
        border: 1px solid #DCD8CE;
        border-collapse: collapse;
        width: 100%;
    }
    div[data-testid="stTable"] th,
    .stMarkdown table th {
        background-color: #EFECE5 !important;
        color: #222222 !important;
        font-weight: 600;
        text-align: left;
        padding: 0.55rem 0.85rem !important;
        font-size: 0.88rem;
        border-bottom: 1px solid #D5D0C5;
    }
    div[data-testid="stTable"] td,
    .stMarkdown table td {
        padding: 0.5rem 0.85rem !important;
        border-bottom: 1px solid #EAE7DF;
        color: #222222;
        font-size: 0.9rem;
    }

    /* File uploader */
    section[data-testid="stSidebar"] div[data-testid="stFileUploader"] > div {
        background-color: #FFFFFF;
        border: 1px solid #CFCAC0;
        border-radius: 4px;
    }

    /* Alerts */
    div[data-testid="stAlert"] {
        border-radius: 4px;
    }

    /* Footer */
    .app-footer {
        color: #6E6D66;
        font-size: 0.82rem;
        padding-top: 0.75rem;
        border-top: 1px solid #D8D4C9;
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="page-header">
    <h1 class="main-title">Hybrid Secure Routing in MANET</h1>
    <p class="sub-title">Cluster-based and direct routing with GSO path optimization and malicious node detection</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Simulation Settings")

    num_nodes   = st.slider("Number of Nodes",       10,  100,  30)
    comm_range  = st.slider("Communication Range",   50,  300, 120)
    sim_steps   = st.slider("Simulation Steps",      10,  100,  40)
    mal_ratio   = st.slider("Malicious Node Ratio %", 5,   30,  10) / 100.0

    st.divider()
    st.subheader("Load from CSV (optional)")
    csv_file = st.file_uploader("Upload nodes CSV", type=["csv"])

    st.divider()
    run_btn = st.button("Run Simulation", width="stretch", type="primary")

# ── Run ───────────────────────────────────────────────────────────────────────
if run_btn:
    with st.spinner("Running simulation…"):

        # Node generation
        if csv_file:
            import tempfile, os
            with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
                tmp.write(csv_file.read())
                tmp_path = tmp.name
            nodes = load_nodes_from_csv(tmp_path)
            os.unlink(tmp_path)
            st.info(f"Loaded {len(nodes)} nodes from CSV.")
        else:
            nodes = generate_nodes(num_nodes, area_size=500, malicious_ratio=mal_ratio)

        # Run simulation
        results = run_simulation(nodes, comm_range, steps=sim_steps)
        summary = summarise(results)

    st.success("Simulation complete.")

    # ── KPI cards ─────────────────────────────────────────────────────────────
    st.markdown('<p class="section-hdr">Key Performance Indicators</p>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Delivered",        summary["total_delivered"])
    c2.metric("Dropped",          summary["total_dropped"])
    c3.metric("PDR",              f"{summary['pdr']:.2%}")
    c4.metric("Avg Delay (ms)",   summary["avg_delay_ms"])
    c5.metric("Malicious Nodes",  summary["malicious_detected"])

    st.divider()

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Network Map",
        "Performance",
        "Delay Analysis",
        "Energy",
        "Security",
    ])

    steps_axis = list(range(1, sim_steps + 1))

    # ── Tab 1: Network Map ────────────────────────────────────────────────────
    with tab1:
        st.subheader("Network Topology")
        fig, ax = plt.subplots(figsize=(7, 7))
        ax.set_facecolor("#f8f9fa")
        ax.set_xlim(0, 500); ax.set_ylim(0, 500)
        ax.set_title("MANET Node Layout", fontsize=13, fontweight='bold')

        # Draw communication links
        for i, a in enumerate(nodes):
            for b in nodes[i+1:]:
                if a.distance_to(b) <= comm_range and not a.malicious and not b.malicious:
                    ax.plot([a.x, b.x], [a.y, b.y], color="#cce0ff", linewidth=0.6, zorder=1)

        # Draw nodes
        for n in nodes:
            if n.malicious:
                color, marker, size = "#e53935", "X", 120
            elif n.role == "cluster_head":
                color, marker, size = "#1a73e8", "^", 150
            elif n.role == "gateway":
                color, marker, size = "#f9a825", "s", 100
            else:
                color, marker, size = "#43a047", "o", 60
            ax.scatter(n.x, n.y, c=color, marker=marker, s=size, zorder=3)
            ax.annotate(str(n.id), (n.x, n.y), fontsize=6, ha='center', va='bottom', zorder=4)

        # Legend
        legend_items = [
            mpatches.Patch(color="#1a73e8", label="Cluster Head"),
            mpatches.Patch(color="#43a047", label="Member"),
            mpatches.Patch(color="#f9a825", label="Gateway"),
            mpatches.Patch(color="#e53935", label="Malicious"),
        ]
        ax.legend(handles=legend_items, loc="upper right", fontsize=8)
        st.pyplot(fig)
        plt.close(fig)

    # ── Tab 2: Performance ────────────────────────────────────────────────────
    with tab2:
        st.subheader("Packet Delivery Performance")
        df_perf = pd.DataFrame({
            "Step"     : steps_axis,
            "Delivered": results["delivered"],
            "Dropped"  : results["dropped"],
        }).set_index("Step")
        st.line_chart(df_perf, color=["#1a73e8", "#e53935"])

        st.subheader("Packet Delivery Ratio per Step")
        pdr_per_step = [
            round(d / (d + dr), 3) if (d + dr) > 0 else 0
            for d, dr in zip(results["delivered"], results["dropped"])
        ]
        df_pdr = pd.DataFrame({"Step": steps_axis, "PDR": pdr_per_step}).set_index("Step")
        st.area_chart(df_pdr, color="#43a047")

    # ── Tab 3: Delay ──────────────────────────────────────────────────────────
    with tab3:
        st.subheader("End-to-End Delay per Step (ms)")
        df_delay = pd.DataFrame({
            "Step" : steps_axis,
            "Delay": results["delay"],
        }).set_index("Step")
        st.line_chart(df_delay, color="#f9a825")

        avg_d = summary["avg_delay_ms"]
        st.info(f"Average end-to-end delay across all steps: **{avg_d} ms**")

    # ── Tab 4: Energy ─────────────────────────────────────────────────────────
    with tab4:
        st.subheader("Energy Consumed per Step")
        df_energy = pd.DataFrame({
            "Step"   : steps_axis,
            "Energy" : results["energy_consumed"],
        }).set_index("Step")
        st.line_chart(df_energy, color="#9c27b0")

        # Remaining energy distribution
        st.subheader("Remaining Node Energy Distribution")
        energies = [n.energy for n in nodes]
        fig2, ax2 = plt.subplots(figsize=(6, 3))
        ax2.hist(energies, bins=15, color="#9c27b0", edgecolor="white")
        ax2.set_xlabel("Energy Level"); ax2.set_ylabel("Node Count")
        ax2.set_title("Energy Distribution After Simulation")
        st.pyplot(fig2)
        plt.close(fig2)

    # ── Tab 5: Security ───────────────────────────────────────────────────────
    with tab5:
        st.subheader("Security Analysis")

        mal_nodes   = [n for n in nodes if n.malicious]
        safe_nodes  = [n for n in nodes if not n.malicious]

        col_a, col_b = st.columns(2)
        col_a.metric("Total Nodes",      len(nodes))
        col_b.metric("Malicious Nodes",  len(mal_nodes))

        if mal_nodes:
            st.warning(f"{len(mal_nodes)} malicious node(s) detected and excluded from routing.")
            mal_df = pd.DataFrame([{
                "ID"    : n.id,
                "X"     : round(n.x, 1),
                "Y"     : round(n.y, 1),
                "Energy": round(n.energy, 1),
            } for n in mal_nodes])
            st.dataframe(mal_df, width="stretch")
        else:
            st.success("No malicious nodes detected. Network is fully secure.")

        # Pie chart
        fig3, ax3 = plt.subplots(figsize=(4, 4))
        ax3.pie(
            [len(safe_nodes), len(mal_nodes)],
            labels=["Trusted", "Malicious"],
            colors=["#43a047", "#e53935"],
            autopct="%1.1f%%",
            startangle=90,
        )
        ax3.set_title("Node Trust Distribution")
        st.pyplot(fig3)
        plt.close(fig3)

    # ── Summary table ─────────────────────────────────────────────────────────
    st.divider()
    st.subheader("Full Summary")
    summary_df = pd.DataFrame([{
        "Metric"  : k.replace("_", " ").title(),
        "Value"   : str(v),
    } for k, v in summary.items()])
    st.table(summary_df)

else:
    # Landing state
    st.info("Configure the simulation in the sidebar and click **Run Simulation** to start.")
    st.markdown("""
    ### How it works
    | Module | Role |
    |---|---|
    | `node.py` | Defines each network device with position, energy & security flag |
    | `clustering.py` | Groups nodes into clusters, elects Cluster Heads |
    | `routing.py` | Hybrid routing — cluster-based paths + direct fallback |
    | `gsa.py` | GSO-inspired scoring to pick the optimal path |
    | `simulate.py` | Runs the full simulation step-by-step |
    | `metrics.py` | Calculates PDR, delay, energy consumption |
    | `app.py` | This Streamlit interface |
    """)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(
    '<div class="app-footer">Hybrid Secure Routing in MANET &middot; Academic Project &middot; Built with Streamlit</div>',
    unsafe_allow_html=True,
)
