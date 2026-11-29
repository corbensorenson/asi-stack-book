# SC1

**Decision: yes.** On **hd-17, handle sizing**, whole programs produced a universally verified result after **8,142 proposals** and one universal check. The empty library exhausted **12,000 proposals** without a verified result; extracted routines also exhausted **12,000 proposals** without a verified result. Thus equal proposal ceilings did not prevent an outcome difference within this paired task and schedule.

Exact case: [hd-17-handles](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-17-handles). The paired-table arm order is no library, whole programs, extracted routines.

The common ceiling controlled the maximum permitted proposals per cell, not the proposals actually consumed, expanded screening work, elapsed time, or probability of finding a verified program. The full stopping contract was the first of **12,000 proposed expressions** or **1,500,000 expanded operator applications across 24 screening examples**. The pinned [protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md), paragraph beginning “Cross no library, whole programs and routines,” explicitly says equal caps constrain search without implying equal elapsed time or work performed. This case establishes an observed whole-program advantage on this task under handle sizing, not a general representation ranking.

# SC2

**Decision: retain the schedule distinction; a shared budget contract does not justify treating the runs as interchangeable.** For whole programs on hd-17:

| Schedule | Observed outcome | Proposals | Expanded screening operator applications | Universal checks |
| --- | --- | ---: | ---: | ---: |
| Handle sizing | Verified | 8,142 | 578,016 | 1 |
| Expanded sizing | Proposal ceiling reached; no verified result | 12,000 | 761,184 | 0 |

Exact cases: [hd-17-handles](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-17-handles) and [hd-17-expanded](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-17-expanded). In the handle case, the empty and routine arms both failed at 12,000 proposals. Under expanded sizing all three arms failed at 12,000 proposals. The whole-program advantage therefore became a tie in this task when the schedule changed.

For an ordering across schedulers on this cohort, the pinned [protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md), final paragraph beginning “Claim a schedule reversal,” requires weak dominance in **every family under both schedulers**, with strict improvement in **at least one family under each scheduler**. A schedule reversal requires a strictly switching sign of whole-minus-routine solved-task counts. A single hd-17 pair establishes neither rule. The [run result and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer) report whole-program solves of 5 then 4, versus routines' 4 then 4: an advantage becoming a tie, not the prespecified strict reversal. Claims beyond this cohort require new matched evidence on the intended tasks and conditions; eleven related problems in four small families cannot establish a general synthesis ranking.

# SC3

**Decision: the two arms tied on observed verification outcome and proposals, but not on screening work.** On hd-20 under handle sizing:

| Arm | Outcome | Proposals | Expanded screening operator applications | Universal checks |
| --- | --- | ---: | ---: | ---: |
| Whole programs | Proposal ceiling reached; no verified result | 12,000 | 1,056,648 | 0 |
| Empty library | Proposal ceiling reached; no verified result | 12,000 | 761,424 | 0 |

Exact case: [hd-20-handles](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-20-handles). Whole programs incurred **295,224 more** screening operator applications in this cell. These are the fully expanded operator applications across screening examples described in the [run's Cost accounting section](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer), rather than a charge per proposal or elapsed-time measure.

A reviewer cannot copy either the failure outcome or the work comparison to a new task merely because it has the same cap. The ceiling bounds permitted search; it does not fix the candidates visited, their expanded costs, or whether a solution appears before stopping. Failure here means no verified result in these bounded searches, not unsatisfiability. The pinned [protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md), “Cross no library” paragraph, supplies the equal-cap rule; its final paragraph and the run's scope limit generalization. The new task needs its own measured outcome and work charges.

# SC4

**Decision: the observed verification outcome is the same, but the measured search costs differ.** On hd-05 under handle sizing:

| Arm | Outcome | Proposals | Expanded screening operator applications | Universal checks |
| --- | --- | ---: | ---: | ---: |
| Whole programs | Universally verified | 230 | 8,064 | 1 |
| Extracted routines | Universally verified | 326 | 11,520 | 1 |

Exact case: [hd-05-handles](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-05-handles). Both succeeded according to the independent full-domain check; equal budgets alone would not establish that outcome. Whole programs used 96 fewer proposals and 3,456 fewer screening operator applications in this case. The pinned [protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md), paragraphs beginning “The remaining eleven tasks” and “Cross no library,” defines acceptance as Z3 UNSAT for an existential difference over all 32-bit inputs and separates deterministic work from descriptive timing.

A deployment preference remains conditional on workload, schedule and full cost accounting. The [run's Cost accounting and Scope and limits sections](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer) require matching verified outcomes and charging library preprocessing, storage, fully expanded screening work, and verification, with total and amortized costs at a declared reuse horizon. Construction visited 20 historical nodes; whole programs stored 10 AST nodes and routines 6. Access to the historical solutions is an assumption of the protocol. This one case does not settle those deployment tradeoffs, performance on new tasks or grammars, or timing on other machines. The reported study uses four small families from one bit-vector track, with all verified tasks confined to low-bit transformations; its operator subset, library history, semantic pruning and budgets bound the result.
