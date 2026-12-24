# An executable illustration of the Atlas estimator

All scores in this packet are invented. They demonstrate how to recompute the comparison after adding a feasible rival. The historical Atlas scores, raw worlds and retained draws are outside this packet.

Run with Python 3.11 or later:

```sh
python3 experiments/atlas_public_estimator/estimate.py > /tmp/atlas-example.json
cmp /tmp/atlas-example.json experiments/atlas_public_estimator/result.json
```

The sample unit is a world. Average the two reported seed conditions within each world, then draw whole worlds jointly across budgets, policies and comparator pools. The input gives scores for a paid-four reference evaluated at the remaining budget and for three comparators at the full budget. Each draw reselects its strongest comparator. The original synthetic pool has two methods. The completed pool adds expand-all. Ordinary limits are approximate percentile quantiles with linear interpolation. The three-budget Bonferroni sensitivity is separate from the continuation rule.

The ordinary decision uses an observed mean at least 0.04 and lower endpoint strictly above 0.02 at any stated budget. The draw-by-draw control checks that adding a comparator cannot raise H4 with the same sampled worlds. The constructed result says nothing about real-world performance, uncertainty after outcome-driven changes, or which comparator would win on independent worlds. The [historical estimator and decision](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html#appendix-b.-estimator-and-operational-decision) retain their own scope.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
