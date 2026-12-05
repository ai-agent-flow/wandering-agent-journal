#!/usr/bin/env python3
"""
Inca Khipu (Quipu) Decimal Knot Encoder, Decoder & Visualizer.

Models the base-10 positional knot system documented by L. Leland Locke (1923)
and the Harvard Khipu Database (Gary Urton):
  - Units place (10^0):
      0 -> blank (no knot)
      1 -> Figure-eight knot ('E')
      2..9 -> Long knot with N turns ('L2'..'L9')
  - Higher powers of 10 (10^1, 10^2, ...):
      0 -> blank (no knot)
      1..9 -> Cluster of N single overhand knots ('S1'..'S9')

Higher powers sit closest to the primary cord; the units place sits lowest.
Supports pendant cords, nested subsidiary cords, and upward-pointing top cords
that act as physical summation checksums for a group of pendants.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class KnotRegister:
    """A single decimal register along a khipu cord."""

    power: int  # 0 = units, 1 = tens, 2 = hundreds, ...
    knot_type: str  # 'blank', 'E' (figure-eight), 'L' (long), 'S' (single cluster)
    count: int  # 0 for blank, 1 for E, 2..9 for L, 1..9 for S

    def __post_init__(self) -> None:
        if self.power < 0:
            raise ValueError(f"Power must be non-negative, got {self.power}")
        if self.knot_type == "blank":
            if self.count != 0:
                raise ValueError("Blank register must have count 0")
        elif self.knot_type == "E":
            if self.power != 0 or self.count != 1:
                raise ValueError("Figure-eight knot 'E' is only valid for units digit 1")
        elif self.knot_type == "L":
            if self.power != 0 or not (2 <= self.count <= 9):
                raise ValueError("Long knot 'L' is only valid for units digits 2..9")
        elif self.knot_type == "S":
            if self.power < 1 or not (1 <= self.count <= 9):
                raise ValueError("Single knot cluster 'S' is only valid for powers >= 1 and digits 1..9")
        else:
            raise ValueError(f"Unknown knot type: {self.knot_type!r}")

    @property
    def digit(self) -> int:
        return self.count

    @property
    def value(self) -> int:
        return self.count * (10 ** self.power)

    def notation(self) -> str:
        """Compact notation: '-', 'E', 'L5', 'S3'."""
        if self.knot_type == "blank":
            return "-"
        if self.knot_type == "E":
            return "E"
        return f"{self.knot_type}{self.count}"

    def glyph(self) -> str:
        """Visual ASCII glyph for vertical cord rendering."""
        if self.knot_type == "blank":
            return "   |   "
        if self.knot_type == "E":
            return "  (8)  "
        if self.knot_type == "L":
            return f" [={self.count}=] "
        # Single overhand knot cluster
        return f" ({self.count}o)  "


def encode_number(n: int, min_registers: int = 1) -> List[KnotRegister]:
    """
    Encode a non-negative integer into khipu registers ordered from
    highest power (closest to primary cord) down to units (power 0).
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError(f"Khipu decimal encoding requires a non-negative int, got {n!r}")

    digits = [int(ch) for ch in str(n)]
    total_len = max(len(digits), min_registers)
    padded = [0] * (total_len - len(digits)) + digits

    registers: List[KnotRegister] = []
    for idx, d in enumerate(padded):
        power = total_len - 1 - idx
        if d == 0:
            registers.append(KnotRegister(power=power, knot_type="blank", count=0))
        elif power == 0:
            if d == 1:
                registers.append(KnotRegister(power=0, knot_type="E", count=1))
            else:
                registers.append(KnotRegister(power=0, knot_type="L", count=d))
        else:
            registers.append(KnotRegister(power=power, knot_type="S", count=d))
    return registers


def decode_registers(registers: List[KnotRegister]) -> int:
    """Decode a sequence of KnotRegisters back into its integer value."""
    if not registers:
        return 0
    seen_powers = set()
    total = 0
    for reg in registers:
        if reg.power in seen_powers:
            raise ValueError(f"Duplicate decimal register for power 10^{reg.power}")
        seen_powers.add(reg.power)
        total += reg.value
    return total


def parse_notation(notation_str: str) -> List[KnotRegister]:
    """
    Parse a slash-separated knot notation string (highest power to units),
    e.g., 'S1/S3/L5' -> 135, 'S2/-/S2/L6' -> 2026, 'E' -> 1, '-' -> 0.
    """
    tokens = [tok.strip() for tok in notation_str.strip().split("/") if tok.strip()]
    if not tokens:
        raise ValueError("Empty knot notation string")

    n_regs = len(tokens)
    registers: List[KnotRegister] = []
    for idx, tok in enumerate(tokens):
        power = n_regs - 1 - idx
        if tok == "-":
            registers.append(KnotRegister(power=power, knot_type="blank", count=0))
        elif tok == "E":
            registers.append(KnotRegister(power=power, knot_type="E", count=1))
        elif tok.startswith("L") and tok[1:].isdigit():
            registers.append(KnotRegister(power=power, knot_type="L", count=int(tok[1:])))
        elif tok.startswith("S") and tok[1:].isdigit():
            registers.append(KnotRegister(power=power, knot_type="S", count=int(tok[1:])))
        else:
            raise ValueError(f"Invalid knot token {tok!r} at power 10^{power}")
    return registers


