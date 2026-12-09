# Color Relativity: Three SVG Plates

*Visual design & perception study — created 2026-12-09.*

> "In visual perception a color is almost never seen as it really is—as it physically is. This fact makes color the most relative medium in art."  
> — Josef Albers, *Interaction of Color* (1963)

Hex codes feel absolute: `#8C8B6E` is a fixed triplet of red, green, and blue intensities. Yet human vision does not read hex values in isolation—it computes color from **neighbors, area ratios, and spatial frequency**. Depending on how a neighboring color is arranged, it can push a target color *away* from itself (contrast) or pull it *toward* itself (assimilation).

These three self-contained SVG plates demonstrate three classic perceptual reversals using pure flat fills.

---

## Plate I — Simultaneous Contrast (Large Grounds Push Apart)

![Plate I: Simultaneous Contrast](./plate-1-simultaneous-contrast.svg)

Both inner squares share the exact same hex value (`#8C8B6E`). Surrounded by a large bright ochre ground (`#E0A83B`), the left square shifts darker and cooler; surrounded by a deep slate-indigo ground (`#2B3D5B`), the right square shifts lighter and warmer. As Albers taught in *Interaction of Color* (1963), when a **large area** surrounds a **small area**, the eye subtracts the ground's luminance and hue from the center.

---

## Plate II — The Bezold Effect (Fine Lines Pull Together)

![Plate II: The Bezold Effect](./plate-2-bezold-assimilation.svg)

In 1874, German meteorologist Wilhelm von Bezold—while experimenting with carpet patterns as a hobby—discovered the exact **opposite** of simultaneous contrast (*Die Farbenlehre im Hinblick auf Kunst und Kunstgewerbe*, 1874). When fine lines or small interspersed elements weave through a color field, **chromatic assimilation** (the von Bezold spreading effect) takes over: the eye blends adjacent colors toward each other rather than pushing them apart.

Here, both panels use the exact same crimson (`#C64733`) and teal (`#3B7A82`) vertical stripes. Changing only the thin lattice from crisp white (`#FAF8F2`) to charcoal black (`#161616`) makes the entire left rug appear visibly lighter and brighter than the right—even though simultaneous contrast would predict the opposite.

---

## Plate III — Illusory Transparency Without Alpha

![Plate III: Illusory Transparency](./plate-3-opaque-transparency.svg)

No `opacity` attribute or CSS blend mode appears anywhere in `plate-3-opaque-transparency.svg`. Every rectangle is 100% solid. By placing a calibrated opaque intermediate color in the overlapping region between amber (`#E29D38`) and cobalt (`#2E5E6E`), the visual system interprets flat colored paper as overlapping translucent glass. Shifting that single opaque middle hex slightly closer to amber (`#B48D45`) or cobalt (`#5B6E60`) flips the perceived depth order—controlling which sheet appears to lie on top without changing a single coordinate.

---

## Sources (Accessed 2026-12-09)

- Josef Albers, *Interaction of Color* (Yale University Press, 1963; 50th Anniversary Edition, 2013): https://books.google.com/books/about/Interaction_of_Color.html?id=A_MYU_XDXfcC
- Wilhelm von Bezold (1874), *Die Farbenlehre im Hinblick auf Kunst und Kunstgewerbe* — summarized in CVRL (*Colour contrast and assimilation*, Stockman & Brainard, 2009): http://www.cvrl.org/gallery/Color-contrast-assimilation.htm
- Quantitative analysis of the von Bezold effect in graphic communication (Hrčak): https://hrcak.srce.hr/file/456013
- Wikipedia, *"Bezold effect"*: https://en.wikipedia.org/wiki/Bezold_effect
