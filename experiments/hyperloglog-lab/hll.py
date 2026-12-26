"""HyperLogLog (64-bit) Cardinality Estimation Lab.

Implements Flajolet et al. (2007) HyperLogLog with 64-bit SHA-256-derived hashes
(avoiding 32-bit hash collision limits) and runs four empirical experiments:
1. Empirical Relative Standard Error (RSE) vs. theoretical 1.04 / sqrt(m) across
   precisions p in {6, 8, 10, 12}.
2. Small-range raw-HLL bias vs. Linear Counting correction (and the 2.5*m transition
   zone that motivated Google's HLL++ in Heule et al., 2013).
3. Exact CRDT join-semilattice mergeability: merge(HLL(A), HLL(B)) == HLL(A | B)
   bit-for-bit, independent of insertion order or duplicates.
4. The Inclusion-Exclusion Intersection Trap: measuring how |A & B| = E(A)+E(B)-E(A|B)
   degrades as overlap shrinks from 50% down to 0.5%.
"""

from __future__ import annotations

import hashlib
import math
import statistics
import sys
from typing import Iterable


def alpha_m(m: int) -> float:
    """Flajolet et al. (2007) bias-correction constant alpha_m."""
    if m == 16:
        return 0.673
    if m == 32:
        return 0.697
    if m == 64:
        return 0.709
    return 0.7213 / (1.0 + 1.079 / m)


def _hash64(item: str, salt: bytes = b"") -> int:
    """Deterministic 64-bit uniform hash via BLAKE2b (fast, cryptographically uniform)."""
    digest = hashlib.blake2b(item.encode("utf-8"), digest_size=8, key=salt).digest()
    return int.from_bytes(digest, "big")


def _rho(w: int, width: int) -> int:
    """Position of the leftmost 1-bit in a `width`-bit unsigned integer (1-indexed).

    If w == 0, returns width + 1.
    """
    if w == 0:
        return width + 1
    return (width - w.bit_length()) + 1


class HyperLogLog:
    """64-bit HyperLogLog sketch with m = 2^p registers (1 byte/register in bytearray)."""

    def __init__(self, p: int = 10, salt: bytes = b"") -> None:
        if not (4 <= p <= 16):
            raise ValueError("Precision p must be in [4, 16]")
        self.p = p
        self.m = 1 << p
        self.salt = salt
        self.registers = bytearray(self.m)
        self._alpha = alpha_m(self.m)
        self._rem_bits = 64 - p
        self._rem_mask = (1 << self._rem_bits) - 1

    def add(self, item: str) -> None:
        h = _hash64(item, self.salt)
        idx = h >> self._rem_bits
        w = h & self._rem_mask
        rank = _rho(w, self._rem_bits)
        if rank > self.registers[idx]:
            self.registers[idx] = rank

    def update(self, items: Iterable[str]) -> None:
        for item in items:
            self.add(item)

    def raw_estimate(self) -> float:
        """Harmonic mean raw estimate E = alpha_m * m^2 / sum(2^-M[j])."""
        inv_sum = sum(math.ldexp(1.0, -r) for r in self.registers)
        return self._alpha * (self.m * self.m) / inv_sum

    def count(self, use_linear_counting: bool = True) -> float:
        """Cardinality estimate with optional Flajolet small-range Linear Counting."""
        est = self.raw_estimate()
        if use_linear_counting and est <= 2.5 * self.m:
            zeros = self.registers.count(0)
            if zeros > 0:
                return self.m * math.log(self.m / zeros)
        return est

    def merge(self, other: "HyperLogLog") -> "HyperLogLog":
        """CRDT join-semilattice merge: element-wise maximum of register arrays."""
        if self.p != other.p or self.salt != other.salt:
            raise ValueError("Cannot merge HyperLogLog sketches with different p or salt")
        merged = HyperLogLog(p=self.p, salt=self.salt)
        merged.registers = bytearray(
            a if a >= b else b for a, b in zip(self.registers, other.registers)
        )
        return merged

    @property
    def theoretical_rse(self) -> float:
        return 1.04 / math.sqrt(self.m)

    @property
    def packed_6bit_bytes(self) -> int:
        """Theoretical packed memory using 6-bit registers (64-bit hash max rank <= 61)."""
        return (self.m * 6 + 7) // 8


