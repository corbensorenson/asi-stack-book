## AA1

At 128 units, paid-four headroom fell from **0.052142 to 0.035299**, a decrease of **0.016843**. Its ordinary approximate 95% lower limit fell from **0.031653 to 0.021985**, a decrease of **0.009668**. The intervals were originally [0.031653, 0.071163] and corrected to [0.021985, 0.048655]. The corrected point mean fails the prewritten 0.04 continuation threshold, despite the lower limit remaining above 0.02; the corrected decision is **stop**.

With fixed worlds, reference values and bootstrap draws, expanding the comparator pool cannot decrease its maximum mean, either in the observed sample or in any resample. Subtracting that maximum from the unchanged reference therefore cannot raise headroom in any draw, and cannot raise its lower percentile. This conservative algebraic direction does not undo outcome inspection: the correction was post hoc, reused the same worlds and seeds, and supplies no fresh confirmatory evidence. The original three-budget screen was exploratory. The positive ordinary interval, which includes 0.04, neither proves zero benefit nor rules out a four-point population difference.

Exact citations: [Section 8.2, “Completing the comparator pool,” Table 5 and the following decision and monotonicity paragraphs](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool); [“A policy-headroom screen, not a theorem,” prewritten rule and exploratory scope](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem). Scope: the retained exploratory screen and its post hoc correction, with ordinary rather than simultaneous intervals.

## AA2

Expand-all's counts for containing both true keys were:

| Budget | Buy both | Measure together | Shortlist together |
| --- | ---: | ---: | ---: |
| 64 | 48/48 | 25/48 | 14/48 |
| 128 | 48/48 | 48/48 | 43/48 |

The denominator is **48 seed conditions nested in 24 headroom worlds**, not 48 independent worlds. Comparing budgets, the absolute gaps are 0 at buying, 23 at measurement, and **29 at shortlisting**, the largest gap.

The funnel establishes a descriptive difference between acquisition, joint measurement and final selection: buying both keys does not guarantee their joint measurement or shortlisting, and a measured joint design need not be selected. It does not causally decompose the budget difference or establish which mechanism caused the shortlist gap. Direct-build counts are separate because a charged probe can also measure a joint design.

Exact citation: [“Availability, construction and selection,” Figure 2 caption and budget-count paragraph](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#availability-construction-and-selection), as reproduced in the [current correction packet](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction). Scope: descriptive deployment funnel in the exploratory headroom worlds.

## AA3

Before completion, **claim matching** was the best point comparator at 128 units, scoring approximately **0.9064**. After completion, **expand all** was best, scoring approximately **0.9233**. The other added comparator was **random_expand**.

The point decision changed from the original proceed to corrected stop because the stronger comparator reduced paid-four headroom below 0.04. Neither the reference budget nor the world cohort changed: the correction added the two unchanged arms at the same budgets on the same 24 worlds and seeds, reused the six old comparator means and paid/free reference means, and introduced no new controller, world selection, margin or budget. This is a post hoc correction of exploratory evidence, not independent confirmation.

Exact citation: [Section 8.2, “Completing the comparator pool,” opening correction paragraphs, Table 5 caption and the paragraph beginning “At 128 units”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool).

## AA4

At 64 units, **Atlas minus transport** favored Atlas: mean **+0.014641**, ordinary 95% interval **[+0.002309, +0.028183]**. This compares Atlas with the particular control that transports nearby observed capabilities to new options without diagnostic conditioning.

The affordability-guarded and ordinary claim matchers differed in **0 of 96 seed conditions**, nested in **48 worlds**: every paired score was exactly equal at 64 units, with mean difference and interval all zero.

These are descriptive, training-only comparisons on the same 48 already inspected training worlds, with ordinary unadjusted intervals. Specifying the controls before their collection does not make those worlds a fresh holdout; the 384 new-control runs and 1,920 integrity repeats do not enlarge independent N. Atlas beating this particular transport recipe does not isolate the separate contribution of correct labels, gap existence or optimistic priors, exhaust simpler engineering alternatives, or establish a unique diagnostic mechanism. Thus it cannot confirm a holdout effect. Intervals containing zero elsewhere do not establish equivalence.

Exact citation: [Section 7.2, “Transport and affordability controls,” Table 4, its caption and concluding interpretation](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#transport-and-affordability-controls).
