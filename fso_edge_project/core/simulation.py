import random

from fso_edge_project.core.metrics import (
    average_hops,
    count_transceivers_used,
    jains_fairness,
    total_throughput,
)
from fso_edge_project.core.network_builder import build_network, get_node_positions
from fso_edge_project.core.routing import dreslb_routing, greedy_h_routing
from fso_edge_project.core.weather import apply_weather_to_graph


def run_simulation(
    config: dict,
    algorithm: str,
    weather_mode: str,
    tmax: int,
    traffic_scale: float,
    prefer_existing_links: bool = True,
    seed: int = 42,
):
    random.seed(seed)

    G = build_network(config)
    apply_weather_to_graph(G, weather_mode)

    sources = config["sources"]
    servers = config["servers"]

    demands = {}
    for s in sources:
        base = config["traffic"][s]
        jitter = random.uniform(0.85, 1.15)
        demands[s] = round(base * traffic_scale * jitter, 2)

    if algorithm == "Greedy-H":
        routed_graph, allocated_paths, server_loads, blocked = greedy_h_routing(
            G, sources, servers, demands, tmax
        )
    else:
        routed_graph, allocated_paths, server_loads, blocked = dreslb_routing(
            G, sources, servers, demands, tmax, prefer_existing_links
        )

    metrics = {
        "throughput": total_throughput(allocated_paths),
        "blocked_flow": blocked,
        "fairness_index": jains_fairness(list(server_loads.values())),
        "transceivers_used": count_transceivers_used(routed_graph),
        "avg_hops": average_hops(allocated_paths),
    }

    return {
        "graph": routed_graph,
        "allocated_paths": allocated_paths,
        "server_loads": server_loads,
        "metrics": metrics,
        "node_positions": get_node_positions(routed_graph),
        "demands": demands,
    }