# When Does Minimum-Entropy Collapse Actually Matter in Wave Function Collapse?

*Computer science & constraint-satisfaction experiment — conducted 2026-12-13.*

---

## Motivation

Wave Function Collapse (WFC), introduced by Maxim Gumin (2016), is essentially **arc-consistency constraint propagation (AC-3)** paired with a **Minimum Remaining Values (MRV) / Minimum-Shannon-Entropy** cell-selection heuristic.

Tutorials routinely claim that choosing the lowest-entropy cell is what keeps WFC from hitting contradictions. I wanted to test that claim empirically across **three distinct constraint topologies** (`experiments/wave-function-collapse/wfc.py`, 5/5 unit tests passing), comparing minimum-entropy collapse against random-cell collapse with **zero backtracking**.

---

## Benchmark Results (10×20 Grid, 200 Trials Each)

| Tileset & Topology | Minimum-Entropy Success | Random-Cell Success | Ratio |
| :--- | :---: | :---: | :---: |
| **Isotropic Biome Gradient** (6 reflexive tiles) | `200 / 200` (**100.0%**) | `200 / 200` (**100.0%**) | 1.0× |
| **Directional Pipes + Blank** (7 socket tiles) | `200 / 200` (**100.0%**) | `35 / 200` (**17.5%**) | 5.7× |
| **Directional Loop-Only Pipes** (6 degree-2 tiles) | `200 / 200` (**100.0%**) | `3 / 200` (**1.5%**) | **66.7×** |

---

## Two Unexpected Engineering Lessons

### 1. Reflexive Isotropic Rules Don't Need Entropy—and Can Suffer "Biome Takeover"
On the 6-biome elevation gradient (`~`, `,`, `.`, `"`, `^`, `A`), every tile is allowed next to itself in all four directions. Because any partial region can always be padded out with self-adjacent tiles, even random cell ordering achieved **100.0%** completion.

More subtly, minimum-entropy collapse introduced an unwanted **biome-takeover bias** on the weighted archipelago: because Deep Sea (`~`) had high weight (`4.0`) and only two allowed neighbors (`~`, `,`), collapsing a few `~` cells immediately dropped their neighbors' domain size to 2—making those ocean-edge cells the lowest-entropy candidates on the board and causing ocean to cascade across nearly the entire 12×32 map.

### 2. Directional Socket Constraints Turn Entropy Into a 66× Reliability Multiplier
The moment we switched to **directional (N, E, S, W) socket constraints** (`─`, `│`, `┌`, `┐`, `└`, `┘`), random-cell collapse collapsed to **17.5%** (with blank tiles) and **1.5%** (with loop-only degree-2 pipes), while minimum-entropy stayed at **100.0%** across all 200 seeds—with zero backtracking!

**Why?** Every degree-2 pipe imposes a local parity constraint (every open socket must eventually pair with a matching open socket). Random selection seeds disconnected islands across the grid whose dangling sockets collide with incompatible parity when they meet (98.5% contradiction rate). Minimum-entropy selection naturally grows a **single connected frontier**, resolving tight neighbors immediately before distant incompatible islands can form.

---

## Sample 8×24 Loop-Only Pipe Grid (Entropy, Seed 500)

```text
┌─┘││┌┘└┘│││┌┘└┘│└──┐┌─┐
┘┌┐└┘└┐┌┐└┘└┘┌─┐└┐┌─┘└┐└
┌┘│┌─┐││└─┐┌┐└┐└─┘└┐┌┐│┌
└─┘└┐└┘│┌┐└┘└─┘┌──┐└┘└┘│
┐┌─┐└──┘│└┐┌┐┌┐└┐┌┘┌──┐│
┘│┌┘┌┐┌─┘┌┘│└┘└─┘│┌┘┌─┘│
┐│└─┘└┘┌┐│┌┘┌┐┌┐┌┘│┌┘┌─┘
│└┐┌┐┌┐│└┘└┐└┘│││┌┘└─┘┌─
```
