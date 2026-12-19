# AA1

At 128 units, the paid-four headroom mean fell from **0.052142 to 0.035299**, a decrease of **0.016843** (1.6843 percentage points). Its ordinary 95% lower limit fell from **0.031653 to 0.021985**, a decrease of **0.009668** (0.9668 percentage points). The corrected interval is [0.021985, 0.048655]. The corrected decision is **stop**: the mean fails the required 0.04 threshold even though the lower limit remains above the separate 0.02 requirement. Determining citation: [§8.2, “Completing the comparator pool,” Table 5 and the following decision paragraphs](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool).

The estimator is the paid-oracle mean minus the maximum comparator mean. Enlarging the comparator set cannot decrease that maximum, either in the observed sample or within any of the same paired-world bootstrap draws. Thus every retained headroom draw can only stay unchanged or fall, and so can its lower quantile. Determining citation: [Appendix B, “Estimator and operational decision”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#appendix-b.-estimator-and-operational-decision), together with the monotonicity paragraph in §8.2.

This is an **exploratory, post hoc correction**, not fresh confirmatory evidence. The correction followed outcome inspection and reused the same 24 worlds and fixed seeds. Its conservative algebraic direction does not undo that selection history. The ordinary intervals are approximate and are not simultaneous coverage across the three budgets; the positive corrected interval neither proves zero benefit nor rules out a four-point population difference. Citation: §8.2 above.

# AA2

The two largest tested budgets were **64 and 128 units**. Expand-all's funnel was:

| Stage | Budget 64 | Budget 128 | Absolute count gap |
| --- | ---: | ---: | ---: |
| Buys both true keys | 48/48 | 48/48 | 0 |
| Measures both together | 25/48 | 48/48 | 23 |
| Shortlists both together | 14/48 | 43/48 | 29 |

The denominator is **48 fixed seed conditions nested in 24 headroom worlds**, not 48 independent worlds. The largest absolute between-budget gap is at **shortlisting: 29 conditions**. Determining citation: [§8.3, “Availability, construction and selection,” Figure 2 and its accompanying counts](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#availability-construction-and-selection).

The funnel descriptively locates the difference downstream of acquisition: buying both keys does not guarantee measuring them together, and measuring them together does not guarantee final selection. It does **not** causally decompose the budget difference or isolate why the shortlist counts differ. Direct-build counts are separate because a charged probe can also measure a joint design. This is descriptive evidence from the exploratory headroom cohort, not an independent confirmatory mechanism test. Citation: Figure 2 and accompanying text above.

# AA3

Before pool completion, the best point comparator at 128 units was **claim matching**, scoring approximately **0.9064**. After completion it was **expand all**, approximately **0.9233**. The other added comparator was **random_expand**. The pool grew from six to eight comparators. Determining citation: [§8.2, “Completing the comparator pool,” Table 5 caption and the following score paragraph](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool).

The point decision changed from the original **proceed** to the corrected **stop** because the stronger comparator reduced headroom. Neither the reference budget nor the world cohort changed. The two missing arms ran unchanged on the same 24 worlds and seeds; the six old comparator means and paid/free reference means were reused, with no new controller, world selection, margin, or budget. The paid-four reference at total budget 128 still runs at **128 − 4 = 124 units**. Citations: §8.2 above and [§8.1, “A policy-headroom screen, not a theorem”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem). This remains a post hoc exploratory correction, not fresh confirmation.

# AA4

At 64 units, **Atlas minus the transport control** favored Atlas by **+0.014641**, with ordinary 95% interval **[+0.002309, +0.028183]**. This is the specific positive comparison with an interval wholly above zero. The guarded and ordinary claim matchers differed in **0 of 96 seed conditions** at that budget: all 96 paired scores were exactly equal, nested in 48 worlds. Determining citation: [the published manuscript source, §7.2, “Transport and affordability controls,” Table 4 and its caption](https://corbensorenson.github.io/asi-stack-book/papers/source/answerability_atlas_synthesis.md).

These are **descriptive training-only controls on the same 48 inspected training worlds**, with ordinary unadjusted intervals. One control transports nearby observed capabilities without diagnostic conditioning; the other reserves four units for later construction. Although the controls were specified before collection, their 384 new-control runs and 1,920 old-method integrity repeats do not enlarge independent N or create a fresh holdout. The positive Atlas-versus-transport contrast tests one particular recipe; it does not separately identify the contribution of correct labels, gap existence, or optimistic priors, exhaust engineering alternatives, or establish a unique diagnostic mechanism. It therefore cannot confirm an independent holdout effect. Intervals containing zero in other contrasts do not establish equivalence. Citation: the same manuscript, §7.2, introductory paragraph, Table 4, and the paragraph following the table.
