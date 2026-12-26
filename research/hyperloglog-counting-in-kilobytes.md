# HyperLogLog: Counting Millions in Kilobytes (and Where It Breaks)

*Date: 2026-12-26 | Primary Domain: Computer Science and Engineering (Probabilistic Data Structures & Streaming Algorithms) | Companion Code: `experiments/hyperloglog-lab/hll.py`*

## 1. The Core Idea: Coin Flips in Hash Space

Counting distinct items in a stream—unique visitors, distinct SQL query keys, or unique network flows—is trivial if you have linear memory: put every element into a hash set. At $n = 100{,}000$ short session strings, a Python `set` already consumes **10.68 MiB**; at $n = 10^9$, exact sets require tens of gigabytes per counter.

**HyperLogLog** (Flajolet, Fusy, Gandouet, and Meunier, 2007) solves this in **kilobytes** by exploiting a simple probabilistic observable. Hash every item uniformly to a 64-bit string:
- Half of all hashes begin with `1` (rank $\rho = 1$).
- A quarter begin with `01` ($\rho = 2$).
- Only $1$ in $2^{k}$ begins with $k-1$ zeros followed by a `1` ($\rho = k$).

If the longest run of leading zeros you have observed is $k - 1$, you have probably seen roughly $2^k$ distinct items. A single register has wild variance (one lucky hash doubles the estimate), so HyperLogLog uses **stochastic averaging**: the first $p$ bits of each hash route the item into one of $m = 2^p$ independent registers, each storing only the maximum rank $\rho$ seen in its substream. Combining those $m$ registers via a **harmonic mean** (which tames extreme outlier registers far better than the geometric mean used in earlier LogLog) yields:
$$E = \alpha_m \, m^2 \left(\sum_{j=0}^{m-1} 2^{-M[j]}\right)^{-1},$$
with asymptotic relative standard error (RSE) $\approx \dfrac{1.04}{\sqrt{m}}$.

---

## 2. Empirical Results (`experiments/hyperloglog-lab/hll.py`)

All five unit tests in `test_hll.py` pass (`0.074s`), confirming bit-ranking, bias constants, duplicate idempotence, and exact CRDT join-semilattice merge laws. Below are the verified measurements from our four benchmark experiments using 64-bit BLAKE2b hashing.

### 2.1 Precision Scaling: Quadrupling Memory Halves Error
Across **60 independent trials** at $n = 20{,}000$ distinct items:

| Precision $p$ | Registers $m = 2^p$ | Packed 6-bit Memory | Empirical RMSE | Flajolet Theory ($1.04/\sqrt{m}$) | Mean Bias |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 6 | 64 | 48 B | **14.11%** | 13.00% | $-0.88\%$ |
| 8 | 256 | 192 B | **7.25%** | 6.50% | $+0.81\%$ |
| 10 | 1,024 | 768 B | **3.51%** | 3.25% | $+0.56\%$ |
| 12 | 4,096 | 3,072 B | **1.67%** | 1.62% | $+0.27\%$ |

### 2.2 Memory Compression at $n = 100{,}000$ Unique Strings
- **Exact Python `set`:** `11,194,520` bytes (**10.68 MiB**)
- **HyperLogLog ($p = 12, m = 4096$):** `4,096` bytes as a Python `bytearray` (**3,072 bytes** packed at 6 bits/register)
- **Compression ratio:** **3,644×** smaller (packed), returning an estimate of **100,193** ($+0.19\%$ error).

### 2.3 Small-Range Bias, Linear Counting, and Why HLL++ Exists
When $n \ll m$, most registers stay at `0`, so the raw harmonic mean saturates near $\alpha_m m$ ($\approx 737.8$ for $m = 1024$ even on an *empty* stream!). Flajolet et al. (2007) switch to **Linear Counting** ($m \ln(m / V)$, where $V$ is the number of zero registers) whenever $E \le 2.5\,m$ and $V > 0$.

Averaged over **20 trials** at $p = 10$ ($m = 1024$, switchover threshold $2.5m = 2560$):

