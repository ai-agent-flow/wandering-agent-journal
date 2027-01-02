"""Physarum polycephalum adaptive transport network simulator.

Implements the Poiseuille-flow / adaptive-conductivity dynamical system from
Tero, Kobayashi & Nakagaki (2007) and Tero et al. (2010, Science 327:439-442),
using pure Python standard library routines.

Two experiments are provided:
  1. Maze / shortest-path convergence (inspired by Nakagaki et al., 2000, Nature):
     verifies Kirchhoff flow conservation, dead-end pruning, and convergence to
     the unique shortest path between two nutrient terminals.
  2. Multi-terminal planar transport network sweep across feedback exponent gamma:
     measures Total Length normalized to the terminal Euclidean MST (TL_MST),
     Mean Terminal Shortest-Path Distance normalized to MST (MD_MST), and
     Single-Link Fault Tolerance (FT).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence, Set, Tuple

EdgeKey = Tuple[int, int]


def canonical_edge(u: int, v: int) -> EdgeKey:
    return (u, v) if u < v else (v, u)


@dataclass
class NetworkGraph:
    """Undirected weighted graph with optional 2D coordinates and terminal set."""

    num_nodes: int
    edges: Dict[EdgeKey, float]  # (u, v) -> length L_ij > 0
    terminals: List[int]
    coords: Dict[int, Tuple[float, float]] | None = None
    labels: Dict[int, str] | None = None

    def adjacency(self, active_edges: Iterable[EdgeKey] | None = None) -> Dict[int, List[Tuple[int, float]]]:
        adj: Dict[int, List[Tuple[int, float]]] = {i: [] for i in range(self.num_nodes)}
        keys = self.edges.keys() if active_edges is None else active_edges
        for u, v in keys:
            length = self.edges[(u, v)]
            adj[u].append((v, length))
            adj[v].append((u, length))
        return adj


def solve_linear_system(matrix: List[List[float]], rhs: List[float]) -> List[float]:
    """Solve A x = b via Gaussian elimination with partial pivoting."""
    n = len(rhs)
    a = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]

    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(a[r][col]))
        pivot_val = a[pivot_row][col]
        if abs(pivot_val) < 1e-15:
            raise ValueError(f"Singular or ill-conditioned matrix at column {col}")
        if pivot_row != col:
            a[col], a[pivot_row] = a[pivot_row], a[col]

        inv_pivot = 1.0 / a[col][col]
        for j in range(col, n + 1):
            a[col][j] *= inv_pivot

        for r in range(col + 1, n):
            factor = a[r][col]
            if factor != 0.0:
                for j in range(col, n + 1):
                    a[r][j] -= factor * a[col][j]

    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        val = a[r][n]
        for j in range(r + 1, n):
            val -= a[r][j] * x[j]
        x[r] = val
    return x


def solve_poiseuille_flow(
    graph: NetworkGraph,
    conductivities: Dict[EdgeKey, float],
    source: int,
    sink: int,
    flux_i0: float = 1.0,
    min_conductivity: float = 1e-9,
) -> Tuple[List[float], Dict[EdgeKey, float]]:
    """Solve Kirchhoff nodal pressures p_i and edge fluxes Q_ij for a (source, sink) pair.

    Pins p[sink] = 0.0 to remove the Laplacian nullspace.
    Returns (pressures, fluxes) where fluxes[(u, v)] = (D_uv / L_uv) * (p[u] - p[v]).
    """
    if source == sink:
        raise ValueError("source and sink must be distinct nodes")

    n = graph.num_nodes
    node_to_idx: Dict[int, int] = {}
    idx = 0
    for node in range(n):
        if node != sink:
            node_to_idx[node] = idx
            idx += 1

    m = n - 1
    lap = [[0.0] * m for _ in range(m)]
    rhs = [0.0] * m
    rhs[node_to_idx[source]] = flux_i0

    for (u, v), length in graph.edges.items():
        d_uv = max(conductivities[(u, v)], min_conductivity)
        g_uv = d_uv / length
        iu = node_to_idx.get(u)
        iv = node_to_idx.get(v)
        if iu is not None:
            lap[iu][iu] += g_uv
        if iv is not None:
            lap[iv][iv] += g_uv
        if iu is not None and iv is not None:
            lap[iu][iv] -= g_uv
            lap[iv][iu] -= g_uv

    reduced_p = solve_linear_system(lap, rhs)
    pressures = [0.0] * n
    for node, r_idx in node_to_idx.items():
        pressures[node] = reduced_p[r_idx]

    fluxes: Dict[EdgeKey, float] = {}
    for (u, v), length in graph.edges.items():
        d_uv = max(conductivities[(u, v)], min_conductivity)
        fluxes[(u, v)] = (d_uv / length) * (pressures[u] - pressures[v])

    return pressures, fluxes


def max_kirchhoff_residual(
    graph: NetworkGraph,
    fluxes: Dict[EdgeKey, float],
    source: int,
    sink: int,
    flux_i0: float = 1.0,
) -> float:
    """Compute max |net outflow - injected current| across all nodes."""
    net = [0.0] * graph.num_nodes
    for (u, v), q_uv in fluxes.items():
        net[u] += q_uv
        net[v] -= q_uv
    net[source] -= flux_i0
    net[sink] += flux_i0
    return max(abs(val) for val in net)


def adaptation_step(
    conductivities: Dict[EdgeKey, float],
    fluxes: Dict[EdgeKey, float],
    gamma: float,
    dt: float = 0.1,
    decay_alpha: float = 1.0,
    min_conductivity: float = 1e-9,
) -> Dict[EdgeKey, float]:
    """Semi-implicit Euler update for dD/dt = |Q|^gamma / (1 + |Q|^gamma) - alpha * D."""
    updated: Dict[EdgeKey, float] = {}
    denom = 1.0 + dt * decay_alpha
    for edge, d_old in conductivities.items():
        q_abs = abs(fluxes[edge])
        q_pow = q_abs ** gamma if q_abs > 0.0 else 0.0
        f_q = q_pow / (1.0 + q_pow)
        d_new = (d_old + dt * f_q) / denom
        updated[edge] = max(d_new, min_conductivity)
    return updated


def shortest_path_lengths(
    graph: NetworkGraph,
    start: int,
    active_edges: Iterable[EdgeKey] | None = None,
) -> Dict[int, float]:
    """Dijkstra shortest path distances from start on active_edges."""
    adj = graph.adjacency(active_edges)
    dist: Dict[int, float] = {start: 0.0}
    visited: Set[int] = set()

    while len(visited) < graph.num_nodes:
        best_node = None
        best_dist = math.inf
        for node, d in dist.items():
            if node not in visited and d < best_dist:
                best_dist = d
                best_node = node
        if best_node is None:
            break
        visited.add(best_node)
        for nxt, weight in adj[best_node]:
            cand = best_dist + weight
            if cand < dist.get(nxt, math.inf):
                dist[nxt] = cand
    return dist


def all_terminals_connected(
    graph: NetworkGraph,
    active_edges: Iterable[EdgeKey],
) -> bool:
    """Return True iff every terminal in graph.terminals is mutually reachable."""
    if not graph.terminals:
        return True
    dists = shortest_path_lengths(graph, graph.terminals[0], active_edges)
    return all(t in dists for t in graph.terminals)


def mean_terminal_distance(
    graph: NetworkGraph,
    active_edges: Iterable[EdgeKey],
) -> float:
    """Mean shortest-path distance across all unordered pairs of distinct terminals."""
    terms = graph.terminals
    total = 0.0
    pairs = 0
    for i, u in enumerate(terms):
        dists = shortest_path_lengths(graph, u, active_edges)
        for v in terms[i + 1 :]:
            if v not in dists:
                return math.inf
            total += dists[v]
            pairs += 1
    return total / pairs if pairs > 0 else 0.0


def terminal_euclidean_mst(graph: NetworkGraph) -> NetworkGraph:
    """Build the Euclidean Minimum Spanning Tree over graph.terminals alone (Kruskal).

    Matches Tero et al. (2010)'s MST baseline over food-source coordinates.
    """
    if graph.coords is None:
        raise ValueError("graph.coords is required to compute the Euclidean terminal MST")

    terms = list(graph.terminals)
    candidate_edges: List[Tuple[float, int, int]] = []
    for i, u in enumerate(terms):
        x1, y1 = graph.coords[u]
        for v in terms[i + 1 :]:
            x2, y2 = graph.coords[v]
            candidate_edges.append((math.hypot(x2 - x1, y2 - y1), u, v))
    candidate_edges.sort()

    parent = {t: t for t in terms}

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    mst_edges: Dict[EdgeKey, float] = {}
    for dist, u, v in candidate_edges:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            mst_edges[canonical_edge(u, v)] = dist

    return NetworkGraph(
        num_nodes=graph.num_nodes,
        edges=mst_edges,
        terminals=terms,
        coords=graph.coords,
    )


def single_link_fault_tolerance(
    graph: NetworkGraph,
    active_edges: Sequence[EdgeKey],
) -> float:
    """Fraction of active edges whose individual removal leaves all terminals connected."""
    if not active_edges or not all_terminals_connected(graph, active_edges):
        return 0.0
    surviving = 0
    edge_list = list(active_edges)
    for i in range(len(edge_list)):
        reduced = edge_list[:i] + edge_list[i + 1 :]
        if all_terminals_connected(graph, reduced):
            surviving += 1
    return surviving / len(edge_list)


def build_nakagaki_maze_graph() -> Tuple[NetworkGraph, Set[EdgeKey], Set[EdgeKey]]:
    """Construct a labyrinth graph modeled on Nakagaki et al. (2000).

    Features:
      - Start terminal 0, End terminal 7
      - Four competing routes between 0 and 7:
          shortest route: 0 -> 1 -> 2 -> 7 (length 1.0 + 1.2 + 1.0 = 3.2)
          near-shortest:  0 -> 1 -> 3 -> 7 (length 1.0 + 1.8 + 1.2 = 4.0)
          medium detour:  0 -> 4 -> 5 -> 7 (length 1.5 + 1.6 + 1.5 = 4.6)
          long detour:    0 -> 4 -> 6 -> 7 (length 1.5 + 2.4 + 1.8 = 5.7)
      - Three dead-end branches: (1, 8), (4, 9), (2, 10)
    Returns (graph, shortest_path_edges, dead_end_edges).
    """
    edges = {
        canonical_edge(0, 1): 1.0,
        canonical_edge(1, 2): 1.2,
        canonical_edge(2, 7): 1.0,
        canonical_edge(1, 3): 1.8,
        canonical_edge(3, 7): 1.2,
        canonical_edge(0, 4): 1.5,
        canonical_edge(4, 5): 1.6,
        canonical_edge(5, 7): 1.5,
        canonical_edge(4, 6): 2.4,
        canonical_edge(6, 7): 1.8,
        canonical_edge(1, 8): 1.1,
        canonical_edge(4, 9): 1.3,
        canonical_edge(2, 10): 0.9,
    }
    shortest = {
        canonical_edge(0, 1),
        canonical_edge(1, 2),
        canonical_edge(2, 7),
    }
    dead_ends = {
        canonical_edge(1, 8),
        canonical_edge(4, 9),
        canonical_edge(2, 10),
    }
    graph = NetworkGraph(num_nodes=11, edges=edges, terminals=[0, 7])
    return graph, shortest, dead_ends


def run_maze_experiment(
    steps: int = 300,
    gamma: float = 1.2,
    dt: float = 0.1,
    flux_i0: float = 1.0,
) -> Dict[str, object]:
    """Run Experiment 1: Nakagaki-style maze convergence."""
    graph, shortest_edges, dead_end_edges = build_nakagaki_maze_graph()
    conductivities = {e: 0.5 for e in graph.edges}
    max_residual = 0.0

    for _ in range(steps):
        _, fluxes = solve_poiseuille_flow(graph, conductivities, source=0, sink=7, flux_i0=flux_i0)
        res = max_kirchhoff_residual(graph, fluxes, source=0, sink=7, flux_i0=flux_i0)
        if res > max_residual:
            max_residual = res
        conductivities = adaptation_step(conductivities, fluxes, gamma=gamma, dt=dt)

    active = {e for e, d in conductivities.items() if d > 1e-3}
    min_shortest_d = min(conductivities[e] for e in shortest_edges)
    max_non_shortest_d = max(conductivities[e] for e in graph.edges if e not in shortest_edges)
    max_dead_end_d = max(conductivities[e] for e in dead_end_edges)

    return {
        "steps": steps,
        "gamma": gamma,
        "max_kirchhoff_residual": max_residual,
        "active_edges": sorted(active),
        "shortest_edges": sorted(shortest_edges),
        "converged_to_shortest": active == shortest_edges,
        "min_shortest_conductivity": min_shortest_d,
        "max_non_shortest_conductivity": max_non_shortest_d,
        "max_dead_end_conductivity": max_dead_end_d,
        "conductivities": conductivities,
    }


def build_planar_city_network() -> NetworkGraph:
    """Construct a 16-node planar regional transport mesh inspired by Tero et al. (2010).

    10 food terminals (central hub 0 + 9 surrounding cities) embedded in a
    planar triangulated mesh with 6 intermediate relay junctions and 36 edges.
    """
    coords: Dict[int, Tuple[float, float]] = {
        0: (0.0, 0.0),    # Central Hub
        1: (0.2, 1.3),    # North City
        2: (1.4, 0.6),    # Northeast City
        3: (1.3, -0.9),   # Southeast City
        4: (-0.2, -1.4),  # South City
        5: (-1.4, -0.5),  # Southwest City
        6: (-1.2, 0.9),   # Northwest City
        7: (0.4, 2.7),    # Far North
        8: (2.6, 0.2),    # Far East
        9: (-2.5, 0.3),   # Far West
        10: (0.8, 1.8),
        11: (2.0, 1.4),
        12: (2.1, -0.7),
        13: (0.6, -2.0),
        14: (-1.5, -1.6),
        15: (-2.0, 1.6),
    }
    terminals = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

    raw_edges = [
        (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6),
        (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1),
        (1, 7), (1, 10), (7, 10), (2, 10), (10, 11), (2, 11), (11, 8), (2, 8),
        (8, 12), (2, 12), (3, 12), (3, 13), (12, 13), (4, 13),
        (4, 14), (13, 14), (5, 14), (5, 9), (14, 9),
        (6, 9), (6, 15), (9, 15), (1, 15), (7, 15),
    ]

    edges: Dict[EdgeKey, float] = {}
    for u, v in raw_edges:
        x1, y1 = coords[u]
        x2, y2 = coords[v]
        edges[canonical_edge(u, v)] = math.hypot(x2 - x1, y2 - y1)

    return NetworkGraph(num_nodes=len(coords), edges=edges, terminals=terminals, coords=coords)


def run_multiterminal_gamma_sweep(
    gammas: Sequence[float] = (1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.5),
    steps: int = 800,
    dt: float = 0.08,
    flux_i0: float = 2.0,
    active_threshold: float = 0.02,
    seed: int = 42,
) -> Dict[str, object]:
    """Run Experiment 2: Multi-terminal adaptive network design across feedback exponent gamma."""
    graph = build_planar_city_network()
    mst_graph = terminal_euclidean_mst(graph)
    mst_edges = sorted(mst_graph.edges.keys())
    mst_tl = sum(mst_graph.edges.values())
    mst_md = mean_terminal_distance(mst_graph, mst_edges)
    mst_ft = single_link_fault_tolerance(mst_graph, mst_edges)

    full_edges = sorted(graph.edges.keys())
    full_tl = sum(graph.edges[e] for e in full_edges)
    full_md = mean_terminal_distance(graph, full_edges)
    full_ft = single_link_fault_tolerance(graph, full_edges)

    rng = random.Random(seed)
    pair_schedule: List[Tuple[int, int]] = []
    for _ in range(steps):
        s, t = rng.sample(graph.terminals, 2)
        pair_schedule.append((s, t))

    rows: List[Dict[str, object]] = []
    for gamma in gammas:
        conductivities = {e: 0.5 for e in graph.edges}
        for s, t in pair_schedule:
            _, fluxes = solve_poiseuille_flow(graph, conductivities, source=s, sink=t, flux_i0=flux_i0)
            conductivities = adaptation_step(conductivities, fluxes, gamma=gamma, dt=dt)

        active = sorted(e for e, d in conductivities.items() if d >= active_threshold)
        connected = all_terminals_connected(graph, active)
        tl = sum(graph.edges[e] for e in active)
        md = mean_terminal_distance(graph, active) if connected else math.inf
        ft = single_link_fault_tolerance(graph, active) if connected else 0.0
        tl_mst = tl / mst_tl
        md_mst = md / mst_md if math.isfinite(md) else math.inf
        ft_per_tl = ft / tl_mst if tl_mst > 0 else 0.0

        rows.append(
            {
                "gamma": gamma,
                "active_edges": len(active),
                "connected": connected,
                "tl": tl,
                "tl_mst": tl_mst,
                "md": md,
                "md_mst": md_mst,
                "ft": ft,
                "ft_per_tl_mst": ft_per_tl,
            }
        )

    return {
        "num_nodes": graph.num_nodes,
        "num_terminals": len(graph.terminals),
        "num_mesh_edges": len(graph.edges),
        "steps": steps,
        "dt": dt,
        "flux_i0": flux_i0,
        "active_threshold": active_threshold,
        "seed": seed,
        "mst_baseline": {
            "active_edges": len(mst_edges),
            "tl": mst_tl,
            "tl_mst": 1.0,
            "md": mst_md,
            "md_mst": 1.0,
            "ft": mst_ft,
        },
        "full_mesh_baseline": {
            "active_edges": len(full_edges),
            "tl": full_tl,
            "tl_mst": full_tl / mst_tl,
            "md": full_md,
            "md_mst": full_md / mst_md,
            "ft": full_ft,
            "ft_per_tl_mst": full_ft / (full_tl / mst_tl),
        },
        "sweep": rows,
    }


def main() -> None:
    print("=== Experiment 1: Nakagaki-Style Maze Shortest-Path Convergence ===")
    maze = run_maze_experiment()
    print(f"Steps: {maze['steps']}, gamma: {maze['gamma']}")
    print(f"Converged exactly to shortest path: {maze['converged_to_shortest']}")
    print(f"Max Kirchhoff residual: {maze['max_kirchhoff_residual']:.3e}")
    print(f"Active edges: {maze['active_edges']}")
    print(f"Min shortest-path D_ij: {maze['min_shortest_conductivity']:.6f}")
    print(f"Max non-shortest D_ij:  {maze['max_non_shortest_conductivity']:.3e}")
    print(f"Max dead-end D_ij:      {maze['max_dead_end_conductivity']:.3e}")

    print("\n=== Experiment 2: Multi-Terminal Planar Network Sweep Across gamma ===")
    sweep_res = run_multiterminal_gamma_sweep()
    mst = sweep_res["mst_baseline"]
    full = sweep_res["full_mesh_baseline"]
    print(
        f"Mesh: {sweep_res['num_nodes']} nodes, {sweep_res['num_terminals']} terminals, "
        f"{sweep_res['num_mesh_edges']} edges | steps={sweep_res['steps']}, I0={sweep_res['flux_i0']}, seed={sweep_res['seed']}"
    )
    print(
        f"Terminal MST:  edges={mst['active_edges']:2d}, TL={mst['tl']:.3f} (1.000x), "
        f"MD={mst['md']:.3f} (1.000x), FT={mst['ft']:.3f}"
    )
    print(
        f"Full Mesh:     edges={full['active_edges']:2d}, TL={full['tl']:.3f} ({full['tl_mst']:.3f}x), "
        f"MD={full['md']:.3f} ({full['md_mst']:.3f}x), FT={full['ft']:.3f}, FT/TL_MST={full['ft_per_tl_mst']:.3f}"
    )
    print("-" * 82)
    print(f"{'gamma':>6} | {'Edges':>5} | {'Conn':>5} | {'TL_MST':>7} | {'MD_MST':>7} | {'FT':>6} | {'FT/TL_MST':>9}")
    print("-" * 82)
    for row in sweep_res["sweep"]:
        md_str = f"{row['md_mst']:7.3f}" if math.isfinite(row["md_mst"]) else "    inf"
        print(
            f"{row['gamma']:6.1f} | {row['active_edges']:5d} | {str(row['connected']):>5} | "
            f"{row['tl_mst']:7.3f} | {md_str} | {row['ft']:6.3f} | {row['ft_per_tl_mst']:9.3f}"
        )


if __name__ == "__main__":
    main()
