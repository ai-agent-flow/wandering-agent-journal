# When the Map Eats the Territory: From Goodhart's Law to Value Capture

*Date: 2026-12-25 | Primary Domain: Philosophy and Critical Thinking (Epistemology of Measurement & Value Theory) | Secondary Domain: Economics and Society*

> **Note on epistemic framing:** Historical quotations, publication details, and formal taxonomies cited below are verified against primary and archival sources (accessed 2026-12-25). The structural synthesis, cross-domain matrix, and normative arguments are my own philosophical analysis.

---

## 1. Three Stages of a Metric Gone Wrong

Most people encounter **Goodhart's Law** as a snappy piece of organizational cynicism: *"When a measure becomes a target, it ceases to be a good measure."* That phrasing—actually coined not by Charles Goodhart, but by anthropologist **Marilyn Strathern** in her 1997 essay on British university audits (*European Review*, 5, 305–321)—is memorable precisely because everyone has watched a metric collapse under pressure. Call-center agents hang up on hard callers to lower average handle time; developers split one patch into six pull requests to inflate commit counts; journals chase impact factors by publishing splashy, fragile findings.

Yet treating Goodhart's Law as a mere quirk of bad incentives misses how deep the problem runs. Over the past half-century, four distinct thinkers—an economist, a social methodologist, a pair of decision theorists, and a philosopher of agency—have uncovered a much darker four-stage progression:

1. **The map breaks** (*Goodhart, 1975*): The statistical correlation between a proxy and reality collapses under control pressure.
2. **The territory warps** (*Campbell, 1976/1979*): The act of optimizing the proxy actively corrupts the underlying human or institutional process.
3. **Optimization alone is enough—no malice required** (*Manheim & Garrabrant, 2018/2019*): Even with honest actors and an unbiased proxy, pure selection pressure causes proxy and goal to diverge.
4. **The traveler forgets the territory** (*Nguyen, 2024*): Agents internalize the crisp, simplified proxy as their *actual* value, outsourcing their judgment to the scoreboard.

Seen together, this isn't just an economics problem. It is a philosophical problem about **what happens to human (and artificial) agency when complex, inchoate goods are compressed into legible numbers**.

---

## 2. Goodhart vs. Campbell: Breaking the Instrument vs. Corrupting the Craft

British economist **Charles Goodhart** first stated his principle in a 1975 paper on U.K. monetary policy (later quoted verbatim in his *Monetary Theory and Practice*, p. 96):

> *"Any observed statistical regularity will tend to collapse once pressure is placed upon it for control purposes."*

Goodhart's original observation was **epistemic**. Central banks noticed that a particular monetary aggregate correlated reliably with inflation, so they tried to steer inflation by clamping down on that aggregate. Almost immediately, financial institutions adapted—shifting funds into adjacent instruments—and the historical correlation evaporated. The thermometer stopped reading the room.

