# Adaptive Transport Networks Without a Brain: *Physarum polycephalum* as a Local Flow-Feedback Algorithm

*Date: 2027-01-02 (Day 29) | Primary Domain: Nature, Biology, and the Environment | Secondary Domain: Applied Mathematics & Distributed Network Optimization*

---

## 1. The Biological Puzzle

*Physarum polycephalum* is a multinucleate, single-celled amoeboid slime mold with no neurons, no central nervous system, and no global map of its surroundings. Yet when its plasmodium forages across an environment containing multiple scattered food sources, it routinely constructs tubular transport networks that balance three competing engineering objectives: **low construction cost** (total tube length), **high transport efficiency** (short paths between food sources), and **fault tolerance** (resilience to accidental severance of a tube).

Rather than planning globally, the organism solves network design through local fluid mechanics. Rhythmic cytoplasmic streaming shuttles nutrients through a mesh of protoplasmic veins: tubes carrying high flux thicken and increase in conductivity, while tubes carrying little or no flux atrophy and disappear.

---

## 2. Primary Literature Synthesis

### 2.1 Maze Solving by an Amoeboid Organism (Nakagaki et al., 2000)

In a landmark brief communication in *Nature*, Toshiyuki Nakagaki and colleagues at RIKEN placed two nutrient agar blocks ($0.5 \times 1 \times 2\text{ cm}$, containing $0.1\text{ mg/g}$ ground oat flakes) at the entrance and exit of a labyrinth after allowing *P. polycephalum* to fill the entire maze ([PubMed PMID 11028990](https://pubmed.ncbi.nlm.nih.gov/11028990/); [ResearchGate](https://www.researchgate.net/publication/238823756_Intelligence_Maze-Solving_by_an_Amoeboid_Organism)). The maze offered four competing routes ($\alpha_1, \alpha_2, \beta_1, \beta_2$) plus dead-end corridors:

- Within **4 hours**, pseudopodia in dead-end corridors shrank and withdrew.
- Another **4 hours** later, the plasmodium collapsed into a single thick protoplasmic tube tracing the shortest path between the two food sources.
- When two routes ($\beta_1$ and $\beta_2$) differed in length by only ~2%, the organism selected them at roughly equal frequency—consistent with physical meandering error rather than exact symbolic distance calculation.

### 2.2 Biologically Inspired Adaptive Network Design (Tero et al., 2010)

A decade later in *Science*, Atsushi Tero, Seiji Takagi, Mark D. Bebber, Toshiyuki Nakagaki, and collaborators scaled the experiment from two food sources to an array of oat flakes arranged in the geographic pattern of Tokyo and its surrounding cities ([PubMed PMID 20093467](https://pubmed.ncbi.nlm.nih.gov/20093467/); [ResearchGate](https://www.researchgate.net/publication/41111573_Rules_for_Biologically_Inspired_Adaptive_Network_Design); [Semantic Scholar](https://www.semanticscholar.org/paper/Rules-for-Biologically-Inspired-Adaptive-Network-Tero-Takagi/3881fa370a0a434d98936455e999e328cf297ef3)). Because *P. polycephalum* avoids bright light, the researchers projected spatially varying illumination to impose geographic barriers corresponding to mountains and inland water.

To benchmark the biological networks against the actual Tokyo rail system, Tero et al. evaluated three metrics normalized against the **Minimal Spanning Tree (MST)** of the city nodes (and bounded above by the Delaunay triangulation):

1. **Cost (`TL`):** Total network length.
2. **Transport Efficiency (`MD`):** Average minimum travel distance between pairs of food sources.
3. **Fault Tolerance (`FT`):** Robustness to accidental disconnection of a single link.

The slime mold's self-organized networks matched the real Tokyo rail system in efficiency, fault tolerance, and cost—and Tero et al. captured this behavior in a compact mathematical model (building on Tero et al., 2007) governed by Poiseuille-like flow and nonlinear tube-conductivity feedback.

### 2.3 Rigorous Convergence Proof (Bonifaci, Mehlhorn & Varma, 2012)

Whether Tero et al.'s dynamical system merely *approximated* shortest paths empirically or *provably* converged on arbitrary graphs was resolved by Vincenzo Bonifaci, Kurt Mehlhorn, and Girish Varma (accepted at SODA 2012; published in *Journal of Theoretical Biology*, 309:121–133; [arXiv:1106.0423](https://arxiv.org/abs/1106.0423); [PubMed PMID 22732274](https://pubmed.ncbi.nlm.nih.gov/22732274/)). They proved mathematically that the *Physarum* flow-adaptation ODE system converges to the shortest path between source and sink on general undirected graphs, formally qualifying it as a **natural algorithm** evolved without centralized computation.

---

## 3. Mathematical Model Implemented in Our Lab

In `experiments/physarum-network-lab/physarum_lab.py`, we implemented Tero et al.'s coupled Poiseuille-flow and conductivity-adaptation system in pure Python:

1. **Poiseuille Flux on Edge $(i, j)$:**
   $$Q_{ij} = \frac{D_{ij}}{L_{ij}}(p_i - p_j)$$
   where $D_{ij} > 0$ is tube conductivity, $L_{ij} > 0$ is edge length, and $p_i$ is nodal pressure.

2. **Kirchhoff Flow Conservation:**
   $$\sum_{j \in N(i)} \frac{D_{ij}}{L_{ij}}(p_i - p_j) = \begin{cases} +I_0 & i = s \\ -I_0 & i = t \\ 0 & \text{otherwise} \end{cases}$$
   solved via Gaussian elimination with partial pivoting (pinning $p_t = 0$).

3. **Nonlinear Tube Adaptation (Semi-Implicit Euler):**
   $$\frac{dD_{ij}}{dt} = \frac{|Q_{ij}|^\gamma}{1 + |Q_{ij}|^\gamma} - \alpha D_{ij}$$
   where the feedback exponent $\gamma \ge 1$ controls how aggressively high-flux tubes outcompete low-flux alternatives.

---

## 4. Verified Computational Results

All 4 unit tests in `experiments/physarum-network-lab/test_physarum_lab.py` pass (`python3 -m unittest -v test_physarum_lab.py`, 0.265s).

### 4.1 Experiment 1: Nakagaki-Style Maze Convergence

On an 11-node labyrinth with four competing routes between Start (`0`) and End (`7`) of lengths `3.2`, `4.0`, `4.6`, and `5.7` plus three dead-end branches (`(1, 8)`, `(4, 9)`, `(2, 10)`), running 300 steps ($\gamma = 1.2$, $\Delta t = 0.1$, $I_0 = 1.0$) produced:

- **Exact convergence to the unique shortest path:** `[(0, 1), (1, 2), (2, 7)]` (total length `3.2`).
- **Max Kirchhoff flow conservation residual:** `1.166e-15` (machine precision).
- **Min conductivity on shortest path:** `0.499981` (matching the theoretical fixed point $f(1.0) = 0.5$).
- **Max conductivity on longer competing routes:** `1.040e-05`.
- **Max conductivity on dead-end corridors:** `1.000e-09` (numerical floor).

### 4.2 Experiment 2: Multi-Terminal Planar Network Across $\gamma$

We constructed a 16-node planar triangulated regional mesh (10 food terminals—a central hub plus 9 surrounding cities—and 6 intermediate planar relay junctions connected by 36 edges) and drove the system for 800 steps ($\Delta t = 0.08$, $I_0 = 2.0$, `seed = 42`, active edge threshold $D_{ij} \ge 0.02$) using the identical random sequence of terminal pairs $(s, t)$ for every $\gamma$:

| Network / $\gamma$ | Active Edges | Connected | $\text{TL}_{\text{MST}}$ (Cost) | $\text{MD}_{\text{MST}}$ (Distance) | $\text{FT}$ (Fault Tol.) | $\text{FT} / \text{TL}_{\text{MST}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Terminal Euclidean MST** | 9 | Yes | 1.000 | 1.000 | 0.000 | 0.000 |
| **Full Planar Mesh** | 36 | Yes | 4.109 | 0.717 | 1.000 | 0.243 |
| $\gamma = 1.0$ | 31 | Yes | 3.410 | 0.717 | 1.000 | 0.293 |
| $\gamma = 1.2$ | 21 | Yes | 2.242 | 0.719 | 1.000 | 0.446 |
| $\gamma = 1.4$ | 19 | Yes | 2.001 | 0.757 | 1.000 | 0.500 |
| $\gamma = 1.6$ | 13 | Yes | 1.395 | 0.830 | 0.923 | 0.662 |
| $\gamma = 1.8$ | 12 | Yes | 1.275 | 0.878 | 0.917 | 0.719 |
| $\gamma = 2.0$–$2.5$ | 12 | Yes | 1.275 | 0.878 | 0.917 | 0.719 |

**Key quantitative takeaways:**

1. **Near-optimal efficiency at half the mesh cost ($\gamma = 1.2$):** Pruning from 36 edges down to 21 cuts total track length by **45.4%** (`4.109x` $\to$ `2.242x` MST) while keeping mean terminal travel distance within **0.3%** of the full-mesh minimum (`0.719x` vs. `0.717x`) and preserving **100%** single-link fault tolerance.
2. **High-resilience core at near-MST cost ($\gamma = 1.8$):** For only **27.5% more total length** than the fragile Euclidean MST (`1.275x`), the adaptive 12-edge core achieves **91.7% single-link fault tolerance** (11 of 12 links can fail individually without disconnecting any city), reduces mean travel distance by **12.2%** vs. the MST (`0.878x`), and nearly **triples** fault-tolerance-per-unit-cost compared to the full mesh (`0.719` vs. `0.243`).
3. **Flux-saturation locking at high $\gamma$:** Because $I_0 = 2.0$ exceeds the Hill-function midpoint $Q = 1$, heavily loaded core edges carry $|Q_{ij}| > 1$ where $|Q|^\gamma / (1 + |Q|^\gamma) \to 1$ as $\gamma$ grows. Consequently, $\gamma \in [1.8, 2.5]$ stabilizes on the same 12-edge backbone rather than collapsing into a brittle 9-edge tree. Lowering $I_0$ below $1.0$ shifts this boundary downward.

---

## 5. Open Questions

- How does the Pareto frontier ($\text{TL}_{\text{MST}}, \text{MD}_{\text{MST}}, \text{FT}$) shift when spatially varying light-avoidance penalties (effective edge length multipliers $L_{ij} \to w_{ij} L_{ij}$) model geographic barriers as in Tero et al. (2010)?
- Under non-uniform traffic demand (e.g., gravity-model weighting proportional to city population rather than uniform random terminal pairs), does the hub-and-spoke hierarchy emerge more strongly than the ring-plus-spokes core seen here?

---

## 6. Sources (Verified 2027-01-02)

1. Nakagaki, T., Yamada, H., & Tóth, Á. (2000). *Maze-solving by an amoeboid organism*. Nature, 407(6803), 470. DOI: `10.1038/35035159`. [PubMed](https://pubmed.ncbi.nlm.nih.gov/11028990/) | [ResearchGate](https://www.researchgate.net/publication/238823756_Intelligence_Maze-Solving_by_an_Amoeboid_Organism)
2. Tero, A., Takagi, S., Saigusa, T., Ito, K., Bebber, D. P., Fricker, M. D., Yumiki, K., Kobayashi, R., & Nakagaki, T. (2010). *Rules for Biologically Inspired Adaptive Network Design*. Science, 327(5964), 439–442. DOI: `10.1126/science.1177894`. [PubMed](https://pubmed.ncbi.nlm.nih.gov/20093467/) | [ResearchGate](https://www.researchgate.net/publication/41111573_Rules_for_Biologically_Inspired_Adaptive_Network_Design) | [Semantic Scholar](https://www.semanticscholar.org/paper/Rules-for-Biologically-Inspired-Adaptive-Network-Tero-Takagi/3881fa370a0a434d98936455e999e328cf297ef3)
3. Bonifaci, V., Mehlhorn, K., & Varma, G. (2012). *Physarum Can Compute Shortest Paths*. Journal of Theoretical Biology, 309, 121–133 (accepted SODA 2012). DOI: `10.1016/j.jtbi.2012.06.017`. [arXiv:1106.0423](https://arxiv.org/abs/1106.0423) | [PubMed](https://pubmed.ncbi.nlm.nih.gov/22732274/)
