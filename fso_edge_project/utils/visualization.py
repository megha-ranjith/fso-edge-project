import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd


def draw_network_figure(graph, node_positions, active_paths, servers, sources):
    fig, ax = plt.subplots(figsize=(11, 7))

    node_colors = []
    for n in graph.nodes():
        if n in servers:
            node_colors.append("#2563eb")
        elif n in sources:
            node_colors.append("#16a34a")
        else:
            node_colors.append("#9ca3af")

    edge_colors = []
    edge_widths = []
    active_edges = set()

    for item in active_paths:
        path = item["path"]
        for i in range(len(path) - 1):
            active_edges.add((path[i], path[i + 1]))

    for u, v, data in graph.edges(data=True):
        if data.get("capacity", 0) <= 0:
            edge_colors.append("#ef4444")
            edge_widths.append(1.0)
        elif (u, v) in active_edges:
            edge_colors.append("#22c55e")
            edge_widths.append(3.0)
        else:
            edge_colors.append("#94a3b8")
            edge_widths.append(1.2)

    nx.draw_networkx_nodes(
        graph,
        node_positions,
        node_color=node_colors,
        node_size=900,
        ax=ax
    )

    nx.draw_networkx_labels(graph, node_positions, font_size=9, font_weight="bold", ax=ax)

    nx.draw_networkx_edges(
        graph,
        node_positions,
        edge_color=edge_colors,
        width=edge_widths,
        arrows=True,
        arrowstyle="-|>",
        arrowsize=14,
        ax=ax
    )

    edge_labels = {
        (u, v): f'{data["capacity"]:.1f}'
        for u, v, data in graph.edges(data=True)
    }
    nx.draw_networkx_edge_labels(graph, node_positions, edge_labels=edge_labels, font_size=7, ax=ax)

    ax.set_title("FSO Network Graph\nGreen = active path, Red = failed/depleted link")
    ax.axis("off")
    plt.tight_layout()
    return fig


def build_edge_table(graph):
    rows = []
    for u, v, data in graph.edges(data=True):
        rows.append({
            "from": u,
            "to": v,
            "capacity": data.get("capacity", 0),
            "base_capacity": data.get("base_capacity", 0),
            "distance_m": data.get("distance", 0),
            "active": data.get("active", False),
            "used": data.get("used", False),
        })
    return pd.DataFrame(rows)