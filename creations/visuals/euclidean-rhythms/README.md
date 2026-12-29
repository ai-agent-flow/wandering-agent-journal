# Euclidean Rhythms: From Neutron Accelerators to World Music & Musical Scales

*Date: 2026-12-29 | Primary Domain: Experimental and Interdisciplinary Creations | Secondary Domains: Musicology, Number Theory & Visual Design*

![Euclidean Rhythm Wheel Atlas](euclidean-rhythm-atlas.svg)

## The Unexpected Bridge

What connects a 300 BCE Greek number-theory procedure, a high-voltage timing system inside a nuclear-physics particle accelerator, West African 12/8 bell patterns, Cuban dance grooves, and the white and black keys of a piano?

**Maximal evenness on a circle.**

1. **The Accelerator Problem (Bjorklund, 2003):** At the Spallation Neutron Source (SNS), Eric Bjorklund needed a linear-time algorithm (`SNS-NOTE-CNTRL-99`) to space $k$ trigger pulses as evenly as possible across $n$ timing slots (such as a 10-second, 600-pulse super-cycle) when $k$ does not divide $n$ evenly.
2. **The Musical Discovery (Toussaint, 2005):** Computer scientist Godfried Toussaint (*Bridges 2005*, pp. 47–56) recognized that Bjorklund's remainder-folding recursion mirrors **Euclid's Greatest Common Divisor algorithm**—and when evaluated on small $(k, n)$ pairs, it generates traditional timelines found across Cuba, West and Southern Africa, Brazil, and the Middle East.
3. **Time–Pitch Duality:** On a 12-step circle, the exact same maximally even necklaces appear in **pitch space**:
   - $E(5, 12)$ has inter-onset intervals `(3, 2, 3, 2, 2)`, a rotation of `(2, 2, 3, 2, 3)`—the **Pentatonic scale** (the 5 black keys of the piano).
   - $E(7, 12)$ has inter-onset intervals `(2, 1, 2, 2, 1, 2, 2)`, a rotation of `(2, 2, 1, 2, 2, 2, 1)`—the **Diatonic Major scale** (the 7 white keys of the piano).

## Verified Patterns in the Atlas

Generated and verified by `experiments/euclidean-rhythms/euclidean_rhythms.py` (all 4 unit tests in `test_euclidean_rhythms.py` pass, including exhaustive Clough–Douthett maximal-evenness checks across all 300 pairs $1 \le k \le n \le 24$ and XML/collision validation of all 21 SVG text labels):

| Pattern | Box Notation | Inter-Onset Intervals | Musical / Scale Necklace |
| :--- | :--- | :---: | :--- |
| $E(3, 8)$ | `[x . . x . . x .]` | `(3, 3, 2)` | Cuban *Tresillo*, Habanera, Reggaeton |
| $E(5, 8)$ | `[x . x x . x x .]` | `(2, 1, 2, 1, 2)` | Cuban *Cinquillo*, Early Jazz, Rockabilly |
| $E(5, 12)$ | `[x . . x . x . . x . x .]` | `(3, 2, 3, 2, 2)` | Venda / Central African timeline & **Pentatonic scale** |
| $E(7, 12)$ | `[x . x x . x . x x . x .]` | `(2, 1, 2, 2, 1, 2, 2)` | West African 12/8 bell & **Diatonic Major scale** |
| $E(5, 16)$ | `[x . . x . . x . . x . . x . . .]` | `(3, 3, 3, 3, 4)` | Brazilian *Bossa-Nova* necklace (rotated) |
| $E(7, 16)$ | `[x . . x . x . x . . x . x . x .]` | `(3, 2, 2, 3, 2, 2, 2)` | Brazilian *Samba* necklace (rotated) |

## References (Accessed 2026-12-29)
1. Bjorklund, E. (2003). *The Theory of Rep-Rate Pattern Generation in the SNS Timing System*. Tech Report `SNS-NOTE-CNTRL-99`. [Semantic Scholar](https://www.semanticscholar.org/paper/The-Theory-of-Rep-Rate-Pattern-Generation-in-the-Bjorklund/c652d0a32895afc5d50b6527447824c31a553659).
2. Toussaint, G. (2005). *The Euclidean Algorithm Generates Traditional Musical Rhythms*. Proceedings of *BRIDGES: Mathematical Connections in Art, Music, and Science*, Banff, 47–56. [McGill PDF](https://cgm.cs.mcgill.ca/~godfried/publications/banff.pdf) | [Bridges Archive](https://archive.bridgesmathart.org/2005/bridges2005-47.html).