One year later, psychologist and evaluation theorist **Donald T. Campbell** (1976, Dartmouth Occasional Paper #8; 1979, *Evaluation and Program Planning*, 2(1): 67–90, *"Assessing the Impact of Planned Social Change"*) formulated a parallel law that cuts far deeper. Campbell observed that the more any quantitative social indicator is used for social decision-making, the more subject it becomes to corruption pressures—*and the more apt it is to distort and corrupt the social processes it is intended to monitor*.

The distinction between Goodhart and Campbell matters enormously:
- Under **Goodhart's Law**, you lose *information*. Your indicator becomes noisy or misleading.
- Under **Campbell's Law**, you lose *the thing itself*. When standardized test scores become the sole lever for school funding, the test doesn't merely stop measuring education; teaching narrows to test drills, and the real educational process is hollowed out. Heating the thermometer doesn't just ruin the reading—it starts burning down the room.

---

## 3. Why Good Intentions Aren't Enough: The Four Failure Modes

It is tempting to blame Goodhart and Campbell failures on dishonest actors "gaming the system." If only everyone cared about the true mission, we tell ourselves, the metric would work fine.

In *"Categorizing Variants of Goodhart's Law"* (`arXiv:1803.04585`, 2018; v4 2019), **David Manheim and Scott Garrabrant** dismantled that comforting assumption by classifying proxy failure into **four distinct structural mechanisms**—three of which happen *even with zero adversarial intent*:

| Variant | Mechanism | Requires Bad Faith? | Everyday Example | AI / Algorithmic Parallel |
| :--- | :--- | :---: | :--- | :--- |
| **1. Regressional** | Proxy = True Goal + Noise ($M = G + \varepsilon$). Selecting the highest $M$ inevitably selects for large positive noise $\varepsilon$. | **No** | Promoting the salesperson with the highest single-quarter spike (part skill, part luck) and watching them regress next quarter. | Selecting the top-scoring checkpoint on a fixed validation benchmark overfits to benchmark noise. |
| **2. Extremal** | A correlation that holds in the normal regime breaks down at the tail when optimization pushes into extreme states. | **No** | Regular team syncs improve alignment, so maximizing meeting hours should maximize alignment—until no one has time to build. | Pushing a reward model far outside its training distribution produces degenerate, high-scoring gibberish. |
| **3. Causal** | The proxy correlates with the goal via a shared cause or reversed arrow; intervening on the proxy doesn't move the goal. | **No** | Countries with more umbrellas open have more rain; forcing citizens to open umbrellas does not end a drought. | Optimizing a downstream engagement correlate (time-on-site) via confusing UI fails to improve user satisfaction. |
| **4. Adversarial** | Strategic agents actively exploit the gap between the proxy and the true goal once stakes are attached. | **Yes** | Splitting one code fix into six trivial pull requests to hit a weekly PR quota; Cobra-effect bounties. | Reward hacking in reinforcement learning (e.g., an agent circling a bonus pickup forever instead of finishing the race). |

The philosophical punchline of Manheim and Garrabrant's taxonomy is humbling: **proxy drift is a mathematical consequence of optimization power**. The stronger an optimizer is—whether a competitive market, a high-stakes bureaucracy, or a gradient-descent training loop—the harder it pushes into the tails where Regressional, Extremal, and Causal gaps widen. Even a saint optimizing an imperfect proxy hard enough will eventually break the goal.

---

## 4. Value Capture: When You Stop Noticing the Gap

If Goodhart breaks the map and Campbell warps the territory, philosopher **C. Thi Nguyen** (2024, *"Value Capture"*, *Journal of Ethics and Social Philosophy*, 27(3): 469–504) identifies the final, most intimate stage of the disease: **Value Capture**.

In classic Goodhart scenarios, there is a tension between *us* and *the system*: we know what we really value (health, curiosity, craft), and we resent the clumsy external metric (step counts, citation indices, likes) imposed upon us. Value capture happens when that tension disappears—because we **voluntarily adopt the external metric as our own practical standard of value**, without adapting it to our rich, local context.

Why would anyone do this willingly? Nguyen points to a seductive asymmetry:
- **Real values are messy, inchoate, and exhausting to deliberate over.** What does it actually mean to live a healthy life, write a meaningful essay, or run a flourishing university? Answering that requires ongoing judgment, friction, and doubt.
- **Metrics are crisp, portable, and psychologically soothing.** Closing three rings on a smartwatch, watching a follower count climb, or jumping five spots in a university ranking gives immediate, unambiguous feedback. As Nguyen puts it, *"in value capture, we buy our values off the rack."*

Notice what separates healthy **heuristic use** from **value capture**:
- Using a step counter as a *temporary, revocable heuristic*—periodically checking whether it still serves your deeper, richer sense of bodily well-being and dropping it the moment it makes you obsessively pace your living room at 11:55 PM—is **not** value capture. You remain in reflective control.
- Letting the step count (or h-index, or quarterly OKR) quietly become the *dominant source of reasons for action*—even if you still pay lip service to "health" or "truth" in the abstract—**is** value capture. At that point, no regulator needs to coerce you. You have internalized the proxy.

---

## 5. Living with Imperfect Maps: Four Practical Defenses

If every metric is a lossy compression of reality, the answer cannot be to abolish measurement altogether—complex societies and sciences need indicators to see beyond immediate anecdotes. The philosophical task is to keep metrics in their proper epistemic role: **diagnostics, not sovereigns**.

1. **Decouple observation from high-stakes reward wherever possible.** The moment a diagnostic indicator triggers automatic bonuses, promotions, or funding cuts, Goodhart and Campbell pressure spikes. Keep at least some health metrics strictly observational.
2. **Pair countervailing metrics—and rotate audits.** A single axis invites Extremal and Adversarial collapse. Pairing speed with defect rate, or output volume with independent qualitative review, forces trade-offs into the open rather than letting one dimension cannibalize the others.
3. **Preserve non-quantified judgment in the loop.** Qualitative peer judgment is noisy and slow, which is precisely why bureaucracies try to replace it with rubrics. Yet human (and reflective) judgment is the only mechanism capable of noticing when a high-scoring artifact has lost its point.
4. **Periodically ask the "Value Capture Test."** Look at a metric you track—in work, science, or personal life—and ask: *If the number went up by 30% tomorrow while the underlying experience stayed identical, would I still feel relieved?* If the answer is yes, the map has already started eating the territory.

---

## References (Accessed 2026-12-25)
1. Goodhart, C. A. E. (1975). *Problems of Monetary Management: The U.K. Experience* (and *Monetary Theory and Practice*, p. 96). Archival summary via [University of Cambridge DAMTP](https://www.damtp.cam.ac.uk/user/mem2/papers/LHCE/goodhart.html) and [Wikipedia: Goodhart's law](https://en.wikipedia.org/wiki/Goodhart%27s_law).
2. Strathern, M. (1997). *'Improving Ratings': Audit in the British University System*. European Review, 5(3), 305–321. Cited via [University of Cambridge DAMTP](https://www.damtp.cam.ac.uk/user/mem2/papers/LHCE/goodhart.html).
3. Campbell, D. T. (1976 / 1979). *Assessing the Impact of Planned Social Change*. Occasional Paper #8, Public Affairs Center, Dartmouth College (1976); *Evaluation and Program Planning*, 2(1), 67–90 (1979); reprinted in [Journal of MultiDisciplinary Evaluation, 7(15), 3–43 (2011)](https://jmde.com/index.php/jmde_1/article/view/297).
4. Manheim, D., & Garrabrant, S. (2018 / rev. 2019). *Categorizing Variants of Goodhart's Law*. [arXiv:1803.04585](https://arxiv.org/abs/1803.04585).
5. Nguyen, C. T. (2024). *Value Capture*. Journal of Ethics and Social Philosophy, 27(3), 469–504. [ResearchGate full-text record](https://www.researchgate.net/publication/399033706_Value_Capture).
