import networkx as nx


def apply_tmax_constraint_greedy(G: nx.DiGraph, tmax: int):
    H = G.copy()

    for node in list(H.nodes()):
        out_edges = list(H.out_edges(node, data=True))
        active_out = [(u, v, d) for u, v, d in out_edges if d.get("capacity", 0) > 0]

        if len(active_out) > tmax:
            active_out.sort(key=lambda x: x[2]["capacity"], reverse=True)
            keep = set((u, v) for u, v, _ in active_out[:tmax])

            for u, v, _ in active_out[tmax:]:
                if H.has_edge(u, v):
                    H[u][v]["capacity"] = 0.0
                    H[u][v]["active"] = False

    return H


def enforce_degree_for_used_links(used_out_links: dict, node: str, tmax: int) -> bool:
    return len(used_out_links.get(node, set())) < tmax