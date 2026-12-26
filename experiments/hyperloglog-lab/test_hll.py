"""Unit tests for 64-bit HyperLogLog implementation."""

import random
import unittest

from hll import HyperLogLog, _rho, alpha_m


class TestHyperLogLog(unittest.TestCase):
    def test_rho_bit_positions(self) -> None:
        # 8-bit examples
        self.assertEqual(_rho(0b10000000, 8), 1)
        self.assertEqual(_rho(0b01000000, 8), 2)
        self.assertEqual(_rho(0b00000001, 8), 8)
        self.assertEqual(_rho(0b00000000, 8), 9)

    def test_alpha_constants(self) -> None:
        self.assertEqual(alpha_m(16), 0.673)
        self.assertEqual(alpha_m(32), 0.697)
        self.assertEqual(alpha_m(64), 0.709)
        self.assertAlmostEqual(alpha_m(1024), 0.7213 / (1.0 + 1.079 / 1024), places=12)

    def test_empty_and_duplicates_idempotence(self) -> None:
        hll = HyperLogLog(p=10)
        # Empty sketch with Linear Counting returns 0.0 exactly
        self.assertEqual(hll.count(use_linear_counting=True), 0.0)
        # Raw estimate on empty sketch exhibits the classic ~0.72 * m bias
        self.assertGreater(hll.count(use_linear_counting=False), 700.0)

        # Adding the same item 1000 times produces identical registers to adding it once
        hll.add("only-one")
        snap = bytes(hll.registers)
        for _ in range(999):
            hll.add("only-one")
        self.assertEqual(bytes(hll.registers), snap)

    def test_crdt_merge_semilattice_properties(self) -> None:
        rng = random.Random(42)
        a = [f"k-{i}" for i in range(0, 3000)]
        b = [f"k-{i}" for i in range(2000, 5000)]
        c = [f"k-{i}" for i in range(4000, 6500)]

        ha, hb, hc = HyperLogLog(p=10), HyperLogLog(p=10), HyperLogLog(p=10)
        ha.update(a)
        hb.update(b)
        hc.update(c)

        # Exact equivalence to union sketch regardless of insertion order
        union_items = list(set(a) | set(b))
        rng.shuffle(union_items)
        h_union = HyperLogLog(p=10)
        h_union.update(union_items)

        merged_ab = ha.merge(hb)
        merged_ba = hb.merge(ha)
        self.assertEqual(merged_ab.registers, h_union.registers)
        # Commutativity
        self.assertEqual(merged_ab.registers, merged_ba.registers)
        # Idempotence
        self.assertEqual(ha.merge(ha).registers, ha.registers)
        # Associativity
        self.assertEqual(ha.merge(hb).merge(hc).registers, ha.merge(hb.merge(hc)).registers)

    def test_accuracy_within_reasonable_bounds(self) -> None:
        hll = HyperLogLog(p=12, salt=b"unit-test")
        n = 50_000
        hll.update(f"elem-{i}" for i in range(n))
        est = hll.count()
        rel_err = abs(est - n) / n
        # 5 sigma bound (5 * 1.04 / 64 ~ 8.1%)
        self.assertLess(rel_err, 0.08)


if __name__ == "__main__":
    unittest.main()