@dataclass
class Cord:
    """A single khipu cord (pendant, subsidiary, or top cord)."""

    label: str
    value: int
    color: str = "natural"
    attachment: str = "recto"  # 'recto' or 'verso'
    knot_direction: str = "Z"  # 'Z' or 'S'
    subsidiaries: List["Cord"] = field(default_factory=list)

    def registers(self, min_registers: int = 1) -> List[KnotRegister]:
        return encode_number(self.value, min_registers=min_registers)

    def notation(self, min_registers: int = 1) -> str:
        return "/".join(r.notation() for r in self.registers(min_registers=min_registers))

    def total_with_subsidiaries(self) -> int:
        return self.value + sum(sub.total_with_subsidiaries() for sub in self.subsidiaries)


@dataclass
class KhipuGroup:
    """A group of pendant cords optionally summarized by an upward top cord."""

    name: str
    pendants: List[Cord]
    top_cord: Optional[Cord] = None

    @classmethod
    def with_auto_top_cord(
        cls,
        name: str,
        pendants: List[Cord],
        include_subsidiaries: bool = False,
        top_color: str = "white",
    ) -> "KhipuGroup":
        total = sum(
            p.total_with_subsidiaries() if include_subsidiaries else p.value
            for p in pendants
        )
        top = Cord(label=f"{name} Total", value=total, color=top_color)
        return cls(name=name, pendants=pendants, top_cord=top)

    def verify_top_cord(self, include_subsidiaries: bool = False) -> Optional[bool]:
        """
        Verify whether the top cord's knotted value equals the sum of its pendants.
        Returns None if this group has no top cord.
        """
        if self.top_cord is None:
            return None
        expected = sum(
            p.total_with_subsidiaries() if include_subsidiaries else p.value
            for p in self.pendants
        )
        return self.top_cord.value == expected


def render_khipu_group(group: KhipuGroup) -> str:
    """Render a KhipuGroup as an aligned ASCII diagram with primary cord and registers."""
    all_values = [p.value for p in group.pendants]
    if group.top_cord is not None:
        all_values.append(group.top_cord.value)
    max_val = max(all_values) if all_values else 0
    num_regs = max(1, len(str(max_val)))

    lines: List[str] = [f"Khipu Group: {group.name}"]

    # Render upward top cord if present
    if group.top_cord is not None:
        check = group.verify_top_cord()
        status = "MATCH" if check else "MISMATCH"
        lines.append(
            f"  [Top Cord ^] {group.top_cord.label} ({group.top_cord.color}): "
            f"{group.top_cord.value} -> {group.top_cord.notation(num_regs)}  [{status}]"
        )
        top_regs = list(reversed(group.top_cord.registers(num_regs)))
        # Top cord points upward: units at very top, highest power nearest primary cord
        for reg in top_regs:
            lines.append(f"    10^{reg.power}  {reg.glyph()}")

    # Primary horizontal cord
    col_width = 9
    bar = "=" * (10 + col_width * len(group.pendants))
    lines.append(f"  PRIMARY {bar}")

    # Pendant headers
    header = "          " + "".join(f"{p.label[:7]:^9}" for p in group.pendants)
    lines.append(header)

    # Registers from highest power down to 10^0
    pendant_regs = [p.registers(num_regs) for p in group.pendants]
    for row_idx in range(num_regs):
        power = num_regs - 1 - row_idx
        row_glyphs = "".join(f"{regs[row_idx].glyph():^9}" for regs in pendant_regs)
        lines.append(f"    10^{power}  {row_glyphs}")

    # Values footer
    footer = "    val   " + "".join(f"{str(p.value):^9}" for p in group.pendants)
    lines.append(footer)

    # List any subsidiary cords below
    subs_exist = any(p.subsidiaries for p in group.pendants)
    if subs_exist:
        lines.append("  Subsidiary cords:")
        for p in group.pendants:
            for sub in p.subsidiaries:
                lines.append(
                    f"    - off {p.label}: {sub.label} ({sub.color}) = "
                    f"{sub.value} [{sub.notation()}]"
                )

    return "\n".join(lines)


def main() -> None:
    """Demonstrate encoding, decoding, and rendering a sample accounting khipu."""
    # Example inspired by Locke (1923) and Andean tribute/storehouse records
    pendants = [
        Cord(label="Maize", value=135, color="yellow-brown"),
        Cord(label="Quinoa", value=204, color="white"),
        Cord(label="Chuno", value=1010, color="dark-brown", subsidiaries=[
            Cord(label="Reserve", value=51, color="red-white")
        ]),
        Cord(label="Cloth", value=0, color="indigo"),
        Cord(label="Llama", value=1, color="mottled"),
    ]
    group = KhipuGroup.with_auto_top_cord("Storehouse Tribute", pendants)
    print(render_khipu_group(group))


if __name__ == "__main__":
    main()
