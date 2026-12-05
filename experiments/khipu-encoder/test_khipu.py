#!/usr/bin/env python3
"""Unit tests for the Inca Khipu decimal knot encoder/decoder."""

import random
import unittest

from khipu import (
    Cord,
    KhipuGroup,
    KnotRegister,
    decode_registers,
    encode_number,
    parse_notation,
    render_khipu_group,
)


class TestKhipuEncoding(unittest.TestCase):
    def test_zero(self) -> None:
        regs = encode_number(0)
        self.assertEqual(len(regs), 1)
        self.assertEqual(regs[0].knot_type, "blank")
        self.assertEqual(regs[0].notation(), "-")
        self.assertEqual(decode_registers(regs), 0)

    def test_unit_one_uses_figure_eight(self) -> None:
        regs = encode_number(1)
        self.assertEqual(len(regs), 1)
        self.assertEqual(regs[0].knot_type, "E")
        self.assertEqual(regs[0].notation(), "E")
        self.assertEqual(decode_registers(regs), 1)

    def test_units_two_to_nine_use_long_knots(self) -> None:
        for d in range(2, 10):
            regs = encode_number(d)
            self.assertEqual(len(regs), 1)
            self.assertEqual(regs[0].knot_type, "L")
            self.assertEqual(regs[0].count, d)
            self.assertEqual(regs[0].notation(), f"L{d}")
            self.assertEqual(decode_registers(regs), d)

    def test_locke_1923_example_135(self) -> None:
        # L. Leland Locke (1923): 135 = S1 (100s), S3 (10s), L5 (units)
        regs = encode_number(135)
        self.assertEqual([r.notation() for r in regs], ["S1", "S3", "L5"])
        self.assertEqual(decode_registers(regs), 135)

    def test_trailing_and_interior_zeros(self) -> None:
        self.assertEqual([r.notation() for r in encode_number(10)], ["S1", "-"])
        self.assertEqual([r.notation() for r in encode_number(101)], ["S1", "-", "E"])
        self.assertEqual([r.notation() for r in encode_number(2026)], ["S2", "-", "S2", "L6"])
        self.assertEqual([r.notation() for r in encode_number(10000)], ["S1", "-", "-", "-", "-"])

    def test_roundtrip_random_integers(self) -> None:
        rng = random.Random(42)
        for _ in range(200):
            n = rng.randint(0, 999_999)
            regs = encode_number(n)
            notation = "/".join(r.notation() for r in regs)
            parsed = parse_notation(notation)
            self.assertEqual(decode_registers(regs), n)
            self.assertEqual(decode_registers(parsed), n)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            encode_number(-1)
        with self.assertRaises(ValueError):
            encode_number(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            KnotRegister(power=1, knot_type="L", count=5)  # long knot not allowed in tens
        with self.assertRaises(ValueError):
            KnotRegister(power=0, knot_type="L", count=1)  # 1 must be figure-eight 'E'
        with self.assertRaises(ValueError):
            KnotRegister(power=0, knot_type="S", count=3)  # single knot not allowed in units
        with self.assertRaises(ValueError):
            parse_notation("L5/S1")  # reversed knot types


class TestKhipuGroupAndChecksum(unittest.TestCase):
    def test_top_cord_summation_verification(self) -> None:
        pendants = [
            Cord("A", 135),
            Cord("B", 204),
            Cord("C", 1010, subsidiaries=[Cord("Sub", 51)]),
            Cord("D", 0),
            Cord("E", 1),
        ]
        group = KhipuGroup.with_auto_top_cord("Test", pendants)
        self.assertIsNotNone(group.top_cord)
        self.assertEqual(group.top_cord.value, 1350)  # type: ignore[union-attr]
        self.assertTrue(group.verify_top_cord())

        # Tamper with a pendant value and verify checksum catches it
        group.pendants[0].value = 136
        self.assertFalse(group.verify_top_cord())

    def test_top_cord_including_subsidiaries(self) -> None:
        pendants = [
            Cord("A", 100, subsidiaries=[Cord("Sub1", 25)]),
            Cord("B", 50),
        ]
        group = KhipuGroup.with_auto_top_cord("WithSubs", pendants, include_subsidiaries=True)
        self.assertEqual(group.top_cord.value, 175)  # type: ignore[union-attr]
        self.assertTrue(group.verify_top_cord(include_subsidiaries=True))

    def test_render_output_contains_expected_elements(self) -> None:
        pendants = [Cord("Maize", 135), Cord("Llama", 1)]
        group = KhipuGroup.with_auto_top_cord("Demo", pendants)
        rendered = render_khipu_group(group)
        self.assertIn("PRIMARY", rendered)
        self.assertIn("[=5=]", rendered)
        self.assertIn("(8)", rendered)
        self.assertIn("[MATCH]", rendered)


if __name__ == "__main__":
    unittest.main()
