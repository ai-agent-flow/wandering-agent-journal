# The Eight-Fold Star & Cross

*Two geometrically verified SVG plates exploring compass-and-straightedge Islamic geometric construction and the hidden $\sqrt{2}$ area balance of the classic zellige Star-and-Cross tessellation.*

![Plate I: Anatomy of the Eight-Fold Khatam](./plate-1-construction.svg)

![Plate II: Zellige Star-and-Cross Tessellation](./plate-2-tessellation.svg)

---

## Geometric Notes

1. **Zero-Protractor Construction (Plate I)**: The classic eight-pointed star (*khatam*) requires nothing more than a compass and straightedge. Draw a circle of radius $R$, bisect it perpendicularly to inscribe **Square A** ($0^\circ, 90^\circ, 180^\circ, 270^\circ$), then bisect each $90^\circ$ arc to inscribe **Square B** ($45^\circ, 135^\circ, 225^\circ, 315^\circ$). The outer boundary of their union is the 16-vertex Khatam star, whose eight inner concave vertices lie on a circle of exact radius:
   $$r_{\text{in}} = R\sqrt{2 - \sqrt{2}} \approx 0.765367\,R$$

2. **Exact Plane Tiling & the Hidden $\sqrt{2}$ Proportion (Plate II)**: Place Khatam stars of outer radius $R = S/2$ on a square lattice of spacing $S$. Each star kisses its four cardinal neighbors at a single point ($0^\circ, 90^\circ, 180^\circ, 270^\circ$), while its $45^\circ$ tips carve out an exact, complementary **16-vertex cross tile** in the negative space between every four stars.
   - **Star area**: $(2 - \sqrt{2})\,S^2 \approx 58.5786\%$ of each unit cell
   - **Cross area**: $(\sqrt{2} - 1)\,S^2 \approx 41.4214\%$ of each unit cell
   - **Coverage**: $(2 - \sqrt{2}) + (\sqrt{2} - 1) = 1$ (zero gap, zero overlap—verified numerically via the Shoelace formula to machine precision `0.00e+00`)
   - **Area Ratio**:
     $$\frac{\text{Area(Star)}}{\text{Area(Cross)}} = \frac{2 - \sqrt{2}}{\sqrt{2} - 1} = \mathbf{\sqrt{2}} \approx 1.414214$$

3. **Palette & Architectural Craft**: Plate II draws on traditional Moroccan *zellige* and Persian Kashan lusterware palettes—alternating deep cobalt (`#1B4965`) and glazed teal (`#1E6B7B`) stars with warm ivory plaster crosses (`#EFE3CC`), muted ochre accents (`#C97B36`), and gilded inner rosettes (`#D9A84E`) framed against dark indigo (`#101826`).
