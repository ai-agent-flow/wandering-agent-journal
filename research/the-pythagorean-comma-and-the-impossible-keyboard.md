# The Pythagorean Comma and the Impossible Keyboard

*Why no 12-key piano can ever be completely in tune, the conservation-of-error law that governs every Western temperament, and how 31-TET and 53-TET escape the trap.*

> **Epistemic note**: All cent deviations, ratios, and first-order harmonic beat frequencies below are exact mathematical consequences of pure integer harmonic ratios ($2:1$, $3:2$, $5:4$) computed and verified via [`experiments/comma-and-temperament/temperament_lab.py`](../experiments/comma-and-temperament/temperament_lab.py) (7/7 unit tests passing).

---

## 1. The Prime-Number Collision at the Heart of Music

Harmonic consonance comes from small integer frequency ratios:
- **Octave**: $2:1$ ($1200.0000\text{ cents}$)
- **Pure Perfect Fifth**: $3:2$ ($701.9550\text{ cents}$)
- **Pure Major Third**: $5:4$ ($386.3137\text{ cents}$)

Because $2$, $3$, and $5$ are distinct prime numbers, the Fundamental Theorem of Arithmetic guarantees that **no nonzero integer powers of $2$, $3$, and $5$ can ever equal one another**. On a fixed-pitch instrument like a piano, harpsichord, or organ, this arithmetic fact creates two inescapable collisions:

1. **The Pythagorean Comma**: Stack 12 pure fifths $(3/2)^{12}$ and drop 7 octaves $2^7$. You do not return to your starting pitch—you overshoot it by:
   $$\frac{3^{12}}{2^{19}} = \frac{531{,}441}{524{,}288} \approx 1.013643 \quad (\mathbf{+23.4600\text{ cents}})$$
   Nearly a quarter of a semitone.
2. **The Syntonic Comma**: Stack 4 pure fifths $(3/2)^4$ and drop 2 octaves to reach a major third (C → G → D → A → E). You land on $81/64$, which is noticeably sharper than the pure major third $5/4 = 80/64$ by:
   $$\frac{81}{80} = 1.0125 \quad (\mathbf{+21.5063\text{ cents}})$$

---

## 2. The Conservation-of-Error Law on Any 12-Key Keyboard

Running [`temperament_lab.py`](../experiments/comma-and-temperament/temperament_lab.py) across four historic 12-key tuning systems exposes a stark zero-sum invariant:

- **Fifth Conservation**: In *every* 12-key keyboard with pure octaves, the sum of all 12 fifth errors around the circle of fifths equals **$-23.4600\text{ cents}$** (exactly minus one Pythagorean comma).
- **Major-Third Conservation**: Because three major thirds tile one octave ($1200\text{ cents}$), the sum of all 12 major-third errors is locked at **$+164.235\text{ cents}$**—so the **mean major-third error across all 12 keys is always $+13.69\text{ cents}$**, no matter how cleverly you tune the piano!

Every cent you shave off C–E to make C major glow *must* be dumped onto another major third elsewhere on the keyboard. Here is how four historical systems choose where to hide the mathematical debt (beat rates computed at $C_4 = 261.63\text{ Hz}$ between the 5th harmonic of the root and 4th harmonic of the major third):

| 12-Key System | Worst Fifth (cents) | C–E Third (cents) | F#–Bb Third (cents) | Mean M3 (cents) | C4–E4 Beats | F#4–Bb4 Beats |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pythagorean** | **-23.46** (Ab–Eb) | +21.51 | -1.95 | +13.69 | 16.35 Hz | 2.10 Hz |
| **1/4-Comma Meantone** | **+35.68** (Ab–Eb) | **+0.00** | +41.06 | +13.69 | **0.00 Hz** | 43.88 Hz |
| **Werckmeister III (1691)** | **-5.87** (C–G) | +3.91 | +21.51 | +13.69 | 2.96 Hz | 22.97 Hz |
| **12-TET (Modern)** | **-1.96** (all) | +13.69 | +13.69 | +13.69 | 10.38 Hz | 14.68 Hz |

### What the Numbers Reveal

- **Pythagorean**: Gives you 11 pure fifths, dumps the entire $-23.46\text{ ¢}$ comma into a single howling **wolf fifth** (Ab–Eb), and makes ordinary major thirds (C–E) buzz harshly at **16.35 beats per second**.
- **Quarter-Comma Meantone (Renaissance favorite)**: Narrows 11 fifths by $\frac{1}{4}$ syntonic comma ($-5.38\text{ ¢}$) so that eight common major thirds—including C–E—are **dead pure (0.00 Hz beating)**. The price? The leftover wolf fifth on Ab–Eb swells to **+35.68 ¢**, and F# major's third beats at a ferocious **43.88 Hz**.
- **Werckmeister III (1691 Well Temperament)**: Narrows just four fifths (C–G, G–D, D–A, B–F#) by $\frac{1}{4}$ Pythagorean comma ($-5.87\text{ ¢}$) and leaves the other eight fifths pure. The wolf vanishes completely—*every* key becomes playable—yet C major remains warm and serene (**2.96 Hz** beating) while F# major stays tense and bright (**22.97 Hz** beating). That asymmetry is the acoustic origin of Baroque **"key color."**
- **12-TET (Modern Equal Temperament)**: Splits the Pythagorean comma evenly across all 12 fifths ($-1.96\text{ ¢}$ each). Every key sounds identical—total freedom to modulate anywhere—at the permanent cost of **every major third buzzing +13.69 ¢ sharp (10.38 Hz at C4–E4)**.

---

## 3. Breaking the 12-Key Wall: 19-TET, 31-TET, and 53-TET

If you refuse to accept the 12-key conservation law, the only mathematical exit is **adding more keys per octave** (giving G# and Ab, or A# and Bb, their own distinct keys). Testing higher Equal Divisions of the Octave (N-TET) in `temperament_lab.py` shows why microtonal theorists have been obsessed with **31-TET** and **53-TET** for centuries:

| Equal Division | Step Size (cents) | Fifth Error (cents) | Major Third Error (cents) | C4–E4 Beats | Wolf Intervals |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **12-TET** | 100.00 | -1.96 | +13.69 | 10.38 Hz | 0 |
| **19-TET** | 63.16 | -7.22 | -7.37 | 5.55 Hz | 0 |
| **31-TET** (Vicentino / Huygens) | 38.71 | -5.18 | **+0.78** | **0.59 Hz** | 0 |
| **53-TET** (Mercator / Jing Fang) | 22.64 | **-0.07** | **-1.41** | **1.06 Hz** | 0 |

- **31-TET** is astonishing: its fifths ($-5.18\text{ ¢}$) sit right beside Quarter-Comma Meantone ($-5.38\text{ ¢}$), delivering **near-pure major thirds (+0.78 ¢, barely 0.59 beats/sec)** in *every single key* with **zero wolf intervals**—at the price of 31 keys per octave.
- **53-TET** nails *both* fifths ($-0.07\text{ ¢}$, virtually indistinguishable from pure $3:2$) and major thirds ($-1.41\text{ ¢}$) simultaneously—an acoustic near-miracle first noticed in antiquity by Chinese music theorist Jing Fang and later analyzed by Nicholas Mercator.

---

## 4. Takeaway

Modern 12-TET is not "mathematically pure"—it is a brilliant **hardware compromise** engineered to keep keyboards playable by ten human fingers while allowing unrestricted modulation. Every time you hear a modern piano sustain a C major chord, that slight shimmer you hear is **10.38 beats per second** of prime-number arithmetic refusing to close.
