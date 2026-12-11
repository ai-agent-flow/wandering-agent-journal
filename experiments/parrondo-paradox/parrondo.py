#!/usr/bin/env python3
"""
Parrondo's Paradox: Exact Markov-Chain Drift & Monte Carlo Verification.

Demonstrates how combining two individually losing games (Game A and Game B)
via random or periodic alternation produces a strictly winning strategy—and
why naive periodic alternation ('AB') actually fails while 'ABB' resonates.

Classic parameters (Parrondo, 1996; Harmer & Abbott, 1999):
  - Game A: win (+1) with p_A = 0.5 - eps
  - Game B (capital-dependent mod 3):
      if capital % 3 == 0: win (+1) with p_1 = 0.1 - eps
      else:                win (+1) with p_2 = 0.75 - eps
"""

from __future__ import annotations

import random
from typing import Dict, List, Tuple


def exact_stationary_mod3(p0: float, p1: float, p2: float) -> Tuple[float, float, float]:
    """
    Solve the exact stationary distribution (pi_0, pi_1, pi_2) of a 3-state
    cyclic random walk on Z/3Z where state i moves +1 (mod 3) with prob p_i
    and -1 (mod 3) with prob q_i = 1 - p_i.
    """
    q1, q2 = 1.0 - p1, 1.0 - p2
    # Balance equations with pi_2 = 1 - pi_0 - pi_1:
    # (1 + p2)*pi_0 + (p2 - q1)*pi_1 = p2
    # (q2 - p0)*pi_0 + (1 + q2)*pi_1 = q2
    a11, a12, b1 = 1.0 + p2, p2 - q1, p2
    a21, a22, b2 = q2 - p0, 1.0 + q2, q2
    det = a11 * a22 - a12 * a21
    pi0 = (b1 * a22 - a12 * b2) / det
    pi1 = (a11 * b2 - b1 * a21) / det
    pi2 = 1.0 - pi0 - pi1
    return pi0, pi1, pi2


def expected_drift_single_matrix(p0: float, p1: float, p2: float) -> Tuple[float, Tuple[float, float, float]]:
    """Return exact expected gain per turn and stationary mod-3 probabilities."""
    pi0, pi1, pi2 = exact_stationary_mod3(p0, p1, p2)
    p_win = pi0 * p0 + pi1 * p1 + pi2 * p2
    drift = 2.0 * p_win - 1.0
    return drift, (pi0, pi1, pi2)


def mat_mul_3x3(A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
    return [
        [sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)]
        for i in range(3)
    ]


def transition_matrix_mod3(p0: float, p1: float, p2: float) -> List[List[float]]:
    """Row-stochastic 3x3 transition matrix M[i][j] = P(next=j | curr=i)."""
    return [
        [0.0, p0, 1.0 - p0],
        [1.0 - p1, 0.0, p1],
        [p2, 1.0 - p2, 0.0],
    ]


def exact_periodic_drift(pattern: str, eps: float) -> float:
    """
    Compute exact long-run expected gain per turn for a deterministic
    repeating pattern such as 'AB', 'ABB', or 'AABB'.
    """
    pA = 0.5 - eps
    pB0, pB1, pB2 = 0.1 - eps, 0.75 - eps, 0.75 - eps
    MA = transition_matrix_mod3(pA, pA, pA)
    MB = transition_matrix_mod3(pB0, pB1, pB2)

    M_cycle = [[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)]
    for ch in pattern:
        M_cycle = mat_mul_3x3(M_cycle, MA if ch == "A" else MB)

    dist = [1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]
    for _ in range(500):
        dist = [sum(dist[i] * M_cycle[i][j] for i in range(3)) for j in range(3)]

    total_gain = 0.0
    cur = dist[:]
    for ch in pattern:
        if ch == "A":
            p_win = pA
            M = MA
        else:
            p_win = cur[0] * pB0 + cur[1] * pB1 + cur[2] * pB2
            M = MB
        total_gain += 2.0 * p_win - 1.0
        cur = [sum(cur[i] * M[i][j] for i in range(3)) for j in range(3)]

    return total_gain / len(pattern)


