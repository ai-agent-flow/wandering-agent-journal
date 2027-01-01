"""Shepard Tone & Shepard-Risset Glissando Psychoacoustics Lab.

Verifies the acoustic mathematics behind three classic auditory paradoxes:
1. Shepard (1964) discrete circular pitch scale: exact octave-wrap spectral
   periodicity (step k=0 vs. k=12) and bounded spectral centroid despite
   monotonic +100 cent upward motion of every partial.
2. Risset (1969) continuous Shepard-Risset glissando: exact analytic phase
   integration of exponential chirps f_j(t) = f_{j,0} * 2^(t/T) under a fixed
   log-frequency Gaussian envelope, proving stationary STFT spectral centroid
   while every partial doubles in frequency.
3. Deutsch (1986) Tritone Paradox symmetry: verifying exact +/- 600-cent
   proximity symmetry and near-identical spectral energy balance for half-octave
   Shepard pairs.
"""

from __future__ import annotations

import math
import numpy as np


def log_gaussian_envelope(freqs_hz: np.ndarray, f_center: float = 440.0, sigma_oct: float = 1.5) -> np.ndarray:
    """Fixed bell-shaped spectral envelope in log2-frequency (octaves)."""
    oct_dist = np.log2(np.maximum(freqs_hz, 1e-12) / f_center)
    return np.exp(-0.5 * (oct_dist / sigma_oct) ** 2)


