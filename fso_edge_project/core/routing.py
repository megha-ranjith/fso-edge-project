import math
import networkx as nx

from fso_edge_project.core.constraints import apply_tmax_constraint_greedy, enforce_degree_for_used_links


def _path_capacity(G, path):
    caps = []
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        caps.append(G[u][v]["capacity"])
    return min(caps) if caps else 0.0


def _path_weight_dreslb(G, path, server_residual):
    bottleneck = _path_capacity(G, path)
    if bottleneck <= 0:
        return math.inf
    hop_penalty = len(path) - 1
    return -(0.8 * bottleneck + 0.2 * server_residual) + 0.05 * hop_penalty


def _feasible_path_under_tmax(path, used_out_links, tmax):
    temp = {k: set(v) for k, v in used_out_links.items()}
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        if v not in temp.get(u, set()):
            temp.setdefault(u, set())
            if len(temp[u]) >= tmax:
                return False
            temp[u].add(v)
    return True


def _commit_path_links(path, used_out_links, G):
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        used_out_links.setdefault(u, set()).add(v)
        G[u][v]["used"] = True


def greedy_h_routing(G, sources, servers, demands, tmax):
    H = apply_tmax_constraint_greedy(G, tmax)
    server_loads = {s: 0.0 for s in servers}
    allocated = []
    blocked = 0.0

    for src, demand in demands.items():
        best_server = None
        best_path = None
        best_cap = 0.0

        for server, server_cap in servers.items():
            residual_server = server_cap - server_loads[server]
            if residual_server <= 0:
                continue
            try:
                path = nx.shortest_path(H, src, server)
                cap = _path_capacity(H, path)
                alloc = min(cap, demand, residual_server)
                if alloc > best_cap:
                    best_cap = alloc
                    best_server = server
                    best_path = path
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                continue

        if best_path is not None and best_cap > 0:
            allocated.append({
                "source": src,
                "server": best_server,
                "path": best_path,
                "flow": round(best_cap, 2),
                "hops": len(best_path) - 1,
            })
            server_loads[best_server] += best_cap
            for i in range(len(best_path) - 1):
                u, v = best_path[i], best_path[i + 1]
                H[u][v]["capacity"] = max(0.0, H[u][v]["capacity"] - best_cap)
                H[u][v]["used"] = True
        else:
            blocked += demand

    return H, allocated, server_loads, blocked


def dreslb_routing(G, sources, servers, demands, tmax, prefer_existing_links=True):
    H = G.copy()
    server_loads = {s: 0.0 for s in servers}
    allocated = []
    blocked = 0.0
    used_out_links = {}

    for src, demand in demands.items():
        best = None
        best_score = math.inf

        for server, server_cap in servers.items():
            residual_server = server_cap - server_loads[server]
            if residual_server <= 0:
                continue

            try:
                all_paths = list(nx.all_simple_paths(H, src, server, cutoff=6))
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                all_paths = []

            for path in all_paths:
                feasible = True
                for i in range(len(path) - 1):
                    u, v = path[i], path[i + 1]
                    if H[u][v]["capacity"] <= 0:
                        feasible = False
                        break
                if not feasible:
                    continue

                if not _feasible_path_under_tmax(path, used_out_links, tmax):
                    continue

                score = _path_weight_dreslb(H, path, residual_server)

                if prefer_existing_links:
                    reused = 0
                    total = len(path) - 1
                    for i in range(len(path) - 1):
                        u, v = path[i], path[i + 1]
                        if H[u][v].get("used", False):
                            reused += 1
                    score -= 0.15 * reused
                    score += 0.05 * max(0, total - reused)

                if score < best_score:
                    cap = _path_capacity(H, path)
                    alloc = min(cap, demand, residual_server)
                    if alloc > 0:
                        best_score = score
                        best = (server, path, alloc)

        if best is None:
            blocked += demand
            continue

        server, path, alloc = best
        allocated.append({
            "source": src,
            "server": server,
            "path": path,
            "flow": round(alloc, 2),
            "hops": len(path) - 1,
        })
        server_loads[server] += alloc
        _commit_path_links(path, used_out_links, H)

        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            H[u][v]["capacity"] = max(0.0, H[u][v]["capacity"] - alloc)
            if H[u][v]["capacity"] == 0:
                H[u][v]["active"] = False

    return H, allocated, server_loads, blocked