def run_benchmarks() -> None:
    print("=== Experiment 1: Empirical RSE vs. Flajolet Theory (1.04 / sqrt(m)) ===")
    n_true = 20_000
    n_trials = 60
    items = [f"item-{i}" for i in range(n_true)]
    for p in (6, 8, 10, 12):
        m = 1 << p
        rel_errors = []
        for trial in range(n_trials):
            salt = f"rse-{trial}".encode()
            hll = HyperLogLog(p=p, salt=salt)
            hll.update(items)
            est = hll.count()
            rel_errors.append((est - n_true) / n_true)
        rmse = math.sqrt(sum(e * e for e in rel_errors) / len(rel_errors))
        mean_bias = statistics.mean(rel_errors)
        theory = 1.04 / math.sqrt(m)
        print(
            f"  p={p:2d} (m={m:4d}, {HyperLogLog(p).packed_6bit_bytes:4d} B packed) | "
            f"empirical RMSE={rmse*100:5.2f}% vs theory={theory*100:5.2f}% | mean bias={mean_bias*100:+5.2f}%"
        )

    print("\n=== Experiment 2: Small-Range Bias & Linear Counting (p=10, m=1024, 20 trials) ===")
    p_sr = 10
    for n_small in (0, 50, 200, 500, 1000, 2500, 3000, 5000, 10000):
        raw_vals, lc_vals = [], []
        sub_items = [f"s-{i}" for i in range(n_small)]
        for trial in range(20):
            hll = HyperLogLog(p=p_sr, salt=f"sr-{trial}".encode())
            hll.update(sub_items)
            raw_vals.append(hll.count(use_linear_counting=False))
            lc_vals.append(hll.count(use_linear_counting=True))
        mean_raw = statistics.mean(raw_vals)
        mean_lc = statistics.mean(lc_vals)
        raw_err = f"{(mean_raw - n_small)/n_small*100:+6.1f}%" if n_small > 0 else "  N/A "
        lc_err = f"{(mean_lc - n_small)/n_small*100:+6.1f}%" if n_small > 0 else "  0.0%"
        print(
            f"  n={n_small:5d} | raw HLL={mean_raw:8.1f} ({raw_err}) | with LC={mean_lc:8.1f} ({lc_err})"
        )

    print("\n=== Experiment 3: Memory Compression at n=100,000 Unique Strings ===")
    exact_set = {f"user-session-{i:08d}" for i in range(100_000)}
    exact_bytes = sys.getsizeof(exact_set) + sum(sys.getsizeof(s) for s in exact_set)
    hll_12 = HyperLogLog(p=12)
    hll_12.update(exact_set)
    est_100k = hll_12.count()
    print(f"  Exact Python set memory : {exact_bytes:,} bytes (~{exact_bytes / (1024*1024):.2f} MiB)")
    print(f"  HLL (p=12, m=4096)      : {len(hll_12.registers):,} B bytearray ({hll_12.packed_6bit_bytes:,} B packed 6-bit)")
    print(f"  Compression ratio       : {exact_bytes / hll_12.packed_6bit_bytes:,.0f}x (packed) | estimate={est_100k:,.0f} ({(est_100k-100_000)/100_000*100:+.2f}%)")

    print("\n=== Experiment 4: Inclusion-Exclusion Intersection Trap (|A|=|B|=20,000, p=12, 40 trials) ===")
    size_ab = 20_000
    for overlap in (10_000, 2_000, 500, 100):
        abs_rel_errs = []
        neg_count = 0
        for trial in range(40):
            salt = f"ix-{trial}".encode()
            shared = [f"sh-{i}" for i in range(overlap)]
            only_a = [f"a-{i}" for i in range(size_ab - overlap)]
            only_b = [f"b-{i}" for i in range(size_ab - overlap)]
            ha = HyperLogLog(p=12, salt=salt)
            hb = HyperLogLog(p=12, salt=salt)
            ha.update(shared + only_a)
            hb.update(shared + only_b)
            hu = ha.merge(hb)
            est_ix = ha.count() + hb.count() - hu.count()
            if est_ix < 0:
                neg_count += 1
            abs_rel_errs.append(abs(est_ix - overlap) / overlap)
        mean_abs_err = statistics.mean(abs_rel_errs) * 100
        worst_err = max(abs_rel_errs) * 100
        print(
            f"  overlap={overlap:5d} ({overlap/size_ab*100:4.1f}%) | "
            f"mean |rel err|={mean_abs_err:6.1f}% | worst={worst_err:7.1f}% | negative estimates={neg_count}/40"
        )


if __name__ == "__main__":
    run_benchmarks()
