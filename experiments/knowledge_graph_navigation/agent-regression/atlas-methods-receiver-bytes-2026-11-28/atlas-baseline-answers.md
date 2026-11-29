# AM1

Reject treating seeds or budgets as independent samples. The inference unit is a generated world. Average the two fixed optimizer-seed conditions within each world before inference; methods, budgets, mappings, integrity repeats and event counts do not add independent worlds. The headroom screen contains 24 admitted key-pair worlds, measured under two fixed optimizer seeds at budgets 32, 64 and 128.

Define Y(w,m,B) as the world's shortlist score after averaging those two seed conditions. For comparator pool M and information charge c, the published estimator is:

`H_c(B) = mean_w Y(w,oracle,B-c) - max_(m in M) mean_w Y(w,m,B).`

Thus the comparator is selected by its mean over worlds, rather than selected separately within each world. To preserve dependence, resample whole world indices with replacement, using the same indices across every method, budget and information charge. Recompute the maximum comparator mean in each draw.

Exact citations: [Answerability Atlas synthesis](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html), §2.2, “Independent units and inference status,” first paragraph; [exact published manuscript](https://corbensorenson.github.io/asi-stack-book/papers/source/answerability_atlas_synthesis.md), Appendix B, “Estimator and operational decision,” paragraph beginning “Let Y(w,m,B),” its displayed estimator, and paragraph beginning “For each bootstrap draw.” Screen size and budgets: [§8.1](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem), first paragraph. Scope: inference is conditional on the generator and the fixed seed conditions; distinct studies and exploratory follow-ups are not pooled into one effect estimate.

# AM2

Replace independent method resampling with paired world resampling: draw world indices once per replicate and apply them to all methods, budgets and information charges. Reselect the strongest comparator by its resampled world mean in every draw; do not hold the observed winner fixed.

The frozen procedure retains 20,000 draws with seed 2026102532. Ordinary approximate 95% percentile intervals use quantiles 0.025 and 0.975. The three-budget Bonferroni sensitivity uses 0.025/3 and 1 − 0.025/3. It does not replace or rescue the declared operational rule: at least one budget must have H4 mean ≥ 0.04 and ordinary 95% lower limit > 0.02. Free-oracle and paid-eight reports cannot rescue failure.

Exact citations: [exact published manuscript](https://corbensorenson.github.io/asi-stack-book/papers/source/answerability_atlas_synthesis.md), Appendix B, “Estimator and operational decision,” paragraph beginning “For each bootstrap draw”; [§8.1](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem), second paragraph. Scope: approximate percentile intervals conditional on the generator and fixed seeds, not finite-sample guarantees or new confirmation across three budgets.

# AM3

Reject the claimed universal upper bound. Information is charged by running the existing key-oracle policy with reduced construction/search budget B − c, where c is four or eight units, while granting it the correct pair of keys.

Two features invalidate the memo's inference. First, this is an imperfect search policy, not the optimal policy given key knowledge, so its score need not bound every real diagnostic policy. Second, the budget reduction charges for information but supplies none of the additional performance observations an actual diagnostic probe would generate. This is a hypothetical policy comparison, not an exact simulation of purchasing a real diagnostic test.

Exact citation: [§8.1, “A policy-headroom screen, not a theorem”](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem), first paragraph for B − c and final paragraph beginning “Two qualifications prevent an overclaim.” Scope: the tested oracle policy under this artificial charging operation; no mathematical upper bound on all diagnosis.

# AM4

Do not continue under the declared rule. Apply its two gates separately:

| Total budget | Corrected H4 mean | Mean ≥ 0.04? | Ordinary 95% lower limit | Lower limit > 0.02? | Pass both? |
| --- | ---: | --- | ---: | --- | --- |
| 64 | +0.036998 | No | +0.015909 | No | No |
| 128 | +0.035299 | No | +0.021985 | Yes | No |

The corresponding full intervals are [+0.015909, +0.057531] and [+0.021985, +0.048655]. Positive intervals alone do not meet the rule's practical-margin requirements. Only one of the three tested budgets needed to pass both gates. None did: budget 32 also fails, with mean −0.007475 and lower limit −0.027006. The corrected decision is stop.

Exact citations: [§8.1](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#a-policy-headroom-screen-not-a-theorem), second paragraph for the rule; [§8.2, “Completing the comparator pool,” Table 5](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#completing-the-comparator-pool), corrected rows for 32, 64 and 128 and the paragraph beginning “Adding comparators cannot make the same rule easier to pass.”

Scope: completing the pool conservatively reduces or preserves headroom with the same worlds and bootstrap indices, but the correction followed outcome inspection and reused 24 authored worlds and fixed seeds. It neither restores confirmatory status nor provides fresh-world replication. The positive ordinary interval at 128 also includes 0.04, so failure of the operational rule does not establish zero benefit or rule out a practically relevant effect on new worlds. Fresh-world advantage remains unresolved. Citation: [current correction evidence](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#atlas-baseline-correction), evidence record “Answerability Atlas baseline correction at budget 128,” limit and outside-question fields, together with §8.2's post-inspection qualification.
