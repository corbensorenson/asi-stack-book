# AM1

Reject the proposed independent-sample treatment. The principal inference unit is a generated world; the headroom screen uses 24 admitted key-pair worlds. Average the two fixed optimizer-seed conditions within each world before inference. Methods, budgets, mappings, integrity reruns, and raw events do not create additional independent worlds. Separate studies, family extensions, development, validation, and exploratory follow-ups are not pooled into one effect estimate.

With Y(w,m,B) denoting a world's score after that seed average, the estimator is

`H_c(B) = mean_w Y(w,oracle,B-c) - max_(m in M) mean_w Y(w,m,B)`.

Preserve dependence by sampling world indices with replacement and using the same sampled indices for every method, budget, and information charge. Recompute the maximum comparator mean within each draw. The comparator is selected by its world mean, rather than separately within each world.

Exact citations: [Independent units and inference status](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#independent-units-and-inference-status); [Appendix B: estimator and operational decision](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#appendix-b.-estimator-and-operational-decision); [screen population](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem). Scope: world-level inference conditional on the locked generator and the two fixed optimizer seeds, not independent seed or budget replication.

# AM2

Resample worlds jointly: use one resampled index vector across all methods, budgets, and information charges, and reselect the comparator with the largest resampled mean inside every draw. Neither independent method resampling nor fixing the observed winning comparator implements the declared procedure.

The frozen procedure retains 20,000 draws with seed `2026102532`. Ordinary percentile intervals use quantiles `0.025` and `0.975`. The prewritten three-budget Bonferroni sensitivity uses `0.025/3` and `1 - 0.025/3`; it does not replace or rescue the operational rule. That rule requires observed H4 mean at least `0.04` and ordinary 95% lower limit strictly greater than `0.02` at one or more tested budgets. Unpaid-oracle and H8 results cannot change the decision.

Exact citation: [Appendix B: estimator and operational decision](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#appendix-b.-estimator-and-operational-decision). Scope: approximate percentile intervals conditional on the generator and fixed seeds, without finite-sample guarantees; the exploratory three-budget screen is not fresh confirmation ([policy headroom screen](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem)).

# AM3

Reject the claimed upper bound. Hypothetical perfect key revelation is charged by running the existing key-oracle policy at budget `B-c`, with `c = 4` or `8`; H4 uses the four-unit charge.

Two features defeat the memo's inference: (1) the reference is an imperfect search policy, rather than the optimal policy given the keys, so its score is not a mathematical upper bound on every diagnostic policy; (2) subtracting budget charges information but supplies none of the additional performance observations a real probe would produce. It therefore does not exactly simulate purchasing a diagnostic test.

Exact citation: [A policy-headroom screen, not a theorem, Section 8.1, paragraphs beginning “The final exploratory question” and “Two qualifications prevent an overclaim”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem). Scope: a hypothetical policy comparison on the admitted worlds and fixed seeds. Performance of a real diagnostic probe, including on independent worlds or new optimizer seeds, remains unresolved.

# AM4

Stop under the declared rule. Positivity alone is insufficient; each budget must satisfy both gates together.

| Budget | Corrected H4 mean and ordinary 95% interval | Mean ≥ 0.04 | Lower limit > 0.02 | Decision |
| --- | --- | --- | --- | --- |
| 64 | 0.036998 [0.015909, 0.057531] | Fail | Fail | Does not qualify |
| 128 | 0.035299 [0.021985, 0.048655] | Fail | Pass | Does not qualify |

The rule needed the conjunction to pass at at least one of the three stated budgets, not at all three. Budget 32 also fails: mean −0.007475, interval [−0.027006, 0.010953]. Thus none qualifies. The lower limit need not exceed 0.04, but exceeding 0.02 cannot compensate for a mean below 0.04.

Exact citations: [Completing the comparator pool, Table 5](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool) for corrected values; [Appendix B: estimator and operational decision](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#appendix-b.-estimator-and-operational-decision) for the gates and one-or-more-budget requirement; [current correction and evidence scope](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction).

Scope: the expanded comparator pool conservatively lowers headroom with worlds and resamples fixed, but it was added after outcome inspection and reused the same 24 authored worlds and fixed seeds. Reselecting comparators in the bootstrap and reporting Bonferroni sensitivity do not restore confirmatory status. The positive corrected interval at 128 includes 0.04; failing the operational rule does not establish zero benefit. Advantage on fresh worlds remains unresolved and needs a new confirmatory comparison with the feasible comparator pool and budget regimes declared beforehand.