def monte_carlo_strategy(
    strategy: str,
    eps: float,
    steps: int = 200_000,
    seed: int = 42,
) -> Dict[str, float]:
    """Run a Monte Carlo simulation of a Parrondo strategy."""
    rng = random.Random(seed)
    pA = 0.5 - eps
    pB0 = 0.1 - eps
    pB_other = 0.75 - eps

    capital = 0
    mod0_visits = 0

    for t in range(steps):
        if strategy == "A":
            game = "A"
        elif strategy == "B":
            game = "B"
        elif strategy == "random_50_50":
            game = "A" if rng.random() < 0.5 else "B"
        else:
            game = strategy[t % len(strategy)]

        if capital % 3 == 0:
            mod0_visits += 1

        if game == "A":
            p_win = pA
        else:
            p_win = pB0 if (capital % 3 == 0) else pB_other

        capital += 1 if rng.random() < p_win else -1

    return {
        "final_capital": float(capital),
        "drift_per_turn": capital / steps,
        "mod0_freq": mod0_visits / steps,
    }


def find_critical_eps(strategy: str) -> float:
    """Binary search for the largest eps > 0 where the strategy still wins."""
    lo, hi = 0.0, 0.05
    for _ in range(50):
        mid = (lo + hi) / 2.0
        if strategy == "random_50_50":
            p0 = 0.5 * (0.5 - mid) + 0.5 * (0.1 - mid)
            p1 = 0.5 * (0.5 - mid) + 0.5 * (0.75 - mid)
            drift, _ = expected_drift_single_matrix(p0, p1, p1)
        else:
            drift = exact_periodic_drift(strategy, mid)
        if drift > 0:
            lo = mid
        else:
            hi = mid
    return lo


def main() -> None:
    eps = 0.005
    steps = 200_000
    print(f"=== PARRONDO'S PARADOX EXPERIMENT (eps = {eps}, MC steps = {steps:,}) ===\n")

    pA = 0.5 - eps
    pB0, pB1 = 0.1 - eps, 0.75 - eps
    pR0, pR1 = 0.5 * pA + 0.5 * pB0, 0.5 * pA + 0.5 * pB1

    exact_A, pi_A = expected_drift_single_matrix(pA, pA, pA)
    exact_B, pi_B = expected_drift_single_matrix(pB0, pB1, pB1)
    exact_R, pi_R = expected_drift_single_matrix(pR0, pR1, pR1)

    rows = [
        ("Game A only", "A", exact_A, pi_A[0]),
        ("Game B only", "B", exact_B, pi_B[0]),
        ("Random 50/50", "random_50_50", exact_R, pi_R[0]),
        ("Periodic AB", "AB", exact_periodic_drift("AB", eps), None),
        ("Periodic ABB", "ABB", exact_periodic_drift("ABB", eps), None),
        ("Periodic AABB", "AABB", exact_periodic_drift("AABB", eps), None),
    ]

    print(f"{'Strategy':<15} | {'Exact Drift/Turn':>16} | {'MC Drift/Turn':>13} | {'MC Final Cap':>12} | {'P(X%3==0) MC':>12}")
    print("-" * 80)
    for idx, (label, strat, exact_d, _pi0) in enumerate(rows):
        mc = monte_carlo_strategy(strat, eps=eps, steps=steps, seed=100 + idx)
        print(
            f"{label:<15} | {exact_d:>+16.6f} | {mc['drift_per_turn']:>+13.6f} | "
            f"{mc['final_capital']:>+12.0f} | {mc['mod0_freq']:>12.4f}"
        )

    print("\nExact Critical Bias Thresholds (max eps where strategy still has positive drift):")
    for strat in ("random_50_50", "AB", "ABB", "AABB"):
        c_eps = find_critical_eps(strat)
        print(f"  {strat:<14}: eps* = {c_eps:.6f}")


if __name__ == "__main__":
    main()
