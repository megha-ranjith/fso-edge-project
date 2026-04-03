def jains_fairness(values):
    vals = [v for v in values if v >= 0]
    if not vals:
        return 0.0
    s = sum(vals)
    ss = sum(v * v for v in vals)
    if ss == 0:
        return 0.0
    return (s * s) / (len(vals) * ss)


def count_transceivers_used(G):
    count = 0
    for _, _, data in G.edges(data=True):
        if data.get("used", False):
            count += 1
    return count


def average_hops(allocated_paths):
    if not allocated_paths:
        return 0.0
    return sum(p["hops"] for p in allocated_paths) / len(allocated_paths)


def total_throughput(allocated_paths):
    return sum(p["flow"] for p in allocated_paths)