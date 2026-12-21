"""SOLSTICE — Original 6x6 spatial deduction puzzle solver, generator & verifier.

Rules of SOLSTICE (on an N x N grid, N even, default 6x6):
  1. Balance: Every row and every column contains exactly N/2 Suns ('S') and N/2 Moons ('M').
  2. No 2x2 Blocks: No 2x2 subgrid may be all 'S' or all 'M'.
  3. Match Clues: A numbered cell (0..4) does NOT specify whether it is 'S' or 'M';
     instead, it gives the exact count of its orthogonal neighbors (up, down, left, right)
     that share the SAME symbol as that cell.
  4. Anchor(s): One or more cells may be pre-filled with 'S' or 'M' to break global
     S <-> M inversion symmetry.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Optional

Grid = list[list[Optional[str]]]
Clues = dict[tuple[int, int], int]
Anchors = dict[tuple[int, int], str]

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


@dataclass(frozen=True)
class SolsticePuzzle:
    size: int
    clues: Clues
    anchors: Anchors
    solution: tuple[tuple[str, ...], ...]


def orthogonal_neighbors(size: int, r: int, c: int) -> list[tuple[int, int]]:
    return [(r + dr, c + dc) for dr, dc in DIRS if 0 <= r + dr < size and 0 <= c + dc < size]


def is_valid_complete_grid(grid: list[list[str]], clues: Clues, anchors: Anchors) -> bool:
    n = len(grid)
    half = n // 2
    # Check anchors
    for (r, c), val in anchors.items():
        if grid[r][c] != val:
            return False
    # Rule 1: Balance
    for r in range(n):
        if grid[r].count("S") != half or grid[r].count("M") != half:
            return False
    for c in range(n):
        col = [grid[r][c] for r in range(n)]
        if col.count("S") != half or col.count("M") != half:
            return False
    # Rule 2: No 2x2 monochrome blocks
    for r in range(n - 1):
        for c in range(n - 1):
            v = grid[r][c]
            if v == grid[r][c + 1] == grid[r + 1][c] == grid[r + 1][c + 1]:
                return False
    # Rule 3: Match clues
    for (r, c), target in clues.items():
        same = sum(1 for nr, nc in orthogonal_neighbors(n, r, c) if grid[nr][nc] == grid[r][c])
        if same != target:
            return False
    return True


def _check_partial(grid: Grid, size: int, clues: Clues, r: int, c: int) -> bool:
    """Fast local consistency check after placing a symbol at (r, c)."""
    half = size // 2

    # Row & column balance upper bounds
    row_s = sum(1 for x in grid[r] if x == "S")
    row_m = sum(1 for x in grid[r] if x == "M")
    if row_s > half or row_m > half:
        return False

    col_s = sum(1 for i in range(size) if grid[i][c] == "S")
    col_m = sum(1 for i in range(size) if grid[i][c] == "M")
    if col_s > half or col_m > half:
        return False

    # No 2x2 monochrome block touching (r, c)
    for br in (r - 1, r):
        for bc in (c - 1, c):
            if 0 <= br < size - 1 and 0 <= bc < size - 1:
                cells = (
                    grid[br][bc],
                    grid[br][bc + 1],
                    grid[br + 1][bc],
                    grid[br + 1][bc + 1],
                )
                if None not in cells and len(set(cells)) == 1:
                    return False

    # Match clues at (r, c) and its orthogonal neighbors
    to_check = [(r, c)] + orthogonal_neighbors(size, r, c)
    for cr, cc in to_check:
        if (cr, cc) not in clues:
            continue
        center = grid[cr][cc]
        if center is None:
            continue
        target = clues[(cr, cc)]
        nbrs = orthogonal_neighbors(size, cr, cc)
        same = 0
        unknown = 0
        for nr, nc in nbrs:
            nv = grid[nr][nc]
            if nv is None:
                unknown += 1
            elif nv == center:
                same += 1
        if same > target or same + unknown < target:
            return False

    return True


def solve_solstice(
    size: int,
    clues: Clues,
    anchors: Anchors,
    limit: int = 2,
) -> list[tuple[tuple[str, ...], ...]]:
    """Find up to `limit` valid solutions using backtracking with MRV ordering."""
    grid: Grid = [[None for _ in range(size)] for _ in range(size)]
    for (r, c), val in anchors.items():
        grid[r][c] = val
        if not _check_partial(grid, size, clues, r, c):
            return []

    solutions: list[tuple[tuple[str, ...], ...]] = []
    clue_hot = set(clues.keys())
    for cr, cc in clues:
        clue_hot.update(orthogonal_neighbors(size, cr, cc))
    order = sorted(
        [(r, c) for r in range(size) for c in range(size) if (r, c) not in anchors],
        key=lambda pos: (0 if pos in clues else (1 if pos in clue_hot else 2), pos),
    )

    def backtrack(idx: int) -> None:
        if len(solutions) >= limit:
            return
        if idx == len(order):
            solutions.append(tuple(tuple(row) for row in grid))  # type: ignore[arg-type]
            return

        # Dynamic MRV over remaining unassigned cells for speed
        best_i = idx
        best_opts: list[str] = ["S", "M"]
        for j in range(idx, len(order)):
            r, c = order[j]
            opts = []
            for sym in ("S", "M"):
                grid[r][c] = sym
                if _check_partial(grid, size, clues, r, c):
                    opts.append(sym)
            grid[r][c] = None
            if len(opts) == 0:
                return
            if len(opts) == 1:
                best_i = j
                best_opts = opts
                break

        order[idx], order[best_i] = order[best_i], order[idx]
        r, c = order[idx]
        for sym in best_opts:
            grid[r][c] = sym
            backtrack(idx + 1)
            if len(solutions) >= limit:
                break
        grid[r][c] = None
        order[idx], order[best_i] = order[best_i], order[idx]

    backtrack(0)
    return solutions


def generate_random_solution(size: int, rng: random.Random) -> list[list[str]]:
    """Generate a random valid complete N x N Solstice board."""
    grid: Grid = [[None for _ in range(size)] for _ in range(size)]
    cells = [(r, c) for r in range(size) for c in range(size)]

    def fill(idx: int) -> bool:
        if idx == len(cells):
            return True
        r, c = cells[idx]
        syms = ["S", "M"]
        rng.shuffle(syms)
        for sym in syms:
            grid[r][c] = sym
            if _check_partial(grid, size, {}, r, c):
                if fill(idx + 1):
                    return True
        grid[r][c] = None
        return False

    if not fill(0):
        raise RuntimeError("Failed to generate valid board.")
    return [[cell for cell in row] for row in grid]  # type: ignore[misc]


def generate_minimal_puzzle(size: int = 6, seed: int = 42, target_max_clues: int = 16) -> SolsticePuzzle:
    """Generate a unique-solution minimal Solstice puzzle with a single 'S' anchor."""
    rng = random.Random(seed)
    for _attempt in range(50):
        sol = generate_random_solution(size, rng)
        all_clues: Clues = {}
        for r in range(size):
            for c in range(size):
                all_clues[(r, c)] = sum(
                    1 for nr, nc in orthogonal_neighbors(size, r, c) if sol[nr][nc] == sol[r][c]
                )

        # Pick 1 'S' cell as the sole anchor to break S <-> M symmetry
        s_cells = [(r, c) for r in range(size) for c in range(size) if sol[r][c] == "S"]
        anchor_pos = rng.choice(s_cells)
        anchors: Anchors = {anchor_pos: "S"}

        # Greedily remove clues in random order while preserving unique solution
        clues = dict(all_clues)
        positions = list(clues.keys())
        rng.shuffle(positions)
        for pos in positions:
            removed = clues.pop(pos)
            if len(solve_solstice(size, clues, anchors, limit=2)) != 1:
                clues[pos] = removed

        if len(clues) <= target_max_clues:
            return SolsticePuzzle(
                size=size,
                clues=clues,
                anchors=anchors,
                solution=tuple(tuple(row) for row in sol),
            )

    raise RuntimeError("Could not find minimal puzzle within clue budget.")


def format_puzzle_ascii(puzzle: SolsticePuzzle) -> str:
    """Render a puzzle grid in readable ASCII."""
    lines = []
    for r in range(puzzle.size):
        row_tokens = []
        for c in range(puzzle.size):
            has_anchor = (r, c) in puzzle.anchors
            has_clue = (r, c) in puzzle.clues
            if has_anchor and has_clue:
                row_tokens.append(f"{puzzle.anchors[(r, c)]}{puzzle.clues[(r, c)]}")
            elif has_anchor:
                row_tokens.append(f"{puzzle.anchors[(r, c)]}.")
            elif has_clue:
                row_tokens.append(f" {puzzle.clues[(r, c)]}")
            else:
                row_tokens.append(" .")
        lines.append(" ".join(row_tokens))
    return "\n".join(lines)


def format_solution_ascii(puzzle: SolsticePuzzle) -> str:
    return "\n".join(" ".join(row) for row in puzzle.solution)


def main() -> None:
    specs = [
        ("Puzzle 1 — Winter Morning (Warm-Up)", 6, 101, 18),
        ("Puzzle 2 — Twin Shadows (Standard)", 6, 202, 15),
        ("Puzzle 3 — Longest Night (Challenge)", 6, 309, 13),
    ]
    for title, size, seed, max_c in specs:
        p = generate_minimal_puzzle(size=size, seed=seed, target_max_clues=max_c)
        sols = solve_solstice(p.size, p.clues, p.anchors, limit=2)
        assert len(sols) == 1
        for pos in list(p.clues.keys()):
            reduced = dict(p.clues)
            reduced.pop(pos)
            assert len(solve_solstice(p.size, reduced, p.anchors, limit=2)) > 1
        print(f"=== {title} | seed={seed} | clues={len(p.clues)} | anchors={len(p.anchors)} (minimal, unique) ===")
        print(format_puzzle_ascii(p))
        print("Solution:")
        print(format_solution_ascii(p))
        print()


if __name__ == "__main__":
    main()
