# AS1

Use the corrected **stop** decision for a new write-up. Adding `expand_all` (buy all) and `random_expand` expanded the comparator pool from six to eight. At budget 128, corrected paid-oracle headroom H4 is **+0.035299**, below the required mean of **at least 0.04**. The separate ordinary 95% lower-limit gate requires **above 0.02**. E18 supersedes the original proceed interpretation.

This was a post hoc correction using the **same 24 authored worlds and fixed seeds**, after outcome inspection; it did **not** use independent fresh worlds. It establishes the operational stop under the declared screen, not an independently confirmed population result. Exact locations: [Answerability Atlas §8.2, “Completing the comparator pool,” Table 5 and following decision paragraphs](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool); [§73.7.4, “Atlas case: completing the baseline changes the decision,” decision rule and scope](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction).

# AS2

Annotate the original six-comparator result historically as **H4 mean +0.052142**, with ordinary approximate 95% interval **[+0.031653, +0.071163]**; its lower limit was therefore **+0.031653**. The rule required a mean **at least 0.04** and an ordinary 95% lower limit **strictly above 0.02**. The original values passed both gates.

Exact historical numerical location: [Answerability Atlas §8.2, Table 5, budget-128 row, “Original H4 mean [95% interval]” column](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool). These are the retained E16 numbers, not the corrected column. [Appendix A, E16 and the final headroom reading-order paragraph](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#appendix-a.-artifact-references-and-historical-reading-order) identifies E16 as superseded and says corrected eight-comparator decision **E18 now governs**. The two-gate rule is stated in [§73.7.4](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction). The intervals are ordinary approximate intervals, not simultaneous coverage across budgets.

# AS3

**Stop; rounding does not produce a pass.** Apply the gates to the reported values:

- Mean gate: **0.035299 < 0.04**, so it fails.
- Lower-limit gate: **0.021985 > 0.02**, so it passes.

Both gates are required. The ordinary approximate 95% interval **[+0.021985, +0.048655]** lies entirely above zero, so this analysis retains positive estimated headroom and does not establish zero benefit. It also contains **0.04**, so it does not statistically rule out a four-point population difference. Failure of the point-estimate continuation rule is a narrower operational conclusion.

Exact location: [Answerability Atlas §8.2, Table 5 budget-128 corrected column, Figure 1 caption, and following decision paragraph](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool). Because this was same-world rescoring after inspection, advantage on **new worlds remains unresolved**; fresh worlds with a comparator pool fixed in advance are needed for a new population claim. Scope: [§73.7.4, opening decision and correction-scope paragraphs](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction).

# AS4

Amend the preregistration to **predeclare the strongest feasible comparator pool separately for each budget regime**, recording each comparator's information, costs, and eligibility before opening the next holdout. Include buy-all where its purchase is affordable; its effect at budget 128 does not justify imposing it as the feasible comparison at every budget. The worked Atlas guidance says buying every component becomes viable at the largest tested budget and that cheap screening can still merit testing where that purchase is infeasible.

Eligibility means an action fits the declared information and resource conditions at that budget. It does not establish empirical superiority, universal optimality, or fresh-world benefit. The confirmatory question is whether screening clears the declared margin against the strongest feasible action **within each predeclared budget regime**, on fresh worlds. The existing correction reused inspected worlds and cannot answer that fresh-world question.

Exact worked-guidance location: [§73.7.4, paragraph beginning “Before opening the next holdout”](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction). The historical scope and post hoc correction are documented in [Answerability Atlas §8.2, opening two paragraphs and Table 5](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool); the table's best full-pool comparators differ by tested budget: neutral prior at 32, guarded claim matching at 64, and expand all at 128.
