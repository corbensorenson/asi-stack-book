# CB1

**Decision:** No. Equal failed outcomes and equal proposal caps do not make the work rows interchangeable. For `hd-19-handles`, both arms stopped at 12,000 proposals without a verified solution, but their counters were:

| Arm | Proposals | Expanded primitive evaluations | Universal checks | Search time | Verification time |
|---|---:|---:|---:|---:|---:|
| Empty library (`none`) | 12,000 | 612,528 | 0 | 0.697 s | 0.000 s |
| Whole programs (`whole`) | 12,000 | 836,736 | 0 | 0.922 s | 0.000 s |

Whole-program reuse therefore incurred **224,208 additional primitive evaluations**. Exact rows: [case table, `case_id=hd-19-handles`, arms `none` and `whole`](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/cases-sygus-external-transfer.csv); corresponding section anchor: [hd-19 under handle size](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer--case-hd-19-handles).

A rule billing a macro handle once would omit the primitive operations inside its expanded body, performed across the screening examples. Handle-tree size is a search schedule, not a complete execution-work charge. The protocol explicitly counts expanded operator applications on 24 examples, retains failures, separates universal checks and elapsed times, and says equal caps imply neither equal work nor equal elapsed time. [Pinned protocol, library accounting and scheduler paragraphs](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md).

**Scope:** This distinguishes these recorded failed searches; it does not establish that whole-program reuse always costs more. Timing is descriptive for the owner's machine. The study covers eleven problems in four small families from one bit-vector track. [Run: cost accounting and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer).

# CB2

**Decision:** No. Two handles apiece do not imply equal preparation, storage, or execution cost. The recorded construction visited **20 history nodes**; stored AST nodes are **0 for no library, 10 for whole programs, and 6 for routines**. Both library arms have two unary macro slots, built from the designated historical solutions. Access to that history is an assumption. [Run, “Cost accounting”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer); [pinned protocol, library construction paragraph](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md).

Use a ledger that preserves units. Let `B_a` be charged construction node visits, `S_a` stored AST nodes, and, for target `i`, record proposals `P_ai`, fully expanded screening operations `E_ai`, solver checks `V_ai`, search time, verification time, and verified outcome. Charge construction once when a library is built; allocate shared preparation once if the implementation actually shares it. For a separately prepared library using the recorded construction, `B_a=20`; `S_whole=10`, `S_routines=6`.

| Quantity | One use | Twenty uses of the retained library |
|---|---:|---:|
| Construction node visits, total | 20 | 20 |
| Construction node visits per use | 20 | 1 |
| Resident stored AST nodes, whole / routines | 10 / 6 | 10 / 6 |
| Expanded screening work | `E_a1` | `sum_i E_ai` |
| Universal checks | `V_a1` | `sum_i V_ai` |
| Search and verification times | Record separately | Sum each separately |

For an explicitly priced scalar comparison, use `C_a(N) = b B_a + storage_cost(S_a, retention horizon) + sum_i [p P_ai + e E_ai + verification_cost(V_ai, verification time_ai) + other declared execution charges]`, avoiding double counting when prices already include time. Report `C_a(N)` and `C_a(N)/N` alongside verified outcomes. If storage is priced as a one-time footprint charge `s S_a`, its allocated share per target is `10s` versus `6s` at one use, and `0.5s` versus `0.3s` at twenty; the physical footprint remains 10 versus 6 nodes. Time-based storage requires the retention duration. If the same library survives this week's one target and next week's twenty, the combined horizon is **21**, with one build and construction allocation `20/21` visits per target.

Match verified outcomes and declare the proposal/expanded-work limits; charge preprocessing, storage, expanded screening, and verification, including failed searches. The recorded limits were 12,000 proposals or 1,500,000 expanded operator applications per cell. Solve counts alone hide these costs: whole programs solved 5 versus routines' 4 under handle size, but both solved 4 under expanded size. [Run: result, accounting, and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer).

**Scope:** This supplies an accounting comparison, not a measured deployment winner. Future target mix, reuse duration, cost conversion, and verification work remain to be measured; twenty future uses are not twenty observed replications. The narrow external cohort does not establish synthesis-wide performance.

