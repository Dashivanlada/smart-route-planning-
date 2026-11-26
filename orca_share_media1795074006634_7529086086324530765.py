"""Route planner for the course map. Python 3.10+, standard library only."""
import argparse
from heapq import heappop, heappush
from math import dist, inf
from statistics import median
from time import perf_counter_ns

POS = dict(zip(list("ABCDEFGHIJ") + ["Goal"],
               [(0,0),(1,3),(3,1),(4,4),(2,-2),(5,-1),(7,2),(6,5),(8,-2),(10,1),(9,4)]))
EDGES = [
    ("A","B",316), ("A","C",316), ("A","E",282), ("B","D",316),
    ("C","D",316), ("C","F",282), ("E","F",316), ("D","H",223),
    ("D","G",360), ("F","I",316), ("F","G",360), ("G","Goal",282),
    ("H","Goal",316), ("I","J",360), ("J","Goal",316),
]
METHODS = ("UCS", "GBFS", "A*")

def make_map(traffic=False):
    graph = {u: {} for u in POS}
    for u, v, cost in EDGES:
        if traffic and (u, v) == ("D", "G"):
            cost = 1000
        graph[u][v] = graph[v][u] = cost
    return graph

def heuristic(graph, goal):
    # Costs are stored in hundredths. One coordinate unit initially costs 100.
    scale = min([100.0] + [w / dist(POS[u], POS[v]) for u in graph
                             for v, w in graph[u].items() if POS[u] != POS[v]])
    return {u: scale * dist(POS[u], POS[goal]) for u in graph}

def search(graph, start, goal, h, method):
    if method not in METHODS or start not in graph or goal not in graph:
        raise ValueError("Unknown method or endpoint")
    frontier = [(0 if method == "UCS" else h[start], start, 0)]
    parent = {start: None}
    best = {start: 0}
    popped = expanded = stale = 0
    peak = 1
    while frontier:
        _, u, cost = heappop(frontier)
        if cost != best[u]:
            stale += 1
            continue
        popped += 1
        if u == goal:
            path = []
            while u is not None:
                path.append(u)
                u = parent[u]
            return path[::-1], cost, popped, expanded, stale, peak
        expanded += 1
        for v, weight in graph[u].items():
            new = cost + weight
            if (method == "GBFS" and v in parent) or new >= best.get(v, inf):
                continue
            best[v], parent[v] = new, u
            priority = {"UCS": new, "GBFS": h[v], "A*": new + h[v]}[method]
            heappush(frontier, (priority, v, new))
        peak = max(peak, len(frontier))
    return [], inf, popped, expanded, stale, peak

def reference(graph):
    # Floyd-Warshall gives an independent integer-cost oracle.
    d = {u: {v: (0 if u == v else graph[u].get(v, inf)) for v in graph} for u in graph}
    for k in graph:
        for u in graph:
            for v in graph:
                d[u][v] = min(d[u][v], d[u][k] + d[k][v])
    return d

def experiment():
    graph = make_map()
    d = reference(graph)
    totals = {m: [0, 0, 0] for m in METHODS}
    for goal in graph:
        h = heuristic(graph, goal)
        for u in graph:
            assert h[u] <= d[u][goal] + 1e-9
            for v, w in graph[u].items():
                assert h[u] <= w + h[v] + 1e-9
            if u == goal:
                continue
            for method in METHODS:
                path, cost, pops, *_ = search(graph, u, goal, h, method)
                assert sum(graph[a][b] for a,b in zip(path, path[1:])) == cost
                totals[method][0] += cost == d[u][goal]
                totals[method][1] += pops
                totals[method][2] = max(totals[method][2], cost - d[u][goal])
    print("All pairs: optimal count, valid pops summed, largest excess (hundredths)", totals)
    h = heuristic(graph, "Goal")
    batches = {m: [] for m in METHODS}
    for m in METHODS:
        for _ in range(100):
            search(graph, "A", "Goal", h, m)
    for batch in range(21):
        for offset in range(3):
            m = METHODS[(batch + offset) % 3]
            tick = perf_counter_ns()
            for _ in range(1000):
                search(graph, "A", "Goal", h, m)
            batches[m].append((perf_counter_ns() - tick) / 1_000_000)
    for m, values in batches.items():
        print(m, "microseconds per query: median, min, max", median(values), min(values), max(values))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("start", nargs="?", default="A", choices=POS)
    parser.add_argument("goal", nargs="?", default="Goal", choices=POS)
    parser.add_argument("--traffic", action="store_true")
    parser.add_argument("--experiment", action="store_true")
    args = parser.parse_args()
    if args.experiment:
        experiment()
    else:
        graph = make_map(args.traffic)
        h = heuristic(graph, args.goal)
        for method in METHODS:
            path, cost, pops, expansions, stale, peak = search(graph, args.start, args.goal, h, method)
            print(method, " -> ".join(path), "cost", cost / 100, "valid pops", pops,
                  "expansions", expansions, "stale pops", stale, "peak queue", peak)
