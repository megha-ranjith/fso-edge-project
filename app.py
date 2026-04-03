import json
from pathlib import Path

import pandas as pd
import streamlit as st

from fso_edge_project.core.simulation import run_simulation
from fso_edge_project.utils.visualization import draw_network_figure, build_edge_table

st.set_page_config(page_title="FSO Edge Load Balancing Simulator", layout="wide")

st.title("FSO Edge Load Balancing Simulator")
st.caption("Paper-inspired simulation of steerable FSO routing, node-degree constraints, and edge-server load balancing.")

data_file = Path("fso_edge_project/data/sample_network.json")
with open(data_file, "r", encoding="utf-8") as f:
    default_config = json.load(f)

with st.sidebar:
    st.header("Simulation Controls")

    algorithm = st.selectbox(
        "Routing Algorithm",
        ["DRESLB", "Greedy-H"],
        index=0
    )

    weather_mode = st.selectbox(
        "Weather Condition",
        ["clear", "light_fog", "heavy_fog"],
        index=0
    )

    tmax = st.slider("Maximum transceivers per node (Tmax)", 1, 6, 3)
    traffic_scale = st.slider("Traffic scale multiplier", 0.5, 3.0, 1.0, 0.1)

    prefer_existing_links = st.checkbox("Prefer previously used links", value=True)
    seed = st.number_input("Random seed", min_value=0, max_value=9999, value=42, step=1)

    run_btn = st.button("Run Simulation", type="primary")

st.markdown("### Network Summary")
c1, c2, c3 = st.columns(3)
c1.metric("Nodes", len(default_config["nodes"]))
c2.metric("Links", len(default_config["edges"]))
c3.metric("Servers", len(default_config["servers"]))

if run_btn:
    result = run_simulation(
        config=default_config,
        algorithm=algorithm,
        weather_mode=weather_mode,
        tmax=tmax,
        traffic_scale=traffic_scale,
        prefer_existing_links=prefer_existing_links,
        seed=seed,
    )

    st.markdown("## KPIs")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Throughput", f'{result["metrics"]["throughput"]:.2f} Gbps')
    k2.metric("Blocked Flow", f'{result["metrics"]["blocked_flow"]:.2f} Gbps')
    k3.metric("Fairness", f'{result["metrics"]["fairness_index"]:.3f}')
    k4.metric("Tx Used", int(result["metrics"]["transceivers_used"]))
    k5.metric("Avg Hops", f'{result["metrics"]["avg_hops"]:.2f}')

    st.markdown("## Server Load")
    server_df = pd.DataFrame(
        [{"server": k, "load": v} for k, v in result["server_loads"].items()]
    )
    st.dataframe(server_df, use_container_width=True)

    st.markdown("## Selected Paths")
    if result["allocated_paths"]:
        for item in result["allocated_paths"]:
            st.write(
                f'Source {item["source"]} -> Server {item["server"]} | '
                f'Flow={item["flow"]:.2f} Gbps | Hops={item["hops"]} | '
                f'Path={" -> ".join(item["path"])}'
            )
    else:
        st.warning("No feasible paths were found.")

    st.markdown("## Network Visualization")
    fig = draw_network_figure(
        graph=result["graph"],
        node_positions=result["node_positions"],
        active_paths=result["allocated_paths"],
        servers=set(default_config["servers"].keys()),
        sources=set(default_config["sources"]),
    )
    st.pyplot(fig, clear_figure=True)

    st.markdown("## Link Table")
    edge_df = build_edge_table(result["graph"])
    st.dataframe(edge_df, use_container_width=True)
else:
    st.info("Choose parameters in the sidebar and click **Run Simulation**.")