def shepard_partials(
    semitone_offset: float,
    f_center: float = 440.0,
    sigma_oct: float = 1.5,
    n_octaves_each_side: int = 5,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (frequencies_hz, normalized_amplitudes) for a Shepard tone at semitone_offset.

    Wraps semitone_offset modulo 12 so the octave-spaced comb spans a symmetric
    log-frequency grid around f_center (eliminating edge truncation artifacts).
    """
    frac_oct = (semitone_offset % 12.0) / 12.0
    oct_indices = np.arange(-n_octaves_each_side, n_octaves_each_side + 1, dtype=np.float64)
    freqs = f_center * (2.0 ** (oct_indices + frac_oct))
    amps = log_gaussian_envelope(freqs, f_center=f_center, sigma_oct=sigma_oct)
    amps = amps / np.linalg.norm(amps)
    return freqs, amps


def synthesize_shepard_tone(
    semitone_offset: float,
    duration_s: float = 0.5,
    sample_rate: int = 16_000,
    f_center: float = 440.0,
    sigma_oct: float = 1.5,
) -> np.ndarray:
    """Synthesize a discrete Shepard tone waveform."""
    freqs, amps = shepard_partials(semitone_offset, f_center=f_center, sigma_oct=sigma_oct)
    # Keep only partials strictly below Nyquist
    mask = freqs < (0.48 * sample_rate)
    freqs, amps = freqs[mask], amps[mask]
    t = np.arange(int(round(duration_s * sample_rate)), dtype=np.float64) / sample_rate
    signal = np.sum(amps[:, None] * np.sin(2.0 * np.pi * freqs[:, None] * t[None, :]), axis=0)
    return signal


def synthesize_risset_glissando(
    duration_s: float = 4.0,
    octave_period_s: float = 4.0,
    sample_rate: int = 16_000,
    f_center: float = 440.0,
    sigma_oct: float = 1.5,
    n_octaves_each_side: int = 5,
) -> np.ndarray:
    """Synthesize a continuous ascending Shepard-Risset glissando.

    Each voice j sweeps exponentially: f_j(t) = f_{j,0} * 2^(t / T), with exact
    analytic instantaneous phase:
      phi_j(t) = 2 * pi * f_{j,0} * (T / ln 2) * (2^(t / T) - 1).
    """
    n_samples = int(round(duration_s * sample_rate))
    t = np.arange(n_samples, dtype=np.float64) / sample_rate
    signal = np.zeros(n_samples, dtype=np.float64)
    nyquist_limit = 0.48 * sample_rate

    for j in range(-n_octaves_each_side - 1, n_octaves_each_side + 1):
        f0 = f_center * (2.0 ** j)
        f_inst = f0 * (2.0 ** (t / octave_period_s))
        env = log_gaussian_envelope(f_inst, f_center=f_center, sigma_oct=sigma_oct)
        # Smoothly mute any partial approaching Nyquist
        env = np.where(f_inst < nyquist_limit, env, 0.0)
        phase = 2.0 * np.pi * f0 * (octave_period_s / math.log(2.0)) * (2.0 ** (t / octave_period_s) - 1.0)
        signal += env * np.sin(phase)

    peak = float(np.max(np.abs(signal)))
    return signal / peak if peak > 0 else signal


def spectral_centroid_log_hz(signal: np.ndarray, sample_rate: int) -> float:
    """Compute power-weighted geometric-mean (log-frequency) spectral centroid in Hz."""
    win = np.hanning(len(signal))
    spec = np.abs(np.fft.rfft(signal * win)) ** 2
    freqs = np.fft.rfftfreq(len(signal), d=1.0 / sample_rate)
    mask = freqs > 20.0
    power = spec[mask]
    log_f = np.log2(freqs[mask])
    mean_log_f = float(np.sum(power * log_f) / np.sum(power))
    return 2.0 ** mean_log_f


def tritone_proximity_symmetry(base_semitone: float = 0.0) -> dict[str, float]:
    """Measure nearest upward and downward partial distances (in cents) for a 6-semitone shift."""
    f1, a1 = shepard_partials(base_semitone)
    f2, a2 = shepard_partials(base_semitone + 6.0)
    log1 = np.log2(f1) * 1200.0
    log2 = np.log2(f2) * 1200.0

    # For interior partials of tone 1, find nearest higher and lower partial in tone 2
    up_dists, down_dists = [], []
    for c1 in log1[2:-2]:
        diffs = log2 - c1
        up_dists.append(float(np.min(diffs[diffs > 0])))
        down_dists.append(float(np.max(diffs[diffs < 0])))

    # Compare log-frequency centroids of the two tones
    c_geo_1 = 2.0 ** float(np.sum((a1 ** 2) * np.log2(f1)) / np.sum(a1 ** 2))
    c_geo_2 = 2.0 ** float(np.sum((a2 ** 2) * np.log2(f2)) / np.sum(a2 ** 2))
    centroid_diff_cents = 1200.0 * math.log2(c_geo_2 / c_geo_1)

    return {
        "nearest_up_cents": float(np.mean(up_dists)),
        "nearest_down_cents": float(np.mean(down_dists)),
        "centroid_1_hz": c_geo_1,
        "centroid_2_hz": c_geo_2,
        "centroid_diff_cents": centroid_diff_cents,
    }


def run_experiments() -> None:
    sr = 16_000
    print("=== Experiment 1: Discrete Shepard Scale (12 Semitones + Octave Wrap) ===")
    centroids = []
    for k in range(13):
        wav = synthesize_shepard_tone(k, duration_s=0.5, sample_rate=sr)
        c_hz = spectral_centroid_log_hz(wav, sr)
        centroids.append(c_hz)
        if k in (0, 3, 6, 9, 12):
            print(f"  step k={k:2d} ({k*100:4d} cents) | log-spectral centroid = {c_hz:6.2f} Hz")

    w0 = synthesize_shepard_tone(0, duration_s=0.5, sample_rate=sr)
    w12 = synthesize_shepard_tone(12, duration_s=0.5, sample_rate=sr)
    fft_diff = float(np.max(np.abs(np.abs(np.fft.rfft(w0)) - np.abs(np.fft.rfft(w12)))))
    drift_cents = 1200.0 * math.log2(max(centroids) / min(centroids))
    print(f"  Max FFT magnitude diff (k=0 vs k=12): {fft_diff:.3e}")
    print(f"  Centroid band across full +1200c octave: {min(centroids):.2f} - {max(centroids):.2f} Hz (span = {drift_cents:.2f} cents)")

    print("\n=== Experiment 2: Continuous Shepard-Risset Glissando (+1200 cents over 4.0 s) ===")
    gliss = synthesize_risset_glissando(duration_s=4.0, octave_period_s=4.0, sample_rate=sr)
    win_len = sr // 2  # 0.5 s windows
    gliss_centroids = []
    for w_idx in range(8):
        seg = gliss[w_idx * win_len : (w_idx + 1) * win_len]
        c_hz = spectral_centroid_log_hz(seg, sr)
        gliss_centroids.append(c_hz)
        t_mid = (w_idx + 0.5) * 0.5
        print(f"  t={t_mid:4.2f}s (partials +{t_mid/4.0*1200:6.1f} cents) | STFT log-centroid = {c_hz:6.2f} Hz")
    gliss_span = 1200.0 * math.log2(max(gliss_centroids) / min(gliss_centroids))
    print(f"  STFT centroid total excursion while partials rose +1200c: {gliss_span:.2f} cents")

    print("\n=== Experiment 3: Deutsch Tritone Paradox Exact Symmetry (k=0 -> k=6) ===")
    tri = tritone_proximity_symmetry(0.0)
    print(f"  Nearest upward partial shift   : +{tri['nearest_up_cents']:.2f} cents")
    print(f"  Nearest downward partial shift : {tri['nearest_down_cents']:.2f} cents")
    print(f"  Tone 1 vs Tone 2 centroid      : {tri['centroid_1_hz']:.2f} Hz vs {tri['centroid_2_hz']:.2f} Hz (diff = {tri['centroid_diff_cents']:+.3f} cents)")


if __name__ == "__main__":
    run_experiments()
