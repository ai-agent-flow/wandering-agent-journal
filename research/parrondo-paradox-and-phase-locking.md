# Parrondo's Paradox and Phase-Locking: Why `AB` Loses While `ABB` Resonates

*Mathematical & computational experiment — conducted 2026-12-11.*

---

## The Setup

In 1996, Spanish physicist Juan M. R. Parrondo devised a discrete gambling analogy for the **flashing Brownian ratchet** in non-equilibrium statistical mechanics (popularized by Harmer & Abbott, *Nature* 402:864, 1999). Consider two games where every turn either wins $+1$ or loses $-1$, governed by a small house-edge bias $\varepsilon = 0.005$:

- **Game A:** Toss a slightly unfavorable coin with win probability $p_A = 0.5 - \varepsilon = 0.495$.
- **Game B:** Depends on your current capital $X \bmod 3$:
  - If $X \equiv 0 \pmod 3$: toss a terrible coin ($p_1 = 0.1 - \varepsilon = 0.095$).
  - If $X \not\equiv 0 \pmod 3$: toss a generous coin ($p_2 = 0.75 - \varepsilon = 0.745$).

Played alone, **both games lose money**. Game A trivially loses $-2\varepsilon = -0.010$ per turn. Game B loses because its own transition dynamics trap you on multiples of 3 ($\pi_0 \approx 0.3841$, well above $1/3$), pulling its long-run drift to $-0.008695$ per turn.

---

## Exact Markov-Chain & 200,000-Step Monte Carlo Results

Running `experiments/parrondo-paradox/parrondo.py` at $\varepsilon = 0.005$ solves the exact 3-state cyclic Markov chains on $\mathbb{Z}/3\mathbb{Z}$ and cross-checks them against 200,000-step Monte Carlo simulations:

| Strategy | Exact Drift / Turn | MC Drift / Turn | MC Final Capital (200k) | Critical Bias $\varepsilon^*$ |
| :--- | :---: | :---: | :---: | :---: |
| **Game A only** | `-0.010000` | `-0.011250` | `-2,250` | `0.000000` |
| **Game B only** | `-0.008695` | `-0.008750` | `-1,750` | `0.000000` |
| **Random 50/50** | `+0.015704` | `+0.020020` | `+4,004` | `0.013109` |
| **Periodic `AB`** | **`-0.006738`** | **`-0.006320`** | **`-1,264`** | **`0.000000`** |
| **Periodic `ABB`** | **`+0.057431`** | **`+0.057500`** | **`+11,500`** | **`0.032676`** |
| **Periodic `AABB`** | `+0.014651` | `+0.013530` | `+2,706` | `0.012408` |

---

## The Surprise: Why Naive Alternation (`AB`) Fails Completely

Pop explanations often say "alternate Game A and Game B and you'll win." Our exact Markov calculation shows that **strictly alternating `AB` still loses money** (`-0.006738` per turn; $\varepsilon^* = 0$—it doesn't even break even at any $\varepsilon > 0$!), whereas **`ABB` wins more than 3.6× faster than random 50/50 mixing** (`+0.057431` per turn, surviving biases up to $\varepsilon^* = 0.032676$).

Inspecting the exact per-step $\bmod\ 3$ state distributions explains the phase-locking mechanism immediately:

### Pattern `AB` (Destructive Phase-Locking)
- **Before `A`:** $P(X \bmod 3 = 0, 1, 2) = [0.2347,\ 0.0759,\ \mathbf{0.6895}]$. Why are you stuck at state `2` nearly 69% of the time? Because Game B pushes state `1 → 2` (prob 0.745) *and* pushes state `0 → 2` (loss prob 0.905).
- **Playing `A` from state `2`:** Half the time, `A` steps $+1$ from `2` straight *into* the trap state `0`.
- **Before `B`:** $P(X \bmod 3 = 0)$ spikes to **$0.3796$**—nearly as bad as Game B alone ($0.3841$). Both steps lose: `A` yields `-0.01000`, `B` yields `-0.00348`.

### Pattern `ABB` (Constructive Resonance)
- **Before `A`:** $P(X \bmod 3 = 0, 1, 2) = [\mathbf{0.4429},\ 0.1743,\ 0.3827]$. Two consecutive plays of `B` pile probability mass onto state `0`.
- **Playing `A` from state `0`:** Because `A` always moves $\pm 1$, it **guarantees** kicking you *out* of state `0`.
- **Before the first `B`:** $P(X \bmod 3 = 0)$ plunges to **$0.2775$**, harvesting a massive **`+0.12926`** expected gain.
- **Before the second `B`:** $P(X \bmod 3 = 0)$ is still only **$0.3361$**, harvesting another **`+0.05303`** before returning probability mass to `0` just in time for `A` to kick it loose again.

---

## Connection to Physics

In a **flashing Brownian ratchet**, an asymmetric sawtooth potential (Game B) is periodically switched off so particles diffuse symmetrically (Game A). Turning the potential off for the wrong duration or phase can fail to produce net transport—just as `AB` feeds particles right back into the potential well—while tuning the switching period (`ABB`) extracts maximal directed current from pure noise and asymmetry.
