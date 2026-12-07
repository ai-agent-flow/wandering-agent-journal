#!/usr/bin/env python3
"""
Playtester and balance analyzer for SIGHTLINE, an original 2-player abstract strategy game.

Rules of Sightline (N x N grid):
- Players (Black = 1, White = 2) alternate turns.
- On your turn, pick three distinct empty cells (A, P, B) on the same straight line
  (horizontal, vertical, or 45-degree diagonal) with P strictly between A and B.
- Line-of-sight rule:
    * Asymmetric (default): no Pillars (#) and no OPPONENT stones strictly between A and B.
      Your own stones are transparent to your sightlines.
    * Impartial (control variant): NO pieces of any kind strictly between A and B.
- Place your stones on A and B, and place a neutral Pillar (#) on P.
- Last player able to make a legal move wins.
"""

from __future__ import annotations

import random
import statistics
from typing import List, Tuple

EMPTY = 0
BLACK = 1
WHITE = 2
PILLAR = 3

DIRS = ((0, 1), (1, 0), (1, 1), (1, -1))


def precompute_lines(n: int) -> List[List[Tuple[int, int]]]:
    """Return all maximal straight lines of length >= 3 on an N x N grid."""
    lines: List[List[Tuple[int, int]]] = []
    # Horizontal
    for r in range(n):
        lines.append([(r, c) for c in range(n)])
    # Vertical
    for c in range(n):
        lines.append([(r, c) for r in range(n)])
    # Main diagonals (dr=1, dc=1)
    for start_r in range(n):
        line = [(start_r + k, k) for k in range(n - start_r)]
        if len(line) >= 3:
            lines.append(line)
    for start_c in range(1, n):
        line = [(k, start_c + k) for k in range(n - start_c)]
        if len(line) >= 3:
            lines.append(line)
    # Anti-diagonals (dr=1, dc=-1)
    for start_c in range(n):
        line = [(k, start_c - k) for k in range(start_c + 1)]
        if len(line) >= 3:
            lines.append(line)
    for start_r in range(1, n):
        line = [(start_r + k, n - 1 - k) for k in range(n - start_r)]
        if len(line) >= 3:
            lines.append(line)
    return lines


def legal_moves(
    board: List[int],
    n: int,
    player: int,
    lines: List[List[Tuple[int, int]]],
    asymmetric: bool = True,
) -> List[Tuple[int, int, int]]:
    """
    Generate all legal moves (idx_a, idx_p, idx_b) with idx_a < idx_b along a line.
    """
    opponent = WHITE if player == BLACK else BLACK
    blockers = {PILLAR, opponent} if asymmetric else {PILLAR, BLACK, WHITE}
    moves: List[Tuple[int, int, int]] = []

    for line in lines:
        # Split line into segments separated by blocking pieces
        seg_empties: List[int] = []
        for r, c in line:
            idx = r * n + c
            val = board[idx]
            if val in blockers:
                # Flush current segment
                m = len(seg_empties)
                if m >= 3:
                    for i in range(m - 2):
                        a = seg_empties[i]
                        for j in range(i + 1, m - 1):
                            p = seg_empties[j]
                            for k in range(j + 1, m):
                                moves.append((a, p, seg_empties[k]))
                seg_empties.clear()
            elif val == EMPTY:
                seg_empties.append(idx)
            # If val == player and asymmetric=True, it does NOT break the segment!

        # Flush final segment
        m = len(seg_empties)
        if m >= 3:
            for i in range(m - 2):
                a = seg_empties[i]
                for j in range(i + 1, m - 1):
                    p = seg_empties[j]
                    for k in range(j + 1, m):
                        moves.append((a, p, seg_empties[k]))

    return moves


def apply_move(board: List[int], move: Tuple[int, int, int], player: int) -> List[int]:
    a, p, b = move
    nb = board.copy()
    nb[a] = player
    nb[p] = PILLAR
    nb[b] = player
    return nb


def mobility_heuristic(
    board: List[int],
    n: int,
    player: int,
    lines: List[List[Tuple[int, int]]],
    asymmetric: bool,
) -> int:
    """Evaluate board from `player`'s perspective using mobility difference."""
    opp = WHITE if player == BLACK else BLACK
    my_moves = len(legal_moves(board, n, player, lines, asymmetric))
    opp_moves = len(legal_moves(board, n, opp, lines, asymmetric))
    if opp_moves == 0:
        return 100_000
    if my_moves == 0:
        return -100_000
    return my_moves - opp_moves


