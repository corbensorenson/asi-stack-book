# CF1

**Decision:** Equal caps establish common stopping limits, not equal scheduling headroom, realized work, or total efficiency. Each task × library × schedule cell stops at **12,000 proposed expressions or 1,500,000 expanded operator applications on the 24 screening examples**, whichever cap is reached first. Handle-tree size and fully expanded AST size determine enumeration order; they are not the two work caps. The proposal budget charges proposed expressions, rather than only successful or universally checked candidates. The screening budget charges expanded primitive operator applications across the examples, so a macro's internal operators count rather than its single library handle. Observational duplicates are eliminated after screening. Universal solver checks, library construction and storage, and elapsed search/verification time are separate accounting quantities; the two caps do not equalize them. See the pinned [SyGuS protocol, library-construction paragraph and “Cross no library…” paragraph](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md).

Lower screening work with more verifier invocations establishes a tradeoff between those measured components. It does not establish lower total cost: solver calls have variable cost, and their time is outside the expanded-screening counter. Compare verified outcomes alongside construction, search and verification work, including failed searches and unsuccessful checks. Measure search and verification time separately on matched hardware; do not add unlike operation counts without a declared cost conversion. The protocol explicitly says equal caps do not imply equal work or elapsed time and treats this run's timing as descriptive. Total efficiency remains unresolved from the proposed facts alone.

# CF2

**Decision:** Keep whole-program reuse conditional; do not promote it to a general default from this run.

| Schedule | Whole programs | Extracted routines | Empty library |
| --- | ---: | ---: | ---: |
| Increasing handle-tree size | 5/11 | 4/11 | 4/11 |
| Increasing expanded AST size | 4/11 | 4/11 | 4/11 |

These are universally verified solves, not merely screening matches. The one-task advantage becomes a tie under expanded size; the prespecified strict scheduler reversal did not transfer. Exact result and scope: [external SyGuS run, `#run-sygus-external-transfer`](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer). The [pinned protocol, final paragraph](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md) permits a cross-schedule preference only with weak dominance in every family under both schedules and a strict improvement in at least one family under each. An aggregate tie throughout the expanded schedule cannot supply that strict improvement.

A credible conventional comparator is a tuned ordinary enumerative SyGuS solver with the same legal grammar, screening examples, observational pruning and universal Z3 acceptance rule, using an empty library; retain ordinary retrieval of complete historical solutions as another practical comparator. The existing empty-library arm already tests the former within this runner, but does not establish superiority over conventional synthesis systems generally.

**Proposed follow-up:** Preregister a prospective comparison on independently authored, deduplicated tasks from additional benchmark lineages and families. Freeze historical training solutions, library contents, retrieval rules, grammar, tuning choices, both schedules, stopping rules and acceptance criteria before seeing held-out outcomes. Give reuse arms matched historical access and library capacity; compare whole programs, routines and the conventional baseline on the same tasks and seeds/order variants. Require universal correctness, retain failures/timeouts, and report paired family-level results with uncertainty. Prespecify a deployment-relevant improvement threshold and test robustness under both schedules before choosing a default.

Report verified solves against complete work, including historical-solution acquisition where incurred, library construction nodes examined, stored AST size, retrieval/indexing, proposed expressions, expanded screening applications, duplicate pruning, and all universal verification attempts. Report construction/search/verification time and resource use, with an explicit amortization horizon for reusable setup; charge the tuning and evaluation used to obtain the representation decision as well. An overall score needs declared weights or a common resource unit, with the component counts retained. This is a proposed stronger evaluation, not a result of the current study. Current evidence covers eleven problems in four small families from one bit-vector track; every verified task was a low-bit transformation, and timing was owner-run on one machine. It cannot establish a synthesis-wide default.

# CF3

**Decision:** Admitting a formerly held route after new evidence does not by itself refute the original selection theorem. Its conclusion is relative to a particular candidate list, eligibility declarations and modeled costs at selection time. A route excluded from that list, or ineligible under the original declarations, was outside the original minimum comparison.

