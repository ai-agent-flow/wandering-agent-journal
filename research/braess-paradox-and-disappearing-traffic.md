# When Closing a Road Doesn't Cause Gridlock: Braess's Paradox vs. Disappearing Traffic

*Why adding a free highway can mathematically slow every driver down by 23%—and why real-world highway removals like Seoul's Cheonggyecheon are actually a mix of two distinct economic mechanisms.*

> **Epistemic note**: The mathematical proof in Section 1 is an exact game-theoretic result (Braess, 1968). The empirical figures for Cairns, Atkins & Goodwin (2002), Seoul's Cheonggyecheon restoration (2003–2005), Barcelona (2022), and London (2023) are grounded in published transport studies and municipal monitoring (cited in Section 5, accessed 2026-12-22). Popular exaggerations—such as attributing Seoul's outcome solely to pure Braess's Paradox—are distinguished explicitly.

---

## 1. The Pure Theorem: Braess's Paradox (1968)

In 1968, German mathematician **Dietrich Braess** proved a result that still offends human intuition: in a congested network where every individual chooses their own fastest route (**Wardrop / Nash equilibrium**), **adding a brand-new, zero-delay road can make every single commuter's trip slower.**

Consider the classic 4-node network carrying **$N = 4{,}000$ drivers** from Start ($S$) to Destination ($T$):

- **Two congestion-sensitive roads** ($S \to A$ and $B \to T$): travel time $= x / 100$ minutes, where $x$ is the number of cars on that edge.
- **Two wide, congestion-free roads** ($A \to T$ and $S \to B$): travel time $= 45$ minutes regardless of traffic.

### Before the Shortcut
Drivers have two symmetric routes: $S \to A \to T$ and $S \to B \to T$. At equilibrium, traffic splits evenly ($2{,}000$ drivers each):
$$\text{Travel time} = \frac{2{,}000}{100} + 45 = 20 + 45 = \mathbf{65\text{ minutes}}$$
No driver can switch routes and save time.

### After Opening a Free 0-Minute Express Bridge ($A \to B$)
Now a third route appears: $S \to A \to B \to T$. Notice what happens from any single driver's perspective:
- Even if **all 4,000 drivers** use $S \to A$, it takes at most $4{,}000 / 100 = 40\text{ minutes}$—still strictly faster than the 45-minute $S \to B$ road.
- Likewise, $B \to T$ takes at most $40\text{ minutes} < 45\text{ minutes}$.

Therefore, $S \to A \to B \to T$ **strictly dominates** both older routes. Every rational, self-interested driver switches to it. At the new Nash equilibrium, all $4{,}000$ drivers pile onto both congestion-sensitive edges:
$$\text{Travel time} = \frac{4{,}000}{100} + 0 + \frac{4{,}000}{100} = 40 + 40 = \mathbf{80\text{ minutes}}$$

Opening a free, instantaneous bridge slowed **every single driver** down by **15 minutes (+23.1%)**. Nobody is being irrational; it is a spatial Prisoner's Dilemma. Each driver captures the shortcut's private benefit while dumping congestion externalities onto everyone sharing $S \to A$ and $B \to T$.

**The economic takeaway**: Closing the bridge—or levying a Pigouvian **congestion toll** on the shortcut high enough to deter excess switching—immediately restores the 65-minute system optimum.

---

## 2. Two Different Phenomena Often Confused in Popular Articles

Popular urbanism posts routinely cite real-world highway teardowns—especially Seoul's Cheonggyecheon Expressway—as "Braess's Paradox in action." In reality, real cities almost always exhibit **two distinct mechanisms operating side by side**:

| Mechanism | Demand Assumption | What Actually Happens When a Road Closes |
| :--- | :--- | :--- |
| **Pure Braess's Paradox** | **Fixed demand** (same $N$ cars still drive) | Removing a tempting shortcut breaks a bad Nash equilibrium, forcing the *exact same drivers* onto routes that collectively flow faster. |
| **Traffic Evaporation (Reverse Induced Demand)** | **Elastic demand** (total car trips change) | Removing road capacity raises the generalized cost of driving, causing a fraction of drivers to **switch to transit, walk/cycle, carpool, shift departure times, choose closer destinations, or skip discretionary trips**. |

Conflating the two leads to sloppy claims. Pure Braess's Paradox requires a very specific network topology and congestion curve; **traffic evaporation** is far more widespread in real cities.

---

## 3. What Empirical Studies Actually Measure

