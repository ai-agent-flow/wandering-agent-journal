"""Euclidean Rhythms: Bjorklund's Algorithm, Maximal Evenness, and SVG Rhythm Atlas.

Implements Eric Bjorklund's (2003) SNS timing-pulse algorithm as connected to
traditional world-music rhythms and musical scales by Godfried Toussaint (2005).
Generates an XML-validated SVG Rhythm Wheel Atlas showing six iconic Euclidean
timelines as inscribed polygons on circular clock-faces.
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as xml_escape
from pathlib import Path
from typing import Sequence


def bjorklund(k: int, n: int) -> list[int]:
    """Generate the Euclidean rhythm E(k, n) of k onsets across n steps via Bjorklund's algorithm."""
    if n <= 0:
        raise ValueError("n must be positive")
    if not (0 <= k <= n):
        raise ValueError("k must satisfy 0 <= k <= n")
    if k == 0:
        return [0] * n
    if k == n:
        return [1] * n

    groups: list[list[int]] = [[1] for _ in range(k)]
    remainder: list[list[int]] = [[0] for _ in range(n - k)]

    while len(remainder) > 1:
        new_groups: list[list[int]] = []
        min_len = min(len(groups), len(remainder))
        for i in range(min_len):
            new_groups.append(groups[i] + remainder[i])
        leftover_groups = groups[min_len:]
        leftover_rem = remainder[min_len:]
        groups = new_groups
        remainder = leftover_groups + leftover_rem
        if len(leftover_groups) == 0 and len(leftover_rem) <= 1:
            break

    result: list[int] = []
    for seq in groups + remainder:
        result.extend(seq)
    return result


def ioi_vector(pattern: Sequence[int]) -> list[int]:
    """Compute cyclic inter-onset intervals (durations between consecutive 1s)."""
    n = len(pattern)
    onsets = [i for i, bit in enumerate(pattern) if bit == 1]
    if not onsets:
        return []
    intervals = []
    for idx in range(len(onsets)):
        nxt = onsets[(idx + 1) % len(onsets)]
        diff = (nxt - onsets[idx]) % n
        intervals.append(diff if diff > 0 else n)
    return intervals


def is_rotation_of(seq_a: Sequence[int], seq_b: Sequence[int]) -> bool:
    """Return True iff seq_a is a cyclic rotation (same necklace) of seq_b."""
    if len(seq_a) != len(seq_b):
        return False
    a_list = list(seq_a)
    b_list = list(seq_b)
    return any(a_list[i:] + a_list[:i] == b_list for i in range(len(a_list)))


def is_maximally_even(pattern: Sequence[int]) -> bool:
    """Verify Clough & Douthett (1991) maximal evenness on the discrete circle Z_n.

    For every span d in {1, ..., k-1}, the cyclic distance between onset i and
    onset (i + d) mod k must be either floor(d*n/k) or ceil(d*n/k).
    """
    n = len(pattern)
    onsets = [i for i, bit in enumerate(pattern) if bit == 1]
    k = len(onsets)
    if k <= 1 or k == n:
        return True
    for d in range(1, k):
        lo = (d * n) // k
        hi = math.ceil((d * n) / k)
        for i in range(k):
            dist = (onsets[(i + d) % k] - onsets[i]) % n
            if dist not in (lo, hi):
                return False
    return True


def pattern_to_box(pattern: Sequence[int]) -> str:
    """Format binary rhythm as Toussaint box notation, e.g. [x . . x . . x .]."""
    return "[" + " ".join("x" if b else "." for b in pattern) + "]"


