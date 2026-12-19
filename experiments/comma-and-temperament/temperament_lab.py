"""Computational acoustics lab comparing historical and equal tuning systems.

Computes exact interval deviations (in cents) relative to just intonation
(pure fifth 3:2, pure major third 5:4) and first-order acoustic beat rates
for triads across:
  - Four 12-key keyboard temperaments (Pythagorean, Quarter-Comma Meantone,
    Werckmeister III [1691], and modern 12-TET)
  - Four Equal Divisions of the Octave (12-TET, 19-TET, 31-TET, 53-TET)
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Exact fundamental ratios
PURE_FIFTH = 3.0 / 2.0
PURE_M3 = 5.0 / 4.0
PYTHAGOREAN_COMMA = (3.0 ** 12) / (2.0 ** 19)  # 531441 / 524288
SYNTONIC_COMMA = 81.0 / 80.0


def ratio_to_cents(ratio: float) -> float:
    """Convert a positive frequency ratio to cents (1200 cents = 1 octave)."""
    if ratio <= 0:
        raise ValueError("Ratio must be positive.")
    return 1200.0 * math.log2(ratio)


def cents_to_ratio(cents: float) -> float:
    """Convert cents to a frequency ratio."""
    return 2.0 ** (cents / 1200.0)


PURE_FIFTH_CENTS = ratio_to_cents(PURE_FIFTH)
PURE_M3_CENTS = ratio_to_cents(PURE_M3)
PYTHAGOREAN_COMMA_CENTS = ratio_to_cents(PYTHAGOREAN_COMMA)
SYNTONIC_COMMA_CENTS = ratio_to_cents(SYNTONIC_COMMA)


def build_12_note_scale_from_fifths(fifth_adjustments_cents: dict[str, float]) -> dict[str, float]:
    """Build 12 pitch classes (cents above C) around the circle of fifths.

    Generates 11 fifths from Eb up to Ab (G#):
      Eb - Bb - F - C - G - D - A - E - B - F# - C# - Ab
    leaving Ab -> Eb as the closing 12th fifth.
    """
    chain_up = ["C", "G", "D", "A", "E", "B", "F#", "C#", "Ab"]
    chain_down = ["C", "F", "Bb", "Eb"]

    cents = {"C": 0.0}
    for i in range(len(chain_up) - 1):
        a, b = chain_up[i], chain_up[i + 1]
        adj = fifth_adjustments_cents.get(f"{a}-{b}", 0.0)
        cents[b] = (cents[a] + PURE_FIFTH_CENTS + adj) % 1200.0

    for i in range(len(chain_down) - 1):
        a, b = chain_down[i], chain_down[i + 1]
        adj = fifth_adjustments_cents.get(f"{b}-{a}", 0.0)
        cents[b] = (cents[a] - (PURE_FIFTH_CENTS + adj)) % 1200.0

    return cents


def build_pythagorean() -> dict[str, float]:
    """11 pure fifths (Eb up to Ab), leaving Ab-Eb as the wolf fifth."""
    return build_12_note_scale_from_fifths({})


def build_quarter_comma_meantone() -> dict[str, float]:
    """11 fifths each narrowed by 1/4 syntonic comma, leaving Ab-Eb as wolf."""
    qsc = -SYNTONIC_COMMA_CENTS / 4.0
    chain = ["Eb", "Bb", "F", "C", "G", "D", "A", "E", "B", "F#", "C#", "Ab"]
    adjustments = {f"{chain[i]}-{chain[i+1]}": qsc for i in range(len(chain) - 1)}
    return build_12_note_scale_from_fifths(adjustments)


def build_werckmeister_iii() -> dict[str, float]:
    """Werckmeister III (1691): four fifths narrowed by 1/4 Pythagorean comma.

    Tempered fifths: C-G, G-D, D-A, and B-F# (each -1/4 PC).
    All other eight fifths are pure (3:2), so the circle closes exactly.
    """
    qpc = -PYTHAGOREAN_COMMA_CENTS / 4.0
    return build_12_note_scale_from_fifths({
        "C-G": qpc,
        "G-D": qpc,
        "D-A": qpc,
        "B-F#": qpc,
    })


def build_12_tet() -> dict[str, float]:
    """Modern 12-tone equal temperament (every fifth narrowed by 1/12 PC)."""
    adj = -PYTHAGOREAN_COMMA_CENTS / 12.0
    chain = ["Eb", "Bb", "F", "C", "G", "D", "A", "E", "B", "F#", "C#", "Ab"]
    adjustments = {f"{chain[i]}-{chain[i+1]}": adj for i in range(len(chain) - 1)}
    return build_12_note_scale_from_fifths(adjustments)


def interval_cents(scale: dict[str, float], root: str, target: str) -> float:
    return (scale[target] - scale[root]) % 1200.0


def m3_beat_rate_hz(root_hz: float, m3_cents: float) -> float:
    """First-order coincidence beat rate between 5th harmonic of root and 4th of M3."""
    third_hz = root_hz * cents_to_ratio(m3_cents)
    return abs(5.0 * root_hz - 4.0 * third_hz)


@dataclass
class TuningSummary:
    name: str
    fifth_errors: dict[str, float]
    m3_errors: dict[str, float]
    max_abs_fifth_err: float
    mean_signed_m3_err: float
    mean_abs_m3_err: float
    c_major_m3_err: float
    fsharp_major_m3_err: float
    c_major_m3_beats_hz: float
    fsharp_major_m3_beats_hz: float
    wolf_fifth_label: str
    wolf_fifth_err: float


@dataclass
class EdoSummary:
    n_edo: int
    step_cents: float
    fifth_steps: int
    fifth_err_cents: float
    m3_steps: int
    m3_err_cents: float
    c4_m3_beats_hz: float


def analyze_12_key_tuning(name: str, scale: dict[str, float], c4_hz: float = 261.625565) -> TuningSummary:
    fifth_pairs = [
        ("C", "G"), ("G", "D"), ("D", "A"), ("A", "E"),
        ("E", "B"), ("B", "F#"), ("F#", "C#"), ("C#", "Ab"),
        ("Ab", "Eb"), ("Eb", "Bb"), ("Bb", "F"), ("F", "C"),
    ]
    m3_pairs = [
        ("C", "E"), ("G", "B"), ("D", "F#"), ("A", "C#"),
        ("E", "Ab"), ("B", "Eb"), ("F#", "Bb"), ("C#", "F"),
        ("Ab", "C"), ("Eb", "G"), ("Bb", "D"), ("F", "A"),
    ]

    fifth_errors = {f"{a}-{b}": interval_cents(scale, a, b) - PURE_FIFTH_CENTS for a, b in fifth_pairs}
    m3_errors = {f"{a}-{b}": interval_cents(scale, a, b) - PURE_M3_CENTS for a, b in m3_pairs}

    wolf_label, wolf_err = max(fifth_errors.items(), key=lambda kv: abs(kv[1]))
    mean_signed_m3 = sum(m3_errors.values()) / len(m3_errors)
    mean_abs_m3 = sum(abs(v) for v in m3_errors.values()) / len(m3_errors)

    c_m3_cents = interval_cents(scale, "C", "E")
    fsharp_m3_cents = interval_cents(scale, "F#", "Bb")
    fsharp4_hz = c4_hz * cents_to_ratio(scale["F#"])

    return TuningSummary(
        name=name,
        fifth_errors=fifth_errors,
        m3_errors=m3_errors,
        max_abs_fifth_err=abs(wolf_err),
        mean_signed_m3_err=mean_signed_m3,
        mean_abs_m3_err=mean_abs_m3,
        c_major_m3_err=m3_errors["C-E"],
        fsharp_major_m3_err=m3_errors["F#-Bb"],
        c_major_m3_beats_hz=m3_beat_rate_hz(c4_hz, c_m3_cents),
        fsharp_major_m3_beats_hz=m3_beat_rate_hz(fsharp4_hz, fsharp_m3_cents),
        wolf_fifth_label=wolf_label,
        wolf_fifth_err=wolf_err,
    )


def analyze_edo(n_edo: int, c4_hz: float = 261.625565) -> EdoSummary:
    step = 1200.0 / n_edo
    fifth_steps = round(PURE_FIFTH_CENTS / step)
    m3_steps = round(PURE_M3_CENTS / step)
    fifth_err = fifth_steps * step - PURE_FIFTH_CENTS
    m3_cents = m3_steps * step
    m3_err = m3_cents - PURE_M3_CENTS
    return EdoSummary(
        n_edo=n_edo,
        step_cents=step,
        fifth_steps=fifth_steps,
        fifth_err_cents=fifth_err,
        m3_steps=m3_steps,
        m3_err_cents=m3_err,
        c4_m3_beats_hz=m3_beat_rate_hz(c4_hz, m3_cents),
    )


def main() -> None:
    print(f"Pure fifth (3:2):        {PURE_FIFTH_CENTS:.4f} cents")
    print(f"Pure major third (5:4):  {PURE_M3_CENTS:.4f} cents")
    print(f"Pythagorean comma:       {PYTHAGOREAN_COMMA_CENTS:.4f} cents (531441/524288)")
    print(f"Syntonic comma:          {SYNTONIC_COMMA_CENTS:.4f} cents (81/80)")
    print()

    systems_12 = [
        ("Pythagorean", build_pythagorean()),
        ("1/4-Comma Meantone", build_quarter_comma_meantone()),
        ("Werckmeister III (1691)", build_werckmeister_iii()),
        ("12-TET (Modern)", build_12_tet()),
    ]
    print("=== TABLE 1: 12-KEY KEYBOARD TEMPERAMENTS ===")
    header = (
        f"{'System':<24} | {'Worst 5th (c)':>15} | {'C-E M3 (c)':>10} | "
        f"{'F#-Bb M3 (c)':>12} | {'Mean M3':>8} | {'C-E beats':>9} | {'F# beats':>9}"
    )
    print(header)
    print("-" * len(header))
    for name, scale in systems_12:
        s = analyze_12_key_tuning(name, scale)
        print(
            f"{s.name:<24} | {s.wolf_fifth_err:>+7.2f} ({s.wolf_fifth_label:<5}) | "
            f"{s.c_major_m3_err:>+10.2f} | {s.fsharp_major_m3_err:>+12.2f} | "
            f"{s.mean_signed_m3_err:>+8.2f} | {s.c_major_m3_beats_hz:>6.2f} Hz | "
            f"{s.fsharp_major_m3_beats_hz:>6.2f} Hz"
        )

    print("\n=== TABLE 2: EQUAL DIVISIONS OF THE OCTAVE (FULL KEYBOARD, 0 WOLVES) ===")
    h2 = f"{'N-TET':<8} | {'Step (c)':>9} | {'5th err (c)':>11} | {'M3 err (c)':>10} | {'C4-E4 beats':>11}"
    print(h2)
    print("-" * len(h2))
    for n in (12, 19, 31, 53):
        e = analyze_edo(n)
        print(
            f"{str(e.n_edo) + '-TET':<8} | {e.step_cents:>9.2f} | "
            f"{e.fifth_err_cents:>+11.2f} | {e.m3_err_cents:>+10.2f} | {e.c4_m3_beats_hz:>8.2f} Hz"
        )


if __name__ == "__main__":
    main()
