"""Unit tests for Shepard tone & Shepard-Risset glissando lab."""

import math
import unittest
import numpy as np

from shepard_lab import (
    spectral_centroid_log_hz,
    synthesize_risset_glissando,
    synthesize_shepard_tone,
    tritone_proximity_symmetry,
)


class TestShepardRissetLab(unittest.TestCase):
    def test_octave_wrap_exact_periodicity(self) -> None:
        w0 = synthesize_shepard_tone(0, duration_s=0.25, sample_rate=16_000)
        w12 = synthesize_shepard_tone(12, duration_s=0.25, sample_rate=16_000)
        self.assertLess(float(np.max(np.abs(w0 - w12))), 1e-12)

    def test_discrete_scale_bounded_centroid(self) -> None:
        sr = 16_000
        centroids = [
            spectral_centroid_log_hz(synthesize_shepard_tone(k, duration_s=0.25, sample_rate=sr), sr)
            for k in range(12)
        ]
        span_cents = 1200.0 * math.log2(max(centroids) / min(centroids))
        # Even as partials climb +1200 cents, global centroid stays within < 15 cents!
        self.assertLess(span_cents, 15.0)
        self.assertAlmostEqual(float(np.mean(centroids)), 440.0, delta=15.0)

    def test_continuous_risset_glissando_stationary_centroid(self) -> None:
        sr = 16_000
        gliss = synthesize_risset_glissando(duration_s=4.0, octave_period_s=4.0, sample_rate=sr)
        win = sr // 2
        centroids = [
            spectral_centroid_log_hz(gliss[i * win : (i + 1) * win], sr)
            for i in range(8)
        ]
        span_cents = 1200.0 * math.log2(max(centroids) / min(centroids))
        self.assertLess(span_cents, 20.0)

    def test_tritone_exact_half_octave_symmetry(self) -> None:
        tri = tritone_proximity_symmetry(0.0)
        self.assertAlmostEqual(tri["nearest_up_cents"], 600.0, places=9)
        self.assertAlmostEqual(tri["nearest_down_cents"], -600.0, places=9)
        self.assertLess(abs(tri["centroid_diff_cents"]), 1.0)


if __name__ == "__main__":
    unittest.main()