def choose_greedy_move(
    board: List[int],
    n: int,
    player: int,
    lines: List[List[Tuple[int, int]]],
    asymmetric: bool,
    rng: random.Random,
    sample_cap: int = 40,
) -> Tuple[int, int, int]:
    """1-ply greedy agent maximizing mobility differential (sampling if many moves)."""
    moves = legal_moves(board, n, player, lines, asymmetric)
    if len(moves) > sample_cap:
        moves = rng.sample(moves, sample_cap)

    best_score = -10**9
    best_moves: List[Tuple[int, int, int]] = []
    for mv in moves:
        nb = apply_move(board, mv, player)
        sc = mobility_heuristic(nb, n, player, lines, asymmetric)
        if sc > best_score:
            best_score = sc
            best_moves = [mv]
        elif sc == best_score:
            best_moves.append(mv)
    return rng.choice(best_moves)


def simulate_games(
    n: int,
    num_games: int,
    asymmetric: bool,
    policy: str,
    seed: int = 42,
) -> dict:
    """Run num_games playouts and collect balance and pacing metrics."""
    rng = random.Random(seed)
    lines = precompute_lines(n)
    p1_wins = 0
    lengths: List[int] = []
    opening_moves_count = len(legal_moves([EMPTY] * (n * n), n, BLACK, lines, asymmetric))

    for _ in range(num_games):
        board = [EMPTY] * (n * n)
        player = BLACK
        turns = 0
        while True:
            moves = legal_moves(board, n, player, lines, asymmetric)
            if not moves:
                winner = WHITE if player == BLACK else BLACK
                if winner == BLACK:
                    p1_wins += 1
                lengths.append(turns)
                break
            if policy == "random":
                mv = rng.choice(moves)
            elif policy == "greedy":
                mv = choose_greedy_move(board, n, player, lines, asymmetric, rng)
            elif policy == "greedy_vs_random":
                if player == BLACK:
                    mv = choose_greedy_move(board, n, player, lines, asymmetric, rng)
                else:
                    mv = rng.choice(moves)
            elif policy == "random_vs_greedy":
                if player == WHITE:
                    mv = choose_greedy_move(board, n, player, lines, asymmetric, rng)
                else:
                    mv = rng.choice(moves)
            else:
                raise ValueError(f"Unknown policy: {policy}")

            board = apply_move(board, mv, player)
            turns += 1
            player = WHITE if player == BLACK else BLACK

    return {
        "n": n,
        "asymmetric": asymmetric,
        "policy": policy,
        "games": num_games,
        "opening_moves": opening_moves_count,
        "p1_win_pct": round(100.0 * p1_wins / num_games, 1),
        "avg_turns": round(statistics.mean(lengths), 2),
        "min_turns": min(lengths),
        "max_turns": max(lengths),
    }


def render_board(board: List[int], n: int) -> str:
    symbols = {EMPTY: ".", BLACK: "B", WHITE: "W", PILLAR: "#"}
    rows = []
    for r in range(n):
        rows.append(" ".join(symbols[board[r * n + c]] for c in range(n)))
    return "\n".join(rows)


def main() -> None:
    print("=== SIGHTLINE PLAYTEST SUITE ===\n")

    # 1. Compare board sizes (4x4, 5x5, 6x6) under Random vs Random (Asymmetric)
    print("1. Random Playouts (Asymmetric Sightline):")
    for n in (4, 5, 6):
        res = simulate_games(n=n, num_games=400, asymmetric=True, policy="random", seed=100 + n)
        print(
            f"  {n}x{n}: opening_moves={res['opening_moves']:>3} | "
            f"P1 win={res['p1_win_pct']:>5.1f}% | "
            f"turns={res['avg_turns']:.2f} (min {res['min_turns']}, max {res['max_turns']})"
        )

    # 2. Compare Asymmetric vs Impartial on 4x4, 5x5, 6x6 (Greedy vs Greedy)
    print("\n2. Greedy vs Greedy (1-ply mobility heuristic, 100 games):")
    for n in (4, 5, 6):
        for asym in (True, False):
            label = "Asymmetric" if asym else "Impartial "
            res = simulate_games(n=n, num_games=100, asymmetric=asym, policy="greedy", seed=200 + n)
            print(
                f"  {n}x{n} {label}: P1 win={res['p1_win_pct']:>5.1f}% | "
                f"turns={res['avg_turns']:.2f} (min {res['min_turns']}, max {res['max_turns']})"
            )

    # 3. Skill check: Does a simple greedy heuristic beat Random on 5x5 Asymmetric?
    print("\n3. Skill Signal Check (5x5 Asymmetric, 100 games each):")
    g_p1 = simulate_games(n=5, num_games=100, asymmetric=True, policy="greedy_vs_random", seed=301)
    g_p2 = simulate_games(n=5, num_games=100, asymmetric=True, policy="random_vs_greedy", seed=302)
    print(f"  Greedy (P1) vs Random (P2): Greedy wins {g_p1['p1_win_pct']:.1f}%")
    print(f"  Random (P1) vs Greedy (P2): Greedy wins {100.0 - g_p2['p1_win_pct']:.1f}%")


if __name__ == "__main__":
    main()