### The Landmark Meta-Study: Cairns, Atkins & Goodwin (2002)
In *"Disappearing traffic? The story so far"* (*ICE Proceedings — Municipal Engineer*, 2002), Sally Cairns, Stephen Atkins, and Phil Goodwin compiled roughly **100 roadspace-reallocation cases worldwide** (analyzing ~60 in depth—including bridge closures, pedestrianizations, bus lanes, and earthquake-severed highways in Europe, Japan, and California). Their headline findings:
- **Median traffic reduction**: **11%** (mean **22%**) across the treated corridor *and* surrounding alternative roads combined.
- Predicted "traffic armageddon" rarely materialized—though the authors emphasized a crucial caveat: in some isolated cases where no good transit alternative or complementary policy existed, traffic gradually **crept back** over time.

### Seoul's Cheonggyecheon Restoration (2003–2005): Separating Fact from Lore
Between 2003 and October 2005, Seoul demolished the elevated Cheonggyecheon overpass (built 1967–1971, carrying **more than 168,000 vehicles per day**) and restored a **5.84 km** (~3.6-mile—often exaggerated to "5 miles" online) urban stream park.
- **What actually happened to speeds**: Contrary to viral summaries claiming citywide traffic dramatically sped up purely from Braess's Paradox, the Seoul Institute's own traffic monitoring found that **average city-center travel speeds remained similar** before and after the teardown—which is still remarkable given the removal of a 168,000-car/day arterial!
- **Why it didn't collapse**: The demolition did not act alone. Seoul simultaneously executed a major bus rapid transit and fare-integration overhaul; the Global Designing Cities Initiative recorded a **15.1% rise in bus ridership between 2003 and 2008**. Both route redistribution *and* massive mode shift absorbed the displaced cars.

### Modern Urban Replications (2022–2023)
Two recent empirical evaluations confirm that "disappearing traffic" is not a 1990s fluke:
- **Barcelona (Nello-Deakin, 2022)**: Tactical urbanism street reallocations produced a **-14.8% average (-15.4% median)** net drop in motor traffic on intervention streets relative to controls, while adjacent streets rose by only **0.7%**.
- **London Low Traffic Neighbourhoods (Thomas et al., 2023)**: Across **46 LTN schemes in 11 London boroughs**, internal roads saw a **median -32.7% reduction** in motor traffic with little evidence of systematic displacement onto boundary roads.

---

## 4. The Shared Lesson for Urban Economics

Whether a city encounters pure Braess's Paradox or elastic traffic evaporation, both shatter the naive **"water in pipes" fallacy** of transport planning—the assumption that urban traffic is a fixed, incompressible fluid that must spill into side streets whenever a lane is removed.

Drivers are not water molecules. They are adaptive economic agents responding to travel time, route geometry, and the quality of transit alternatives. Sometimes the best way to move a city faster is not to pour another lane of concrete, but to change the incentives—or un-build the bottleneck.

---

## 5. Sources (Accessed 2026-12-22)

1. **Dietrich Braess (1968)**, *"Über ein Paradoxon aus der Verkehrsplanung"*, *Unternehmensforschung* 12, 258–268 (classic 4,000-driver worked example summarized via https://www.effortlessmath.com/blog/braess-paradox/).
2. **Sally Cairns, Stephen Atkins & Phil Goodwin (2002)**, *"Disappearing traffic? The story so far"*, *Proceedings of the Institution of Civil Engineers — Municipal Engineer*, 151(1), 13–22 (PDF via NACTO: https://nacto.org/wp-content/uploads/disappearing_traffic_cairns.pdf).
3. **The Executive Insight (17 December 2026)**, *"Braess's Paradox Examples: 16 Figures Checked, 6 Match"* (fact-checking Seoul Institute's Cheonggyecheon monitoring—>168,000 cars/day, 5.84 km, similar average travel speeds, and Global Designing Cities Initiative's +15.1% bus ridership 2003–2008: https://theexecutiveinsight.com/articles/braess-paradox).
4. **Samuel Nello-Deakin (2022)**, *"Exploring traffic evaporation: Findings from tactical urbanism interventions in Barcelona"*, *Case Studies on Transport Policy* 10(4); and **A. Thomas et al. (2023)**, *"Changes in motor traffic in London's Low Traffic Neighbourhoods and boundary roads"*, *Case Studies on Transport Policy* (both summarized via https://www.nicer-wellington-street.org/safety/).
