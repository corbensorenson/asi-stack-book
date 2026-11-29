# AF1

The corrected full-pool winners and H4 point estimates are:

| Total budget | Best full-pool comparator | Original H4 | Corrected H4 |
| --- | --- | --- | --- |
| 32 | Neutral prior | −0.007475 | −0.007475 |
| 64 | Guarded claim matching | +0.036998 | +0.036998 |
| 128 | Expand all | +0.052142 | +0.035299 |

Only budget 128 moved. Its former best point comparator was claim matching; admitting expand all reduced headroom below the required 0.04 mean. The corrected decision is stop at every tested budget. The corrected 128 interval, [+0.021985, +0.048655], remains positive and includes 0.04; failure of the operational rule does not establish zero benefit or a population difference below 0.04. Exact location: [Section 8.2, Table 5, its caption, and the paragraph beginning “At 128 units”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool).

These results do not justify transferring the 128 winner into a smaller regime without checking feasibility and acquisition costs. Buy-all performs poorly at small budgets here and becomes strong at the largest budget; its acquisition cost consumes the budget available for construction and use. The guidance is to predeclare each budget regime’s strongest feasible comparators, including their information, costs, and eligibility, before a fresh comparison. Exact locations: [Section 8.3, final paragraph](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#availability-construction-and-selection) and [“Atlas case: completing the baseline changes the decision,” paragraph beginning “Before opening the next holdout”](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction). Scope: a post hoc correction on the same 24 authored worlds and fixed seeds, not fresh confirmation or universal optimality of buy-all.

# AF2

No. Within a fixed retained draw, H4 is the paid-four mean minus the maximum comparator mean. If the newly admitted comparator exceeds the old maximum while the paid-four score stays fixed, H4 strictly decreases by that increase in the maximum. It cannot rise.

The correction reuses the bootstrap indices and recomputes the best comparator inside each draw, rather than keeping the observed sample’s winning comparator fixed. World indices are sampled with replacement and shared across methods, budgets, and information charges. The retained procedure uses 20,000 draws, seed 2026102532, and ordinary percentile limits at 0.025 and 0.975. Exact location: [Appendix B, “Estimator and operational decision,” the headroom formula and paragraph beginning “For each bootstrap draw”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html).

This establishes algebraic monotonicity for the fixed observed sample and retained draws; the paper reports checking it for every retained draw. It does not establish an independent replication. The correction followed outcome inspection and reran missing arms on the same 24 worlds and seeds. Matching old results and checking harness parity do not restore confirmatory status or substitute for fresh worlds with a pool fixed beforehand. Exact location: [Section 8.2, first two paragraphs, Table 5 caption, and final paragraph beginning “Adding comparators”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool). The bootstrap intervals are conditional on this generator and fixed seed conditions, not finite-sample guarantees.

# AF3

At budget 64, expand all bought both true keys in **48/48 seed conditions**, measured them together in **25/48**, and shortlisted them together in **14/48**. Exact location: [Section 8.3, Figure 2 caption and paragraph beginning “At budgets 32, 64 and 128”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#availability-construction-and-selection).

Buying the keys establishes availability, not joint measurement or final deployment. Even a measured joint design can lose one of the four shortlist places; capability, cost, state, context, competition, and measurement history affect selection. Thus 48 purchases cannot stand in for 14 final joint shortlists, and the losses do not uniquely diagnose a construction defect. Direct-build counts are separate because a charged probe can also measure a joint design. The funnel is descriptive, not a causal decomposition.

Scope: these are 48 seed conditions nested in **24 headroom worlds**, not 48 independent worlds. Use the **world** as the inference/resampling unit, averaging its two fixed optimizer-seed scores and preserving pairing across methods. Exact locations: [Section 8.3, Figure 2 caption and final paragraph](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#availability-construction-and-selection), and [Appendix B, definition of Y(w,m,B) and paired-world bootstrap procedure](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html).

# AF4

H4 is the paid-four key-oracle policy’s score minus the best comparator’s score: mean oracle score at budget B−4, less the maximum comparator mean at budget B. Proceed requires both an observed H4 mean **at least 0.04** and an ordinary 95% lower limit **strictly above 0.02**, at one or more tested budgets. A free-oracle or paid-eight result cannot rescue a failed paid-four screen. The lower limit need not exceed 0.04, but clearing 0.02 alone is insufficient. Exact locations: [Section 8.1, first two paragraphs](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem), and [Appendix B, formula and final operational-rule paragraph](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html).

The study charged hypothetical perfect key revelation by reducing the existing key-oracle policy’s operating budget from B to B−c, with c=4 or 8. This gives a hypothetical policy-headroom comparison: it does not provide the extra performance observations that an actual diagnostic probe would generate. The oracle reference is itself an imperfect search policy, so its score is not a mathematical upper bound on all policies using diagnosis. Exact location: [Section 8.1, first and final paragraphs](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem). Scope: an exploratory screen on 24 admitted key-pair worlds, two fixed optimizer seeds, and budgets 32, 64, and 128; the correction leaves a stop decision at all three budgets.
