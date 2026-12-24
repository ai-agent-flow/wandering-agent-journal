"""Rogue Wave Physics Lab: Statistics, Focusing NLSE, and Crossing Seas.

Computational verification of three pillars of modern ocean rogue-wave physics:
1. Linear Rayleigh vs. Tayfun second-order crest & finite-bandwidth wave-height tails
   (anchored to the January 1, 1995 Draupner wave: H = 25.6 m, crest = 18.5 m, Hs = 11.9 m).
2. 1D Focusing Nonlinear Schrodinger Equation (NLSE) solved via Strang Split-Step
   Fourier Method (SSFM):
   - Exact Peregrine (1983) rational breather verification (3x amplitude amplification).
   - Benjamin-Feir (1967) modulational instability: unstable band (0 < k_m < 2) vs.
     stable band (k_m > 2).
3. Crossing-sea kinematic interference (0 deg, 60 deg, 120 deg): demonstrating why
   large crossing angles reduce horizontal crest particle velocity relative to vertical
   elevation (suppressing classic plunging breaking, as seen in McAllister et al. 2019).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
import numpy as np


# ---------------------------------------------------------------------------
# 1. Statistical Tail Models (Rayleigh vs. Tayfun Second-Order & Bandwidth)
# ---------------------------------------------------------------------------

def rayleigh_height_exceedance(k: float) -> float:
    """Linear narrow-band Rayleigh exceedance P(H / Hs > k) = exp(-2 k^2)."""
    if k < 0:
        raise ValueError("k must be non-negative")
    return math.exp(-2.0 * k * k)


def tayfun_bandwidth_height_exceedance(k: float, r: float) -> float:
    """Tayfun (1990) finite-bandwidth wave-height tail P(H / Hs > k) ~ exp(-4 k^2 / (1 + r)).

    Here r in [0, 1] is the crest-trough correlation (r = 1 recovers Rayleigh).
    """
    if k < 0:
        raise ValueError("k must be non-negative")
    if not (0.0 <= r <= 1.0):
        raise ValueError("crest-trough correlation r must lie in [0, 1]")
    return math.exp(-4.0 * k * k / (1.0 + r))


def rayleigh_crest_exceedance(c: float) -> float:
    """Linear Rayleigh crest exceedance P(eta_c / Hs > c) = exp(-8 c^2)."""
    if c < 0:
        raise ValueError("c must be non-negative")
    return math.exp(-8.0 * c * c)


def tayfun_crest_exceedance(c: float, mu: float) -> float:
    """Tayfun (1980) second-order nonlinear crest exceedance P(eta_c / Hs > c).

    Parameters
    ----------
    c : float
        Normalized crest height eta_c / Hs.
    mu : float
        Characteristic wave steepness mu = k_p * sqrt(m0) = k_p * Hs / 4 (>= 0).
        In the limit mu -> 0, converges to Rayleigh exp(-8 c^2).
    """
    if c < 0:
        raise ValueError("c must be non-negative")
    if mu < 0:
        raise ValueError("steepness mu must be non-negative")
    if mu < 1e-12:
        return rayleigh_crest_exceedance(c)
    u = (math.sqrt(1.0 + 8.0 * mu * c) - 1.0) / mu
    return math.exp(-0.5 * u * u)


# ---------------------------------------------------------------------------
# 2. Focusing 1D NLSE Solver (Strang Split-Step Fourier Method)
#    i * dpsi/dt + 0.5 * d^2psi/dx^2 + |psi|^2 * psi = 0
# ---------------------------------------------------------------------------

def peregrine_exact(x: np.ndarray, t: float) -> np.ndarray:
    """Exact Peregrine (1983) rational breather for i psi_t + 0.5 psi_xx + |psi|^2 psi = 0."""
    denom = 1.0 + 4.0 * x * x + 4.0 * t * t
    return (1.0 - 4.0 * (1.0 + 2.0j * t) / denom) * np.exp(1.0j * t)


def benjamin_feir_growth_rate(k_m: float) -> float:
    """Linear Benjamin-Feir growth rate for i psi_t + 0.5 psi_xx + |psi|^2 psi = 0.

    For unit background |psi_0| = 1, unstable for 0 < k_m < 2 with
    gamma(k_m) = 0.5 * k_m * sqrt(4 - k_m^2), peaking at k_m = sqrt(2) (gamma = 1.0).
    """
    if k_m <= 0.0 or k_m >= 2.0:
        return 0.0
    return 0.5 * k_m * math.sqrt(4.0 - k_m * k_m)


@dataclass
class NLSEResult:
    x: np.ndarray
    times: np.ndarray
    psi_final: np.ndarray
    max_amp_history: np.ndarray
    l2_norm_initial: float
    l2_norm_final: float

    @property
    def relative_l2_drift(self) -> float:
        return abs(self.l2_norm_final - self.l2_norm_initial) / self.l2_norm_initial


def solve_nlse_ssfm(
    psi0: np.ndarray,
    L: float,
    t0: float,
    t1: float,
    n_steps: int,
) -> NLSEResult:
    """Integrate i psi_t + 0.5 psi_xx + |psi|^2 psi = 0 on [-L/2, L/2) via Strang SSFM."""
    N = len(psi0)
    dx = L / N
    x = np.linspace(-L / 2.0, L / 2.0, N, endpoint=False)
    k = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    dt = (t1 - t0) / n_steps

    # Linear dispersion operator: dpsi/dt = +0.5 i psi_xx => in k-space: -0.5 i k^2
    lin_half = np.exp(-0.5j * (k * k) * (0.5 * dt))

    psi = psi0.astype(np.complex128).copy()
    l2_init = float(np.sum(np.abs(psi) ** 2) * dx)
    times = np.linspace(t0, t1, n_steps + 1)
    max_amps = np.empty(n_steps + 1, dtype=np.float64)
    max_amps[0] = float(np.max(np.abs(psi)))

    for step in range(1, n_steps + 1):
        # Half linear step
        psi = np.fft.ifft(np.fft.fft(psi) * lin_half)
        # Full nonlinear step: dpsi/dt = +i |psi|^2 psi
        psi = psi * np.exp(1.0j * (np.abs(psi) ** 2) * dt)
        # Half linear step
        psi = np.fft.ifft(np.fft.fft(psi) * lin_half)
        max_amps[step] = float(np.max(np.abs(psi)))

    l2_final = float(np.sum(np.abs(psi) ** 2) * dx)
    return NLSEResult(
        x=x,
        times=times,
        psi_final=psi,
        max_amp_history=max_amps,
        l2_norm_initial=l2_init,
        l2_norm_final=l2_final,
    )


# ---------------------------------------------------------------------------
# 3. Crossing-Sea Kinematic Superposition (0 deg, 60 deg, 120 deg)
# ---------------------------------------------------------------------------

def crossing_sea_crest_kinematics(angle_deg: float) -> dict[str, float]:
    """Compute focal crest kinematics for two equal deep-water wave trains crossing at angle_deg.

    Each train has unit amplitude a = 1/2, wavenumber k = 1, frequency omega = 1 (so total
    linear crest at the focal point is eta = 1.0 regardless of crossing angle).
    At the focal crest (x=0, y=0, t=0):
      - Wave 1 propagates along (1, 0), horizontal surface velocity u1 = (0.5, 0)
      - Wave 2 propagates along (cos theta, sin theta), u2 = (0.5 cos theta, 0.5 sin theta)
      - Combined horizontal crest speed |u_h| = cos(theta / 2)
      - Crest-width aspect ratio (transverse vs. longitudinal curvature) reflects
        transition from a 2D long-crested wall (0 deg) to a localized 3D pyramid.
    """
    theta = math.radians(angle_deg)
    u_x = 0.5 * (1.0 + math.cos(theta))
    u_y = 0.5 * math.sin(theta)
    u_horiz = math.hypot(u_x, u_y)  # Exact identity: cos(theta / 2)
    return {
        "angle_deg": angle_deg,
        "focal_crest_elevation": 1.0,
        "horizontal_crest_speed_ratio": u_horiz,
        "longitudinal_curvature_ratio": 0.5 * (1.0 + math.cos(theta) ** 2),
        "transverse_curvature_ratio": 0.5 * (math.sin(theta) ** 2),
    }


def run_all_experiments() -> None:
    print("=== Experiment 1: Draupner Wave (1995) Statistical Exceedance ===")
    Hs = 11.9
    H_draupner = 25.6
    crest_draupner = 18.5
    k_d = H_draupner / Hs
    c_d = crest_draupner / Hs

    p_h_ray_2 = rayleigh_height_exceedance(2.0)
    p_h_ray_d = rayleigh_height_exceedance(k_d)
    p_h_tay_r07 = tayfun_bandwidth_height_exceedance(k_d, r=0.7)
    p_c_ray_d = rayleigh_crest_exceedance(c_d)

    print(f"Draupner parameters: Hs={Hs} m, H={H_draupner} m (H/Hs={k_d:.3f}), crest={crest_draupner} m (c/Hs={c_d:.3f})")
    print(f"  Rayleigh P(H/Hs > 2.000)         = {p_h_ray_2:.4e} (1 in {1/p_h_ray_2:,.0f} waves)")
    print(f"  Rayleigh P(H/Hs > {k_d:.3f})         = {p_h_ray_d:.4e} (1 in {1/p_h_ray_d:,.0f} waves)")
    print(f"  Tayfun BW (r=0.7) P(H/Hs>{k_d:.3f})  = {p_h_tay_r07:.4e} (1 in {1/p_h_tay_r07:,.0f} waves)")
    print(f"  Rayleigh Crest P(c/Hs > {c_d:.3f})   = {p_c_ray_d:.4e} (1 in {1/p_c_ray_d:,.0f} waves)")
    for mu in (0.05, 0.08, 0.10):
        p_c_tay = tayfun_crest_exceedance(c_d, mu)
        boost = p_c_tay / p_c_ray_d
        print(f"  Tayfun Crest (mu={mu:.2f})           = {p_c_tay:.4e} (1 in {1/p_c_tay:,.0f} waves; {boost:,.1f}x Rayleigh)")

    print("\n=== Experiment 2A: Focusing NLSE — Peregrine Breather Verification ===")
    L, N = 80.0, 2048
    x = np.linspace(-L / 2.0, L / 2.0, N, endpoint=False)
    psi_init = peregrine_exact(x, t=-3.0)
    res_peak = solve_nlse_ssfm(psi_init, L=L, t0=-3.0, t1=0.0, n_steps=1200)
    exact_peak = peregrine_exact(x, t=0.0)
    err_peak = float(np.max(np.abs(res_peak.psi_final - exact_peak)))

    res_decay = solve_nlse_ssfm(res_peak.psi_final, L=L, t0=0.0, t1=3.0, n_steps=1200)
    exact_decay = peregrine_exact(x, t=3.0)
    err_decay = float(np.max(np.abs(res_decay.psi_final - exact_decay)))

    print(f"  Initial max |psi| at t=-3.0 : {res_peak.max_amp_history[0]:.5f}")
    print(f"  Peak max |psi| at t= 0.0    : {res_peak.max_amp_history[-1]:.5f} (exact = 3.00000)")
    print(f"  Final max |psi| at t=+3.0   : {res_decay.max_amp_history[-1]:.5f}")
    print(f"  L_inf error at t=0.0        : {err_peak:.3e}")
    print(f"  L_inf error at t=+3.0       : {err_decay:.3e}")
    print(f"  Relative L2 norm drift      : {res_peak.relative_l2_drift:.3e}")

    print("\n=== Experiment 2B: Benjamin-Feir Modulational Instability ===")
    for label, km in [("Unstable peak (k_m=sqrt(2))", math.sqrt(2.0)), ("Stable mode (k_m=2.5)", 2.5)]:
        L_bf = 4.0 * (2.0 * math.pi / km)  # Exactly 4 wavelengths of modulation
        N_bf = 512
        x_bf = np.linspace(-L_bf / 2.0, L_bf / 2.0, N_bf, endpoint=False)
        psi0_bf = 1.0 + 0.01 * np.cos(km * x_bf)
        res_bf = solve_nlse_ssfm(psi0_bf, L=L_bf, t0=0.0, t1=8.0, n_steps=1600)
        peak_val = float(np.max(res_bf.max_amp_history))
        peak_t = float(res_bf.times[int(np.argmax(res_bf.max_amp_history))])
        gamma = benjamin_feir_growth_rate(km)
        print(f"  {label:28s}: theory gamma={gamma:.3f}, max |psi|={peak_val:.4f} at t={peak_t:.2f}, L2 drift={res_bf.relative_l2_drift:.2e}")

    print("\n=== Experiment 3: Crossing-Sea Focal Crest Kinematics ===")
    for ang in (0.0, 60.0, 90.0, 120.0, 180.0):
        kin = crossing_sea_crest_kinematics(ang)
        print(
            f"  angle={ang:5.1f} deg | crest={kin['focal_crest_elevation']:.2f} | "
            f"horiz_speed={kin['horizontal_crest_speed_ratio']:.4f} | "
            f"curv_long={kin['longitudinal_curvature_ratio']:.3f}, curv_trans={kin['transverse_curvature_ratio']:.3f}"
        )


if __name__ == "__main__":
    run_all_experiments()