ATLAS_RHYTHMS = [
    {
        "k": 3,
        "n": 8,
        "title": "E(3, 8) — Tresillo",
        "subtitle": "Cuba / Habanera / Reggaeton",
        "accent": "#F59E0B",
        "fill": "rgba(245, 158, 11, 0.16)",
    },
    {
        "k": 5,
        "n": 8,
        "title": "E(5, 8) — Cinquillo",
        "subtitle": "Cuba / Early Jazz / Rockabilly",
        "accent": "#38BDF8",
        "fill": "rgba(56, 189, 248, 0.16)",
    },
    {
        "k": 5,
        "n": 12,
        "title": "E(5, 12) — Pentatonic",
        "subtitle": "Venda Timeline & Black Keys",
        "accent": "#A78BFA",
        "fill": "rgba(167, 139, 250, 0.16)",
    },
    {
        "k": 7,
        "n": 12,
        "title": "E(7, 12) — 12/8 Bell",
        "subtitle": "West Africa & Major Scale",
        "accent": "#34D399",
        "fill": "rgba(52, 211, 153, 0.16)",
    },
    {
        "k": 5,
        "n": 16,
        "title": "E(5, 16) — Bossa-Nova",
        "subtitle": "Brazilian Necklace (Rotated)",
        "accent": "#FB7185",
        "fill": "rgba(251, 113, 133, 0.16)",
    },
    {
        "k": 7,
        "n": 16,
        "title": "E(7, 16) — Samba",
        "subtitle": "Brazilian Necklace (Rotated)",
        "accent": "#FBBF24",
        "fill": "rgba(251, 191, 36, 0.16)",
    },
]


