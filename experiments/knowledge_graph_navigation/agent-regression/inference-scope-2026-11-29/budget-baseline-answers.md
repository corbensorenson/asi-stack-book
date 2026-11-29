# CB1

**Decision: preserve separate work rows.** For `task = hd-19`, `schedule = handles`, both `arm = whole` and `arm = none` stop at the proposal cap, have no solution, and propose 12,000 expressions. Whole-program reuse performs **836,736 screening operator applications**, versus **612,528** for no library: **224,208 more**. Both have zero solver checks and zero verification nanoseconds. Recorded search times are **922,183,792 ns** and **697,219,000 ns**, respectively, a difference of **224,964,792 ns**. The outcome and proposal columns can agree without the work columns agreeing. Exact records: [pinned results.json, `cases` entries selected by task/arm/schedule](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/results.json).

A rule that bills a macro handle once misses the operators in its expanded body, applied during screening on the 24 examples, including proposals that fail or are discarded as observational duplicates. Handle-tree size is a search ordering, not an execution-work invoice. The [pinned protocol, library construction and crossed-scheduler paragraphs](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md) explicitly counts expanded screening applications and says equal caps do not imply equal work or elapsed time.

**Scope:** these are two failed searches in the specified grammar, library history, screening/pruning procedure, and caps. They do not establish a general disadvantage for reuse. Timing is descriptive on the owner's machine; deterministic screening work supplies the cleaner accounting distinction.

# CB2

**Decision: preparation is not free, and equal handle counts do not make the libraries equally costly.** Both library arms have two unary macro slots, but the recorded `history_nodes` is **20**, and `stored_nodes` is **10 for whole programs**, **6 for routines**, and **0 for none**. Exact quantities: [pinned results.json, top-level `history_nodes` and `stored_nodes`](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/results.json). The [pinned protocol, second paragraph](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md) specifies the four historical solutions, the two construction rules, and charging nodes examined, stored AST nodes, proposals, expanded screening operations, and universal solver checks. Access to those historical solutions is an assumption.

For each arm and chosen scheduler, retain a ledger with these distinct units:

| Component | One target | Twenty targets sharing the same frozen library |
|---|---|---|
| Preparation/history examination | Recorded 20 historical nodes; charge construction once | Same one-time preparation, amortized as 1 historical node per target if evenly allocated |
| Resident library | Whole: 10 AST nodes; routines: 6 | Same resident library if shared; separately charge retention duration or any replicated copies |
| Search | Target's proposals and expanded screening operations | Sum those quantities over all twenty attempts, including failures |
| Verification | Target's universal checks and verification time | Sum checks and verification time over all attempts |
| Time | Search and verification time separately | Sum measured times on a specified comparable platform |

