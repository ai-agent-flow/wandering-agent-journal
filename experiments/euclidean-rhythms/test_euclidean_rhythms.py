"""Unit tests for Euclidean rhythms, maximal evenness, scale duality, and SVG atlas."""

import unittest

from euclidean_rhythms import (
    bjorklund,
    build_rhythm_atlas_svg,
    ioi_vector,
    is_maximally_even,
    is_rotation_of,
    validate_svg_no_text_overlap,
)


class TestEuclideanRhythms(unittest.TestCase):
    def test_bjorklund_and_toussaint_canonical_patterns(self) -> None:
        # Bjorklund (2003) / Toussaint (2005) worked example E(5, 13)
        self.assertEqual(bjorklund(5, 13), [1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0])
        # Cuban Tresillo E(3, 8)
        self.assertEqual(bjorklund(3, 8), [1, 0, 0, 1, 0, 0, 1, 0])
        self.assertEqual(ioi_vector(bjorklund(3, 8)), [3, 3, 2])
        # Cuban Cinquillo E(5, 8)
        self.assertEqual(bjorklund(5, 8), [1, 0, 1, 1, 0, 1, 1, 0])
        self.assertTrue(is_rotation_of(ioi_vector(bjorklund(5, 8)), [2, 1, 2, 1, 2]))

    def test_rhythm_and_pitch_scale_duality(self) -> None:
        # E(5, 12) necklace == 12-TET Pentatonic scale intervals (2, 2, 3, 2, 3)
        pentatonic_ioi = [2, 2, 3, 2, 3]
        self.assertTrue(is_rotation_of(ioi_vector(bjorklund(5, 12)), pentatonic_ioi))

        # E(7, 12) necklace == 12-TET Diatonic Major scale intervals (2, 2, 1, 2, 2, 2, 1)
        diatonic_major_ioi = [2, 2, 1, 2, 2, 2, 1]
        self.assertTrue(is_rotation_of(ioi_vector(bjorklund(7, 12)), diatonic_major_ioi))

        # E(5, 16) necklace == Bossa-Nova (3, 3, 4, 3, 3)
        self.assertTrue(is_rotation_of(ioi_vector(bjorklund(5, 16)), [3, 3, 4, 3, 3]))

    def test_maximal_evenness_exhaustive_up_to_24(self) -> None:
        # Every E(k, n) for 1 <= k <= n <= 24 must satisfy Clough-Douthett maximal evenness
        for n in range(1, 25):
            for k in range(1, n + 1):
                pat = bjorklund(k, n)
                self.assertEqual(len(pat), n)
                self.assertEqual(sum(pat), k)
                self.assertTrue(
                    is_maximally_even(pat),
                    f"E({k}, {n}) failed maximal evenness: {pat}",
                )

    def test_svg_atlas_xml_and_zero_overlaps(self) -> None:
        svg = build_rhythm_atlas_svg()
        n_texts = validate_svg_no_text_overlap(svg)
        self.assertEqual(n_texts, 21)


if __name__ == "__main__":
    unittest.main()
