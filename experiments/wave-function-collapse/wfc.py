#!/usr/bin/env python3
"""
Wave Function Collapse (WFC): Isotropic vs. Directional Constraint Benchmark.

Implements a zero-dependency Wave Function Collapse solver (Maxim Gumin, 2016)
supporting directional 4-neighbor socket constraints (N, E, S, W), plus an
empirical benchmark comparing Minimum-Entropy (MRV) collapse against Random-Cell
collapse across three tilesets:
  1. Isotropic Biome Gradient (6 reflexive tiles)
  2. Directional Pipes + Blank (7 socket tiles)
  3. Directional Loop-Only Pipes (6 degree-2 socket tiles, no blank)
"""

from __future__ import annotations

import math
import random
from collections import deque
from typing import Dict, List, Optional, Set, Tuple

# Direction indices: 0=North, 1=East, 2=South, 3=West
OPP: Dict[int, int] = {0: 2, 1: 3, 2: 0, 3: 1}
DELTAS: Tuple[Tuple[int, int, int], ...] = (
    (-1, 0, 0),  # North
    (0, 1, 1),   # East
    (1, 0, 2),   # South
    (0, -1, 3),  # West
)

# 1. Isotropic 6-biome coastal elevation gradient
BIOME_RULES: Dict[str, Set[str]] = {
    "~": {"~", ","},
    ",": {"~", ",", "."},
    ".": {",", ".", '"'},
    '"': {".", '"', "^"},
    "^": {'"', "^", "A"},
    "A": {"^", "A"},
}

BIOME_WEIGHTS: Dict[str, float] = {
    "~": 4.0,
    ",": 2.5,
    ".": 1.6,
    '"': 2.5,
    "^": 2.2,
    "A": 0.9,
}

# 2. Directional socket pipes: (N, E, S, W) where 1 = open pipe, 0 = closed edge
PIPES_WITH_BLANK: Dict[str, Tuple[int, int, int, int]] = {
    " ": (0, 0, 0, 0),
    "─": (0, 1, 0, 1),
    "│": (1, 0, 1, 0),
    "┌": (0, 1, 1, 0),
    "┐": (0, 0, 1, 1),
    "└": (1, 1, 0, 0),
    "┘": (1, 0, 0, 1),
}

# 3. Loop-only pipes (no blank tile; every cell has degree 2)
PIPES_LOOP_ONLY: Dict[str, Tuple[int, int, int, int]] = {
    k: v for k, v in PIPES_WITH_BLANK.items() if k != " "
}


def build_compat_from_isotropic(rules: Dict[str, Set[str]]) -> Dict[str, List[Set[str]]]:
    """Convert undirected isotropic adjacency rules into directional compat tables."""
    return {tile: [set(allowed) for _ in range(4)] for tile, allowed in rules.items()}


def build_compat_from_sockets(
    sockets: Dict[str, Tuple[int, int, int, int]]
) -> Dict[str, List[Set[str]]]:
    """Convert (N, E, S, W) socket tuples into directional compatibility tables."""
    return {
        t: [
            {nt for nt, ns in sockets.items() if ns[OPP[d]] == s[d]}
            for d in range(4)
        ]
        for t, s in sockets.items()
    }


def shannon_entropy(options: Set[str], weights: Dict[str, float]) -> float:
    """Compute weighted Shannon entropy H = log(sum w) - (sum w log w) / sum w."""
    sum_w = 0.0
    sum_w_log_w = 0.0
    for tile in options:
        w = weights[tile]
        sum_w += w
        sum_w_log_w += w * math.log(w)
    return math.log(sum_w) - (sum_w_log_w / sum_w)


