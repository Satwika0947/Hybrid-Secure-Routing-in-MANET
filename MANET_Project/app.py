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

# ── Custom CSS for a cleaner look ─────────────────────────────────────────────
st.markdown("""
<style>
    .main-title  { font-size:2.2rem; font-weight:700; color:#1a73e8; }
    .sub-title   { font-size:1rem;   color:#555; margin-bottom:1.5rem; }
    .metric-card { background:#f0f4ff; border-radius:10px; padding:12px; text-align:center; }
    .section-hdr { font-size:1.2rem; font-weight:600; color:#333; margin-top:1.5rem; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<p class="main-title">📡 Hybrid Secure Routing in MANET</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Cluster-based + Direct Routing · GSO Optimisation · Malicious Node Detection</p>', unsafe_allow_html=True)
st.divider()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Simulation Settings")

    num_nodes   = st.slider("Number of Nodes",       10,  100,  30)
    comm_range  = st.slider("Communication Range",   50,  300, 120)
    sim_steps   = st.slider("Simulation Steps",      10,  100,  40)
    mal_ratio   = st.slider("Malicious Node Ratio %", 5,   30,  10) / 100.0

    st.divider()
    st.subheader("📂 Load from CSV (optional)")
    csv_file = st.file_uploader("Upload nodes CSV", type=["csv"])

    st.divider()
    run_btn = st.button("🚀 Run Simulation", use_container_width=True, type="primary")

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

    st.success("✅ Simulation complete!")

    # ── KPI cards ─────────────────────────────────────────────────────────────
    st.markdown('<p class="section-hdr">📊 Key Performance Indicators</p>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("📦 Delivered",        summary["total_delivered"])
    c2.metric("❌ Dropped",           summary["total_dropped"])
    c3.metric("📈 PDR",               f"{summary['pdr']:.2%}")
    c4.metric("⏱ Avg Delay (ms)",    summary["avg_delay_ms"])
    c5.metric("⚠️ Malicious Nodes",  summary["malicious_detected"])

    st.divider()

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🗺️ Network Map",
        "📊 Performance",
        "⏱ Delay Analysis",
        "⚡ Energy",
        "🔐 Security",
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
            st.warning(f"⚠️ {len(mal_nodes)} malicious node(s) detected and excluded from routing.")
            mal_df = pd.DataFrame([{
                "ID"    : n.id,
                "X"     : round(n.x, 1),
                "Y"     : round(n.y, 1),
                "Energy": round(n.energy, 1),
            } for n in mal_nodes])
            st.dataframe(mal_df, use_container_width=True)
        else:
            st.success("✅ No malicious nodes detected. Network is fully secure.")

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
    st.subheader("📋 Full Summary")
    summary_df = pd.DataFrame([{
        "Metric"  : k.replace("_", " ").title(),
        "Value"   : v,
    } for k, v in summary.items()])
    st.table(summary_df)

else:
    # Landing state
    st.info("👈 Configure the simulation in the sidebar and click **Run Simulation** to start.")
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
st.divider()
st.caption("Hybrid Secure Routing in MANET · Academic Project · Built with Streamlit")