The controlling declaration is `AsiStackProofs.Efficiency.selected_route_has_minimum_modeled_cost`, in the pinned [Lean source, `Efficiency.lean#L175`](https://github.com/corbensorenson/asi-stack-book/blob/6425fc7da1434b8ba8f0a679bc4991fa90686210/lean/AsiStackProofs/Efficiency.lean#L175):

```lean
theorem selected_route_has_minimum_modeled_cost
    {candidates : List RouteCandidate} {selected : RouteCandidate}
    (selection : SelectMinimumEligible candidates = some selected) :
    ∀ candidate, candidate ∈ candidates → RouteEligible candidate →
      selected.cost.total ≤ candidate.cost.total
```

The exact [declaration export](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#selected_route_has_minimum_modeled_cost) identifies the same-list eligible-alternative premise. In that pinned source, `RouteEligible` requires authorization, passed quality, preserved utility, and a recorded residual whenever obligations are open. New evidence must support these declarations; the theorem does not establish their real-world truth.

Before publishing a new minimum, version the updated evidence, candidate list, eligibility declarations and complete cost vectors; rerun the eligibility checks and `SelectMinimumEligible` over the updated list, and re-establish the selected-route and minimum conclusions for that instance. Cost 2 beats 4 only if the route is now eligible and no other eligible listed route is cheaper. If the cost-2 route was already eligible and listed with those same costs when the selector allegedly returned cost 4, then `4 ≤ 2` exposes an inconsistent log, implementation, input record or claimed selector premise. The theorem itself has not failed. Neither the old nor new result guarantees a minimum over undiscovered routes or measured production costs.

# CF4

**Decision:** A cheaper production trace challenges the modeled costs' fidelity and the empirical production preference for the selected route. It does not contradict a theorem about declared costs. One trace also does not establish a stable production preference.

The exact controlling declaration is `AsiStackProofs.Efficiency.selected_route_has_minimum_modeled_cost`, at [pinned `Efficiency.lean#L175`](https://github.com/corbensorenson/asi-stack-book/blob/6425fc7da1434b8ba8f0a679bc4991fa90686210/lean/AsiStackProofs/Efficiency.lean#L175), with the statement quoted in CF3. Its conclusion compares `selected.cost.total` with `candidate.cost.total`; it contains no measured-production-cost term. The [exact declaration passage](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#selected_route_has_minimum_modeled_cost) explicitly leaves measured production cost open. The same pinned source also declares `lower_cost_authorized_quality_candidate_rejects_minimum_viable_route`: a qualifying cheaper alternative defeats the corresponding minimum-viable claim within the supplied reviews. Applying that idea to production requires comparable measured totals and validated eligibility, not merely a lower partial trace metric.

**Proposed matched benchmark:** Freeze the two routes, selector, candidate set, modeled estimates, eligibility requirements, representative workload and scoring rule. Run paired tasks with equivalent inputs, permissions, quality/utility thresholds, hardware, cache conditions and resource limits. Randomize execution order and repeat across representative workload strata. Independently check outcomes and retain failed runs, retries and timeouts. Require equivalent acceptable outcomes before interpreting cost savings, and report paired differences, uncertainty and any quality or reliability tradeoff.

Measure the seven cost classes represented by `CostVector.total` in the pinned source: model, context, verification, repair, human review, regression and rollback. Include actual execution, checking and recovery costs rather than only model inference. Additionally charge the work that obtains the choice: candidate generation/retrieval, collecting eligibility and cost evidence, estimating costs, running selection, and the benchmark/tuning used to choose the policy. Report one-time and recurring costs separately, specify how setup is amortized over a prospective workload horizon, and report both component measurements and a prespecified total in common units. For example, compare total cost per successfully validated task with quality and reliability constraints, rather than raw latency alone.

A production preference would require a reproducible net advantage after these decision costs on the stated workload. It would remain bounded to the measured routes, workloads, hardware, eligibility policy and amortization horizon; it would not establish a global optimum or retrospectively invalidate the modeled-cost proof.
