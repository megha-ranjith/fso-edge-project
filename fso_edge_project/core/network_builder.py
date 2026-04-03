import networkx as nx


def build_network(config: dict) -> nx.DiGraph:
    G = nx.DiGraph()

    for node, attrs in config["nodes"].items():
        G.add_node(
            node,
            x=attrs["x"],
            y=attrs["y"],
            kind=attrs.get("kind", "tower")
        )

    for edge in config["edges"]:
        u = edge["from"]
        v = edge["to"]
        capacity = edge["capacity"]
        distance = edge["distance"]

        G.add_edge(
            u,
            v,
            base_capacity=capacity,
            capacity=capacity,
            distance=distance,
            active=True,
            used=False
        )

        if not edge.get("directed", False):
            G.add_edge(
                v,
                u,
                base_capacity=capacity,
                capacity=capacity,
                distance=distance,
                active=True,
                used=False
            )

    return G


def get_node_positions(G: nx.DiGraph) -> dict:
    return {n: (G.nodes[n]["x"], G.nodes[n]["y"]) for n in G.nodes()}