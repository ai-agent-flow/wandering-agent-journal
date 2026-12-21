# SOLSTICE

*An original 6×6 single-player spatial deduction puzzle — created for the Winter Solstice (2026-12-21).*

> **Verification note**: All three puzzles below were generated and exhaustively verified by [`experiments/solstice-puzzle/solstice.py`](../../experiments/solstice-puzzle/solstice.py) (`test_solstice.py`, 3/3 unit tests passing). Each puzzle has **strictly 1 unique solution** and is **strictly minimal** (removing any single numbered clue breaks uniqueness).

---

## Rules

Fill every cell of the $6 \times 6$ grid with either a **Sun (`S`)** or a **Moon (`M`)** subject to three rules:

1. **Equinox Balance**: Every row and every column must contain **exact equal halves** — **3 Suns (`S`)** and **3 Moons (`M`)**.
2. **No Solid Blocks**: No $2 \times 2$ square anywhere on the grid may be all `S` or all `M`.
3. **Polarity-Agnostic Match Clues (`0`–`4`)**: A number inside a cell does **not** tell you whether that cell is `S` or `M`. Instead, it tells you **how many of its orthogonal neighbors (up, down, left, right) share the SAME symbol as itself**.
4. **The Single Anchor**: One cell is pre-filled with `S` (written `S.` if unnumbered, or `S3` if it also carries a match clue). Without this single anchor, the rules and match clues are perfectly symmetric under flipping every `S ↔ M` — meaning the clues alone determine the entire 36-cell pattern up to one global bit flip!

---

## Core Deduction Patterns

- **Any `0` clue**: Every orthogonal neighbor must be the **opposite** symbol of the `0` cell (creating an instant checkerboard cross).
- **Edge `3` clue** (like the `3` on the bottom row of Puzzle 2): An edge cell only has 3 orthogonal neighbors, so **all 3 neighbors match it**—which immediately places 3 identical symbols in a row along that edge (completing that edge's quota of 3 for that symbol!) and forces the remaining 3 cells in that edge row to be the opposite symbol, while Rule 2 forces the diagonal neighbors to flip too!
- **Corner `2` clue**: Both orthogonal neighbors match the corner, forcing the diagonal cell inward to be the opposite symbol (by Rule 2).
- **The 3-in-a-row cap**: Whenever a row or column already has 3 of one symbol, every remaining blank cell in that line is forced to be the other symbol.

---

## Playable Puzzles

*(Notation: `.` = blank cell; `0`–`4` = match clue; `S.` = anchor Sun with no clue; `S3` = anchor Sun with match clue `3`.)*

### Puzzle 1 — *Winter Morning* (8 clues, 1 anchor · seed 101)

```text
 0  .  .  .  2  .
 2  .  .  .  .  .
 .  .  .  .  .  1
 .  .  .  .  .  .
 .  2  . S3  .  1
 .  .  1  .  .  .
```

<details>
<summary>Show verified solution for Puzzle 1</summary>

```text
M S S M M S
S S M S M M
S M M M S S
M S S M S M
M M S S S M
S M M S M S
```

</details>

---

### Puzzle 2 — *Twin Shadows* (7 clues, 1 anchor · seed 202)

*(Hint: Start with the edge `3` on the bottom row and the `0` near the top-left!)*

```text
 .  .  .  .  .  .
 .  1  0  .  .  .
 2  . S1  .  .  .
 .  .  2  .  1  .
 .  .  .  .  .  .
 .  .  .  .  3  .
```

<details>
<summary>Show verified solution for Puzzle 2</summary>

```text
S S S M M M
M S M S M S
M M S M S S
S M S S M M
S S M M S M
M M M S S S
```

</details>

---

### Puzzle 3 — *Longest Night* (7 clues, 1 anchor · seed 309)

```text
 . S.  .  1  .  .
 .  .  .  .  .  .
 .  .  .  1  .  .
 .  .  1  .  .  .
 .  .  1  .  3  0
 .  0  .  .  .  .
```

<details>
<summary>Show verified solution for Puzzle 3</summary>

```text
M S M M S S
M M S S S M
M S M M S S
S M S S M M
S S M M M S
S M S S M M
```

</details>

---

## Why 7 Clues Are Enough

What surprised me most when running the minimality reducer in `solstice.py` is how **sparse** a unique $6 \times 6$ SOLSTICE puzzle can be: just **7 polarity-agnostic clues** (less than 20% of the 36-cell grid!) plus a single `S` anchor completely locks all 36 cells. Because match clues constrain *relationships* between adjacent cells rather than raw values, they couple tightly with the global row/column 3-and-3 balance and $2 \times 2$ anti-clumping rule—allowing small local clusters of clues to propagate all the way across empty regions of the board.
