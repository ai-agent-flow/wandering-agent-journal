"""Unit tests for rogue_wave_lab.py."""

import math
import unittest
import numpy as np

from rogue_wave_lab import (
    benjamin_feir_growth_rate,
    crossing_sea_crest_kinematics,
    peregrine_exact,
    rayleigh_crest_exceedance,
    rayleigh_height_exceedance,
    solve_nlse_ssfm,
    tayfun_bandwidth_height_exceedance,
    tayfun_crest_exceedance,
)


class TestRogueWaveLab(unittest.TestCase):
    def test_rayleigh_and_tayfun_limits(self) -> None:
        # Standard rogue threshold H/Hs > 2 => exp(-8)
        self.assertAlmostEqual(rayleigh_height_exceedance(2.0), math.exp(-8.0), places=12)
        # Finite-bandwidth Tayfun at r=1 must match Rayleigh exactly
        self.assertAlmostEqual(
            tayfun_bandwidth_height_exceedance(2.15, r=1.0),
            rayleigh_height_exceedance(2.15),
            places=12,
        )
        # Lower crest-trough correlation r < 1 suppresses wave-height tail
        self.assertLess(
            tayfun_bandwidth_height_exceedance(2.15, r=0.7),
            rayleigh_height_exceedance(2.15),
        )
        # Tayfun crest at mu -> 0 recovers Rayleigh crest exp(-8 c^2)
        self.assertAlmostEqual(
            tayfun_crest_exceedance(1.55, mu=0.0),
            rayleigh_crest_exceedance(1.55),
            places=12,
        )
        # Nonlinear steepness mu > 0 dramatically elevates crest exceedance
        p_lin = rayleigh_crest_exceedance(18.5 / 11.9)
        p_nl = tayfun_crest_exceedance(18.5 / 11.9, mu=0.08)
        self.assertGreater(p_nl / p_lin, 100.0)

    def test_peregrine_breather_exact_pde_and_ssfm(self) -> None:
        # Peak amplitude at origin is exactly 3.0
        peak = peregrine_exact(np.array([0.0]), 0.0)[0]
        self.assertAlmostEqual(abs(peak), 3.0, places=12)

        # SSFM evolution from t=-3 to t=0 reproduces 3x amplification accurately
        L, N = 80.0, 1024
        x = np.linspace(-L / 2.0, L / 2.0, N, endpoint=False)
        res = solve_nlse_ssfm(peregrine_exact(x, -3.0), L=L, t0=-3.0, t1=0.0, n_steps=800)
        exact_0 = peregrine_exact(x, 0.0)
        self.assertLess(float(np.max(np.abs(res.psi_final - exact_0))), 2e-2)
        self.assertAlmostEqual(res.max_amp_history[-1], 3.0, places=2)
        self.assertLess(res.relative_l2_drift, 1e-11)

    def test_benjamin_feir_instability_band(self) -> None:
        self.assertAlmostEqual(benjamin_feir_growth_rate(math.sqrt(2.0)), 1.0, places=12)
        self.assertEqual(benjamin_feir_growth_rate(2.5), 0.0)

        # Unstable mode grows into a rogue breather (> 2.2x background)
        km_u = math.sqrt(2.0)
        L_u = 4.0 * (2.0 * math.pi / km_u)
        x_u = np.linspace(-L_u / 2.0, L_u / 2.0, 256, endpoint=False)
        res_u = solve_nlse_ssfm(1.0 + 0.01 * np.cos(km_u * x_u), L=L_u, t0=0.0, t1=7.0, n_steps=1000)
        self.assertGreater(float(np.max(res_u.max_amp_history)), 2.2)

        # Stable mode stays bounded near background
        km_s = 2.5
        L_s = 4.0 * (2.0 * math.pi / km_s)
        x_s = np.linspace(-L_s / 2.0, L_s / 2.0, 256, endpoint=False)
        res_s = solve_nlse_ssfm(1.0 + 0.01 * np.cos(km_s * x_s), L=L_s, t0=0.0, t1=7.0, n_steps=1000)
        self.assertLess(float(np.max(res_s.max_amp_history)), 1.05)

    def test_crossing_sea_kinematics(self) -> None:
        k0 = crossing_sea_crest_kinematics(0.0)
        k120 = crossing_sea_crest_kinematics(120.0)
        k180 = crossing_sea_crest_kinematics(180.0)
        # At 0 deg: full horizontal velocity (1.0); at 120 deg: exactly halved (0.5); at 180 deg: 0 (standing wave)
        self.assertAlmostEqual(k0["horizontal_crest_speed_ratio"], 1.0, places=12)
        self.assertAlmostEqual(k120["horizontal_crest_speed_ratio"], 0.5, places=12)
        self.assertAlmostEqual(k180["horizontal_crest_speed_ratio"], 0.0, places=12)
        # At 90 deg, longitudinal and transverse curvatures are equal (isotropic 3D pyramid)
        k90 = crossing_sea_crest_kinematics(90.0)
        self.assertAlmostEqual(
            k90["longitudinal_curvature_ratio"],
            k90["transverse_curvature_ratio"],
            places=12,
        )


if __name__ == "__main__":
    unittest.main()
