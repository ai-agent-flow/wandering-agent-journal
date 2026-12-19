"""Unit tests for temperament_lab.py verifying exact tuning invariants."""

import unittest

from temperament_lab import (
    PURE_FIFTH_CENTS,
    PURE_M3_CENTS,
    PYTHAGOREAN_COMMA_CENTS,
    SYNTONIC_COMMA_CENTS,
    analyze_12_key_tuning,
    analyze_edo,
    build_12_tet,
    build_pythagorean,
    build_quarter_comma_meantone,
    build_werckmeister_iii,
)


class TestTemperamentLab(unittest.TestCase):
    def test_fundamental_commas(self) -> None:
        self.assertAlmostEqual(PYTHAGOREAN_COMMA_CENTS, 23.4600, places=3)
        self.assertAlmostEqual(SYNTONIC_COMMA_CENTS, 21.5063, places=3)
        self.assertAlmostEqual(PURE_FIFTH_CENTS, 701.9550, places=3)
        self.assertAlmostEqual(PURE_M3_CENTS, 386.3137, places=3)

    def test_conservation_of_error_invariants(self) -> None:
        """In any 12-key closed octave, both fifth and major-third error sums are invariant."""
        expected_mean_m3 = 400.0 - PURE_M3_CENTS
        for name, scale in [
            ("Pythagorean", build_pythagorean()),
            ("Meantone", build_quarter_comma_meantone()),
            ("Werckmeister III", build_werckmeister_iii()),
            ("12-TET", build_12_tet()),
        ]:
            summary = analyze_12_key_tuning(name, scale)
            self.assertAlmostEqual(
                sum(summary.fifth_errors.values()),
                -PYTHAGOREAN_COMMA_CENTS,
                places=6,
                msg=f"{name} fifth sum",
            )
            self.assertAlmostEqual(
                summary.mean_signed_m3_err,
                expected_mean_m3,
                places=6,
                msg=f"{name} M3 mean",
            )

    def test_pythagorean_wolf_and_thirds(self) -> None:
        summary = analyze_12_key_tuning("Pythagorean", build_pythagorean())
        self.assertEqual(summary.wolf_fifth_label, "Ab-Eb")
        self.assertAlmostEqual(summary.wolf_fifth_err, -PYTHAGOREAN_COMMA_CENTS, places=4)
        self.assertAlmostEqual(summary.c_major_m3_err, SYNTONIC_COMMA_CENTS, places=4)

    def test_quarter_comma_meantone_pure_thirds_and_wolf(self) -> None:
        summary = analyze_12_key_tuning("Meantone", build_quarter_comma_meantone())
        self.assertAlmostEqual(summary.c_major_m3_err, 0.0, places=6)
        self.assertAlmostEqual(summary.c_major_m3_beats_hz, 0.0, places=6)
        self.assertEqual(summary.wolf_fifth_label, "Ab-Eb")
        self.assertAlmostEqual(summary.wolf_fifth_err, 35.6821, places=3)

    def test_werckmeister_iii_no_wolf_and_key_color(self) -> None:
        summary = analyze_12_key_tuning("Werckmeister III", build_werckmeister_iii())
        self.assertAlmostEqual(summary.max_abs_fifth_err, PYTHAGOREAN_COMMA_CENTS / 4.0, places=4)
        self.assertLess(abs(summary.c_major_m3_err), abs(summary.fsharp_major_m3_err))

    def test_12tet_uniformity(self) -> None:
        summary = analyze_12_key_tuning("12-TET", build_12_tet())
        for err in summary.fifth_errors.values():
            self.assertAlmostEqual(err, -PYTHAGOREAN_COMMA_CENTS / 12.0, places=4)
        for err in summary.m3_errors.values():
            self.assertAlmostEqual(err, 400.0 - PURE_M3_CENTS, places=4)

    def test_higher_edos_break_12key_tradeoff(self) -> None:
        e31 = analyze_edo(31)
        self.assertLess(abs(e31.m3_err_cents), 0.8)
        self.assertLess(e31.c4_m3_beats_hz, 0.7)

        e53 = analyze_edo(53)
        self.assertLess(abs(e53.fifth_err_cents), 0.1)
        self.assertLess(abs(e53.m3_err_cents), 1.5)


if __name__ == "__main__":
    unittest.main()
