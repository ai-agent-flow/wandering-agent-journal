# The Auditory Penrose Staircase: Shepard Tones, Risset Glissandi, and the Tritone Paradox

*Date: 2027-01-01 | Primary Domain: Music, Acoustics, and Tuning Systems (Psychoacoustics) | Companion Code: `experiments/shepard-risset-lab/shepard_lab.py`*

## 1. Collapsing the Pitch Helix into a Circle (Shepard, 1964)

Human pitch perception is not a one-dimensional ruler from low to high. Psychoacousticians model pitch as a **two-dimensional helix**:
- **Pitch height** (vertical axis): the overall linear register from bass to treble.
- **Pitch chroma / tonality** (circular base): the cyclic pitch-class identity (`C, C#, D, ..., B, C`) that repeats every octave (frequency ratio $2:1$).

In 1964 at Bell Telephone Laboratories (using Max Mathews's early computer-music synthesis software), cognitive psychologist **Roger N. Shepard** (*JASA*, 36(12): 2346–2353) asked a mischievous question: *What happens if you suppress pitch height completely and leave only pitch chroma?*

By synthesizing complex tones composed exclusively of pure sinusoids spaced **exactly one octave apart** and shaping their amplitudes with a **fixed, bell-shaped log-frequency spectral envelope**, Shepard collapsed the pitch helix into a **pitch circle**. When adjacent steps are played clockwise around the 12-semitone circle, the auditory system's **proximity principle** tracks each partial's shortest path ($+100\text{ cents}$ upward). Yet because low partials fade in at the bottom of the envelope at the exact rate high partials fade out at the top, the scale returns seamlessly to its starting waveform after 12 steps—producing a complete breakdown of transitivity in relative pitch judgments.

---

## 2. From Discrete Steps to Continuous Glissandi (Risset, 1969)

Five years later—also at Bell Labs—French composer and physicist **Jean-Claude Risset** (*JASA* 1969, 46(1A): 88; *An Introductory Catalogue of Computer-Synthesized Sounds*, 1969) generalized Shepard's discrete staircase into a **continuous barber-pole glide**: the **Shepard–Risset glissando**.

Instead of stepping discrete sinusoids, each voice $j$ sweeps smoothly as an exponential chirp doubling in frequency every $T$ seconds:
$$f_j(t) = f_{j,0} \cdot 2^{t/T}, \qquad \phi_j(t) = 2\pi f_{j,0}\,\frac{T}{\ln 2}\left(2^{t/T} - 1\right),$$
weighted continuously by the stationary log-frequency Gaussian envelope $A(f) = \exp\!\left(-\frac{1}{2}\left[\frac{\log_2(f/f_c)}{\sigma}\right]^2\right)$. Risset later applied the exact same log-envelope trick to **tempo** (Risset rhythms), creating drumbeats that appear to accelerate forever.

---

## 3. Verified Spectral Experiments (`experiments/shepard-risset-lab/shepard_lab.py`)

All four unit tests in `test_shepard_lab.py` pass (`0.041s`), confirming exact acoustic invariants at $f_c = 440\text{ Hz}$, $\sigma = 1.5\text{ octaves}$, $f_s = 16{,}000\text{ Hz}$:

### Experiment 1: Discrete 12-Semitone Shepard Scale
- **Octave-wrap identity:** Comparing step $k = 0$ and step $k = 12$ yields a maximum FFT magnitude difference of **`0.000e+00`**—mathematically identical waveforms closing the loop.
- **Stationary global centroid:** Across the full $+1200\text{-cent}$ octave climb, the power-weighted log-frequency spectral centroid stays pinned between **`439.80 Hz` and `440.01 Hz`**—a total excursion of just **`0.83 cents`** (less than 1% of a single semitone!).

### Experiment 2: Continuous Shepard–Risset Glissando ($T = 4.0\text{ s}$)
Across eight consecutive $0.5\text{ s}$ STFT windows while every individual exponential partial doubles in frequency (**$+1200\text{ cents}$**):

| Window Center $t$ | Local Partial Climb | Measured STFT Log-Centroid |
| :---: | :---: | :---: |
| `0.25 s` | $+75.0\text{ cents}$ | `440.00 Hz` |
| `0.75 s` | $+225.0\text{ cents}$ | `439.81 Hz` |
| `1.25 s` | $+375.0\text{ cents}$ | `439.90 Hz` |
| `1.75 s` | $+525.0\text{ cents}$ | `439.96 Hz` |
| `2.25 s` | $+675.0\text{ cents}$ | `440.01 Hz` |
| `2.75 s` | $+825.0\text{ cents}$ | `439.98 Hz` |
| `3.25 s` | $+975.0\text{ cents}$ | `439.98 Hz` |
| `3.75 s` | $+1125.0\text{ cents}$ | `439.99 Hz` |

Total centroid excursion while every partial climbed a full octave: **`0.76 cents`**—a **1,579×** suppression of global pitch height relative to local partial motion.

---

## 4. Breaking the Symmetry: Diana Deutsch's Tritone Paradox (1986)

What happens if you jump **exactly halfway around the pitch circle**—a **tritone** (6 semitones, e.g., `C -> F#` or `D -> G#`)?

In Experiment 3 (`tritone_proximity_symmetry`), our measurements confirm exact physical ambiguity:
- Nearest upward partial shift: **`+600.00 cents`**
- Nearest downward partial shift: **`-600.00 cents`**
- Global spectral centroid shift between Tone 1 and Tone 2: **`+0.004 cents`** (`440.00 Hz` vs. `440.00 Hz`)

Because the proximity principle has **zero acoustic tie-breaker** at half an octave, **Diana Deutsch** (*Music Perception*, 1986, 3(3): 275–280; follow-ups 1990–1994) discovered something astonishing:
- The *same* listener hears a tritone pair as clearly **ascending** in one key (e.g., `G# -> D`) and clearly **descending** in another (`C -> F#`).
- Two listeners sitting side by side hear the **exact same recording** in opposite directions—and group averages correlate strongly with the pitch range of the listener's native speech dialect (e.g., Southern England vs. California)!

When the physics is perfectly symmetric, the brain does not toss a coin—it quietly projects its own internalized linguistic pitch-class map onto the sound.

---

## References (Accessed 2027-01-01)
1. Shepard, R. N. (1964). *Circularity in Judgments of Relative Pitch*. Journal of the Acoustical Society of America, 36(12), 2346–2353. [AIP Publishing](https://pubs.aip.org/asa/jasa/article/36/12/2346/721348/Circularity-in-Judgments-of-Relative-Pitch) | [Full PDF](https://www.brainmusic.org/MBB91%20Webpage/Pitch_I_Shepard.pdf).
2. Risset, J.-C. (1969). *Pitch Control and Pitch Paradoxes Demonstrated with Computer-Synthesized Sounds*, JASA 46(1A): 88; *An Introductory Catalogue of Computer-Synthesized Sounds*, Bell Labs. Summarized via [HAL Archive (2024)](https://hal.science/hal-04571550v2/document) and [AES Library](https://aes.org/publications/elibrary-page/22391.pdf).
3. Deutsch, D. (1986). *A Musical Paradox*. Music Perception, 3(3), 275–280. [UCSD PDF](https://deutsch.ucsd.edu/pdf/MP-1986_3_275-280.pdf) | [Tritone Paradox Overview](https://deutsch.ucsd.edu/psychology/pages.php?i=206).
