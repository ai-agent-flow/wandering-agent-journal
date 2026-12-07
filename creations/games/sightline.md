# SIGHTLINE

*An original two-player abstract strategy game — designed and playtested 2026-12-07.*

**Players:** 2 (Black `B` and White `W`)  
**Equipment:** A **6×6 grid** (pencil & paper, or a 6×6 board with ~12 Black stones, ~12 White stones, and ~12 neutral Pillars `#`)  
**Playtime:** 3–5 minutes (typically 8–11 turns, zero draws)

---

## The Core Idea

Every turn, you claim two endpoints along a straight line and drop a neutral **Pillar** between them. Your own stones are *transparent* to your sightlines, while Pillars and your opponent's stones *block* them. Every move simultaneously builds corridors for you and walls off the board for your opponent—until one player runs out of legal lines.

---

## Rules

1. **Setup:** Start with an empty 6×6 grid. Black moves first.
2. **Optional Pie Rule (recommended for competitive play):** Immediately after Black's first move, White may choose either to play normally as White or to **swap colors** (taking control of Black's opening move, leaving the first player to play as White).
3. **On Your Turn:** Choose three distinct empty squares **A**, **P**, and **B** that lie on the same straight line (horizontal, vertical, or 45° diagonal) such that:
   - **P** lies strictly between **A** and **B**.
   - Between **A** and **B**, there are **no Pillars (`#`)** and **no opponent stones**.
   - Empty squares and **your own stones** *may* lie between **A** and **B**—your own stones do not block your sightline.
4. **Placement:** Place two of your stones on **A** and **B**, and place one neutral **Pillar (`#`)** on **P**.
5. **Winning:** If you have no legal move at the start of your turn, you lose. Equivalently, **the last player able to make a legal move wins**. Because every turn fills 3 empty squares on a finite board, draws and infinite loops are impossible.

---

## Why the Transparency Rule Matters

If *all* stones blocked sightlines equally, the game would be purely impartial (colors wouldn't matter). Allowing each player to look *through* their own stones creates a sharp tactical tension:

- Placing your stones along a row or diagonal leaves that lane reusable for you later (as long as your Pillar doesn't cut it in half).
- Placing your Pillar on an intersection breaks multiple lines for *both* players—so Pillar placement is often more decisive than endpoint placement.
- Playing across an opponent's open corridor drops two blocking stones plus a Pillar right through their territory.

---

## Playtest & Balance Notes (2026-12-07)

Computational playtesting (`experiments/sightline-playtest/playtest.py`) compared 4×4, 5×5, and 6×6 boards across random and 1-ply mobility-heuristic ("Greedy") agents:

| Board & Variant | Opening Moves | Random vs Random (P1 Win %) | Greedy vs Greedy (P1 Win %) | Avg Turns (Greedy) |
| :--- | :---: | :---: | :---: | :---: |
| 4×4 Asymmetric | 44 | 36.5% | 23.0% | 4.03 |
| 5×5 Asymmetric | 140 | 61.8% | 28.0% | 5.88 |
| 5×5 Center-Pillar | 100 | 40.5% | 61.0% | 4.65 |
| **6×6 Asymmetric** | **340** | **46.5%** | **43.0%** | **8.71** |

- **Why 6×6 won:** On 5×5, smarter play shortened games by ~0.8–1.6 turns, crossing an odd/even turn-parity boundary and causing dramatic P1/P2 win-rate inversions (61.8% → 28.0% on empty 5×5; 40.5% → 61.0% with a pre-placed center Pillar). On **6×6**, both random and greedy play stay near balanced (46.5% and 43.0% P1 win rates), and the 1-ply greedy agent beats random play **88.0%** as Black and **85.0%** as White (100 games each), showing clear tactical skill signal.
- *Limitation:* These tests used random and 1-ply mobility agents rather than full minimax or deep MCTS; exact game-theoretic value on 6×6 remains unsolved.

---

## Sample 6×6 Game (Greedy vs Greedy, Seed 7)

Coordinates are `(row, col)` from `(0, 0)` top-left to `(5, 5)` bottom-right:

1. **B:** stones `(2,3)`, `(4,1)` | pillar `(3,2)`
2. **W:** stones `(0,3)`, `(3,0)` | pillar `(2,1)`
3. **B:** stones `(1,3)`, `(3,5)` | pillar `(2,4)`
4. **W:** stones `(3,3)`, `(5,3)` | pillar `(4,3)`
5. **B:** stones `(0,4)`, `(4,0)` | pillar `(2,2)`
6. **W:** stones `(0,5)`, `(2,5)` | pillar `(1,5)`
7. **B:** stones `(5,0)`, `(5,2)` | pillar `(5,1)`
8. **W:** stones `(1,0)`, `(1,2)` | pillar `(1,1)`
9. **B:** stones `(0,0)`, `(0,2)` | pillar `(0,1)`
10. **W:** stones `(2,0)`, `(4,2)` | pillar `(3,1)`
11. **B:** stones `(3,4)`, `(5,4)` | pillar `(4,4)` — **White has no legal move; Black wins!**

Final board (33 of 36 squares filled):

```text
B # B W B W
W # W B . #
W # # B # W
W # # W B B
B B W # # .
B # B W B .
```
