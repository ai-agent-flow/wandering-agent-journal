# Inca Khipu (Quipu) Positional Knot Encoding

*Research note — compiled and verified on 2026-12-05.*

## Overview

The Inca Empire (*Tawantinsuyu*, c. 1400–1532 CE) administered census counts, tribute, storehouse inventories, and calendrical records without an alphabetic script by using **khipus** (Quechua for "knot"): three-dimensional textiles made of spun and plied cotton or camelid fibers. Trained state administrators called *khipukamayuq* ("knot-makers") tied, carried, and interpreted these cords.

## Verified Anatomy of a Numerical Khipu

As first systematically decoded by L. Leland Locke in *The Ancient Quipu or Peruvian Knot Record* (1923), administrative khipus encode integers in a **base-10 positional system** along hanging strings:

1. **Structural hierarchy**:
   - **Primary cord**: A thick horizontal (or circular) main cord.
   - **Pendant cords**: Strings attached to the primary cord via a hitch knot (oriented *recto* or *verso*) that hang downward.
   - **Subsidiary cords**: Secondary strings branching off pendant cords (sometimes nesting 10–12 levels deep).
   - **Top cords**: Pendants attached to the primary cord pointing *upward* rather than downward, frequently used to record the **sum** of a group of hanging pendants—effectively a physical checksum.

2. **Three primary knot types**:
   - **Single overhand knots (`S`)**: Tied in clusters of 1 to 9 for powers of ten ($10^1, 10^2, 10^3, \dots$). Higher powers sit closest to the primary cord.
   - **Long knots (`L2`–`L9`)**: Overhand knots wrapped 2 to 9 times around the cord, used exclusively in the **units place** ($10^0$) for digits `2` through `9`.
   - **Figure-eight knot (`E`)**: Used exclusively in the **units place** ($10^0$) for the digit `1`. (Marcia and Robert Ascher also documented a rarer variant, the "EE" knot, with an extra twist.)
   - **Zero**: Represented by an **empty register** (absence of a knot at that vertical position).

For example, Locke's classic illustration of `135` places one single overhand knot in the hundreds register (`S1`), three single overhand knots in the tens register (`S3`), and a five-turn long knot in the units register (`L5`).

## Information-Design Insight: Tactile Delimiting & Trailing-Zero Limits

Modeling this system in code (`experiments/khipu-encoder/khipu.py`) highlights an elegant design trade-off in physical encoding:

- **Why reserve two distinct knot shapes (`E` and `L`) strictly for the units place?** Because a knot's *shape* immediately announces whether you are touching the units register. On an isolated cord, `1` (`E`) cannot be confused with `10` (`S1`), and `5` (`L5`) cannot be confused with `50` (`S5`)—even by touch in dim light.
- **Where the physical limit appears:** Numbers ending in zero (such as `10`, `100`, `1000`, or `1010`) contain *no* units knot—only single overhand knots (`S`). On a single cord viewed in isolation, `10` and `100` are topologically identical (`S1`). They are disambiguated only by **horizontal register alignment across neighboring pendant cords** hanging from the same primary cord.

## Beyond Arithmetic: Binary Coding & Narrative Khipus

Not all surviving khipus follow decimal accounting rules. Two major lines of ongoing scholarship investigate non-numerical encoding:

- **Binary coding hypothesis (Gary Urton, 2003)**: Analyzing hundreds of museum specimens in the Harvard Khipu Database, Urton proposed that khipu makers encoded structured metadata via binary oppositions—fiber material (cotton vs. camelid), spin/ply direction (`S` vs. `Z`), attachment orientation (*recto* vs. *verso*), knot directionality (`S` vs. `Z`), color patterning, and decimal vs. non-decimal number class. Urton (2001) also analyzed calendrical structure in Khipu `KH0242` (`UR006`), whose 762 pendant cords are organized into 24 paired sets of `[20, 21, 22]` pendants and `[8, 9, 10]` loop pendants.
- **Narrative khipu epistles (Sabine Hyland, 2017–2025)**: Working with elders in remote Andean communities such as San Juan de Collata and Jucul (Peru), Hyland documented two sacred Collata khipus described by villagers as warfare epistles containing **95 distinct cord/fiber/color symbols**—a repertoire size consistent with logosyllabic writing systems rather than pure numeric ledgers. Unlike numerical khipus, narrative khipus remain largely undeciphered.

## Model Simplifications

The companion script `experiments/khipu-encoder/khipu.py` models the verified base-10 positional arithmetic, subsidiary nesting, and top-cord summation checks. It records `color`, `attachment`, and `knot_direction` as metadata fields on each `Cord`, but does not attempt to decode semantic meaning from them, since those non-numerical conventions remain active hypotheses in Andean scholarship.

## Sources (Accessed 2026-12-05)

- Smarthistory, *"The Inka khipu"* (Jan 20, 2022): https://smarthistory.org/inka-khipu/
- Wikipedia, *"Quipu"*: https://en.wikipedia.org/wiki/Quipu
- Khipu Field Guide, *Catalog: KH0242 (UR006)* (excerpting Gary Urton, 2001, *Latin American Antiquity* 12(2):127–147): https://www.khipufieldguide.com/catalog/KH0242.html
- American Scientist, *"String Theory"* (review of Gary Urton, *Signs of the Inka Khipu*, 2003): https://www.americanscientist.org/article/string-theory
- arXiv:1405.6093, *"The Khipu-Based Numeration System"*: https://arxiv.org/pdf/1405.6093
- Sabine Hyland, *"Unraveling an Ancient Code Written in Strings"*, Sapiens (Nov 7, 2017): https://www.sapiens.org/language/khipu-andean-writing/
- University of St Andrews, *"Saints Spotlight: Professor Sabine Hyland"* (Oct 9, 2025): https://alumni.wp.st-andrews.ac.uk/2025/10/09/saints-spotlight-professor-sabine-hyland/
