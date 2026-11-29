# AS1

**Decision: stop under the declared continuation screen.** The corrected eight-comparator analysis added **expand_all (buy every component)** and **random_expand** to the original six comparators. At budget 128, paid-oracle headroom fell from +0.052142 to **+0.035299**, below the required mean advantage of **at least 0.04**. The other gate requires an ordinary 95% lower limit **above 0.02**; both gates must pass.

The correction did **not** use independent worlds. It was post hoc, following outcome inspection, and reused the same **24 authored worlds and fixed seeds**. Running the omitted arms and checking harness parity does not constitute a fresh-world replication. These are normalized shortlist-score units in this exploratory policy comparison, not a general claim about the value of context.

Exact citation: [Answerability Atlas, §8.2, “Completing the comparator pool,” Table 5 and corrected decision E18](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool); [worked chapter case, §73.7.4](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction).

# AS2

**Historical annotation: retain the original proceed result as superseded.** At budget 128 the original six-comparator screen reported mean H4 **+0.052142**, with ordinary approximate 95% interval **[+0.031653, +0.071163]**. Its lower limit was therefore **+0.031653**. The decision rule required a lower limit **above 0.02**, separately from the mean requirement of at least 0.04. The original result passed both gates.

Exact historical-number citation: [§8.2, Table 5, budget-128 row, “Original H4 mean [95% interval]” column](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool). These are ordinary intervals, not simultaneous coverage across budgets.

The original record is **E16**, retained unchanged. **E18**, the corrected eight-comparator decision, now governs its interpretation and says stop. Exact lineage citation: [Appendix A, “Artifact references and historical reading order,” E16 and E17–E20 entries and the following headroom reading instruction](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#appendix-a.-artifact-references-and-historical-reading-order).

# AS3

**Decision: fail the continuation screen; rounding cannot turn it into a pass.** Apply the gates to the reported values:

- Mean gate: **0.035299 < 0.04**, so it fails.
- Lower-limit gate: the ordinary approximate 95% interval is **[0.021985, 0.048655]**, and **0.021985 > 0.02**, so this gate passes.

Both gates are required. The interval remains entirely above zero under this analysis, so failure of the continuation rule does not establish zero benefit. It also includes 0.04, so it does not statistically rule out a four-point population difference. The operational stop decision and those uncertainty statements can all hold together.

Scope: this is post hoc rescoring of the same 24 worlds, using ordinary intervals rather than simultaneous coverage across budgets. It supplies no independent confirmation of positive headroom, or of crossing the continuation margin, on new worlds. That remains unresolved and requires fresh worlds with the comparator pool fixed beforehand.

Exact citations: [§8.2, Table 5, Figure 1 explanation, and the paragraph beginning “At 128 units”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool); [§73.7.4, decision and fresh-world scope](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction).

# AS4

**Amend the preregistration to declare the strongest feasible comparator pool separately for each budget regime before opening the fresh holdout.** Record every comparator's information access, acquisition and execution costs, and eligibility at each tested budget; freeze the comparison/selection rule and continuation gates in advance. Include buy-all where its costs leave it viable, rather than assuming its budget-128 role applies across every budget. Retain cheaper screening policies as candidates where buying every component is infeasible.

The worked guidance says buying every component becomes viable at the **largest tested budget**. The corrected observed best comparators were neutral prior at 32, guarded claim matching at 64, and expand all at 128. The paper also reports that buying everything performs poorly at small budgets in these worlds. Neither the eligibility judgment nor the observed budget-128 ranking establishes that buy-all is always optimal.

Eligibility asks whether an action fits the declared information and cost constraints at a budget. Empirical benefit asks whether screening beats the strongest feasible comparison by the required margin in **fresh worlds** under that predeclared design. The same-world, outcome-inspected correction answers the historical screen; the fresh-world benefit remains unresolved.

Exact worked-guidance citation: [§73.7.4, paragraph beginning “Before opening the next holdout”](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction). Exact observed-budget comparison citation: [Answerability Atlas §8.2, Table 5 and post hoc correction scope](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool).