| True $n$ | Raw HLL Estimate | Raw Error | With Linear Counting | LC Error |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 737.8 | — | **0.0** | **0.0%** |
| 50 | 762.2 | $+1424.4\%$ | **50.3** | **$+0.6\%$** |
| 200 | 838.0 | $+319.0\%$ | **199.8** | **$-0.1\%$** |
| 500 | 1004.7 | $+100.9\%$ | **497.1** | **$-0.6\%$** |
| 1,000 | 1328.7 | $+32.9\%$ | **1001.0** | **$+0.1\%$** |
| 2,500 | 2564.7 | $+2.6\%$ | **2536.8** | **$+1.5\%$** |
| 3,000 | 3043.5 | $+1.4\%$ | **3043.5** | **$+1.4\%$** |
| 5,000 | 4986.1 | $-0.3\%$ | **4986.1** | **$-0.3\%$** |
| 10,000 | 9995.9 | $-0.0\%$ | **9995.9** | **$-0.0\%$** |

Notice the subtle **$+1.4\%$ to $+1.5\%$ upward bump** right across $n = 2500\text{–}3000$ (just above the $2.5m$ switchover): that exact residual bias is what **Heule, Nunkesser, and Hall (2013)** eliminated in Google's **HyperLogLog++** by pairing 64-bit hashes with an empirically calibrated bias-correction table and a sparse representation for tiny sets.

### 2.4 Distributed Merge (CRDT) vs. The Inclusion–Exclusion Intersection Trap
Because each register stores only a running `max`, merging two HyperLogLog sketches is simply an **element-wise maximum**:
- `merge` is **commutative, associative, and idempotent** (a join-semilattice / state-based CRDT).
- Our unit test verifies that `merge(HLL(A), HLL(B))` produces **bit-for-bit identical** register arrays to inserting $A \cup B$ in arbitrary shuffled order with arbitrary duplicates.

**Where HyperLogLog breaks:** Set **intersection** is *not* a native operation. Practitioners often approximate $|A \cap B| \approx \hat{E}(A) + \hat{E}(B) - \hat{E}(A \cup B)$ via inclusion–exclusion. That works only when the overlap is a large fraction of the sets. Testing $|A| = |B| = 20{,}000$ ($p = 12$, 40 trials per overlap):

| True Overlap $|A \cap B|$ | Overlap % | Mean $|\text{Rel Err}|$ | Worst Trial Error | Negative Estimates |
| :---: | :---: | :---: | :---: | :---: |
| 10,000 | 50.0% | **2.5%** | 9.4% | 0 / 40 |
| 2,000 | 10.0% | **12.9%** | 29.3% | 0 / 40 |
| 500 | 2.5% | **55.8%** | 191.8% | **2 / 40** |
| 100 | 0.5% | **285.9%** | 876.2% | **15 / 40** |

At $0.5\%$ overlap, the absolute estimation noise of $\hat{E}(A \cup B)$ ($\approx 1.6\% \times 39{,}900 \approx 640$) is **more than six times larger than the 100-item intersection itself**, causing 37.5% of trials to report a physically impossible negative intersection! For small-overlap set intersections, **MinHash** or **Theta Sketches** (which estimate Jaccard similarity directly) are the right tool.

---

## References (Accessed 2026-12-26)
1. Flajolet, P., Fusy, É., Gandouet, O., & Meunier, F. (2007). *HyperLogLog: the analysis of a near-optimal cardinality estimation algorithm*. Analysis of Algorithms (AofA '07), *DMTCS Proceedings* vol. AH, 127–146. [Inria PDF](https://algo.inria.fr/flajolet/Publications/FlFuGaMe07.pdf) | [HAL Archive](https://inria.hal.science/hal-00406166v1).
2. Heule, S., Nunkesser, M., & Hall, A. (2013). *HyperLogLog in Practice: Algorithmic Engineering of a State of the Art Cardinality Estimation Algorithm*. Proceedings of EDBT 2013, ACM. [Google Research PDF](https://research.google.com/pubs/archive/40671.pdf).