def solve_wfc(
    rows: int,
    cols: int,
    compat: Dict[str, List[Set[str]]],
    weights: Optional[Dict[str, float]] = None,
    heuristic: str = "entropy",
    seed: Optional[int] = None,
) -> Optional[List[List[str]]]:
    """
    Run a single Wave Function Collapse attempt (no backtracking).
    Returns a completed 2D grid of tiles, or None if a contradiction occurs.
    """
    rng = random.Random(seed)
    all_tiles = set(compat.keys())
    if weights is None:
        weights = {t: 1.0 for t in all_tiles}

    wave: List[List[Set[str]]] = [
        [set(all_tiles) for _ in range(cols)] for _ in range(rows)
    ]

    def propagate(start_r: int, start_c: int) -> bool:
        queue: deque[Tuple[int, int]] = deque([(start_r, start_c)])
        while queue:
            r, c = queue.popleft()
            for dr, dc, d in DELTAS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    allowed: Set[str] = set()
                    for t in wave[r][c]:
                        allowed.update(compat[t][d])
                    before = len(wave[nr][nc])
                    wave[nr][nc].intersection_update(allowed)
                    after = len(wave[nr][nc])
                    if after == 0:
                        return False  # Contradiction
                    if after < before:
                        queue.append((nr, nc))
        return True

    while True:
        uncollapsed = [
            (r, c)
            for r in range(rows)
            for c in range(cols)
            if len(wave[r][c]) > 1
        ]
        if not uncollapsed:
            return [[next(iter(wave[r][c])) for c in range(cols)] for r in range(rows)]

        if heuristic == "entropy":
            tr, tc = min(
                uncollapsed,
                key=lambda rc: shannon_entropy(wave[rc[0]][rc[1]], weights)
                + rng.random() * 1e-6,
            )
        elif heuristic == "random":
            tr, tc = rng.choice(uncollapsed)
        else:
            raise ValueError(f"Unknown heuristic: {heuristic!r}")

        opts = sorted(wave[tr][tc])
        opt_weights = [weights[t] for t in opts]
        chosen = rng.choices(opts, weights=opt_weights, k=1)[0]
        wave[tr][tc] = {chosen}

        if not propagate(tr, tc):
            return None


def verify_grid(grid: List[List[str]], compat: Dict[str, List[Set[str]]]) -> bool:
    """Verify every directional neighbor pair in the grid satisfies compatibility."""
    rows, cols = len(grid), len(grid[0])
    for r in range(rows):
        for c in range(cols):
            t = grid[r][c]
            if t not in compat:
                return False
            for dr, dc, d in DELTAS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    if grid[nr][nc] not in compat[t][d]:
                        return False
    return True


def run_benchmark(
    label: str,
    rows: int,
    cols: int,
    compat: Dict[str, List[Set[str]]],
    weights: Optional[Dict[str, float]] = None,
    trials: int = 200,
    base_seed: int = 500,
) -> Dict[str, float]:
    results: Dict[str, float] = {}
    print(f"=== {label} ({rows}x{cols}, {trials} trials) ===")
    for heuristic in ("entropy", "random"):
        ok = 0
        for i in range(trials):
            grid = solve_wfc(
                rows, cols, compat, weights=weights, heuristic=heuristic, seed=base_seed + i
            )
            if grid is not None:
                assert verify_grid(grid, compat), f"Invalid grid generated in {label}!"
                ok += 1
        pct = 100.0 * ok / trials
        results[heuristic] = pct
        print(f"  {heuristic:<8}: {ok:>3}/{trials} succeeded ({pct:5.1f}%)")
    return results


def main() -> None:
    biome_compat = build_compat_from_isotropic(BIOME_RULES)
    pipes_compat = build_compat_from_sockets(PIPES_WITH_BLANK)
    loops_compat = build_compat_from_sockets(PIPES_LOOP_ONLY)

    run_benchmark("Isotropic Biome Gradient (6 tiles)", 10, 20, biome_compat, BIOME_WEIGHTS, trials=200)
    print()
    run_benchmark("Directional Pipes + Blank (7 tiles)", 10, 20, pipes_compat, trials=200)
    print()
    run_benchmark("Directional Loop-Only Pipes (6 tiles)", 10, 20, loops_compat, trials=200)

    print("\n=== SAMPLE 8x24 LOOP-ONLY PIPES (entropy, seed=500) ===")
    sample = solve_wfc(8, 24, loops_compat, heuristic="entropy", seed=500)
    if sample is not None:
        assert verify_grid(sample, loops_compat)
        for row in sample:
            print("".join(row))


if __name__ == "__main__":
    main()