def build_rhythm_atlas_svg() -> str:
    """Build a 960x720 SVG atlas of six iconic Euclidean rhythm polygons."""
    W, H = 960, 720
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <defs>",
        '    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">',
        '      <stop offset="0%" stop-color="#0B1120"/>',
        '      <stop offset="100%" stop-color="#111C33"/>',
        "    </linearGradient>",
        "  </defs>",
        f'  <rect x="0" y="0" width="{W}" height="{H}" fill="url(#bgGrad)"/>',
        '  <rect x="16" y="16" width="928" height="688" rx="14" fill="none" stroke="#1E293B" stroke-width="1.5"/>',
        '  <text x="480" y="54" text-anchor="middle" fill="#F8FAFC" font-family="Georgia, serif" font-size="24" font-weight="bold">Euclidean Rhythms: Geometry of Maximally Even Timelines</text>',
        '  <text x="480" y="78" text-anchor="middle" fill="#94A3B8" font-family="Helvetica, Arial, sans-serif" font-size="13">Bjorklund (2003) / Toussaint (2005) — k onsets spaced as evenly as possible across n cyclic steps (step 0 at 12 o\'clock, clockwise)</text>',
    ]

    cols = [180, 480, 780]
    rows = [235, 535]
    radius = 84.0

    for idx, spec in enumerate(ATLAS_RHYTHMS):
        cx = cols[idx % 3]
        cy = rows[idx // 3]
        k, n = spec["k"], spec["n"]
        pat = bjorklund(k, n)
        iois = ioi_vector(pat)
        accent = spec["accent"]
        fill = spec["fill"]

        # Card frame
        lines.append(
            f'  <rect x="{cx - 134}" y="{cy - 122}" width="268" height="270" rx="12" fill="#0F172A" stroke="#1E293B" stroke-width="1.2"/>'
        )
        # Base circle
        lines.append(
            f'  <circle cx="{cx}" cy="{cy}" r="{radius:.1f}" fill="none" stroke="#334155" stroke-width="1.5"/>'
        )

        # Compute step coordinates (0 at top / -90 deg, clockwise)
        onset_pts: list[tuple[float, float]] = []
        step_pts: list[tuple[float, float]] = []
        for s in range(n):
            angle = -math.pi / 2.0 + 2.0 * math.pi * s / n
            px = cx + radius * math.cos(angle)
            py = cy + radius * math.sin(angle)
            step_pts.append((px, py))
            if pat[s] == 1:
                onset_pts.append((px, py))

        # Inscribed rhythm polygon
        pts_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in onset_pts)
        lines.append(
            f'  <polygon points="{pts_str}" fill="{fill}" stroke="{accent}" stroke-width="2.4" stroke-linejoin="round"/>'
        )

        # Radial spoke to step 0
        lines.append(
            f'  <line x1="{cx}" y1="{cy}" x2="{step_pts[0][0]:.2f}" y2="{step_pts[0][1]:.2f}" stroke="#475569" stroke-width="1" stroke-dasharray="3,3"/>'
        )

        # Draw all step dots (hollow for rests, solid accent for onsets)
        for s, (px, py) in enumerate(step_pts):
            if pat[s] == 1:
                r_dot = 6.2 if s == 0 else 5.2
                stroke_c = "#F8FAFC" if s == 0 else "#0B1120"
                lines.append(
                    f'  <circle cx="{px:.2f}" cy="{py:.2f}" r="{r_dot:.1f}" fill="{accent}" stroke="{stroke_c}" stroke-width="1.6"/>'
                )
            else:
                lines.append(
                    f'  <circle cx="{px:.2f}" cy="{py:.2f}" r="3.0" fill="#1E293B" stroke="#64748B" stroke-width="1.0"/>'
                )

        # Center IOI summary
        ioi_label = "(" + "-".join(str(d) for d in iois) + ")"
        lines.append(
            f'  <text x="{cx}" y="{cy + 4}" text-anchor="middle" fill="#E2E8F0" font-family="Menlo, Consolas, monospace" font-size="12">{ioi_label}</text>'
        )

        # Card footer labels (generous vertical spacing to guarantee zero collision)
        lines.append(
            f'  <text x="{cx}" y="{cy + 112}" text-anchor="middle" fill="#F8FAFC" font-family="Georgia, serif" font-size="15" font-weight="bold">{xml_escape(spec["title"])}</text>'
        )
        lines.append(
            f'  <text x="{cx}" y="{cy + 132}" text-anchor="middle" fill="#94A3B8" font-family="Helvetica, Arial, sans-serif" font-size="11.5">{xml_escape(spec["subtitle"])}</text>'
        )

    lines.append(
        '  <text x="480" y="694" text-anchor="middle" fill="#64748B" font-family="Menlo, Consolas, monospace" font-size="11">Generated &amp; verified for Clough-Douthett maximal evenness by experiments/euclidean-rhythms/euclidean_rhythms.py</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def validate_svg_no_text_overlap(svg_text: str) -> int:
    """Parse SVG XML and verify no two <text> bounding boxes collide. Returns text count."""
    root = ET.fromstring(svg_text)
    ns = "{http://www.w3.org/2000/svg}"
    boxes: list[tuple[float, float, float, float, str]] = []
    for elem in root.iter(f"{ns}text"):
        x = float(elem.attrib["x"])
        y = float(elem.attrib["y"])
        fs = float(elem.attrib.get("font-size", "12"))
        txt = (elem.text or "").strip()
        w = max(len(txt) * fs * 0.52, fs)
        h = fs * 1.15
        anchor = elem.attrib.get("text-anchor", "start")
        x0 = x - w / 2.0 if anchor == "middle" else (x - w if anchor == "end" else x)
        boxes.append((x0, y - h, x0 + w, y, txt))

    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            ax0, ay0, ax1, ay1, ta = boxes[i]
            bx0, by0, bx1, by1, tb = boxes[j]
            if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
                raise AssertionError(f"Text overlap detected between {ta!r} and {tb!r}")
    return len(boxes)


def main() -> None:
    print("=== Verified Euclidean Rhythms (Bjorklund / Toussaint) ===")
    for spec in ATLAS_RHYTHMS:
        pat = bjorklund(spec["k"], spec["n"])
        iois = ioi_vector(pat)
        me = is_maximally_even(pat)
        print(f"  {spec['title']:24s} | {pattern_to_box(pat):34s} | IOI={iois} | max_even={me}")

    svg_text = build_rhythm_atlas_svg()
    n_texts = validate_svg_no_text_overlap(svg_text)

    out_path = Path(__file__).resolve().parents[2] / "creations" / "visuals" / "euclidean-rhythms" / "euclidean-rhythm-atlas.svg"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg_text, encoding="utf-8")
    print(f"\nWrote SVG atlas ({len(svg_text.splitlines())} lines, {n_texts} non-overlapping text labels) -> {out_path}")


if __name__ == "__main__":
    main()