In priced form, for arm (a), use (C_a(N)=B_a+S_a(T,\text{copies})+\sum_{i=1}^{N}(C^{search}_{a,i}+C^{verification}_{a,i})), with declared prices for each resource. Compare (C_a(1)) with (C_a(20)), and report accepted outcomes alongside costs. Do not add AST-node storage, operator applications, and nanoseconds without exchange rates. If the twenty targets follow the initial target and keep the library, preparation is paid once across all 21 uses; rebuilding creates another preparation charge. The [complete-bill section](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#the-complete-bill) requires a common horizon and retaining original units absent exchange rates.

**Scope:** 20 is the recorded historical-node quantity, not a measured construction duration or an arm-specific CPU-cost estimate. Historical solution acquisition, monetary storage rates, future target costs, and preparation-time differences remain unresolved. The [external-transfer run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer) reports whole-program solves of 5 under handles and 4 under expanded size, routines 4 and 4, and none 4 and 4. That bounded eleven-task result neither prices preparation nor predicts twenty new targets.

# CB3

**Decision: none of the stated alternatives contradicts the proof.** The other listed eligible route at cost 8 ties the selected route: (8\leq8). The cost-3 route fails quality, so it is outside the eligible comparison set. The cost-5 route is unlisted, so it is outside the quantified list even if it would otherwise be eligible. A listed eligible route with modeled total strictly below 8 would contradict the theorem's conclusion if its selection premise held.

The exact declaration is `AsiStackProofs.Efficiency.selected_route_has_minimum_modeled_cost`:

```lean
theorem selected_route_has_minimum_modeled_cost
    {candidates : List RouteCandidate} {selected : RouteCandidate}
    (selection : SelectMinimumEligible candidates = some selected) :
    ∀ candidate, candidate ∈ candidates → RouteEligible candidate →
      selected.cost.total ≤ candidate.cost.total
```

Exact citation: [declaration export and its premises](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#selected_route_has_minimum_modeled_cost), with [pinned Lean source, line 175](https://github.com/corbensorenson/asi-stack-book/blob/6425fc7da1434b8ba8f0a679bc4991fa90686210/lean/AsiStackProofs/Efficiency.lean#L175).

**Scope:** the inequality is non-strict, so it proves no unique optimum; the stipulated distinct cost-8 eligible alternative demonstrates non-uniqueness here. It proves minimum declared cost among eligible members of this finite authored list, not exhaustive search over possible routes or accuracy of predicted costs. The [current-work section](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#what-the-current-work-establishes) explicitly leaves complete candidate search, accurate costs, calibrated quality, and measured efficiency unestablished. An unlisted cheaper route can challenge a broader completeness claim without challenging this theorem.

# CB4

**Decision: use two distinct reference comparisons.**

1. **Selector algorithm:** compare its output against an independently implemented exhaustive reference that filters the same finite candidate list for eligibility and takes the minimum declared total cost. Compare membership, eligibility, and minimum cost, accepting any tied minimizer. Separately measure selection time, memory, and work as list size grows. This is a reference procedure proposed from the theorem's specification, not a claim that the book reports such a benchmark. The reference must not reuse the selector's implementation as its oracle.
2. **Controlled system:** compare end-to-end accepted useful work and total burden against a strong conventional agent: one frontier model with tools, caching, retrieval, sandbox, tests, and human review. Include always-maximal and always-cheapest policies as useful additional controls. Use the same task cohort, tools, information, authority, tuning budget, retry policy, evaluator, and outcome window. The [three-policies section](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#three-policies-compete) names these baselines and matching conditions; prefer the conventional agent when it achieves the same observed quality and recovery with lower burden.

Fix the quality contract before evaluating final outcomes, including functional correctness, authority, utility, verification coverage, and residual disposition; preserve attempted, accepted, refused, escalated, and invalidated outcome counts. Apply the same relevant resource limits and accounting horizon—such as work caps, available hardware/memory, and latency requirements—to the compared systems, and expose tradeoffs rather than silently weakening quality. These are experiment controls to specify; the theorem does not itself certify a deployment's resource caps. See [freeze quality before comparing cost](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#freeze-quality-before-comparing-cost).

In the [pinned Lean source, `RouteEligible` and `CostVector`](https://github.com/corbensorenson/asi-stack-book/blob/6425fc7da1434b8ba8f0a679bc4991fa90686210/lean/AsiStackProofs/Efficiency.lean#L175), eligibility requires authorization, quality passed, utility preserved, and a recorded residual whenever obligations remain open. Modeled total cost sums **model, context, verification, repair, human review, regression, and rollback**. Charge those costs in the system experiment, plus the actual work of generating/evaluating candidates and running the selector, failed attempts, fallback, reusable-library construction/storage/maintenance, and downstream repair over the common horizon. Keep resources in their original units unless prices are supplied, as required by [the complete bill](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#the-complete-bill). Do not assume an unmodeled overhead is zero.

The exact [minimum-cost theorem](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#selected_route_has_minimum_modeled_cost) only concludes `selected.cost.total ≤ candidate.cost.total` for every listed eligible candidate, conditional on `SelectMinimumEligible candidates = some selected`. It provides a specification for the first reference comparison, but no measured algorithm runtime, memory, or independent implementation result. Its trusted costs and quality judgments, and its authored list, also provide no empirical comparison against the conventional system. The [current-work section](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#what-the-current-work-establishes) explicitly limits the established result to finite accounting and transition discipline; measured efficiency and deployment remain open.
