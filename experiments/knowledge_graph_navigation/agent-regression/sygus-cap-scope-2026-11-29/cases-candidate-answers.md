# SC1

**Decision:** Yes. The counterexample is **hd-17 under handle sizing**. Whole programs verified a solution after **8,142 proposals**; the empty library and routines each reached **12,000 proposals without a verified solution**. Their screening charges were respectively 578,016, 761,424, and 783,288 primitive evaluations; whole programs made one universal check, the other arms zero. See the exact [hd-17 handle case](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-17-handles) and the [case table, rows with case_id `hd-17-handles`](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/cases-sygus-external-transfer.csv).

The common ceiling controlled the permitted search budget: stop at the first of **12,000 proposed expressions or 1,500,000 fully expanded operator applications across 24 screening examples per cell**. It did not equalize realized proposals, screening work, elapsed time, or solve outcomes. Acceptance required Z3 UNSAT for a candidate/specification difference over the full 32-bit domain. These are the search and acceptance rules in the [pinned protocol, paragraphs beginning “The remaining eleven tasks” and “Cross no library”](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md). This establishes a within-task, within-schedule counterexample to the reviewer's claim, not a general representation ranking.

# SC2

**Decision:** Preserve the scheduler distinction. The same budget contract did not produce the same outcome for whole programs on hd-17.

| Schedule | Whole programs | Empty library | Routines |
|---|---|---|---|
| Handle sizing | Verified, 8,142 proposals | No verified solution; proposal cap, 12,000 | No verified solution; proposal cap, 12,000 |
| Expanded sizing | No verified solution; proposal cap, 12,000 | No verified solution; proposal cap, 12,000 | No verified solution; proposal cap, 12,000 |

The exact locations are the [handle case](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-17-handles), [expanded case](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-17-expanded), and [hd-17 schedule summary](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#task-hd-17), which states that only whole-program handles solved and the other five cells exhausted 12,000. Pooling can describe a declared mixture of schedules, but cannot establish scheduler-independent behavior.

For an ordering beyond this case, use the prespecified family-by-scheduler comparison: prefer a representation across schedulers only if it weakly dominates in **every family under both schedulers**, with a strict improvement in at least one family **under each scheduler**. A schedule reversal separately requires the sign of whole-minus-routine solved tasks to switch strictly. See the [pinned protocol, final paragraph](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md). The observed cohort totals were whole programs 5/11 under handles and 4/11 under expanded sizing, versus routines and empty library 4/11 under each. The [run's result and disposition](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer) therefore retain a conditional choice and report no strict reversal. Broader deployment or synthesis claims remain unresolved: eleven tasks in four small families from one bit-vector track, the operator subset, history, semantic pruning, and budgets delimit this evidence. Broader claims need corresponding matched evidence on the intended tasks and schedules.

# SC3

**Decision:** Both arms failed to obtain a verified result within the hd-20 handle-sizing search budget, but their realized screening work differed.

| Arm | Outcome | Proposals | Expanded primitive screening evaluations | Universal checks |
|---|---|---:|---:|---:|
| Whole programs | Proposal cap; no verified result | 12,000 | 1,056,648 | 0 |
| Empty library | Proposal cap; no verified result | 12,000 | 761,424 | 0 |

Whole programs incurred **295,224 additional screening evaluations** despite equal proposal counts. These are the exact [hd-20 handle-case charges](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-20-handles); the displayed arm order is empty, whole, routines, as labeled in the [case CSV](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/cases-sygus-external-transfer.csv). Neither arm exhausted the 1,500,000 screening-work ceiling.

A reviewer cannot transfer either the unsuccessful outcome or these work charges to a new task merely because its cap matches. The [pinned protocol's “Cross no library” paragraph](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md) explicitly distinguishes equal caps from equal elapsed time or performed work. This case establishes bounded failure and unequal screening charges for this task, schedule, libraries, grammar, examples, and pruning procedure. Failure here does not prove the specification unsatisfiable or the libraries incapable at larger budgets. Success and realized work on the new task require evidence from that task or a separately justified transfer argument; both remain unresolved from cap equality alone.

# SC4

**Decision:** The arms share a verified-success outcome on hd-05 under handle sizing, but not an equal realized cost.

| Arm | Verified expression | Proposals | Expanded primitive screening evaluations | Universal checks |
|---|---|---:|---:|---:|
| Whole programs | `(bvnot (bvand (bvneg x) (bvsub (bvneg x) #x00000001)))` | 230 | 8,064 | 1 |
| Routines | `(bvor x (bvsub x #x00000001))` | 326 | 11,520 | 1 |

See the exact [hd-05 handle case](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-05-handles) and [case CSV, rows with case_id `hd-05-handles`](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/cases-sygus-external-transfer.csv). Whole programs used 96 fewer proposals and 3,456 fewer screening evaluations. Both candidates passed the protocol's full-domain universal verification; matching budgets alone would not have established that outcome.

The local proposal/screening advantage does not settle deployment cost. The [run's cost-accounting passage](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer) requires matching verified outcomes, charging library preprocessing, storage, expanded screening and verification, and reporting total and amortized cost at a declared reuse horizon. Construction visited 20 historical AST nodes; whole programs stored 10 nodes and routines 6. The case records search/verification times of 0.014/0.105 seconds for whole programs and 0.027/0.043 seconds for routines, so lower deterministic search charges do not by themselves establish lower end-to-end time. Timing is descriptive for the owner's machine under the [pinned protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md).

Still open are total and amortized deployment costs at the intended reuse horizon, the availability and cost of the historical solutions assumed by library construction, deployment timing/resource behavior, and outcome/cost transfer to the intended task distribution and schedules. The observed result supports the stated hd-05 comparison; the run limits do not support a universal deployment winner.
