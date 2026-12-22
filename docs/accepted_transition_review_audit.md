# Accepted Transition Review Audit

**Current reading.** Of 25 historical upward decisions, 4 were withdrawn to argument. 21 remain within scope, including 5 with qualifications. The two measured collections account for 14 of the original decisions and 0 withdrawals. No chapter core inherits support. See [the reviewed events](../claim_decisions/support_corrections.json). The audit below concerns historical acceptance.

The Accepted Transition Review Audit checks the real accepted transition
records under `evidence_transitions/` and the accepted no-promotion ledger in
`claim_decisions/v1_0_core_claim_no_promotion.json`.

It verifies 115 accepted transition records, including twenty-five bounded
non-core upward transitions, three accepted historical `refuted` labels now
bounded by N1/N2 competence ceilings, and no accepted
upward transition for a chapter core claim.
It also checks the accepted no-promotion decision ledger for current manifest
core claims. The audit requires accepted review status, review-accepted
validity state, changelog references, evidence packet references, verification
commands, limitations, reviewer-independence disclosure, support-state effect
boundaries, terminal refutation semantics, and non-claims. It runs seven
expected-invalid mutation controls
for core upward promotion, missing changelog, missing non-claims, upward
transition without evidence packets, upward transition with unresolved
acceptance blockers, no-change support movement, and no-promotion support
effect drift.

The separate canonical identity graph at
`evidence_quality/claim_identity_graph.json` now resolves all 115 records as 25
exact atom identities, 61 bounded subclaims, and 29 proxies. Its full public
crosswalk is `docs/claim_identity_graph_reconciliation.md`. Identity resolution
has no support-state effect and does not rehabilitate historical negative
results.

## Why the status reports 14 and the audit reports 25

As of December 11 the [public status builder](../scripts/build_canonical_public_status.py)
computes `accepted_non_core_upward_transitions` over two measured collections.
It counts a transition ID once, requires `review_accepted` validity and
`accepted` review, and tests for an `upward` effect. Of 54 accepted
decisions, three moved up in `v1_0_measured` and eleven in `v1_x_measured`.
The other 40 retained their state and blocked promotion.

The [full crosswalk](claim_identity_graph_reconciliation.md#complete-crosswalk)
adds 61 decisions from `v1_0_pilot` (26), `post_v2` (3), `post_v2_1` (6)
and `post_v2_3` (26). All eleven additional upward decisions come from
`post_v2_3`. That gives 25 upward decisions among 115 accepted records.
Each row below answers **which proposition was tested**. Each column
answers **what decision was recorded for the campaign claim**.

| Relation to the canonical claim | Upward | Unchanged | Historical refutation | All |
|---|---:|---:|---:|---:|
| Exact atom | 2 | 23 | 0 | 25 |
| Narrower claim | 19 | 42 | 0 | 61 |
| Proxy | 4 | 22 | 3 | 29 |
| All | 25 | 87 | 3 | 115 |

Only two decisions belong to both groups of 25. Neither the number of
studies nor the strength of evidence can be inferred by adding the margins.
No chapter core was promoted.

1. **Exact atom.** The [Circle receipt](../evidence_transitions/post_v2_3/p5_circle_named_target_receipt_prototype_backed.json)
   names the same proposition as `circle-calculus-and-proof-carrying-ai-contracts.mechanism.003`.
   The June record reports a build of one pinned Circle target. The July audit built the book’s local proof target. The batch validator checks a saved result. The local consumer accepted one receipt and rejected four altered examples.
   This supports the recorded prototype for that target. A new consumer
   or a stronger theorem needs its own check.
2. **Narrower claim.** The [exact-object test](../evidence_transitions/post_v2_3/kerc_protected_exact_handle_synthetic_test_backed.json)
   preserved five objects in each of 64 authored bilingual records.
   Removing protection before normalization took recall from 1 to 0.
   This licenses a claim about that compiler and those fixtures. The
   wider case for separating exact and latent state remains open.
3. **Proxy.** The [July routing decision](../evidence_transitions/post_v2_1/ambiguous_routing_narrow.json)
   retains the historical wording. Use the [corrected interpretation](../chapters/routing-heads-and-specialist-cores.qmd#post-v2.1-ambiguous-routing-result)
   for inference. Route labels matched on 59 of 60 requests. None of 240
   generations had a recorded closing marker and none of 360 scored slots
   passed. The 20 credited actions were abstentions and clarifications.
   The route score cannot tell us how often completed answers would be
   right or whether routing beats a direct model on useful work.

To reconstruct the table, run the contributor test with the repository's
Python dependencies installed. The two audits check acceptance and identity
independently of the table.

```bash
python3 -m unittest discover -s tests -p test_contributor_commands.py -k transition_counts
python3 scripts/validate_accepted_transition_review_audit.py
python3 scripts/validate_claim_identity_graph.py
```

The historical local record for the acceptance audit is

```text
experiments/accepted_transition_review/results/2026-07-02-local.json
```

This audit does not prove evidence truth, prove reviewer independence, prove
source interpretation, promote chapter core claims, approve new support-state
transitions, or prove external review quality. In short: no support-state
transition.