# CB3

**Decision:** None of the three alternatives contradicts the proof as written. A listed eligible alternative at cost 8 satisfies `8 ≤ 8`; ties are permitted. The listed failed-quality route at cost 3 fails the eligibility premise. The unlisted route predicted to cost 5 fails the list-membership premise. A contradiction would require a listed, eligible route with strictly smaller **declared modeled total cost** under the same selection premise.

The exact declaration is:

```lean
theorem selected_route_has_minimum_modeled_cost
    {candidates : List RouteCandidate} {selected : RouteCandidate}
    (selection : SelectMinimumEligible candidates = some selected) :
    ∀ candidate, candidate ∈ candidates → RouteEligible candidate →
      selected.cost.total ≤ candidate.cost.total
```

Exact pinned citation: [`AsiStackProofs/Efficiency.lean`, declaration at L175](https://github.com/corbensorenson/asi-stack-book/blob/0840781d56c31b7b15c37515afc99ba1df0648f6/lean/AsiStackProofs/Efficiency.lean#L175). [Declaration export and application boundary](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#selected_route_has_minimum_modeled_cost).

**Scope:** The non-strict inequality establishes minimum modeled cost among eligible members of that finite supplied list, conditional on the selector returning the selected route. It establishes no unique optimum; the stated eligible tie precludes uniqueness among these alternatives. It establishes neither complete search over all possible routes nor accurate predicted or measured production costs. The unlisted route can motivate expanding the candidate set and testing its eligibility and costs, but it is outside this theorem's quantified comparison. [“What the Current Work Establishes,” finite model and limits](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#what-the-current-work-establishes).

# CB4

**Decision:** Run two distinct reference comparisons:

1. **Selector algorithm overhead:** Compare the selector with an ordinary eligibility filter followed by a minimum over the **same candidate list and cost inputs**, using the same eligibility conditions and handling ties consistently. Check returned eligibility and minimum modeled cost, then measure the work/time of filtering and selection under matched resources. Keep candidate generation identical, and disclose its cost when reporting the complete pipeline.
2. **Controlled system efficiency:** Compare the resulting system against a **tuned conventional route chosen on development data**, evaluated on matched workloads with the same validated quality requirement, authority constraints, and resource limits. Measure end-to-end cost, charging candidate generation, selection, verification, repair, and failed or held work. State the quality validation and resource caps explicitly; include preparation/storage and expanded work where libraries are used, rather than treating unsuccessful or preparatory work as free.

These are the proposed comparisons in the [minimum-cost declaration export, empirical test passage](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#selected_route_has_minimum_modeled_cost). For the SyGuS application, the stated quality check is Z3 UNSAT for an existential difference on all 32-bit inputs; unknowns/timeouts earn no credit. Its resource boundary is 12,000 proposals or 1,500,000 expanded screening operations over 24 examples per cell. These are study-specific constraints, not universal production requirements. [Pinned protocol, checker and budget paragraphs](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/7c34af73b33448608aed888f74538c21cc1dec44/experiments/sygus_forward_transfer/protocol.md).

The exact Lean result is `selected_route_has_minimum_modeled_cost`, quoted in CB3: if `SelectMinimumEligible candidates = some selected`, then every `candidate ∈ candidates` satisfying `RouteEligible candidate` obeys **`selected.cost.total ≤ candidate.cost.total`**. [Pinned declaration, L175](https://github.com/corbensorenson/asi-stack-book/blob/0840781d56c31b7b15c37515afc99ba1df0648f6/lean/AsiStackProofs/Efficiency.lean#L175).

**Scope:** That inequality measures neither the selector's own runtime against an ordinary filter/minimum nor the controlled system's observed efficiency against a tuned conventional system. It assumes the authored list, eligibility predicates, and declared costs; it supplies no cost calibration, quality calibration, complete search, or production measurement. Both benchmark outcomes remain unresolved until those comparisons are run. [“What the Current Work Establishes,” explicit non-claims](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#what-the-current-work-establishes).
