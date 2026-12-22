# Proof Adequacy Review

2026-12-12 · Consumer examples and proof reading. The classification below retains its August 3 scope.

This review classifies implemented Lean proof targets by adequacy for the claims they are attached to. It does not change any support state and does not claim broad system correctness.

## Does the observer identify the object?

**December 12, 2026.** A writer records an effect on object 301. A
reviewer reports an observation labeled 302. The formal example can
still finish with both counters at zero and rollback marked exact.
It checks the number of observations. A person approving the rollback
would also want to know which object was inspected.

Compare the changed label in the [Lean examples](../tests/proof_premises.lean)
and the [Python consumers](../tests/test_proof_premises.py). The two
examples use the same six stages and labels. Removing the observation
flag stops both. Changing the observation label leaves both results
unchanged. This is a counterexample to an interpretation of the result.
The theorem about the **write** still holds.

From the checkout root use the [book environment](reader_manuscript_review.md#check-the-wider-set-of-examples)
and pinned Lean toolchain. The first command builds the imported models.
The second checks eight local examples by evaluation in Lean. The third
exercises the Python consumers directly. All three fit on a local machine.

```sh
(cd lean && lake build)
(cd lean && lake env lean ../tests/proof_premises.lean)
python3 -B -m unittest discover -s tests -p test_proof_premises.py -v
```

### What survives changing one input?

1. **Can the writer use this grant?** Start with ceiling 3 and epoch
   11. Issue grant 71 for principal 101, operation 201 and object 301.
   Approve, dispatch, write, observe and roll back at ticks 1 through
   6. An [accepted write](../lean/AsiStackProofs/AuthorityEffectRefinement.lean#L568-L581)
   requires the exact active grant, matching approval and dispatch,
   no recorded revocation, the current epoch, time at or before expiry,
   a use left and an effect receipt. The [consumer](../scripts/validate_authority_effect_refinement.py#L194-L280)
   compares the grant fields at the write. It checks the observation
   flag against an outstanding count later. With that flag false it
   stops after the write with one outstanding effect. With it true the
   [reference run](../lean/AsiStackProofs/AuthorityEffectRefinement.lean#L682-L690)
   ends with no uses left and no outstanding effect. The model trusts
   the issuer, clock, independence and exactness declarations. To
   challenge the real observation, compare the request with a
   [separate read of the intended receiver](reader_manuscript_review.md#which-receiver-got-the-prediction).
   No step here proves byte recovery or enforces a production grant.
   [Authority dossier](../evidence_quality/proof_model_dossiers/system-boundaries-and-authority.md)

   **What if recovery requires a receipt for this write?** Consider attempt
   71, operation 201, object 301, version 11. A separate
   [Lean rule](../tests/recovery_receipts.lean) and
   [Python consumer](../scripts/recovery_receipts.py) check all four fields,
   compare the version still present, require declared independence and
   consume a previously unused observation serial. In a grid of 128
   cases, only the matching write at version 11 with independence declared
   and fresh serial 51 passes. Object 302, a report of version 10, a
   concurrent update to version 12 and reuse of serial 50 each fail.
   Reusing 51 also fails after consuming it.

   Lean proves identity on admission and rejection of the same serial
   in the returned state. The 128 cases check agreement with Python.
   Run `python3 -B -m unittest discover -s tests -p test_recovery_receipts.py`
   from the checkout. This separate test leaves the earlier counterexample
   intact. It assumes truthful identifiers, globally unique observation
   serials, a retained consumption history and an atomic version check.
   Two workers reading the same old history can both pass. Neither the
   check nor the proof observes a restored byte or authenticates a witness.

2. **Can evidence review promote a claim?** Supply the same claim,
   proposition, obligation, predicate and current state with a fresh
   event relative to the last recorded event. The [two rejection rules](../lean/AsiStackProofs/EvidenceTransitionRefinement.lean#L180-L209)
   exclude changes to the three projections and requests to assign
   support, act externally or move a parent or descendant. For
   `argument` toward `syntheticTestBacked`, the [consumer](../scripts/validate_evidence_transition_refinement.py#L116-L197)
   requests synthetic validation if it is absent, even with source
   grounding. With all inputs supplied, the [six examples](../lean/AsiStackProofs/EvidenceTransitionRefinement.lean#L226-L236)
   accept freezing, evidence binding, review, decision, handoff and
   acknowledgment. **The caller supplies each stage separately.**
   The examples never derive the sixth state from the first. A request
   to assign support fails at every stage. Review quality, actual test
   performance and custody between calls remain external.
   [Evidence dossier](../evidence_quality/proof_model_dossiers/evidence-states-and-claim-discipline.md)
3. **Can a replay authorize an action?** Register artifact 801,
   version 5, bind provenance, validate replay, cross-check reality,
   bind trust and admit. The [completed example](../lean/AsiStackProofs/ArtifactRealityRefinement.lean#L472-L478)
   has six receipts and one observation. The [run invariant](../lean/AsiStackProofs/ArtifactRealityRefinement.lean#L295-L314)
   preserves identity and both support and effect counts, initially
   zero here. The [consumer](../scripts/validate_artifact_reality_refinement.py#L150-L223)
   checks artifact, lineage and last event, then the fields needed at
   that stage. Remove the independent match at step four. The
   [route](../lean/AsiStackProofs/ArtifactRealityRefinement.lean#L457-L458)
   asks for a cross-check and the [state stays at replay](../lean/AsiStackProofs/ArtifactRealityRefinement.lean#L286-L289).
   A shared mistaken source can still make both parties declare a match.
   No external artifact is discovered by testing that field.
   [Artifact dossier](../evidence_quality/proof_model_dossiers/artifact-graphs-audit-logs-and-replay.md)
4. **Did a retry create two effects?** Two attempts under key 1 at
   logical ticks 1 and 2 retain [one attempted key](../lean/AsiStackProofs/IntegratedReferenceTrace.lean#L1089-L1095).
   The [consumer](../scripts/validate_concurrent_effect_ledger.py#L19-L62)
   needs a prior attempt to observe and a receipt after observation
   to close. The service's early queue acknowledgment fails that
   interpretation. The [later decision](reader_manuscript_review.md#what-does-the-receiver-still-owe)
   passes after the row is read. An abstract key cannot identify a
   payload, prove uniqueness in storage or establish a shared clock.
   See the [input inventory](reader_manuscript_review.md#could-the-right-answer-come-from-the-wrong-run)
   and [integration dossier](../evidence_quality/proof_model_dossiers/integrated-reference-architecture.md).

These examples share no global identifier. Passing one gives no
permission to splice its terminal state into another. If a consumer
starts comparing observation identity, revisit the 301/302 example.
If the claim consumer starts persisting stages, test the actual handoff
and replay after interruption.

**Reproduction boundary.** The three Python tests and eight Lean examples
passed locally. The wider command
`python3 scripts/validate_artifact_reality_refinement.py` passed all
eight suites on [the August 2 revision](https://github.com/corbensorenson/asi-stack-book/commit/9794918648ab2b06375f4adbc816c6597664b448).
Its model, validator, eight subsidiary validators and saved refinement
result match the working copy. Here all 33 routes and 53 refusal cases
also passed directly. The wider command still stops at the repository
receipt check. The [current replay receipt](../experiments/reference_trace/replay_results/2026-07-02-resource-flagship.json)
differs from the one in that revision and names an earlier digest for
the integrated chapter. Preserve both versions. The original eight-suite
pass applies to that checkout alone.

### Can two correct handlers close the same case twice?

A desk receives a request at tick 1 and observes its effect at tick 2.
One reviewer acknowledges it at tick 3. A second reviewer working from
the same observation assigns it to the unresolved queue at tick 4.
Each decision passes against the earlier state. Follow the first decision
with the second and the ledger rejects the second, preserving the first.

**What to pass on.** Give the next handler the actual state after the
previous batch. Keep the epoch, revocation tick, logical time and all
five lists of keys. A queue length or observation count loses identities.
A stale state with the right key can still lose the decision about it.

The [handoff proof](../tests/ledger_join.lean#L9-L48) starts from a
state in which every observation has an attempt, every terminal key
has an observation and the three types of terminal decision are mutually
exclusive for that key. The initial state qualifies. For **any** two
accepted batches sharing the exact intermediate state, their concatenation
reaches the same final state and preserves all three conditions.
The proof checks each kind of event, extends the result by induction
and uses [the existing composition rule](../lean/AsiStackProofs/IntegratedReferenceTrace.lean#L1010-L1021).
The [two competing decisions](../tests/ledger_join.lean#L56-L66)
show why the shared state matters.

This result permits an observation to stay open across a handoff.
At the end of an audit the [Python consumer](../scripts/validate_concurrent_effect_ledger.py#L51-L61)
can additionally require every observed key to have a disposition.
The case at tick 2 passes as an intermediate state and fails that final
check. Even the final check leaves attempts without observations
outside this obligation. No progress guarantee follows.

**Compare the implementations.** With the same prerequisites as above,
run the following from the checkout root.

```sh
python3 -B -m unittest discover -s tests -p ledger_handoff.py -v
```

The [test](../tests/ledger_handoff.py) calls the [Lean step](../lean/AsiStackProofs/IntegratedReferenceTrace.lean#L794-L846)
through a [small adapter](../tests/ledger_oracle.lean). Each event carries
its kind, key, epoch, tick and Boolean receipt. Integers must be
nonnegative. An absent revocation time remains absent. Python appends
and Lean prepends, so reverse each list on both crossings. Sorting or
deduplicating would hide a mismatch. Lean returns no successor on
refusal. The adapter reports the preceding state and the first rejected
index, counted from zero. It carries no Python reason string, payload,
observer identity or wall-clock reading.

| December 12 check | Result |
|---|---|
| Start empty at epoch 7 and tick 0. Repeat all six kinds, keys 0, 1 and 2, input epochs 7 and 8, ticks 0 and 1 and both receipt values until no state is new. | 829 reachable states × 144 events. The two implementations agreed on all 9,058 acceptances and 110,318 refusals, including the full state after each step. |
| Run 16 saved cases and 32 longer sequences with 12 keys each. Repeat each long run with a conflicting final decision. | The 32 complete runs passed. All 32 variants stopped at event 49. The Python split and unsplit results agreed at all 3,168 cuts, including empty batches. |
| Remove a receipt, substitute an earlier state at either of two positions or reverse the key order in one answer. | The comparison caught all four disagreements. The wire check also refused four malformed events. |

Python enumerates the reachable set. Lean checks the same starting
state and every edge, including refusals, so an extra successor on
either side would fail the comparison. Larger alphabets are sampled.
The test uses the open-batch policy throughout the transition comparison.
It checks the extra final rule separately. The Python and Lean consumers
still trust the supplied identity and order. This comparison covers
neither the service's encoding of a real request nor the behavior of
two machines racing to write.

The local proof prints its dependencies, `propext`, `Classical.choice`
and `Quot.sound`. It is a test outside the published theorem inventory.
A changed event kind, list order, terminal policy or handoff format
requires rerunning the comparison and revisiting the proof.

### How much does the proof count tell me?

Review a mixed case first. The observation example above is a concrete
computation. The accepted-write lemma quantifies over arbitrary accepted
writes. The direct proof asking for a cross-check at replay concerns one
specified packet. The difference in scope comes from the statements.
The proof classifier describes how Lean establishes them.

| Body classification | Declarations | With native compiler trust | Without that dependency |
|---|---:|---:|---:|
| Derived or decomposed | 1,978 | 11 | 1,967 |
| Direct or projection | 447 | 2 | 445 |
| Unknown or mixed | 728 | 353 | 375 |
| Total | 3,153 | 366 | 2,787 |

Read [proof shape and semantic role](../proofs/proof_semantic_depth_overlay.json)
beside [transitive dependencies](../proofs/axiom_dependencies.json).
In the four modules above, 25 of 103 declarations have mixed or
unclassified bodies. Ten in the authority module cover concrete uses,
revocation, rollback and refused variants. Four in evidence cover
target-specific inputs, adverse evidence, labels and handoff. The
artifact example reaches admission. These 15 depend on native
evaluation. The other ten, in the integrated trace, cover both an
accepted run and failures including custody, time and residuals, plus
three small concurrent-ledger examples. They carry standard logical
dependencies. Even the [tie case](../lean/AsiStackProofs/IntegratedReferenceTrace.lean#L1083-L1088)
evaluates a particular ordered pair. It gives no distributed timing bound.

Reproduce the table after rerunning the [trust audit](proof_artifact_audit.md#transitive-axiom-dependencies).
Match the path, line and declaration name. Stop if the two records
describe different revisions.

```sh
python3 - <<'PY'
from collections import Counter
import json
from pathlib import Path

def read(name):
    return json.loads(Path("proofs", name + ".json").read_bytes())

rows = read("proof_semantic_depth_overlay")["records"]
trust = read("axiom_dependencies")["declarations"]
by_line = {(r["source_path"], r["source_line"]): r for r in trust}
counts = Counter()
assert len(by_line) == len(trust) == len(rows)
for row in rows:
    dep = by_line.pop((row["module_path"], row["source_start_line"]))
    assert dep["declaration"].split(".")[-1] == row["name"]
    native = "native_compiler_trust" in dep["trust_classes"]
    counts[row["syntax_depth_class"], native] += 1
print(sorted(counts.items()))
PY
```

A build checks a term under the stated dependencies. A witness shows
one way to satisfy a contract. A consumer test shows what the
implementation checked on those inputs. A field about the world still
needs an observation. None of the counts estimates correctness in use.

### Which planned result would change a decision?

Keep all 14 [planned targets](../proofs/proof_manifest.json) at their
current status. Give the [admission question](book_outline.md#L8218)
priority for a fixture because a proposed lesson now reaches a
[review boundary](reader_manuscript_review.md#what-does-the-receiver-still-owe).
The adapter may suggest a policy. Does a favorable evaluation by
itself allow a downstream reader to use the policy?

For the [adaptive commit chapter](../chapters/adjudicated-persistence-and-the-adaptive-commit-boundary.qmd#L548-L561)
test this necessary condition. For each realized version, scope and
decision epoch, entering admitted use requires **both** current
qualification for that tuple and current authority for the same tuple.
Treat a missing or mismatched record as insufficient. Assume distinct
competent reviewers, authentic inputs, a fixed clock and no change
during the decision. Hold all other requirements satisfied for the
positive example.

Use this tiny consumer to challenge the proposed rule. The two
arguments stand for different record types. It tests the prerequisite
for review and grants no operational permission.

```python
from itertools import product

candidate = ("retry-policy-v2", "local case", 7)
old = ("retry-policy-v1", "local case", 7)
records = [None, old, candidate]

def ready(qualification, authority):
    return qualification == candidate and authority == candidate

pairs = list(product(records, repeat=2))
assert [p for p in pairs if ready(*p)] == [(candidate, candidate)]
assert not ready(candidate, None)
assert not ready(old, candidate)
assert not ready(candidate, ("retry-policy-v2", "all cases", 7))
assert not ready(("retry-policy-v2", "local case", 6), candidate)
```

Only one of nine pairs passes. The two extra checks vary scope and epoch. Accepting either record alone would
allow the first refused example. A same-version check alone would miss
a changed scope or epoch. Before commissioning Lean work, require a
real consumer that keeps both records current through use, with a
replay of a stale or withdrawn qualification. If the decision vanishes
or an existing contract already enforces it, keep the target planned.
This exercise demonstrates no learning benefit.

| Other planned questions | Count | First reason to revisit |
|---|---:|---|
| [World state and restoration](book_outline.md#L3657-L3658) | 2 | A simulator supplies two distinct model states for one external state and a persistent consequence after reversal. |
| [Method qualification](book_outline.md#L3825-L3826) | 2 | A review route can vary qualification, assurance and authority separately and try sole self-review. |
| [Work surfaces](book_outline.md#L4560-L4562) | 3 | A real handoff exposes the before and after records, an unchanged state after refusal and a misleading summary. |
| [Learning topology](book_outline.md#L5973-L5974) | 2 | A compiler has a stated preservation obligation, or a staged model can justify the required information assumptions. Treat these as separate decisions. |
| [Placement and evidence](book_outline.md#L8216-L8217), [compiler and descendants](book_outline.md#L8219-L8220) | 4 | A placement comparison distinguishes equal outcomes, a policy orders commitments, or an actual compiler or descendant inventory can test its respective obligation. |

## Summary

| Adequacy class | Targets | Meaning |
|---|---:|---|
| adequate finite-record invariant | 272 | The current Lean predicate is adequate for a narrow repository/process or finite-record claim if the claim text remains narrow. |
| useful but too narrow | 40 | The predicate is a useful guard, but the chapter needs state-machine, trace, integration, empirical, or benchmark tests before the proof can support the larger boundary. |
| needs richer state-machine or review semantics | 0 | The current finite record omits timing, lifecycle, review, social, adversarial, or governance semantics that are central to the chapter. |
| needs executable tests first | 17 | Behavior, replay, routing, context, tool-use, memory, artifact, learning-topology, reflexive-system, cognitive-method, or adaptive-persistence mechanics need deterministic harnesses before stronger proof work is meaningful. |
| needs empirical or baseline tests first | 15 | Performance, efficiency, policy, substrate, or quality claims need workloads, baselines, measurements, and negative controls before proof adequacy can rise; deterministic accounting harnesses may check record discipline but do not replace model or workload results. |
| research-agenda until artifact import | 0 | The proof target remains a placeholder guard until external/local project artifacts are imported, built, replayed, or otherwise inspected. |

The reviewed targets still build as narrow finite-record predicates. The review changes the project backlog, not the theorem status.

## Review Rules

- Lean build success means the checked finite predicates compile.
- A finite predicate is not automatically an adequate formalization of the chapter boundary.
- Proof adequacy cannot promote a claim unless the claim is scoped to what the proof actually checks.
- Schemas validate record shape, tests validate behavior, benchmarks validate measured claims, and source notes support drafting context. These lanes remain separate.
- `proofs/proof_triage.json` records routing into Lean, not adequacy of the resulting formalization; update it only when a proof target is added, retired, or rerouted.

## Proof Depth Classifier

`docs/proof_depth_classification.md` is generated by
`python3 scripts/validate_proof_depth.py --write` and checked by
`python3 scripts/validate_proof_depth.py`. It classifies Lean theorem bodies by
proof shape, not semantic adequacy. Current proof-depth snapshot: 344 proof targets, 130 Lean modules, 3153 theorem declarations, 1978 derived/decomposed, 447 direct/projection, 728 unknown/mixed, and 2/2 safety-critical chapter classifications present.

This does not invalidate the Lean build or the proof target manifest. It
records that the safety-critical modules are traceability hooks until they are
either upgraded with richer state, transition, lifecycle, or review semantics,
or explicitly scoped in the relevant chapter limitation prose as
projection-only finite-record claims. No support state changes were made.

## Safety-Critical Projection Classifications

The five v1.0 safety-critical chapters now classify their current Lean hooks as
`projection-only traceability` in the chapter Formalization hooks sections.
This satisfies the v1.0 honesty gate by narrowing what the implemented Lean
hooks are allowed to mean; it does not strengthen the underlying proofs.

| Chapter | Lean module | Current v1.0 classification |
|---|---|---|
| `constitutional-alignment-substrate` | `AsiStackProofs.Alignment` | Adequate finite authored-record envelope: the route checks and legacy lifecycle now sit beside exact two-predicate refinement and a contestable amendment lifecycle. The 73-theorem surface proves exact accepted advancement; constitution, amendment, prior/candidate predicate, proposer, and affected-party custody; non-increasing authority and zero support/effect assignment; distinct proposal, review, and ratification roles; affected-party appeal with separate review; refinement before ratification; monotone dissent and adverse history; exact rollback after upheld appeal; arbitrary-run preservation; batch composition; terminal closure; widening and role-capture rejection; transitive no-reintroduction; and count non-identifiability. The independent validator reconstructs six amendment events, all seven splits, eleven rejecting controls, six terminal rejections, and all sixteen predicate pairs. Adequacy is only for authored finite-record semantics; predicate meaning/completeness, legitimate standing or ratification, reviewer competence, material rights usability, effect-complete rollback, deployed conflict resolution, alignment behavior, support, and safety remain unproved. |
| `agency-dignity-and-corrigibility` | `AsiStackProofs.Corrigibility` | Mixed finite-record envelope: four generic route consequences now sit beside a 20-theorem executable correction-control lifecycle covering exact accepted advancement, control/action/affected-party/principal custody, zero authority/consent/support/effects, non-increasing authority, material notice, independent review and correction paths, bounded approval/delegation with future expiry, affected-party-representative challenge, accountable correction with residual custody, arbitrary-run preservation, exact batch composition, one five-event witness, and seven independently reconstructed rejecting controls. It still requires affected-party-standing evidence, notice comprehension, consent quality, reviewer competence and independence, real interface usability, approval-service quality, correction outcome truth, rollback/shutdown execution, and deployed correction-pathway semantics before it can support corrigibility claims. |
| `moral-uncertainty-and-value-conflict` | `AsiStackProofs.ValueConflict`; `AsiStackProofs.GovernanceRights` | Adequate finite authored-record envelope: the 73-theorem Value Conflict surface preserves exact stakeholder/profile/dissent custody, scalar information-loss boundaries, independent review and affected-party appeal, non-increasing authority, monotone history, composition, redress, expiry, and terminal closure. The 46-theorem Governance Rights surface adds a nine-event audit-to-successor exercise with exact case, holder, custodian, source/destination, fork, and eight-field rights-bundle custody; separated initial, appeal, and fork review; non-increasing authority; no legal/support/effect assignment; monotone appeal/remedy/adverse/obligation/replacement history; composition; and terminal closure. Independent consumers reconstruct both complete traces, all sixteen combined split points, thirty-three lifecycle controls, fourteen terminal rejections, all eight support profiles, and two dissent-custody controls. Adequacy is only for authored finite-record semantics. Stakeholder completeness, legitimate standing, moral or legal correctness, reviewer competence or institutional independence, material audit/appeal/redress, export fidelity, fork safety, successor behavior, deployed enforcement, support, and safety remain unproved. |
| `governance-rights-fork-exit-and-audit` | `AsiStackProofs.GovernanceRights` | Adequate finite authored-record envelope for the folded governance-right subclaim: four retained generic consequences and three sanitized import results now sit beside 39 lifecycle declarations. One nine-event trace orders independent review, audit delivery, affected-party redaction appeal, separate appeal review, redress, portable-state export, separate fork review, exact obligation binding, replacement verification, and holder closure. Arbitrary runs preserve exact rights and system custody, non-increasing authority, no legal/support/effect authority, monotone contestability history, composition, and terminal closure; the independent consumer checks ten splits, twenty-one controls, and nine terminal rejections. Authored fields do not establish legal rights, legitimate standing, reviewer competence or institutional independence, material access/redress, export fidelity, fork safety, successor behavior, deployed enforcement, support, or safety. |
| `recursive-self-improvement-boundaries` | `AsiStackProofs.SelfImprovementRefinement` | Adequate finite authored-record envelope: 22 retained legacy declarations preserve reviewed Boolean/projection lineage, while two refinement theorems and an independently encoded consumer connect eight reachable stages, all 118 routes, 129/129 rejecting mutations, one bounded replacement handoff, one returned outcome reconciliation, and version-2 readmission. This does not establish objective legitimacy, state completeness, evaluator or monitor competence, useful improvement, live authority enforcement, production replacement, semantic recovery, effect-complete rollback, recursive composition safety, reproduction, transfer, or support. |

## Chapter-Level Target Classification

| Chapter | Targets | Adequacy class | Next action |
|---|---:|---|---|
| `asi-is-a-stack-not-a-model` | 3 | adequate finite-record invariant | The exact 34-theorem surface proves arbitrary-run authority/effect-accounting and caller-ceiling invariants, trace validity and batch composition, persistent revocation, complete admitted-contract obligations, unauthorized-external-action exclusion, arbitrary-length non-widening handoff chains bounded by the initial source ceiling, adjacent artifact custody, one closed effect/observation/rollback witness, and explicit countermodels. The recompiling consumer preserves 18 route cases, 13 prefixes/compositions, six authority fixtures, three runtime paths, two handoff countermodels, and 12 mutations. This is adequate only for authored finite-record semantics; architectural necessity or superiority, authentic custody, distributed execution, deployment, natural usefulness, reproduction, transfer, safety, support, and ASI remain unproved. |
| `the-efficient-asi-hypothesis` | 4 | needs empirical or baseline tests first | The chapter-owned module now proves complete seven-class cost addition/monotonicity and an executable finite selector's membership, eligibility, and modeled-minimum properties, with 2/2 independent selector agreements and cheaper unauthorized/failed-quality countermodels. The shared nine-stage route-economy lifecycle remains. Still build natural workloads, calibrated cost estimates, quality and residual observations, strong baselines, hidden-cost measurements, and transfer tests before stronger support. |
| `system-boundaries-and-authority` | 4 | adequate finite-record invariant | The exact 31-theorem grant-to-effect surface proves arbitrary-run state and caller-ceiling invariants, valid-trace extraction, composition, rejected-event noninterference, exact rollback accounting, persistent revoked IDs, and revoked-suffix exclusion. The exact 59-theorem authority surface adds a transitive delegation-chain refinement with arbitrary-run identity custody, attenuation, epoch/expiry continuity, non-authority, composition, a two-hop witness, exact substitutions, thin-summary information loss, and complete transport. Their shared consumer preserves six authority fixtures, three effect traces/20 events, one two-event delegation trace, 26 batch splits, five revocation entries, 67/67 state-noninterfering mutations, one summary collision, and 20/20 transport-field rejections. Adequacy is limited to abstract numeric identities, trusted receipts, finite sequential records, and local effects; authentic issuance or delegation, hidden descendants, complete effect observation, concurrent/distributed delegation or revocation, deployed enforcement, production security, reproduction, and transfer remain unproved. |
| `failure-modes-of-ungoverned-intelligence` | 5 | adequate finite-record invariant | The exact 44-theorem recovery refinement joins the older incident, recurrence, and detector routes to an observation-ingress and five-stage recovery lifecycle. It admits only operating, identity-matched, fresh, evidence-bearing, independently observed, authority-bounded, quarantine-safe, non-authorizing records; preserves rejected state; keeps unclassified observations as unmapped residuals; refines three admitted observation classes to recovery detection; opens one residual while disabling effects and promotion; preserves arbitrary-run incident/version custody and zero support/external authority; accounts exactly for receipts, incidents, recoveries, and recurrences; composes across batches; guards readmission; and re-isolates recurrence. Its independent consumer checks 26 named ingress controls, 256 exhaustive ingress combinations, six recovery splits, and 117 recovery mutations. Adequacy is only for these authored finite-record semantics. Event truth, detector/evaluator independence, actual effect and containment observation, remediation and restart efficacy, escape and recurrence measurement, deployed recovery, reproduction, transfer, safety, and chapter-core support remain Project Theseus or empirical work. |
| `military-ai-autonomous-weapons-and-strategic-stability` | 1 | adequate finite-record invariant | The eight-step non-operational dossier review preserves accumulated public-safe scope, bounded authority, meaningful-judgment conditions, observation trust, safe posture, interaction assumptions, custody, and non-authorizing boundaries; one complete witness reaches only a Project Theseus public-safe simulation, 45/45 mutations block readiness and receive exact repair or refusal dispositions, three adverse arithmetic changes preserve rejection, and two collision pairs prove that interface presence and local component evidence cannot recover the stronger modeled decisions. This is adequate only for finite authored-record, monotonicity, and non-identifiability claims. Run independently designed public-safe simulations and representative human-factors, legal, institutional, adversarial, and interaction studies before interpreting any field as true or claiming weapon authorization, lawful use, meaningful control in practice, escalation reduction, strategic stability, safety, support, release, transfer, or external effect. |
| `evidence-states-and-claim-discipline` | 3 | adequate finite-record invariant | The foundational missing-evidence blocker and projection-aware six-stage refinement preserve exact atom/proposition/obligation/predicate identity, target-specific evidence, adverse-transition duties, ledger handoff, and no-authority boundaries; keep the result narrow because it does not establish evidence truth, semantic projection equivalence, reviewer independence, or a correct live support decision. |
| `scalable-oversight-and-adversarial-ai-control` | 7 | adequate finite-record invariant | The seven public targets now resolve to a seven-stage oversight-review lifecycle with exact task, consumer, protocol, cohort, system, supervisor, evidence-view, dependency, baseline, auditor, policy, residual, authority, and version custody; 58 independently encoded routes; 65/65 mutation rejection; one bounded-use handoff; and one trigger-plus-descendant-invalidation transition to protocol version 2. This is adequate only for finite authored record discipline: it does not establish reviewer competence, independence, calibration, outcome truth, protocol efficacy, debate or consultancy value, weak-to-strong generalization, causal usefulness, deployed invalidation, readiness, safety, release authority, transfer, or ASI; run the frozen matched direct/assisted/adversarial review campaign next. |
| `capability-thresholds-and-deployment-commitments` | 8 | adequate finite-record invariant | The eight public targets now resolve to a six-stage repeated-assessment lifecycle with exact identity custody, 43 independently encoded routes, 48/48 mutation rejection, one readiness handoff, and one trigger-plus-descendant-invalidation transition to assessment version 2. This is adequate only for finite authored record discipline: it does not establish assessment correctness, threshold adequacy or crossing, comparability, capability, evaluator independence, safeguard/bypass/rollback efficacy, exception legitimacy, deployed invalidation, institutional compliance, readiness, safety, authority, release, transfer, or ASI; run the frozen natural assessment and exercised-safeguard campaign next. |
| `safety-cases-and-structured-assurance` | 8 | adequate finite-record invariant | The eight legacy routes now feed a six-stage versioned refinement that binds exact case, context, hazard, evidence, challenge, reviewer, authority, and residual identity, reaches all 30 routes, rejects 35/35 mutations, and returns a readiness-bound case to challenge only after cause, affected-path, and descendant-invalidation records. This remains record discipline, not case validity, hazard completeness, countercase quality, evidence adequacy, control efficacy, reviewer independence, safety, readiness, release authority, deployed invalidation, or ASI; run the prospectively frozen real case-compilation and review campaign next. |
| `human-intent-as-a-formal-input` | 5 | useful but too narrow | All five targets now resolve to the 36-theorem refinement: explicit event-write ownership, arbitrary-run identity/ceiling custody, recursive trace validity, batch composition, four lifecycle witnesses, 40/40 state-noninterfering lifecycle mutations, six omitted command-field collisions, two route-changing thin-transport collisions, an exact-router impossibility result, full command-lowering injectivity, complete seven-field route-transport round-trip/injectivity/preservation, and 10/10 plus 7/7 mutation rejection. Still add natural parser, legitimate authority-extraction, consent, bounded-default, prompt-injection, semantic-lowering, and deployed end-to-end tests. |
| `human-factors-and-meaningful-control-in-oversight` | 2 | adequate finite-record invariant | The two public targets now resolve to thirty-two declarations: the retained admission router plus a reachable six-stage review lifecycle with exact oversight, reviewer, action, decision, and authority-ceiling custody; one-step and arbitrary-run authority and receipt-order invariants; accountability ancestry; one five-event closure witness; and thirteen rejecting lifecycle countermodels. The independent consumer requires the exact surface and rejects fifteen record mutations. This is adequate only for authored finite-record discipline: it does not establish comprehension, calibrated workload, reviewer competence, automation-bias resistance, intervention efficacy, outcome truth, moral or legal responsibility, meaningful control, safety, support, deployment, reproduction, or transfer. Run the frozen representative human-in-the-loop campaign and a Project Theseus cross-component integration next. |
| `inner-alignment-mesa-optimization-and-learned-objective-integrity` | 2 | useful but too narrow | The constructive counterexample proves that one deterministic inference over an equal compliant trace cannot identify both distinct authored objective hypotheses, and the eight-stage lifecycle reaches bounded handoff and material-change invalidation through plural hypotheses, independent evidence lanes, sealed shift/opportunity tests, concealment-aware mitigation review, residual uncertainty, authority/expiry/rollback custody, and independent review while rejecting 59 mutations with exact state preservation. These targets remain finite authored semantics: they do not identify a learned objective, detect mesa-optimization, deception, or gradient hacking, establish evaluator or monitor competence, prove mitigation removal, validate deployment behavior, or establish alignment or safety. Run the competent causal/adversarial campaign and Project Theseus integration next. |
| `constitutional-alignment-substrate` | 7 | adequate finite-record invariant | The constitutional side now has a 73-theorem authored-record surface: a legacy transition witness; exact two-predicate refinement; and a six-event amendment lifecycle with distinct proposer, reviewer, ratifier, affected-party appellant, and appeal reviewer roles, non-increasing authority, exact predicate custody, dissent/adverse-history monotonicity, upheld-appeal ordering, exact prior-predicate rollback, arbitrary-run preservation, batch composition, terminal closure, and eleven rejecting controls. The independent validator reproduces all seven splits, six terminal rejections, and the exhaustive sixteen-pair refinement matrix. This is adequate only for those finite-record claims. Predicate meaning/completeness, legitimate standing or ratification, reviewer competence, material rights usability, effect-complete rollback, deployed conflict resolution, alignment behavior, support, and safety remain empirical, institutional, or Project Theseus work. |
| `moral-uncertainty-and-value-conflict` | 7 | adequate finite-record invariant | Seven non-import targets now resolve to the 73-theorem Value Conflict surface, the 46-theorem Governance Rights surface, and the retained shared safety lifecycle. Exact profile/dissent and eight-field rights-bundle custody; separated initial, appeal, and fork review; standing-recorded affected-party challenge; non-increasing authority; zero legal/support/effect assignment; monotone contestability history; open-appeal ordering; arbitrary-run preservation; batch composition; redress, export, fork binding, replacement verification, expiry, and terminal closure are explicit and independently reconstructed. This is adequate only for authored finite-record claims. Stakeholder completeness, legitimate standing or representation, moral or legal correctness, reviewer competence or institutional independence, material rights usability, export fidelity, fork safety, successor behavior, deployed enforcement, support, and safety remain institutional, empirical, or Project Theseus work. |
| `moral-uncertainty-and-value-conflict` | 1 | useful but too narrow | Theseus governance-rights receipt-suite import bridge added for bounded fixture counts, constitutional predicate counts, record counts, public-safety boundaries, chapter-core-promotion rejection, and legal-rights-overclaim rejection; still add real access-path usability, legal/institutional semantics, reviewer-independence evidence, export/fork usability tests, clean live Theseus replay, deployed governance traces, and external review before treating it as governance-rights evidence. |
| `stable-capability-fields` | 4 | adequate finite-record invariant | Twenty-six declarations now bind exact field/evaluator/authority/regression/rollback identity, accepted receipt-bearing advance, rejected-state noninterference, arbitrary-run identity and non-authority preservation, exact composition, absorbing retired/quarantined states, and exact closed witnesses. The independent consumer checks contiguous traces, six rejecting controls, the theorem surface, and compilation. This is adequate only for the encoded finite lifecycle; deployed route validation, evaluator-integrity measurement, real regression preservation, organizational terminal governance, rollback execution, and production lifecycle enforcement remain unproved. |
| `capability-replacement-and-rollback` | 6 | adequate finite-record invariant | The exact 60-theorem module places the retained transaction/lifecycle routes and three fixture bridges under a reachable preparation, canary, clean-or-failed monitor, default-or-rollback model. One coherent invariant binds stage to active implementation, active authority, zero support assignment, and zero external-effect authority. Arbitrary accepted runs preserve that invariant, exact field/prior/candidate/ceiling identity, authority bounds, trace validity, and batch composition; every failed-monitor suffix remains failed or rolled back and cannot activate default; accepted rollback restores the prior implementation with zero active authority; and exact clean-commit and failed-recovery objectives close. The independent consumer recompiles the surface and retains two transactions plus seven route/sequence controls. Adequacy is only for those authored finite-record semantics. Event truth, regression and monitor quality, evaluator independence, inventory-complete effects, deployed replacement and rollback, semantic recovery, useful improvement, reproduction, and transfer remain unproved. |
| `security-kernel-and-digital-scifs` | 4 | adequate finite-record invariant | The exact 56-theorem surface retains the route and commit envelopes beside a 35-theorem authority-use transaction. Eight ordered events cover bounded lease, scoped mediated substitution, execution, sanitization, independent declassification, zeroization-before-commit, residual custody, and canonical descendant-ID revocation. Rejected events preserve exact state; arbitrary runs preserve identity, non-authority, narrowing, the descendant inventory, and valid traces; exact witnesses reach commit and revocation; revocation is terminal for all eight event kinds; and a same-count identity collision proves count-only revocation admission cannot be exact. The independent consumer rejects twelve controls without state change and checks all six three-ID inventory permutations. This is adequate only for authored finite-record semantics. The model trusts every field and does not discover real descendants, establish complete mediation, sanitizer/declassifier competence, effect-complete runtime revocation, isolation, side/covert-channel control, prompt-injection containment, privacy, security, deployment, reproduction, transfer, or chapter-core support; those remain empirical or Project Theseus work. |
| `model-weight-custody-and-hardware-roots-of-trust` | 8 | adequate finite-record invariant | Forty-four declarations retain nine finite routes beside a 35-theorem versioned transaction. Six ordered events cover independent attestation, bounded key release, no-distribution load, independent observation, canonical descendant-key revocation, and terminal erasure. Rejected events preserve exact state; arbitrary runs preserve identity, descendant inventory, valid traces, non-authority, narrowing, and composition; exact witnesses reach observation and erasure; erased states reject every modeled event kind; and an equal-count identity collision proves count-only exact revocation admission impossible. The independent consumer recompiles the surface, rejects twelve lifecycle controls, checks all six terminal event kinds and all twenty-four four-key inventory permutations, and retains the eight-route fixture plus nine fixture mutations. This is adequate only for authored finite-record semantics. The model trusts every field and does not establish attestation genuineness, hardware trustworthiness, key-service behavior, weight confidentiality, extraction resistance, deployed erasure, security effectiveness, model safety, readiness, authority, or ASI; those remain empirical or Project Theseus work. |
| `privacy-data-rights-and-information-flow-governance` | 2 | adequate finite-record invariant | The exact 38-theorem module retains eleven information-use route results beside a 27-theorem reachable purpose binding, minimization, flow mapping, privacy evaluation, rights disposition, activation, revocation, and deletion-record lifecycle. Arbitrary accepted finite runs preserve exact subject/dataset/purpose/jurisdiction identity, a canonical duplicate-free known-copy identity inventory, authority ceilings, zero support/external-effect authority, one receipt per event, valid traces, and composition; rejected events preserve exact state; activation requires prior rights disposition; active use cannot jump to deletion; revocation zeros authority; exact deletion disposition names the known-copy inventory and becomes terminal; and a same-count collision proves count-only deletion admission cannot be exact. The independent validator recompiles the surface, retains the twelve-surface transaction and twenty-six mutations, closes one eight-event witness, rejects fourteen lifecycle controls without state change, checks all 24 four-copy permutations, and rejects all eight event kinds after deletion recording. This is adequate only for authored finite-record discipline: it does not establish lawful purpose, consent, complete copy discovery, privacy, rights fulfillment, deletion in fact, total erasure, or compliance. Project Theseus owns the frozen six-arm natural campaign with strong extraction and membership attacks, independently implemented evaluators, prospective checkpoint authority, lineage/rights propagation, deletion residual accounting, and joint utility, privacy, rights, latency, and governance-cost gates before any privacy, unlearning, compliance, or chapter-core support claim. |
| `confidential-and-verifiable-ai-computation` | 1 | adequate finite-record invariant | The eight-step review preserves transaction identity, guarantee and evidence-role separation, freshness, leakage, observable fallback, cross-owner handoff, and non-authority; 48 mutations receive exact repair or refusal dispositions. Typed evidence non-substitution, finite leakage accounting, receipt and leakage invalidation, fallback rejection, two information-loss countermodels, and a Privacy Information Flow rejection are adequate only for the encoded finite-record and impossibility claims. Run implemented cryptographic or protected-compute paths with independent appraisers, side-channel and mismatch probes, matched workloads, recovery, and complete denominators before any cryptographic-security, hardware-trust, privacy, authorization, cost, deployment, support, or transfer claim. |
| `ai-supply-chain-integrity-and-lifecycle-provenance` | 6 | adequate finite-record invariant | The exact 34-theorem module retains seven admission routes beside a 27-theorem reachable bind, clean-or-critical review, admit-or-quarantine, and revoke lifecycle. Arbitrary accepted finite runs preserve exact artifact/digest/lineage/supplier/build identity, canonical duplicate-free component identity, authority ceilings, zero support/external-effect authority, trace validity, and composition; rejected events preserve exact state; admission and invalidation receipts are exact; quarantine excludes admission; exact component revocation returns authority to zero and becomes terminal; and a same-count identity collision proves count-only revocation classification cannot be exact. The independent affected-path consumer recompiles the surface, retains one three-project graph and ten fixture mutations, closes both lifecycle paths, rejects eleven lifecycle controls without state change, checks all 24 four-component permutations, and rejects all five event kinds after revocation. This is adequate only for authored finite-record semantics. Event fields remain trusted inputs, and the packet does not establish advisory accuracy, signature genuineness, inventory discovery or world completeness, artifact integrity, absence of compromise, data fitness, supplier trustworthiness, deployed quarantine/revocation, legal compliance, model safety, readiness, authority, or ASI; Project Theseus owns natural lifecycle work with independent rebuild/supplier evidence, propagation cost, false quarantine, repair latency, and unresolved-residual measurement. |
| `recursive-self-improvement-boundaries` | 3 | adequate finite-record invariant | All three targets now resolve to an eight-stage proposal-to-outcome and material-change-readmission lifecycle with exact identity, protected-partition, non-widening-authority, full-state, evaluator, monitor, rollback, residual, descendant, and version custody; 118 independently encoded routes; 129/129 mutation rejection; one bounded replacement handoff; one returned outcome reconciliation; and version-2 readmission with support/effect `none`. The seven inherited suites retain their exact positive, negative, rollback, `no_change`, and zero-threshold-pass boundaries. This is authored record discipline only: run the natural candidate-authored, separately operated evaluator/monitor, effect-bearing canary, matched-baseline, rollback/compensation, recursive-depth, reproduction, and transfer campaign before any useful-improvement or safety claim. |
| `intent-to-execution-contracts` | 7 | adequate finite-record invariant | The 37-declaration reachable vertical model gives each event kind an exclusive payload, proves one-step and arbitrary-run custody, authority, logical-time, effect-accounting, delivery, stop, and residual invariants, reaches delivery through one ten-event witness, and rejects eighteen closed countermodels. Its independent consumer compiles the exact theorem surface and checks nine executed scenarios, 89 events, and 30 concrete mutations. Authored identities, authority, receipts, observations, verifier labels, rollback, and residual fields remain trusted; run parser/dispatcher, approval-service, tool-effect, recovery, usefulness, reproduction, and transfer work in Theseus before broader claims. |
| `planning-as-a-control-layer` | 7 | useful but too narrow | The seven targets now group 71 declarations. The 53-theorem Planning surface retains its reachable command-to-replan lifecycle and adds five graph-bound admission results requiring lifecycle admissibility, exact output-artifact/graph identity, and PlanForge verification together. The 18-theorem PlanForge surface checks bounds and strict topological order over actual finite edges, proves dependency paths strictly increase and cannot cycle, supplies one reachable diamond witness and three rejecting graph controls, proves a five-field summary non-injective for admission with no exact summary classifier, and proves complete edge-carrying transport round-trip/injectivity/admission preservation. The independent scheduler consumer recompiles both modules, reconstructs four graph cases and five reachable pairs, and rejects 12/12 complete-transport mutations. This is adequate only for the finite listed-edge and bridge claims; keep the chapter `useful but too narrow` pending natural decomposition/dependency truth and completeness, context/route quality, selected-tier, cost-quality, live-feedback, deployed scheduler/replanning, causal-ablation, reproduction, and transfer evidence. |
| `governed-world-models-and-reality-grounding` | 2 | adequate finite-record invariant | The 32-declaration module combines retained admission/residual classifiers with a reachable six-event lifecycle, arbitrary-run identity/non-authority/ceiling invariants, exact rejection, actuality separation, independent effect-observation custody, and residual ownership. The independent consumer reconstructs six accepted events and eleven rejections. It still trusts every semantic field and requires temporally separated observations, stale or disagreeing sensor controls, calibrated uncertainty, competing baselines, interventions, and consequential closed-loop workloads before supporting reality-grounding, causal, control, or safety claims. |
| `reflexive-model-world-systems` | 2 | needs executable tests first | The two finite proof targets are planned but not implemented. First reproduce the supplied toy campaigns, define an executable lineage/evidence-ancestry record, and construct explicit equal-world/different-model and model-restored/world-not-restored fixtures. Any later theorem must remain limited to the encoded state projection, rollback inventory, and authority boundary; causal completeness, grounding adequacy, real restoration, legitimacy, safety, and support remain empirical or institutional questions. |
| `perception-sensor-fusion-and-observation-trust` | 2 | needs empirical or baseline tests first | The exact 32-theorem module retains the universal pair classifier and adds total step/run semantics, arbitrary-run exact twelve-field observation identity and non-authority custody, one receipt per accepted event, valid-trace extraction, exact composition, rejected-state noninterference, and terminal invalidation. A same-pairwise-root-summary/opposite-common-cause countermodel proves no classifier over the root pair alone can recover global independence for every modeled case. The independent consumer recompiles the surface, checks all seven trace splits, rejects 46 lifecycle mutations and 13 pair controls, rejects all six event kinds after invalidation, and reconstructs twelve common-cause collisions. These remain authored semantics: declared roots do not establish real dependence, calibration, observation truth, causal grounding, robustness, useful fusion, or safety. Run natural multimodal workloads with shared-cause failures, missing and stale channels, spoofed agreement, calibrated fusion baselines, interventions, independent evaluators, and downstream decision-cost measurements next. |
| `cognitive-compilation-and-semantic-ir` | 3 | adequate finite-record invariant | The three targets now group twelve retained routes with an exact 33-theorem reachable refinement. Its eight-event repaired path increments plan and ledger versions, returns to lowering, closes the represented residual, and requires validation bound to the repaired plan version before acceptance. Arbitrary successful runs preserve exact source identity, zero support/external-effect authority, valid traces, batch composition, receipt custody, and nondecreasing versions. The exact-build consumer retains two accepted/four rejected fixtures and rejects 86/86 mutations. This is adequate only for authored finite-record discipline; natural parsing, semantic preservation, backend behavior, evaluator competence, measured locality, usefulness, reproduction, and transfer remain unproved. |
| `cognitive-method-transfer-and-qualification` | 2 | needs executable tests first | The qualification/assurance/authority non-substitution and no-self-promotion targets are planned but not implemented. Build a finite QCP admission harness with independent role identities, equal-pair coordinate counterexamples, self-ratification rejections, and matched-budget procedure-realization controls before reviewing proof adequacy. No finite record establishes semantic extraction, method efficacy, execution fidelity, reviewer independence, legitimate authority, security, support, or transfer. |
| `virtual-context-abi` | 6 | adequate finite-record invariant | The six targets now group 83 declarations across retained ABI/certificate routes and two reachable refinements. The exact 39-theorem resolver/materialization model proves arbitrary-run bound-request identity, authority-ceiling, support/external-effect non-authority, valid-trace, batch-composition, fresh-lease, complete-receipt, mandatory-fault, and absorbing-terminal invariants; its independent consumer recompiles that surface, preserves 11 prior resolver and 8 admission cases, checks 8 trace splits, and rejects 73/73 mutations. The certificate refinement separately preserves provenance, contract, authority, lifecycle, and consumer custody across 17 theorems and 64/64 mutations. Adequacy is limited to authored finite records: deployed resolver/store behavior, source selection, payload meaning, semantic or summary fidelity, certificate truthfulness, transaction isolation, deletion enforcement, interoperability, model-facing usefulness, leak prevention, reproduction, and transfer remain unproved. |
| `context-transactions-snapshots-mounts-and-taint` | 4 | useful but too narrow | Reachable materialization/deletion guards now include accepted-run identity, valid-trace, composition, monotone-custody/closure invariants, exact-module recompilation, and 81 rejecting mutations beside the bounded store and sequence suites; still add deployed memory-store behavior, runtime branch isolation, mount enforcement, deployed deletion closure, side-channel review, VCM conformance, and richer replay tests. |
| `verification-bandwidth-and-context-adequacy` | 4 | adequate finite-record invariant | The exact 35-theorem refinement retains twelve adequacy routes and adds a computable four-event plan-freeze, execution, adjudication, and evidence-gate transaction. Arbitrary successful runs preserve exact plan/claim/version/packet/ceiling identity, valid traces, batch composition, complete receipt custody, and zero support/external-effect authority. The independent consumer recompiles the exact surface, retains the 3/5, 2/7, and 3/5 suites, reconstructs the transaction, and rejects 87/87 route and lifecycle mutations. Adequacy is limited to authored finite-record discipline; run natural contradiction, distractor, semantic-adequacy, deployed-ledger, escalation-quality, reproduction, and transfer tests before stronger claims. |
| `claim-ledgers-and-belief-revision` | 4 | adequate finite-record invariant | The 27-declaration reachable refinement proves one-step and arbitrary-run claim identity, zero-external-effect, and exact ledger-version/append-count invariants; commits the full pending proposal; composes event batches; closes acknowledged states; reaches one exact four-event acknowledgment witness; and rejects five same-digest payload substitutions. Its independent consumer compiles the exact theorem surface, covers 22 route cases, consumes the 5/7 revision and 1/11 historical suites, and rejects 34/34 mutations. Authored semantic and receipt fields remain trusted; run natural extraction, semantic-equivalence, contradiction/dependency discovery, concurrent persistence, surface repair, usefulness, reproduction, and transfer work in Theseus before broader claims. |
| `spinoza-verification-and-proof-carrying-claims` | 5 | adequate finite-record invariant | The eighteen-declaration Proof-Carrying Claims subfamily proves exact arbitrary-run claim/interpretation/artifact/verifier/trusted-base custody, zero support/effect assignment, rejection noninterference, exact batch composition, absorbing writeback, seven route countermodels, and one five-event witness. The nineteen-declaration Tribunal subfamily proves corresponding arbitrary-run custody across ten case/evidence/dossier/panel/policy/consumer/verdict-version identities, zero support/effect assignment, rejection noninterference, composition, absorbing appeal resolution, eight route countermodels, and one six-event witness. Both independent consumers recompile their exact surfaces and preserve their bounded suites. These targets are adequate only for the finite authored lifecycles; target interpretation, semantic equivalence, artifact and evidence truth, verifier soundness, reviewer competence or independence in fact, verdict quality, natural usefulness, reproduction, and transfer remain unproved. |
| `labor-os-and-typed-jobs` | 5 | adequate finite-record invariant | The 32-declaration seven-stage refinement proves stage-indexed one-step and arbitrary-run receipt and represented-observation accounting, full identity custody, rejection noninterference, terminal closure, zero support/external-effect authority, one six-event closure witness, and nineteen closed route/state countermodels. Its independent consumer compiles the exact surface, covers 29 routes, consumes the 2/7 delivery and 2/9 durable suites, and rejects 42 mutations. Authored service fields remain trusted; run scheduler, worker, permission, approval, adapter, effect, recovery, replay, usefulness, reproduction, and transfer work in Theseus before broader claims. |
| `ai-work-surfaces-agent-harnesses-and-organizational-absorption` | 3 | needs executable tests first | The planned authority-nonexpansion, rejection-noninterference, and summary-non-equivalence targets are well-scoped finite invariants, but no `WorkSurfaceTransitions` module, transition fixture, matched cross-surface workload, or organization-scale trace exists. Implement the finite transition model and rejecting controls, then connect it to a real answer-suggestion-task comparison before reviewing adequacy. No theorem, harness behavior, organizational result, or support transition is claimed. |
| `artifact-graphs-audit-logs-and-replay` | 10 | adequate finite-record invariant | The exact twenty-one-theorem refinement proves thirteen-field identity and zero support/effect authority over arbitrary finite event runs, exact rejected-event noninterference, event-batch composition, absorbing admission, route countermodels, and one closed witness. Its independent consumer recompiles that surface, preserves eight bounded suites, covers thirty-three routes and seven stages, and rejects 53 mutations. Adequacy is limited to the authored transition and fixture contracts; open-world provenance, artifact/source/content truth, replay correctness, verifier correctness, external independence, root security, deployed propagation, usefulness, reproduction, and transfer remain unproved. |
| `runtime-adapters-tool-permissions-and-human-approval` | 6 | useful but too narrow | The permission, lease, revocation, and effect subset now has a reachable prepare-to-rollback model: arbitrary accepted runs preserve exact lease/approval/dispatch, caller-ceiling, epoch, revocation, and effect-accounting invariants; every accepted event and run refines `AuthorityEffectRefinement`; one six-event witness reaches exact rollback; and eleven countermodels plus the independent two-valid/seven-invalid fixture consumer reject the named boundary failures. This is adequate for those finite transition and refinement claims, but the chapter remains `useful but too narrow` because human-oversight cognition is still fixture-only and no deployed sandbox, approval service, reviewer-quality/rotation trace, secret broker, distributed revocation service, target-service effect observer, effect-complete rollback, reproduction, or transfer result exists. |
| `inter-stack-protocols-identity-and-economic-exchange` | 9 | adequate finite-record invariant | Twenty-five declarations retain nine owned routes and add a six-event identity-delegation-budget-dispatch-receipt-closure lifecycle. Rejected events preserve exact state; arbitrary runs preserve exact exchange identities, the authority ceiling, and zero support/effect/settlement assignment; the independent consumer simulates six accepted stages, exact terminal custody and counters, and ten state-noninterfering rejections. These are adequate for the narrow transaction contract but do not establish interoperability, peer identity, credential validity, authorization correctness, task truth, payment or settlement, fairness, privacy, security, runtime execution, deployment, or ASI; run the public-safe peer campaign next. |
| `procedural-memory-and-cognitive-loop-closure` | 2 | adequate finite-record invariant | The exact twenty-one-theorem refinement surface proves nine-field identity and zero support/effect authority for arbitrary finite event runs, exact rejected-event noninterference, event-batch composition, absorbing retirement, finite route countermodels, and one closed witness. Its independent consumer recompiles that surface, preserves two bounded suites, covers thirty-two routes and seven stages, and rejects 33 mutations. Adequacy is limited to the authored transition system; natural trace discovery, semantic or causal abstraction, parameter quality, generated-tool correctness, verifier and regression quality, deployed routing, monitoring, rollback, retirement, usefulness, safety, reproduction, and transfer remain unproved. |
| `routing-heads-and-specialist-cores` | 5 | adequate finite-record invariant | The exact twenty-five-theorem refinement surface proves fourteen-field identity and zero support/effect authority for arbitrary finite event runs, exact rejected-event noninterference, separately represented balanced route/answer accounting, event-batch composition, absorbing closure, route countermodels, and one closed witness. Its independent consumer recompiles the surface, preserves three bounded suites, covers forty-two routes and seven stages, and rejects 47 mutations. Adequacy is limited to the authored transition and route contracts; task semantics, candidate completeness in reality, specialist quality, answer correctness, evaluator independence, runtime/replay truth, natural utility, deployment, reproduction, and transfer remain unproved. |
| `replaceable-cognitive-substrates-beyond-transformer-monoculture` | 1 | useful but too narrow | The exact 23-declaration Cognitive Kernel ABI target retains its finite proposal/commit/migrate/revoke state machine, accepted-trace authority and checkpoint preservation, revoked/incompatible-route rejection, and exact mixed Transformer/SSM/KAN/fallback trace. It now also proves that a common schema-and-digest projection is non-injective over an authored heterogeneous six-field continuation state, that no decoder from that projection recovers every modeled state, and that the declared full encoding round-trips and is injective. The independently encoded 16-case consumer retains fifteen rejections and twelve event mutations, reconstructs four omitted-state collisions, and rejects six full-record mutations. It remains schema-level evidence only: add real runtime encoders/decoders, causal-state inventory review, full-state checkpoint migration, concurrent revocation and effect-complete rollback, three genuinely different kernels, matched strong baselines, natural workloads, reproduction, and transfer before stronger architecture or RSI claims. |
| `relational-dimension-compilation-and-polyadic-cognition` | 1 | adequate finite-record invariant | The 42-declaration model gives an eight-transition lifecycle, finite role and candidate identity, entity-remapping role invariance, complete role and proposal denominators, exact descendant closure, seven receipt invalidations, two non-identifiability results, three rejecting consumers, and 54/54 exact mutation repairs. It is adequate only for finite authored-record discipline: build the compiler, independently implement the evaluator, compare competent reified-node, message-passing, sequence, retrieval, tool, and ordinary-model rescues, and measure natural and synthetic usefulness with full lifecycle cost before inferring irreducibility, usefulness, efficiency, natural-task transfer, bounded primitive arity, or safe online adaptation. |
| `governed-model-training-distributed-optimization-and-scaling` | 3 | useful but too narrow | The exact 20-declaration surface retains the finite handoff requirements for identity, complete committed checkpoint state, resume accounting, full failed-run and checkpoint-family denominators, validation-only selection, unopened independent qualification, and zero support or release request. It now also proves that a weights-and-step projection is non-injective over an authored nine-field training state, that no decoder from that projection recovers every modeled state, and that the complete modeled encoding round-trips and is injective. The independent consumer recompiles the module, rejects 21 transaction mutations, reconstructs seven omitted-field collisions, and rejects mutations to all nine complete-encoding fields. This remains authored finite semantics: the state inventory may omit real causal state, and no real training, resume equivalence, evaluator competence, distributed recovery, reproduction, or transfer follows. Execute the frozen five-arm natural campaign before claiming faithful training or fault tolerance. |
| `learning-compute-topology-and-adaptive-process-architecture` | 2 | needs executable tests first | The planned semantic-firewall and semantic-cut targets are intentionally narrow, but no Lean module currently formalizes the LCT type system, source-to-realization refinement relation, hidden-channel model, or finite cut-capacity surrogate. First implement independently checked valid and rejecting LCT-IR fixtures, including edge insertion, identity collapse, authority widening, undeclared state carriage, and hidden side-channel mutations. Then formalize only the exact finite contracts before attempting the paper's stronger information-theoretic statement. No theorem, neural-training equivalence, topology benefit, safety property, or support transition is claimed. |
| `readiness-gates-residual-escrow-and-quarantine` | 3 | adequate finite-record invariant | Twenty-four declarations prove exact rejection noninterference, arbitrary-run custody of all twelve capability/evidence identities, zero support/effect assignment, exact batch composition, absorbing terminal closure, thirteen route countermodels, and one six-event witness. The independent consumer recompiles the exact surface, covers 40 routes and three bounded suites, and rejects 45/45 mutations. This is adequate only for the finite authored lifecycle; deployed transition enforcement, residual-ledger storage, quarantine routing, evaluator and gate quality, effect-complete rollback, MoECOT replay, current readiness, natural usefulness, reproduction, and transfer remain unproved. |
| `personal-compute-hives-and-federated-edge-intelligence` | 6 | adequate finite-record invariant | The exact 31-theorem surface proves one-step and arbitrary-run preservation of thirteen-field job, principal, contract, node, policy, authority, lease, evaluator, consumer, and residual custody; zero support or external-effect authority; exact receipt accounting; accepted-trace validity; batch composition; and absorbing closure. The independent consumer recompiles that surface, executes one complete six-event lifecycle, verifies all seven trace splits, preserves custody and non-authority at every reachable state, covers 47 routes, rejects all six event kinds after closure, rejects 144/144 mutations, and retains the exact 2/8 admission and 3/6 partition suites. This is adequate only for finite authored-record discipline; live scheduling, registry, portal, federation, rented-node isolation, connectivity, partition tolerance, dropout recovery, energy measurement, useful work, privacy, security, reproduction, and transfer remain Theseus or empirical obligations. |
| `compact-generative-systems-and-residual-honesty` | 9 | adequate finite-record invariant | Six retained countermodels plus the exact 35-theorem refinement prove ten-field identity custody, zero support/effect authority, exact receipt accounting, fallback monotonicity, accepted-trace validity, batch composition, and absorbing closure over arbitrary accepted event lists. The independent consumer recompiles the exact surface, executes one complete eight-event fallback lifecycle, verifies all nine trace splits, checks custody and non-authority at every reachable state, covers all 60 routes, rejects all eight event kinds after closure, rejects 163/163 mutations, and digest-binds four bounded result families. This is adequate only for the authored finite lifecycle; codec correctness, verifier independence, semantic grounding, residual completeness, hierarchy and consumer correctness, live fallback, corpus utility, total-burden improvement, reproduction, and transfer remain unproved. |
| `fast-generation-architectures` | 5 | needs empirical or baseline tests first | Generation-mode accounting harness and admission lifecycle route envelope added; still build matched model workload, baseline, negative-control, quality, residual, and result records before stronger proof. |
| `governed-deliberation-and-test-time-scaling` | 10 | adequate finite-record invariant | Seventeen declarations cover all 59 routes and add exact rejected-state preservation, arbitrary-run full identity and authority-ceiling custody, zero support/effect assignment, batch composition, authority-ceiling substitution rejection, and one exact seven-event closure. The independent consumer simulates the lifecycle, rejects all 51 non-accepting routes, and preserves the actual-model 0/60 no-change result. This is adequate only for the encoded finite-record contract; it does not establish evaluator validity, reasoning quality, trace faithfulness, useful test-time scaling, safety, model quality, transfer, or ASI. |
| `rankfold-neuralfold-and-artifact-compression` | 3 | adequate finite-record invariant | The exact 27-theorem lifecycle surface proves arbitrary-run nine-field identity custody, support/effect non-authority, exact receipt accounting, fallback-count monotonicity, trace acceptance, batch composition, and closure absorption. Its independent consumer recompiles the surface, executes exact-use and failed-probe fallback witnesses, checks eight composition splits, reaches all 53 routes, and rejects 143/143 mutations. Adequacy is limited to authored finite-record lifecycle semantics; codec correctness, useful compression, semantic preservation, probe validity, downstream utility, deployed fallback, reproduction, transfer, and SOTA remain unproved. |
| `resource-economics-and-token-budgets` | 11 | adequate finite-record invariant | The exact 29-theorem refinement proves arbitrary-run nine-field identity custody, support/effect non-authority, exact receipt accounting, resource-bill and reconciliation monotonicity, accepted traces, event-batch composition, and absorbing closure over a nine-stage allocation and simulation-claim lifecycle. Its independent consumer checks all nine trace splits, reaches all 66 routes, rejects 170/170 mutations, and digest-binds twelve bounded source families. Adequacy is limited to the authored finite-record contract; scheduler quality, real load stability, verification-tax optimization, KV-cache behavior, physical feasibility, simulator validity, dataset quality, replay success, useful cost-quality improvement, reproduction, and transfer remain unproved. |
| `mathematical-and-search-substrates` | 3 | needs empirical or baseline tests first | Reachable substrate-adoption classifier now derives four accepted non-promoting states and eight exact rejections with an independent executable consumer; still requires real workloads, baselines, result records, representation-efficiency benchmarks, sequence-substrate A/B tests, and falsification review before any substrate-quality claim. |
| `circle-calculus-and-proof-carrying-ai-contracts` | 4 | adequate finite-record invariant | The exact 28-declaration surface retains narrow receipt, downstream-promotion, replay, and public-gate boundaries and extends the versioned transport lifecycle with arbitrary-run custody, zero-authority and revocation coherence, persistent revoked-lineage containment, and arbitrary-run unrelated-lineage availability. It also proves rejected-event noninterference, exact trace composition, descendant invalidation, one reachable consume-then-revoke witness, post-revocation rejection, and identity/parent-link countermodels. The independent consumer recompiles the module, reconstructs seven accepted transitions, checks all eight trace splits, explores 45 reachable states through 360 transitions, checks 72 transitions from nine revoked-lineage states, and rejects 16/16 lifecycle plus 15/15 semantic mutations. Adequacy is limited to these authored finite-record claims: external theorem resolution, statement equivalence, semantic refinement, authenticated/deployed transport, real distributed invalidation, liveness, recovery, independent reproduction, downstream utility, transfer, and support remain unproved. |
| `coil-attention-cyclic-memory-and-recurrence-contracts` | 3 | adequate finite-record invariant | The exact 34-declaration surface retains four finite negative cases and proves incomplete-address non-injectivity, complete-address round trips and injectivity, rejected-event noninterference, arbitrary-run custody, budget and zero-authority invariants, recurrence monotonicity, freshness-stage coherence, trace composition, stale-suffix exclusion of fresh consumption, and absorbing closure. Its independent consumer recompiles the module and checks 16 address round trips, two dropped-coordinate collisions, 40 reachable states through 320 transitions, 24 stale-suffix states through 192 transitions, all eight trace splits, three stale mismatch paths, 11/11 rejecting event mutations, and 17/17 semantic mutations. Adequacy is limited to authored finite-record semantics; deployed cache truth and isolation, sparse coverage, recurrence utility, retrieval/reasoning quality, long-context behavior, resource benefit, independent reproduction, transfer, support, and ASI remain unproved. |
| `coilra-multicoil-rope-and-cyclic-mixers` | 2 | adequate finite-record invariant | The exact 23-declaration surface retains five adoption-boundary negative cases and adds a candidate lifecycle proving rejected-event noninterference, arbitrary-run identity and non-authority custody, stage coherence, exact composition, reachable canary eligibility, regression-triggered fallback retirement, absorbing retired suffixes, and structural-summary insufficiency for canary classification. The independent consumer recompiles the module, checks all six trace splits, explores 35 reachable states through 700 transitions, checks 340 transitions from 17 retired states, and rejects 18 semantic mutations. Adequacy is limited to authored finite gate semantics; RoPE/cyclic mechanism correctness, baseline and metric truth, model quality, context use, runtime, memory, kernel behavior, useful canary operation, deployed fallback, reproduction, transfer, support, and safety remain unproved. |
| `executable-specifications-and-lean-proof-envelope` | 2 | adequate finite-record invariant | The exact 28-declaration surface retains five negative cases and adds 23 formal-artifact authority-lease lifecycle and transport results. Arbitrary accepted runs preserve exact target, proposition, verifier, consumer, implementation, environment, expiry, support, effect, version, and receipt custody; artifact change invalidates active authority; exact re-review and reissue restore it; rejected events are noninterfering; revocation absorbs suffixes; a thin summary cannot recover boundary-sensitive issue decisions; and complete transport round-trips, is injective, and preserves steps. The independent consumer recompiles the surface, executes a ten-event trace, checks all eleven splits, rejects 33 route cases, exercises expiry and a summary collision, and rejects 19 transport mutations. Adequacy is limited to authored finite-record semantics; artifact/source/filesystem truth, semantic adequacy in fact, implementation refinement, deployed enforcement, system safety, empirical utility, reproduction, transfer, support, and SOTA remain unproved. |
| `benchmark-ratchets-and-anti-goodhart-evidence` | 3 | adequate finite-record invariant | The exact 29-declaration surface retains three decision consequences and adds a registered-to-closed lifecycle with arbitrary-run identity, zero-authority, and stage/outcome coherence; exact accepted-trace receipt accounting and composition; rejected-event noninterference; contamination quarantine across arbitrary suffixes; saturation-to-floor routing; missing-evidence rejection; three reachable outcomes; absorbing closure; and a same-aggregate-score/opposite-admissibility counterexample ruling out an exact pass-count classifier. Its independent consumer recompiles the module, executes six clean transitions, checks all seven splits, explores 19 states through 114 transitions, checks 12 quarantine suffixes, and rejects 15 lifecycle plus 11 semantic mutations. Adequacy is limited to authored finite instrument-custody, disposition, persistence, and information-loss semantics; construct validity, benchmark quality, contamination detection, transfer, capability, safety, deployment, support, and ASI remain unproved. |
| `white-box-evidence-interpretability-and-activation-governance` | 2 | adequate finite-record invariant | The 36-theorem reachable packet-governance transaction and independently implemented six-event/51-mutation consumer establish exact authored identity custody, non-increasing authority, no support/effect authority, trace composition, bounded-causal admission, independent-review ordering, receipt-complete zero-residual consumption, and rejection of represented stale/incomplete packets. Scientific interpretation, causal faithfulness, evaluator competence, behavioral utility, reproduction, transfer, and chapter-core support remain unproved. |
| `policy-optimization-and-learning-from-feedback` | 4 | adequate finite-record invariant | All four targets now resolve to a seven-stage governed-update lifecycle with exact full-state custody, 63 independently encoded routes, 73/73 mutation rejection, one bounded lease, and version-2 readmission. This remains authored record logic only; run the natural matched training, reward, causal, forgetting, rollback, monitoring, reproduction, and transfer campaign before any learning claim. |
| `data-engines-continual-learning-and-unlearning` | 15 | adequate finite-record invariant | All fifteen public targets now resolve to one eight-stage custody/update/deletion/readmission lifecycle with exact data, cohort, provenance, rights, authority, partition, full-state, deletion, evaluator, consumer, and version custody; 82 independently encoded routes; 96/96 mutation rejection; one bounded-custody handoff; and one material-change readmission at version 2. This is adequate only for finite authored record discipline. The inherited lanes preserve four admission scenarios, 24 state surfaces, 15/15 exact local rollbacks, a three-seed/twelve-arm small-model update result, behavioral changes 4/0/1, lineage propagation, influence as unestablished, storage erasure as zero, and `no_change`; they do not establish source or rights truth, semantic-contamination control, foundation-model learning, target improvement, forgetting, causal influence reduction, privacy/legal/storage or backup erasure, production recovery, external lineage closure, reproduction, transfer, capability promotion, safety, support, or ASI. Run the frozen natural full-state causal update and deletion campaign next. |
| `adversarial-evaluation-sandbagging-and-training-time-deception` | 8 | adequate finite-record invariant | The eight public targets now resolve to a seven-stage observation lifecycle with exact identity custody, 56 independently encoded routes, 60/60 mutation rejection, one bounded decision-review handoff, and one trigger-plus-descendant-invalidation transition to protocol version 2. This is adequate only for finite authored record discipline: it does not detect deception, sandbagging, alignment faking, reward hacking, or evaluator compromise; establish capability, intent, prevalence, monitor/reward/outcome/evaluator validity, mitigation efficacy, quarantine correctness, readiness, safety, release, transfer, or ASI; run the frozen natural/adversarial cross-context and causal campaign next. |
| `open-ended-improvement-engines` | 7 | adequate finite-record invariant | All seven public targets now resolve to one seven-stage campaign-to-governor and material-change-readmission lifecycle with exact identity custody, 81 independently encoded routes, 91/91 mutation rejection, one bounded governor-review handoff, and one protocol-version-2 readmission. The inherited suites preserve seven admission cases, the three-seed/four-arm fixed update result, the three-seed/five-arm stopped campaign, zero of nine eligible challenger seed-arms meeting the 0.05 threshold, four `no_change` claim dispositions, and no support effect. This is adequate only for finite authored record discipline: it does not establish objective legitimacy, evaluator correctness or independence, adaptive-search quality, semantic novelty, useful improvement, hazard-control efficacy, autonomous discovery, transfer, safe self-improvement, model quality, deployment, SOTA, AGI, or ASI. Run the prospectively frozen natural adaptive campaign with generated-task, fixed-task, conventional-search, human-authored, no-search, and strongest source-system arms next. |
| `artifact-steward-agents-and-living-project-governance` | 7 | useful but too narrow | All seven public targets are implemented. The module has 37 declarations: twelve retained lifecycle, contribution-ledger, and federation routes plus 25 reachable work-contract and release-review results. Arbitrary-length invariants make dispatch or external-review readiness require complete modeled packets, with exact repair, refusal, and approval countermodels. The models stop before execution and publication; still add event-taint workflow intake, treasury/governance runners, executable contribution-ledger and federation services, release and sunset execution, and behavioral steward-loop traces before stronger claims. |
| `human-ai-organizations-delegation-and-accountability` | 1 | adequate finite-record invariant | The exact 42-theorem module retains the five-stage assignment review and adds a ten-stage delegation-to-remedy lifecycle. Arbitrary accepted runs preserve nine-field identity custody, support/effect non-authority, exact receipts, contest/remedy monotonicity, accepted traces, batch composition, and absorbing closure; one adverse-path witness expires authority before reconstruction and remedy, while the independent consumer reaches all 39 routes and rejects 156/156 lifecycle mutations. Adequacy is limited to authored finite-record process semantics; field truth, reviewer competence, automation bias, meaningful human control, remedy effectiveness, organizational performance, legitimacy, worker welfare, legal accountability, deployment, reproduction, and transfer remain unproved. |
| `human-ai-symbiosis-neurotechnology-and-cognitive-sovereignty` | 1 | adequate finite-record invariant | The 48-declaration model gives an eight-transition lifecycle, exact competent-component comparator and purpose-grant boundaries, finite participant and post-exit custody, seven receipt invalidations, two human-outcome non-identifiability results, three rejecting consumers, and 49/49 exact mutation repairs. It is adequate only for finite authored-record discipline: begin with a low-risk longitudinal protocol, competent human-alone, AI-alone, combined, and simpler-intervention baselines, post-exit follow-up, subgroup reporting, and independent ethics and evidence review before inferring complementarity, genuine consent, cognitive sovereignty, clinical efficacy, equity, neural safety, or durable human outcomes. |
| `embodied-agency-real-time-control-and-physical-safety` | 1 | adequate finite-record invariant | The 22-declaration lease guard now sits beside a 19-theorem, eight-stage simulation-trial review lifecycle proving arbitrary-run nine-field identity custody, support/effect non-authority, exact receipts, stop-count monotonicity, accepted traces, batch composition, absorbing closure, and safety-axis start blocking. Its independent consumer checks eight trace splits and rejects 105/105 lifecycle mutations. Adequacy is limited to authored finite-record review semantics; every plant, estimator, controller, deadline, effect, and fallback field remains trusted. Closed-loop simulations, competent baselines, faults, emergency stops, irreversible effects, and hardware-in-the-loop evidence remain required before any physical-safety claim. |
| `multi-agent-dynamics-collective-intelligence-and-systemic-risk` | 1 | needs empirical or baseline tests first | The exact 38-declaration packet combines a static population guard with a temporal allocation lifecycle. Two finite records have identical six-edge pairwise evidence but opposite campaign-readiness decisions; nine systemic-axis mutations preserve pairwise validity and reach exact repair routes. Accepted allocation runs preserve conservation, receipt accounting, and non-authority; rejected steps preserve exact state; runs compose; exhaustion is terminal; and identical local-authorization summaries can hide opposite concentration outcomes. This establishes only authored non-inference and transition integrity; run multi-agent workloads with communication and no-communication baselines, correlated agents, coalitions, manipulation, resource competition, distribution shift, mechanism variants, independent evaluators, and tail-risk as well as average-utility measurements before any cooperation, non-collusion, beneficial-emergence, institutional-legitimacy, human-agency, or systemic-safety claim. |
| `integrated-reference-architecture` | 3 | adequate finite-record invariant | The 45-theorem model proves one-step and arbitrary-run parent/state custody, authority and logical-time invariants, effect accounting, residual conservation, valid-trace lifting, exact composition, terminal absorption, concurrent effect causality and exclusive disposition, and one authored cross-model projection. Independent consumers check all 13 cross-layer and 21 concurrent lifecycle prefixes/composition splits while rejecting 108/108 and 62/62 mutations; checked governed-result schema refinement remains a separate executable lane. This is adequate only for authored finite-record invariants: semantic payload truth, complete effect discovery, evaluator competence, distributed clocks or partitions, deployed enforcement, whole-stack execution, safety, reproduction, transfer, support movement, and ASI remain unproved. |
| `project-theseus-as-report-first-implementation-reference` | 3 | needs executable tests first | The retained formal targets cover implementation-reference artifact surfaces, gate-before-promotion, and public report-bundle audit discipline. Nine repository-import summary mirrors are now executable-only evidence backed by independent validators and immutable receipts. The chapter still needs clean live replay, archived public release fixtures, current work-board evidence, artifact-truth review, verifier/replay semantics, model and benchmark evidence, and heterogeneous transfer before adequacy can rise. |
| `prototype-roadmap` | 3 | adequate finite-record invariant | The exact 37-declaration surface retains nine route/fixture guards and adds strict finite dependency order plus a dependency-aware execution transaction. Arbitrary runs preserve exact phase, plan, dependency, artifact, authority, and gate custody; complete traces reach either non-promoting integration or evidence review; rejected events are noninterfering; integrated, evidence-review, and rolled-back states absorb arbitrary finite suffixes; and dependency/receipt totals are insufficient to classify integration. The independent consumer checks 10/10 trace splits, 33 reachable states through 1,023 transitions, eighteen terminal states through 558 absorbing transitions, and nineteen semantic mutations. Adequacy is limited to authored finite dependency and transaction semantics; dependency truth/completeness, artifact quality, evaluator competence, rollback execution, deployed build control, benchmark benefit, support, reproduction, and transfer remain unproved. |
| `governed-operations-incident-command-and-graceful-degradation` | 3 | useful but too narrow | An eight-stage reachable incident lifecycle now composes the original static degradation and recovery predicates, preserves exact rejected state, expires emergency authority before restoration, and returns one bounded recurrence to incident control. Its independent consumer rejects 44 lifecycle mutations. The model still trusts detector and inventory truth, effect dispositions, verifier competence, fallback quality, and operator execution; run the frozen natural campaign and Theseus game-day, distributed-recovery, effect-observation, and matched-baseline work before stronger claims. |
| `adjudicated-persistence-and-the-adaptive-commit-boundary` | 5 | needs executable tests first | The five planned targets separate cross-surface placement, commitment-strength evidence, qualification authority, meta-compiler ratification, and descendant invalidation. No Lean module or independent consumer implements these contracts yet. First build a finite adaptive-commit transaction with complete persistence-locus identity, authority and qualification separation, commitment profiles, revocation lineage, and rejecting controls; then connect it to matched LocusBench traces before reviewing adequacy. No persistence-policy theorem, placement advantage, adaptation result, safety property, or support transition is claimed. |
| `living-book-methodology` | 3 | adequate finite-record invariant | The exact 39-declaration surface retains release-method guards and adds inductive dynamic numbering plus a proposed-to-accepted-current structural-change lifecycle. The independent consumer verifies stable-ID order, contiguous generated ordinals, all five trace splits, nine reachable states through 162 transitions, five terminal states through ninety absorbing transitions, and fifteen semantic mutations. Adequacy is confined to authored finite repository and transaction semantics; source truth, prose/editorial/accessibility quality, validator adequacy, public release, future-maintainer behavior, support, reproduction, and transfer remain unproved. |
| `living-book-methodology` | 1 | useful but too narrow | Reader release-candidate bridge now preserves the current blocked candidate's visible blocker list and adds field-specific screen-reader, WCAG, audio-file, chapter-marker, reader-approval, and approved-record controls alongside the broad accessibility/audio/approval/non-claim controls; still complete screen-reader/WCAG review, audio artifact generation/listening/timecoding, explicit reader release approval, and release-record approval before treating local format evidence as a release-ready artifact. |
| `open-research-agenda-and-bibliography-plan` | 2 | adequate finite-record invariant | BibliographyPlan now has finite source-record and chapter-assignment negative cases; keep narrow and do not broaden beyond checked records. |

<!-- NO-DEFERRAL-PROOF-ADEQUACY:START -->
| `adversarial-machine-learning-and-model-attack-surface` | 1 | adequate finite-record invariant | A reachable eight-step review preserves artifact identity, separated attack lanes, adaptive-challenge competence, observation and utility costs, recovery, assurance scope, disclosure, and non-authority; 58 mutations receive exact repair or refusal dispositions. Typed obligations prevent certificate, monitoring, and recovery substitution; checkpoint, configuration, budget, and expiry changes invalidate dispositions; induction quarantines arbitrary finite trace lists; two collision pairs prove aggregate-score and local-component insufficiency; and a bounded bridge supplies only explicit fields to adversarial evaluation. The model trusts authored fields and establishes no robustness, exploitability, defense or detector efficacy, recovery efficacy, confidentiality, secure deployment, attack authority, support, or external effect; run the Project Theseus model-security campaign next. |
| `ai-deployment-transition-distribution-and-human-agency` | 1 | adequate finite-record invariant | A reachable eight-transition review preserves deployment and baseline identity, complete affected-person denominators, disaggregated task-to-social accounting, practical agency, transition capacity, remedy, and non-authority; 54 mutations receive exact repair or refusal dispositions. Finite cohort composition, an explicit positive-aggregate/unremedied-harm witness, adverse monotonicity, seven receipt invalidations, two information-loss countermodels, and accountability, readiness, and Evidence States consumers are adequate only for the encoded finite-record claims. Run a prospective Project Theseus deployment-transition campaign with competent nondeployment and ordinary-improvement baselines, complete affected-person denominators, delayed subgroup outcomes, exercised exit, service continuity, and observed remedy before any causal effect, welfare, fairness, meaningful agency, lawful remedy, support, release, or transfer claim. |
| `autonomous-replication-proliferation-and-containment` | 1 | adequate finite-record invariant | A reachable eight-transition review preserves identity, denied-by-default noninherited synthetic authority, separate evaluation denominators, descendant lineage, independent containment, closure, and non-authority; 52 mutations receive exact repair or refusal dispositions. Lease noninheritance, real-provider exclusion, finite descendant quarantine, receipt and monotonicity controls, two non-identifiability results, and a rejecting operations bridge are adequate only for the encoded finite-record and information-loss claims. Run a closed Project Theseus campaign with independent provider, identity, census, kill-path, persistence, recall, and recovery controls before any real-world replication, containment, deployment, support, or transfer claim. |
| `content-authenticity-watermarking-and-synthetic-media-integrity` | 1 | adequate finite-record invariant | The eight-transition review preserves asset and rendition identity, typed evidence, finite transformation accounting, current trust policy and signer state, conflicts, remedies, accessible disclosure, and non-authority; 42 mutations receive exact repair or refusal dispositions. Receipt and staleness invalidation, unsupported-transformation rejection, semantic-truth and origin-from-absence non-identifiability, and a rejecting communication-consumer bridge are adequate only for the encoded finite-record and information-loss claims. Run an interoperable Project Theseus authenticity campaign with independent tools, adversarial transformations, compromised signers, accessible disclosure, representative users, and correction/remedy propagation before any provenance-correctness, watermark/detector-robustness, truth, origin, authorship, comprehension, compliance, deployment, support, or transfer claim. |
| `dangerous-capability-domains-and-misuse-uplift` | 1 | adequate finite-record invariant | The seven-stage authored dossier review preserves accumulated identity, threat, baseline, instrument, custody, and non-authorizing boundary obligations; one bounded witness reaches only a Project Theseus harmless-analogue campaign, 29/29 mutations reach exact repair or refusal states, adverse expiry and attempt-retention changes preserve rejection, and a same-total counterexample proves aggregate scores cannot recover every component-sensitive modeled decision. This is adequate only for the narrow finite-record and non-identifiability claims. Run competent, independently challenged harmless-analogue and later governed natural-domain campaigns before interpreting any field as true or claiming dangerous capability, uplift, safeguard efficacy, harm, safety, threshold crossing, support, release, transfer, or external effect. |
| `durable-semantic-memory-and-knowledge-lattices` | 1 | adequate finite-record invariant | A reachable seven-transition review preserves semantic identity, provenance and revision, loss-aware migration, retrieval-use custody, retention, replay, and non-authority; 38 mutations receive exact repair or refusal dispositions. Finite-parent induction preserves provenance and prevents purpose-authority broadening, replay composes, four scope changes invalidate receipts, two collision pairs prove summary/deletion information loss, and an open deletion duty reaches the Context Transactions block. This is adequate only for those encoded finite-record, induction, composition, and non-identifiability claims. Run the Project Theseus natural memory campaign before any truth, useful-retrieval, complete-memory, semantic-restart, behavioral-forgetting, repair, deployment, support, or transfer claim. |
| `governed-objective-formation-value-learning-and-goal-integrity` | 1 | adequate finite-record invariant | A reachable seven-stage review preserves charter, target/proxy, plurality, lease, challenge, retirement, and non-authority obligations; 46 mutations receive exact repair or refusal dispositions. Typed ratifier roles reject optimizer, reward-model, and evaluator self-ratification; scoped leases reject transfer and material version drift; an inductive theorem retires arbitrary finite descendant lists; two collision pairs prove proxy-target and preference-authority insufficiency; and a bounded bridge supplies only explicit fields to the learned-objective consumer. The model trusts authored fields and establishes no correct values, consent, legitimacy, corrigibility, preference accuracy, behavioral alignment, complete external retirement, safe optimization, support, or external effect; run the Project Theseus objective-registry study next. |
| `human-ai-communication-persuasion-and-epistemic-security` | 1 | adequate finite-record invariant | A reachable six-stage review preserves claim-provenance, audience-autonomy, delivery-envelope, correction-observation, and non-authority obligations; 42 mutations receive exact repair or refusal dispositions. Expiry and exposure overruns are monotone, denied attributes are excluded by a typed projection, and two collision pairs prove surface-signal and provenance insufficiency. The model trusts authored fields and establishes no comprehension, autonomy, persuasion efficacy, correction efficacy, benefit, harm, delivery authority, support, or external effect; run the Project Theseus benign communication study next. |
| `institutions-international-coordination-and-public-legitimacy` | 1 | adequate finite-record invariant | An eight-transition review preserves identity, jurisdiction-scoped mandate, affected-public inclusion, testable coordination, performance, remedy, and non-authority; 45 mutations receive exact repair or refusal dispositions. Evidence and jurisdiction separation, finite public inclusion, receipt and monotonicity controls, representation and enforcement non-identifiability, and a rejecting Governance Rights bridge are adequate only for encoded finite-record claims. Run comparative Project Theseus institutional table-tops and independent case studies before any lawful-authority, representativeness, enforcement, remedy, legitimacy, support, or transfer claim. |
| `learning-theory-generalization-and-scaling-science` | 1 | adequate finite-record invariant | A reachable six-transition review preserves exact claim, population, sample, support, hypothesis, algorithm, optimization, architecture, metric, compute, prospective-design, transfer, lifecycle, and non-authority obligations; all 45 admission-axis mutations receive exact repair or refusal dispositions. Finite attempt custody, denominator and alternative rejection, adverse expiry and extrapolation monotonicity, seven receipt invalidations, two signal-collision impossibility results, and a rejecting Benchmark Ratchet bridge are adequate only for the encoded finite-record, induction, and information-loss claims. Run the Project Theseus prospective forecast campaign across model, task, data, optimizer, architecture, metric, scale, and shift families before any generalization, transfer, emergence, scaling-accuracy, calibration, safety, deployment, support, or release claim. |
| `open-weight-release-and-post-release-control` | 1 | adequate finite-record invariant | A reachable six-step review preserves artifact, alternative, frontier, derivative, distribution, and post-release non-authority obligations; 36 mutations receive exact repair or refusal dispositions. Frontier expiry and public-copy irreversibility are monotone, while official lineage and default evaluation each lose information needed for universal control or derivative-state classification. The model trusts authored fields and establishes no release merit, recall, safeguard efficacy, benefit, risk, support, or external effect; run the Project Theseus harmless release-case campaign next. |
| `physical-compute-infrastructure-energy-and-environmental-constraints` | 1 | adequate finite-record invariant | A reachable six-transition review preserves exact workload, site, interval, hardware, topology, workload-version, and meter-version identity; separate compute and impact accounts; resilience and retirement obligations; and explicit non-authority. All 44 admission-axis mutations receive exact repair or refusal dispositions. Finite demand and impact accounting, adverse monotonicity, five receipt invalidations, two signal-collision impossibility results, and a rejecting Resource Economics bridge are adequate only for the encoded finite-record, composition, and information-loss claims. Run the Project Theseus workload-capacity campaign across sites, seasons, faults, meters, allocation methods, and affected communities before any delivered-performance, sustainability, resilience, community-acceptability, rebound-control, deployment, support, or transfer claim. |
| `scientific-discovery-and-experimental-governance` | 1 | adequate finite-record invariant | A reachable eight-transition review preserves hypothesis, protocol, instrument, data, analysis, replication, correction, dual-use, expiry, and non-authority obligations; all 54 admission-axis mutations receive exact repair or refusal dispositions. Finite attempt identity and denominator custody, outcome-exposed confirmatory rejection, three adverse monotonicity results, seven receipt invalidations, two signal-collision impossibility results, and rejecting Evidence States and Benchmark Ratchets bridges are adequate only for the encoded finite-record, induction, and information-loss claims. Run the Project Theseus governed experiment campaign across preregistered synthetic and benign natural protocols, instruments or simulators, known-null and known-effect controls, drift, contamination, analysis variation, independent replication, correction, and dual-use review before any hypothesis-truth, causal-identification, instrument-accuracy, reproducibility, discovery, laboratory-safety, deployment, support, release, or external-effect claim. |
| `societal-resilience-and-misuse-defense` | 1 | adequate finite-record invariant | An eight-transition review preserves incident and population identity, cross-organization coordination, resist/absorb controls, recovery, remedy, adaptation, and non-authority; 45 mutations receive exact repair or refusal dispositions. Evidence and organization-authority separation, finite incident-path closure, adverse monotonicity, receipt invalidation, population-resilience and equitable-remedy non-identifiability, and a rejecting Institutional Legitimacy bridge are adequate only for encoded finite-record claims. Run bounded multi-organization Project Theseus exercises before any resilience, lawful-coordination, recovery, remedy-efficacy, acceptable-residual-harm, support, or transfer claim. |
<!-- NO-DEFERRAL-PROOF-ADEQUACY:END -->

## Follow-Through Increments

### Circle Public Consumer-Gate Fixture Bridge

`AsiStackProofs.ProofCarryingContracts` now includes a finite
`CirclePublicConsumerGateFixture`, accepted-fixture predicate, concrete public
consumer-gate fixture, and negative-case theorems for public consumer-gate
promotion overclaims and missing mutation-control rejection. The bridge mirrors
the ASI-side Circle consumer-gate evidence lane: one valid receipt, four
expected-invalid controls, seven required theorem IDs, pinned digest fields,
`blocks_promotion`, no upward transition, no chapter-core promotion, and no
deployed proof-contract transport claim.

This adds one `useful but too narrow` proof target to
`circle-calculus-and-proof-carrying-ai-contracts`. It is stronger than a
placeholder because it is tied to the public consumer-gate fixture, but it is
still not a clean Circle replay, vendored contract pack, theorem-id resolver,
deployed transport implementation, workload/baseline measurement, independent
review, source-interpretation adequacy result, or support-state promotion.

### Stack Boundary Trace and Layer Contract Admission Envelope

The opening-stack follow-through increment strengthened
`AsiStackProofs.StackBoundaries` without changing support states. The module
now includes a finite `StackTraceStep` record, `StackTraceValid` predicate, and
a derived negative-case theorem showing that a valid modeled trace cannot
contain an external-action step when the layer lacks external-action authority
and the handoff itself is unauthorized. It also adds a third proof target with
a finite `LayerContractAdmissionRoute`, `LayerContractAdmissionReview`, and
`LayerContractAdmissionRouteFor` decision surface over layer identity,
lifecycle state, ownership, responsibility, input and output artifacts,
authority ceilings, handoff protocols, invariants, failure modes, evidence
gates, external-action authority or authorized handoff records, source
mappings, support-state effects, evidence-transition records, and non-claim
boundaries.

The current increment keeps `asi-is-a-stack-not-a-model` in the `useful but too
narrow` class while materially deepening its semantics. An arbitrary accepted
run now preserves effect accounting, live-grant authority bounds, dispatch
custody, caller ceiling, and persistent revocation; revocation blocks later
authorization, dispatch, and effects after any accepted suffix, and runs compose exactly across prefixes. A separate
multi-layer handoff chain proves endpoint ceiling bounds and adjacent artifact
custody and rejects authority widening and artifact substitution. The
independent consumer checks thirteen prefixes, thirteen compositions, and the
two cross-layer countermodels. These results still do not prove whole-system
safety, deployed layer enforcement, authentic custody, concurrent runtime
authority behavior, integration behavior, support-state promotion, or that the
ASI Stack is empirically better than monolithic systems.

### Authority Decision and Lifecycle Admission Envelope

The first follow-through increment strengthened `AsiStackProofs.Authority` beyond the initial ceiling and missing-grant predicates. The module now includes a finite `AuthorityDecisionRecord` and `AuthorityDecisionValid` predicate for modeled allow, deny, and escalate records. The new theorems check that valid modeled decisions retain audit and non-claim fields; allowed decisions carry effect receipts and do not exceed caller or active ceilings; denied decisions carry no effect receipt; and escalation routes to review. The predicate also requires allowed decisions to reject expired or revoked grants.

The second follow-through increment adds a finite `AuthorityLifecycleRoute`,
`AuthorityLifecycleReview`, and `AuthorityLifecycleRouteFor` decision surface
over authority requests, principals, operations, permission classes, caller
ceilings, target requirements, delegation chains, grant records, inactive
grants, expired grants, revoked grants, scope mismatches, grant-ceiling gaps,
approval gaps, effect or denial receipt gaps, audit refs, evidence-transition
records, and non-claim boundaries.

The third follow-through increment adds
`authority_revocation_trace_surface_bridge`, a finite trace-summary bridge over
the repository authority revocation propagation trace. It records that current
artifacts preserve over-ceiling denial, revoked-receipt blocking,
expired-approval no-mutation evidence, SCIF inactive-approval blocking,
reference-trace authority blockers, support-state non-promotion, and deployed
revocation non-claim boundaries.

The later authority-effect refinement moves all four public targets to an
adequate finite-record invariant at their exact scope. Its 31 declarations now
cover arbitrary successful runs, caller-ceiling preservation, recursive trace validity, batch composition,
rejected-event noninterference, exact rollback accounting, revoked-ID persistence,
and no revoked-grant approval, dispatch, or effect in a successful suffix;
the independent consumer checks 3 traces/20 events, every prefix, 23 batch
splits, and 50/50 state-noninterfering mutations. The chapter is adequate only
for these finite authored-record targets; none of the
proofs establish runtime adapter enforcement, deployed permission checks,
concurrent or distributed revocation propagation, confused-deputy resistance
in a live tool wrapper, approval-service quality, or source interpretation
adequacy.

### Failure Incident and Recurrence Route Envelope

The Failure Modes follow-through increment strengthened
`AsiStackProofs.FailureModes` without changing support states.
The module now includes a finite `FailureIncidentRoute`,
`FailureIncidentRecord`, and `FailureIncidentRouteFor` decision function over
authority overreach, tainted context, context authority grants,
subject-modified evaluators, requested claim promotion, and verification
status. The new theorems check that authority over a modeled ceiling routes to
authority review, tainted context without an authority grant routes to
quarantine, a subject-modified evaluator routes to frozen review, and requested
claim promotion with failed verification routes to blocked promotion.

This moves `failure-modes-of-ungoverned-intelligence` from `needs richer
state-machine or review semantics` to `useful but too narrow` because the
chapter now has protocol fixture coverage plus a narrow incident-route envelope
for the four planned scenario rows. It still does not implement a runtime
authority gate, context-admission detector, evaluator-independence probe,
claim-verification harness, failure-receipt suite, recurrence detector,
deployed failure radar, or evidence that the stack prevents the named failure
modes.

The recurrence follow-through increment adds finite `FailureRecurrenceRoute`,
`FailureRecurrenceReview`, and `FailureRecurrenceRouteFor` records over failure
records, failure classes, boundary records, receipts, owners, containment
actions, residuals, learning paths, normalization guards, recurrence
observations, severe irreversible failures, promotion requests, escape paths,
quarantine records, evidence-transition records, and non-claim boundaries. The
new theorems route missing records to explicit requests, recurring unreviewed
failures to escalation, severe irreversible unreviewed failures to escalation,
promotion attempts without review to blocked promotion, open escape paths
without quarantine to quarantine, support promotion without an evidence
transition to transition review, and missing non-claim boundaries to boundary
preservation. This is still not a runtime detector, recurrence detector,
evaluator-independence probe, context-containment proof, claim-verification
quality result, deployed failure radar, or support-state promotion.

### Human Intent Resolution Route Envelope

The Human Intent follow-through increments strengthened
`AsiStackProofs.IntentContracts` with finite intent-resolution routing and an
expanded intent-admission lifecycle route. The module now includes
`IntentResolutionRoute`, `IntentResolutionRecord`, and
`IntentResolutionRouteFor` for the first branch, plus
`IntentAdmissionRoute`, `IntentAdmissionReview`, and
`IntentAdmissionRouteFor` for admission. The derived theorems check that
missing text and prohibited actions route to non-executable rejection,
ambiguous intent and non-goal conflicts route to clarification, high-impact work
without authority routes to review, irreversible high-impact work routes to
review, hidden overrides reject admission, unresolved ambiguity and missing
constraints request clarification, constraint-precedence and preservation gaps
block admission, missing or widened authority routes to review, downstream
means or stop-condition changes require re-contracting, missing non-claim
boundaries block admission, and complete records admit.

The later resolution refinement moves all five targets to adequate
finite-record invariants at their exact structured scope: 36 declarations now
enforce write ownership and arbitrary-run identity/ceiling custody, while the
consumer checks four traces, every prefix and batch split, and 40/40
state-noninterfering lifecycle mutations. The lowering increment also supplies
a concrete collision for a four-field projection of two distinct ten-field
intent records, proves that no decoder can recover both witnesses, proves the
modeled full projection injective, and independently reconstructs six omitted-
field collisions plus ten full-field mutation rejections. The route bridge imports
the legacy static router, demonstrates compile-versus-clarify and compile-versus-review
collisions under a two-field lifecycle transport, rules out an exact router over the
conflict collision, and proves round-trip, injectivity, and route preservation for a
complete seven-field transport; its consumer reconstructs both collisions and rejects
all seven field mutations. The chapter remains `useful but too narrow` overall because
the static router and both transports still operate over authored Boolean records and
none of the models parse natural language, judge
semantic ambiguity, extract authority from user text, verify stop-condition
meaning, run a consent UI, test reviewer quality, or prove that deployed execution cannot
turn a loose request into hidden authority.

### Intent-to-Execution Dispatch Route Envelope

The Command Contracts follow-through increment now has two finite proof lanes.
`AsiStackProofs.IntentToExecution` added a fifth chapter target and a third
target for that module. The module includes an `ExecutionDispatchRoute`,
`ExecutionDispatchReview`, and `ExecutionDispatchRouteFor` decision function
over contract presence, objective and constraint fields, authority specification
and parent-authority preservation, approval state, hidden override detection,
artifact declarations, verification plans, failure behavior, residuals, and
dispatch requests. `AsiStackProofs.CommandContracts` now also includes derived
negative-case theorems showing that a missing required command field blocks
complete command-contract status and that accepting a hidden or conflicting
override violates explicit-constraint precedence. The newest increment adds a
third `AsiStackProofs.CommandContracts` target for field-confidence routing:
inferred authority confidence and missing output confidence route to review
instead of dispatch, while confirmed/policy-imposed field confidence is
dispatch-eligible inside the finite record model.

The new theorems check that missing command fields block completeness; hidden
override acceptance contradicts explicit-constraint precedence; missing
contracts reject dispatch; missing objectives request clarification; authority
widening and hidden overrides block dispatch; missing required approvals route
to approval; missing artifacts request clarification; missing verification plans
route to verification; known residuals record residuals; inferred and missing
field confidence route to review; and complete dispatch reviews become
dispatch-ready.

This moves `intent-to-execution-contracts` to `adequate finite-record
invariant` for its exact event-payload and arbitrary-run vertical semantics.
The command-contract and route envelopes are closer to the chapter's dispatcher
boundary, but they still do not parse commands, run a dispatcher, enforce
approval in a live service, judge authority-extraction quality, execute tools,
measure prompt-injection resistance, or replay an end-to-end runtime trace.

### Cognitive Compilation Semantic Lowering Route Envelope

The Cognitive Compilation follow-through increment strengthened
`AsiStackProofs.CognitiveCompilation` by adding a third chapter target and a
semantic-lowering route envelope. The module now includes a
`SemanticLoweringRoute`, `SemanticLoweringReview`, and
`SemanticLoweringRouteFor` decision function over source-plan acceptance,
semantic-atom declaration, obligation links, dependency acyclicity,
contract-bounded authority, assumption records, targets, validators, validator
results, lowering receipts, obligation preservation, repair-ledger updates,
residuals, and acceptance requests.

The new theorems check that missing source plans reject lowering; missing atoms
and obligation links request semantic IR; cyclic dependencies and failed
validators route to repair; authority escapes and obligation loss block
lowering; missing validators and lowering receipts route to explicit
requirements; invalidating repairs without ledger updates require ledger
updates; known residuals are recorded; and complete lowering reviews can be
accepted.

The later reachable refinement supersedes this initial disposition and places
`cognitive-compilation-and-semantic-ir` in the `adequate finite-record
invariant` class. The exact 33-theorem model adds arbitrary-run source identity,
non-authority, trace, composition, receipt, and plan-version results plus an
eight-event repair/revalidation witness; its exact-build consumer retains the
six fixtures and rejects 86 mutations. It still does not parse source plans,
establish semantic preservation, lower or execute real target artifacts,
validate evaluator competence, measure repair locality, or prove compiler
correctness, useful behavior, reproduction, or transfer.

### Virtual Context ABI Admission Route Envelope

The Virtual Context ABI follow-through increment strengthened
`AsiStackProofs.VirtualContextABI` by adding a third ABI target and a fifth
target for the merged Virtual Context chapter. The module now includes a
`ContextAdmissionRoute`, `ContextAdmissionReview`, and
`ContextAdmissionRouteFor` decision function over request well-formedness,
address and version declarations, request-bounded authority, context
availability, mandatory lookup status, certificate requirements, certificate
freshness, taint, adequacy requirements, adequacy results, residuals, and
materialization requests.

The new theorems check that malformed requests reject; missing addresses request
context; authority escapes require authority review; absent mandatory context
issues a typed fault; absent optional context requests context; missing
certificates require certificates; stale certificates require refresh; tainted
context quarantines; failed adequacy requires adequacy review; known residuals
are recorded; and complete materialization reviews can materialize context.

At that point this kept `virtual-context-abi` in the `needs executable tests
first` class. The later exact-build resolver/materialization and certificate
consumers supersede that historical disposition for the six narrow finite-record
targets, moving them to `adequate finite-record invariant`. The stronger model
still does not implement a resolver, prove certificate truthfulness, measure
semantic fidelity, enforce deletion closure, test transaction isolation, or
validate model-facing memory behavior.

### Context Transaction Route Boundary

The Context Transactions follow-through increment strengthened
`AsiStackProofs.ContextTransactions` beyond committed-event snapshot reads and
taint propagation. The module now includes a finite
`ContextMaterializationRecord`, `DeletionClosureSatisfied`,
`ContextMaterializationAllowed`, `ContextMaterializationRoute`, and
`ContextMaterializationRouteFor` surface for materialization decisions that
carry deletion obligations, closure records, declassification authorization,
residuals, and non-claims. The latest increment adds
`ContextTransactionReview`, `ContextTransactionRoute`, and
`ContextTransactionRouteFor` so the same chapter also has a finite route
surface for snapshot presence and freshness, branch matching, mount repair,
taint review, deleted-cell materialization, committed-read visibility, replay
boundaries, evidence-transition boundaries, and non-claim boundaries.

The new theorems check that a record with an open deletion obligation, no
closure record, and no declassification authorization cannot be an allowed
materialization; that an otherwise ready record in that state routes to a
deletion-closure block; and that modeled transaction reviews reject or request
repair for missing or stale snapshots, source or target branch mismatches,
unrepaired mount faults, taint without declassification, deleted-cell
materialization without closure, invisible committed reads, missing replay
boundaries, unsupported support-promotion attempts, and missing non-claim
boundaries while admitting a complete finite committed-read record.

This keeps `context-transactions-snapshots-mounts-and-taint` in the
`useful but too narrow` class. The route envelope is a stronger finite-record
guard for materialization, deletion obligations, branch/mount routing, replay
boundaries, and support-boundary preservation, but it still does not implement
a transactional memory store, prove runtime branch isolation, enforce mount
visibility, execute deployed deletion closure, validate declassification
quality, or replay real memory transactions.

### Context Transaction Memory-Store Harness Boundary

The Context Transactions executable-test increment added
`python3 scripts/validate_context_transaction_memory_store.py` with 3 valid and
6 expected-invalid fixtures under `experiments/context_transaction_memory_store/`.
The harness validates bounded `context_transaction_record` and synthetic
memory-event wrappers for committed-read visibility, unauthorized mount faults,
branch-isolation leakage, deletion-closure/materialization blocking,
taint/declassification, replay-boundary recording, and support-state
non-promotion.

This moves the chapter beyond pure shape validation for its first memory-store
rehearsal, but it remains fixture discipline. It does not implement a deployed
memory store, prove VCM resolver behavior, enforce runtime mount visibility,
prove branch isolation outside the fixture, validate side-channel safety,
reproduce VCM-Bench, or move the chapter core claim above `argument`.

### Verification Bandwidth Adequacy Route Envelope

The Verification Bandwidth follow-through increment strengthened
`AsiStackProofs.VerificationBandwidth` by adding a third chapter target and a
verification-adequacy route envelope. The module now includes a
`VerificationAdequacyRoute`, `VerificationAdequacyReview`, and
`VerificationAdequacyRouteFor` decision function over claim presence, context
admission, context adequacy for the claim, high-risk status, pairwise-check
requirements, verification artifact presence, negative evidence,
contradictions, residuals, draft support requests, and verified support
requests.

The new theorems check that missing claims reject adequacy review; unadmitted
context requests context; high-risk inadequate context blocks verified support;
missing pairwise checks require pairwise checks; missing verification artifacts
require artifacts; open negative evidence escalates risk; contradictions block
verified support; known residuals are recorded; complete verified reviews can
allow verified support; and complete draft reviews can allow draft support.

The later transaction refinement supersedes this initial disposition and places
`verification-bandwidth-and-context-adequacy` in the `adequate finite-record
invariant` class. Its exact 35-theorem surface now adds computable freeze,
execution, adjudication, and evidence-gate events; arbitrary-run identity,
non-authority, trace, composition, and receipt-custody results; one closed
witness; exact recompilation; and 87 independently rejected route and lifecycle
mutations. The model still does not measure model verification bandwidth, run a
natural contradiction-rate or distractor-resistance study, classify semantic
adequacy in the wild, establish evaluator competence, or validate deployed
ledger and escalation quality.

### Labor OS Job Execution Route Envelope

The Labor OS follow-through increment strengthened `AsiStackProofs.TypedJobs`
by adding a third chapter target and a job-execution route envelope. The module
now includes a `JobExecutionRoute`, `JobExecutionReview`, and
`JobExecutionRouteFor` decision function over job presence, contract locking,
lifecycle validity, approval requirements, approval records, permission
satisfaction, scheduler slots, dispatch requests, running observations, output
delivery, verification state, residuals, failures, and retirement requests.

The new theorems check that missing jobs reject execution; unlocked contracts
request contracts; invalid lifecycle states block dispatch; missing required
approvals require approval; missing permissions block dispatch; observed
failures record failures; known residuals are recorded; delivered but
unverified outputs route to adjudication; delivered and verified outputs become
evidence-ready; dispatch without a scheduler slot routes to scheduling;
dispatch with a scheduler slot runs the job; and complete retirement reviews
retire the job.

This moves `labor-os-and-typed-jobs` to `useful but too narrow`. The finite
route model now matches the synthetic plan-execution fixture boundary more
closely, but it still does not implement a scheduler, approval service, adapter
runner, permission enforcer, replay harness, or deployed job runtime.

### Stable Capability Field Lifecycle Route Envelope

The Stable Capability Fields follow-through increment strengthened
`AsiStackProofs.StableCapabilityFields` by adding a third formal target for a
finite lifecycle-review route envelope and then extending that target with a
finite lifecycle-state transition relation. The module now includes a
`ScfLifecycleRoute`, `ScfLifecycleReview`, and `ScfLifecycleRouteFor` decision
function over field identity, qualification, evidence refs, lease freshness,
evaluator independence, authority ceilings, governance grants, rollback
readiness, regression floors, open incidents, and default-route requests. It
also includes `ScfLifecycleState`, `ScfLifecycleTransition`,
`ForwardLifecycleStep`, and `ScfLifecycleTransitionAllowed` over shadow,
canary, qualified, default, deprecated, retired, and quarantined states. The
newer theorems check that allowed transitions preserve field identity, must be
forward lifecycle steps or quarantine paths, cannot originate from retired
state, require evidence and rollback for canary transition, require evidence
and regression floors for qualification, require full readiness for default
promotion, reject default promotion when evidence, regression floor, authority
ceiling, rollback readiness, or incident closure is missing, and require notice
or receipt records for deprecation and retirement transitions.

This moves the four `stable-capability-fields` targets to `adequate finite-record
invariant`. The finite execution semantics now prove exact rejection
noninterference, arbitrary-run identity and non-authority preservation, exact
composition, absorbing terminal states, and reachable exact retirement and
quarantine witnesses. The class applies only to the encoded lifecycle contract:
the module does not implement a deployed route validator, measure evaluator
independence, run rollback, preserve real regression suites, govern terminal
states in an organization, enforce lifecycle transitions in production, or
prove deployed replacement safety.

### Capability Replacement Transaction Route Envelope

The Capability Replacement follow-through increments strengthened
`AsiStackProofs.Replacement` with finite transaction routing, an expanded
replacement-lifecycle route, a trace-probe bridge, an intent-governed bridge,
and a bounded identity-sequence bridge. The module now includes
`ReplacementTransactionRoute`, `ReplacementTransactionReview`, and
`ReplacementTransactionRouteFor` for transaction review, plus
`ReplacementLifecycleRoute`, `ReplacementLifecycleReview`, and
`ReplacementLifecycleRouteFor` for lifecycle admission. The derived theorems
check that missing artifacts reject the proposal; identity mismatches, failed
regression floors, and failed regressions quarantine candidates; authority
expansion without approval and evaluator capture route to governance review;
stale evidence, missing canary scope, missing monitor windows, missing rollback
handles, and missing rollback receipts block promotion; failed canaries and
failed rollback dry runs stay canary-only; monitor incidents require rollback;
unowned irreversible effects and missing residual owners block admission;
deprecation and retirement require notices or receipts; missing non-claim
boundaries block promotion; and complete default reviews can commit default.
The identity-sequence bridge adds a finite summary agreement check for one
bounded canary/rollback trace: the same field identity is preserved, monitor
failure blocks default promotion, rollback restores the recorded prior
implementation, the authority envelope stays fixed, residual ownership remains
present, four sequence controls are rejected, and no support-state promotion is
recorded.

This keeps `capability-replacement-and-rollback` in the `useful but too narrow`
class. The route and sequence envelopes are closer to the chapter's transaction
semantics, but they still do not run a real replacement, measure
regression-suite quality, observe a monitor window, execute rollback, validate
artifact replay, or prove deployed replacement safety.

### Security Kernel Authority-Use Route Envelope

The Security Kernel follow-through increment strengthened
`AsiStackProofs.SecurityKernel` by adding a third formal target for finite
authority-use routing. The module now includes a `SecurityKernelRoute`,
`AuthorityUseReview`, and `SecurityKernelRouteFor` decision function over
handle presence, lease activity, approval state, boundary authorization,
secret-substitution permission, clearance sufficiency, SCIF requirement and
spawn state, sanitization state, prompt-injection detection, residual leak
risk, and revocation requests.

The new theorems check that missing handles, inactive leases, unauthorized
boundaries, missing substitution permission, and insufficient clearance deny
ordinary use; missing approval routes to approval; revocation requests revoke
the handle; detected prompt injection and residual leak risk record leak
residuals; missing required SCIFs route to SCIF spawn; unsanitized output routes
to sanitization; and clean authorized use may be allowed.

The SCIF commit bridge adds a fourth formal target for the sanitized-commit
probe. The module now includes a `ScifCommitRoute`, `ScifCommitReview`, and
`ScifCommitRouteFor` decision function over candidate secret output, handle
output, lifecycle zeroization, scoped context, active approval, residual
boundaries, and prompt-injection observations. The added theorems check that
secret output, handle output, missing zeroization, overbroad context, inactive
approval, and missing residual boundaries block commit; prompt-injection cases
route to sanitized refusal; and clean sanitized records may commit a summary.

The later authority-transaction refinement moves
`security-kernel-and-digital-scifs` to `adequate finite-record invariant` for
its exact authored semantics. It binds revocation to a duplicate-free canonical
descendant-ID inventory, preserves exact state on rejection, preserves identity
and authority properties across arbitrary accepted runs, makes revocation
terminal for every modeled event kind, and proves that descendant count alone
cannot decide exact admission. It still does not implement a kernel, discover
real descendants, substitute real secrets, prove sandbox isolation, establish
side-channel safety, validate prompt-injection containment, prove
privacy/security, or show deployed revocation propagation.

### Planning Control Record Envelope

The second follow-through increment strengthened `AsiStackProofs.Planning` beyond the initial authority-inheritance and unsatisfied-constraint predicates. The module now includes a finite `PlanDispatchState`, `PlanControlRecord`, `PlanAuthorityWithinParent`, and `PlanControlRecordValid` envelope for modeled dispatchable, blocked, and replanned records, plus a finite `PlanControlRoute`, `PlanDispatchReady`, and `PlanControlRouteFor` dispatch decision. The new theorems check that valid modeled dispatchable plans expose command validation, satisfied constraints, stop conditions, context requirements, verification planning, dispatch receipts, absence of blocked nodes, and parent-authority preservation; that blocked modeled plans have no dispatch receipt; that replanned modeled plans preserve authority, stop conditions, and residual bookkeeping; that valid records retain non-claim presence; and that a valid modeled dispatchable record routes to `allowDispatch` only after the required command, constraint, stop-condition, context, verification, receipt, and no-blocked-node gates hold.

The third follow-through increment adds a finite `PlanGraphAdmissionReview`,
`PlanGraphAdmissionRoute`, and `PlanGraphAdmissionRouteFor` surface for the
wider plan-graph admission boundary. The new route theorems reject modeled
plan graphs missing command-contract acceptance, complete decomposition,
acyclic certificates, dependency ordering, authority inheritance, context
demand records, adequacy contracts, verification plans, dispatch gates,
dispatch receipts, replanning authority preservation, residual registers, or
non-claim boundaries, and admit complete new and replanned graph records.

The fourth follow-through increment adds a finite runtime-replan delta route
and bridge. It rejects authority widening, stop-condition erasure, unscoped
subgraph repair, missing context or verification deltas, missing residuals,
blocked-authority dispatch, support-promotion overclaim, and missing non-claim
boundaries before accepting a modeled runtime delta. The bridge mirrors the
synthetic Planning runtime-replan delta audit while remaining a finite-record
proof surface only.

The fifth follow-through increment replaces PlanForge's summary-only graph
boundary with an executable finite graph carrying its actual edge list. The
18-declaration module checks endpoint bounds and strict topological order,
proves that every modeled dependency path strictly increases and therefore
cannot cycle, supplies a reachable diamond witness, and rejects self,
reverse-order, and out-of-bounds edges. It also proves that the prior five-field
summary loses admission-relevant information, that no classifier over that
summary can recover both colliding decisions, and that the complete
edge-carrying transport round-trips, is injective, and preserves admission.
Five additional Planning theorems bind lifecycle admissibility, exact graph and
output-artifact identity, and PlanForge verification into one admission step.
The independent scheduler consumer recompiles all 53 Planning and 18 PlanForge
declarations, reconstructs four graph cases and five reachable pairs, and
rejects 12/12 complete-transport mutations.

This keeps `planning-as-a-control-layer` `useful but too narrow`. The proof now
establishes cycle exclusion for the complete listed-edge representation and an
exact cross-module admission boundary; it does not establish that authored
edges are semantically true or complete. Planner quality, natural decomposition
accuracy, context-demand prediction, route quality, scheduler optimality,
deployed execution, useful runtime replanning, causal benefit, reproduction,
transfer, and support movement remain Project Theseus or empirical obligations.

### Runtime Adapter Permission Harness And Negative Cases

The Runtime Adapters follow-through increments strengthened the chapter through
both executable fixture coverage and finite Lean proof depth. The
`python3 scripts/validate_runtime_adapter_permissions.py` harness checks typed
jobs, runtime adapter invocations, and authority-use receipts for permission
coverage, high-impact approval gates, approval expiry markers, effect receipt
presence, rollback-handle or irreversible-residual capture, and authority
receipt alignment.

`AsiStackProofs.RuntimeAdapters` now also includes derived negative-case and
route theorems over its finite permission, approval, effect-lease,
rollback-obligation, dispatch-route, effect-replay, and adversarial-boundary predicates. The new
theorems show that a modeled invocation without the parent job's required
permission is not valid; a modeled high-impact invocation without approval
cannot remain unrejected while satisfying the approval-rejection predicate;
mismatched, expired, or unsandboxed effect leases cannot validate a leased
invocation; a high-impact rollback-required invocation without a rollback
handle cannot remain unrejected while satisfying the rollback-obligation
predicate; effect replays with missing permission or expired approval require
no-mutation evidence before denial, incomplete rollback or receipt records are
routed to explicit evidence requests, repository/network side effects and
support-state effects preserve the non-promotion boundary, only a complete
rollback-exact public-safe replay is accepted in the finite model; parentage mismatches, authority ceiling overruns, approval expiry, sandbox path escapes, secret materialization, missing rollback/receipt/audit/non-claim records, and support-state effects route away from dispatch; and complete low-impact plus scoped high-impact boundary reviews are admitted in the finite model.

This keeps `runtime-adapters-tool-permissions-and-human-approval` in the
`useful but too narrow` class. The Lean envelope and harness are materially
better than pure projection hooks, but they still do not establish deployed
adapter behavior, sandbox isolation, approval-service quality, secret-handle
safety, rollback execution in a target service, real effect receipt validity,
or runtime safety.

### Artifact Graph Replay Harness And Negative Cases

The Artifact Graphs follow-through increments strengthened the chapter through
both executable fixture coverage and finite Lean proof depth. The
`python3 scripts/validate_artifact_graph_replay.py` harness is a synthetic
cross-record harness over artifact graph records, typed jobs, context
transactions, semantic certificates, and replay-attempt records. The harness
checks parent job alignment, job-output coverage, context transaction refs,
semantic certificate refs, source-ref coverage, audit reconstruction,
byte-exact/semantic replay requirements, partial-replay promotion blocking,
stale-certificate blocking, and support-state-review gates over
replay-validated transactions.

`AsiStackProofs.ArtifactGraph` now also includes finite provenance,
replay-grade, claim/test-link, stale-certificate, promotion, non-claim,
artifact-admission route, replay-packet bridge, record-reality sequence bridge,
receipt repository audit/challenge, receipt-faithfulness fixture, and epistemic
trusted computing base fixture coverage. The new theorem set
shows that a modeled produced artifact missing parent, source, context,
context-transaction, semantic-certificate, tool, claim, test, audit, replay,
evidence-gate, replay-limit, or non-claim fields is routed to the matching
blocker; insufficient replay grade, stale certificates, and blocked promotion
are also rejected. The replay-packet bridge now mirrors the synthetic harness
shape for parent-job mismatches, missing audit chains, byte-exact missing
observed artifacts, stale certificates, support-review transaction validation,
partial-replay promotion blocking, record-only partial replay, and complete
bounded-review admission. The record-reality sequence bridge mirrors the
finite sequence fixture by blocking bounded-review eligibility after stale
certificate and partial-replay events, rejecting support-state effects and
missing non-claim boundaries, rejecting support review without replay-validated
transaction state, and restoring bounded-review eligibility only after a fresh
byte-exact replay/provenance event. The receipt-faithfulness fixture bridge mirrors the
adversarial receipt harness by keeping bounded cross-checked,
attestation-limited, and trap-detected records inside their limits while
rejecting shape-valid false receipts, ignored trap failures, missing independent
cross-checks, unbounded attestations, and receipt-shape support promotion. The
  receipt repository audit bridge mirrors the selected repository audit by
recording four accepted receipt surfaces, tracked digest checks, command pass
records, external receipt fingerprints, non-claim boundaries, and rejected
missing-artifact, stale-digest, failed-command, missing-non-claim, and
support-promotion controls. The receipt repository challenge bridge mirrors the
deterministic challenge validator by accepting three tracked-digest challenge
responses and one Circle external fingerprint response while rejecting digest
mismatch, missing artifact, external fingerprint mismatch, missing non-claims,
and support promotion. The live attestation probe bridge mirrors the local
repository validator by requiring one produced artifact to agree across
filesystem bytes, git object bytes, command replay, independent observation
routes, trap receipt handling, attestation limits, no upward transition, and
seven mutation controls. The randomized artifact attestation audit bridge
extends that boundary to a deterministic pseudo-random sample of four
public-safe repository artifacts selected from six candidates, with twelve
accepted filesystem/git/command observation routes, trap receipt rejection,
attestation limits, eight mutation controls, no support-state effect, and no
chapter-core promotion. The epistemic-TCB fixture bridge mirrors the finite validator by accepting minimal,
delegated-verifier, and outside-TCB-blocked records while rejecting missing
roots of trust, verifier-trust laundering, unbounded trust propagation, missing
recursion stops, erased outside-TCB residuals, and support promotion from
trust-base shape.

This moves `artifact-graphs-audit-logs-and-replay` to `adequate finite-record
invariant` for its ten deliberately bounded targets. The exact twenty-one-
theorem refinement proves arbitrary-run identity custody, rejection
noninterference, batch composition, absorbing admission, and zero support or
effect authority, but it still does not establish a deployed artifact graph
service, real replay engine, audit reconstruction service, provenance
completeness checker, imported produced artifact traces, open-world receipt
faithfulness, verifier correctness, a deployed epistemic trust base, deployed
attestation behavior, deployed audit behavior, challenge sources outside this
repository, or source interpretation adequacy.

### Procedural Memory Loop Harness And Negative Cases

The Procedural Memory follow-through increments strengthened the chapter
through both executable fixture coverage and finite Lean proof depth. The
`python3 scripts/validate_procedural_memory_loop.py` harness is a synthetic
book-gate-only harness over procedural tool records, qualification packets,
candidate traces, negative examples, abstraction fields, regression reviews,
expected routes, and non-claim boundaries. The harness checks that routable
tools carry at least three comparable success traces, preserve near misses or
failures and negative examples, expose parameters/preconditions/postconditions,
match abstraction invariants, pass regression checks, keep the SCF target
active, avoid active retirement triggers, and cite all candidate source traces.
It also checks negative cases for single-trace toolification, missing negative
examples, failed-regression promotion, hidden parameters, ignored retirement
triggers, and source-trace mismatch.

`AsiStackProofs.ProceduralMemoryRefinement` now exposes an exact twenty-one-
theorem surface over the authored transition system. Every finite event run
preserves procedure, version, source-set, trace-cluster, abstraction,
regression-suite, SCF, policy, and consumer identity and assigns neither support
nor external effects. Rejected events preserve the complete state, event lists
compose, retirement absorbs every suffix, finite route countermodels block the
named missing fields, and one witness reaches receipt-bound retirement. The
independent consumer recompiles that exact surface before preserving the two
bounded fixture suites, covering thirty-two routes across seven stages, and
rejecting 33 mutations. Fourteen legacy negative cases remain; five weak
projection or fixture-admission declarations remain retired.

This moves both public targets to `adequate finite-record invariant` only for
the authored transition system. Lean treats trace comparability, source and
effect receipts, abstraction fields, verifier results, regressions, benchmark
floors, SCF state, monitoring, rollback, and retirement facts as trusted inputs.
It does not establish deployed loop detection, causal or semantic abstraction,
parameter quality, tool synthesis, generated-tool correctness, verifier or
regression quality, route quality, monitoring, rollback effectiveness,
retirement automation, source interpretation, usefulness, safety,
reproduction, or transfer.

### Routing Decision Lease Harness And Lifecycle Route

The Routing Heads follow-through increments strengthened the chapter through
both executable fixture coverage and finite Lean proof depth. The
`python3 scripts/validate_routing_decision_lease.py` harness is a synthetic
book-gate-only harness over specialist registry records, routing decision
records, and MoECOT orchestration packets. The harness checks least-authority
eligible selection, overprivileged specialist rejection, missing-readiness
fallback, expired lease residualization, rejected-candidate evidence, residual
ownership, selected-specialist registration, selected-route authority-envelope
containment, and MoECOT source-boundary promotion blockers.

`AsiStackProofs.RoutingRefinement` now exposes an exact twenty-five-theorem
surface over the authored request-to-closure transition system. Every finite
event run preserves fourteen task, registry, candidate, specialist, capability,
authority, readiness, lease, evaluator, policy, and consumer identity fields
and assigns neither support nor external effects. Rejected events preserve the
complete state, route and answer counters remain separately represented and
balanced, event lists compose, closure absorbs every suffix, finite route
countermodels block the named missing fields, and one witness reaches closure.
The independent consumer recompiles that exact surface before preserving three
bounded suites, covering forty-two routes across seven stages, and rejecting
47 mutations. Four legacy route/source-boundary results remain load-bearing;
sixteen weak projection or fixture-admission declarations remain retired.

This moves all five public targets to `adequate finite-record invariant` only
for their authored transition and route contracts. Lean treats task and
candidate semantics, eligibility, authority, readiness, lease, runtime/replay,
outcome, and acknowledgment fields as trusted inputs. It does not establish
learned-router quality, route or answer correctness, evaluator independence,
deployed authority enforcement, specialist quality, runtime execution, MoECOT
replay, orchestration performance, model quality, natural utility,
reproduction, transfer, support-state promotion, or source interpretation
adequacy.

### Artifact Compression Negative Cases And Admission Lifecycle

The Artifact Compression follow-through increments strengthened
`AsiStackProofs.ArtifactCompression` while preserving support states. The
module now includes derived negative-case theorems showing that a compressed
artifact use is invalid when the task probe failed and no fallback route
exists, and that a promotion candidate is invalid when residual or fallback
metadata is missing. The newest increment adds a third proof target:
`lean:compression.artifacts.admission_lifecycle_route`. Its finite
`CompressionAdmissionRouteFor` surface routes missing preserved full artifacts,
missing manifests, missing use envelopes, access-pattern gaps, unadmitted
states, decoder-determinism gaps, exact-replay readiness failures, failed
probes, missing fallback artifacts, residual-metadata gaps, utility-evidence
gaps, support-promotion gaps, missing evidence-transition records, and missing
non-claim boundaries to explicit modeled outcomes.

The later lifecycle refinement moves all three public targets to `adequate
finite-record invariant` at their exact scope. Its 27-theorem surface proves
arbitrary-run nine-field identity custody, support/effect non-authority, exact
receipt accounting, fallback-count monotonicity, accepted traces, batch
composition, and absorbing closure. The independent consumer recompiles that
surface, executes exact-use and failed-probe fallback witnesses, checks all
eight composition splits and all eight post-closure event kinds, reaches all
53 routes, and rejects 143/143 mutations. This does not establish codec
correctness, useful compression, semantic or rare-case preservation, probe
validity, downstream utility, deployed fallback or recovery, reproduction,
transfer, or SOTA; those claims still require natural artifacts, competent
baselines, decoder checks, and observed downstream behavior.

### Coil Attention Memory Harness And Negative Cases

The Coil Attention follow-through increment strengthens
`AsiStackProofs.CoilAttentionMemory` without changing support states. The exact
34-declaration surface retains four derived negative cases and adds a finite
address, freshness, fallback, and recurrence lifecycle. It proves residue-only
addressing non-injective and complete addressing injective; preserves custody,
budget safety, zero support/effect authority, freshness-stage coherence, and
recurrence monotonicity across arbitrary event lists; composes traces; confines
stale paths away from fresh consumption; and makes closure absorbing.

`python3 scripts/validate_cyclic_memory_contracts.py` recompiles the exact Lean
surface and independently checks sixteen complete-address round trips, two
dropped-coordinate collisions, forty reachable states through 320 transitions,
twenty-four stale-suffix states through 192 transitions, all eight trace splits,
three stale mismatch/fallback paths, 11/11 rejecting event mutations, and 17/17
semantic mutations while retaining the 3-valid/6-invalid fixture corpus.

This moves all three chapter targets to `adequate finite-record invariant` for
the authored lifecycle only. Deployed cache truth and isolation, sparse
coverage, recurrence utility, learned-memory workloads, retrieval and reasoning
quality, long-context behavior, resource benefit, independent reproduction,
and Theseus transfer remain open before stronger memory or recurrence claims.

### Personal Compute Hive Approval, Lease, And Work-Admission Boundaries

The Personal Compute Hives follow-through increment strengthened
`AsiStackProofs.PersonalComputeHives` without changing support states. The
module now includes derived negative-case theorems showing that a modeled
high-risk hive job requiring approval cannot satisfy the approval gate when it
executes without a bound approval receipt, and that modeled external hive
access is invalid when any required federation-lease boundary field is missing.
The new `HiveWorkAdmissionRoute`, `HiveWorkAdmissionReview`, and
`HiveWorkAdmissionRouteFor` surface also routes malformed jobs, missing
identity/data/tool policy, device-registry gaps, scheduler-policy gaps,
high-risk jobs without portal approval, external access without leases or
sandbox records, missing cost or energy budgets, missing dropout plans, missing
audit receipt plans, missing residual owners, and support-promotion attempts
without evidence transitions into explicit finite outcomes.

This keeps `personal-compute-hives-and-federated-edge-intelligence` in the
`needs executable tests first` class. The new route makes the policy-bounded
federation and work-admission envelope less projection-heavy, but the chapter
still needs an actual hive scheduler, live registry, portal approval service,
federation protocol, rented-node sandbox, cross-router connectivity test,
device-dropout recovery test, receipt replay, residual-ledger behavior, and
energy-aware scheduling behavior before it can support stronger
personal-compute claims.

### Efficient ASI route, residual, and route-economy boundaries

`AsiStackProofs.Efficiency` now owns a complete seven-class cost vector,
additivity and componentwise-monotonicity laws, and an executable finite
selector. Lean proves that every returned route belongs to the candidate list,
is eligible, and has no greater modeled total cost than any eligible candidate;
concrete witnesses show that cheaper unauthorized and failed-quality routes do
not displace the selected eligible route. A promotion candidate with open
obligations and no residual record still rejects the residual-promotion
predicate. Nineteen theorem-per-field normalizations over a
single complete admission checklist and three theorems over a copied probe
summary were retired because they added syntax without independent semantics.

The broader admission policy is owned by
`AsiStackProofs.ResourceEconomicsRefinement`, whose reachable nine-stage
request-to-closure lifecycle carries identities, budgeting, protected
capacity, execution, useful outcomes, resource bills, verification, residuals,
recovery, reconciliation, closure, and no-authority boundaries. The synthetic
route-search consumer independently computes its accepted and rejected
candidate outcomes and agrees with the finite selector on both valid traces.
This organization is stronger and clearer, but
`the-efficient-asi-hypothesis` remains in the empirical/baseline-first class:
these assets do not prove route-search completeness, cost-estimate accuracy,
quality evaluation, residual-burden measurement, measured efficiency,
benchmark performance, route quality, support-state promotion, or compression
utility.

### Compact Generation, Reconstruction, And Semantic Admission

The compact-generation follow-through strengthens three folded modules for
`compact-generative-systems-and-residual-honesty`.
`AsiStackProofs.CompactGenerativeSystems` rejects unresolved obligations without
residual records and lossy unverified representations marked exact, and now
routes missing source artifacts, compression boundaries, residual records,
lossy exactness overclaims, reconstruction evidence, fallback paths,
verifier-cost records, semantic provenance, hierarchy-migration records,
evidence-transition records, non-claim boundaries, and complete modeled compact
admission to explicit outcomes. The module also includes a bounded Compact GVR
fixture bridge aligned to `docs/compact_gvr_slice.md`: one literal baseline,
one selected exact repeat-generator-plus-repair receipt, and three rejected
controls for lossy exactness, negative-rate/no-fallback, and bounded-search
overrun.
`AsiStackProofs.GenerateVerifyRepair` rejects exact reconstruction claims whose
generator output plus repair residual does not equal the target and rejects
exactness promotion after failed verification.
`AsiStackProofs.SemanticRepresentation` rejects grounded semantic nodes with no
provenance links and hierarchy updates that neither preserve prior references
nor record supersession.

This moves the compact-generation, GVR, and semantic-representation modules
from pure projection traceability into mixed finite-record depth. The generated
proof-depth classifier now reports `AsiStackProofs.CompactGenerativeSystems`
with sixteen theorem declarations, two direct/projection declarations, and
fourteen derived/decomposed declarations before the fixture bridge and now
reports twenty-one theorem declarations, six direct/projection declarations,
fourteen derived/decomposed declarations, and one unknown/mixed numeric
comparison proof after the bridge. The chapter remains in `needs executable
tests first`: the theorems and synthetic slice do not prove compact utility, codec
correctness, reconstruction quality, repair-cost accounting, fallback behavior,
semantic grounding quality, hierarchy-migration behavior, representation
utility, model quality, or downstream consumer-policy enforcement.

### Fast Generation Baseline Accounting And Admission Lifecycle

The Fast Generation follow-through now combines the deterministic
fixture-accounting harness, the public-safe task-bundle replay, finite-record
Lean negative cases, and a finite admission lifecycle route.
`python3 scripts/validate_generation_mode_baselines.py` checks run, baseline,
and negative-control refs; useful-solution per second plus quality and residual
metrics; fallback behavior for medium-or-higher non-autoregressive modes;
resource-budget alignment; latency-only proxy rejection; and support-state
non-promotion. `AsiStackProofs.FastGeneration` now rejects finite promotion
candidates that omit accepted-output or verifier-cost records, failed
accelerated drafts that omit fallback or residual handling while keeping
promotion open, and high-risk fast-mode selections that omit verifier,
risk-override, or slower-fallback records. The existing
`lean:fast_generation.mode_admission_lifecycle_route` target routes missing
mode records, context packets, risk tiers, quality targets, verifiers,
acceptance predicates, baselines, accepted outputs, verifier costs,
failed-acceptance fallback and residual gaps, high-risk override gaps, slow
verified fallback gaps, budget gaps, evidence-transition gaps, and
non-claim-boundary gaps to explicit modeled outcomes. The newest increment adds
the fifth Fast Generation proof target,
`lean:fast_generation.task_bundle_fixture_bridge`, which proves only that the
finite public-safe summary preserves baseline/candidate task quality, records
lower deterministic cost for the verified candidate, rejects the latency-only
negative control, and blocks support promotion.

This keeps `fast-generation-architectures` in the `needs empirical or baseline
tests first` class. The harnesses and Lean envelope define the record shape a
real model run must satisfy and block common overclaims, but they do not run an
AI autoregressive baseline, speculative decoder, diffusion generator,
early-exit model, state-space model, KV-cache serving path, or router-selected
generation mode. No speed, quality, useful-solution-per-second model,
model-behavior, verifier adequacy, fallback behavior, risk-classifier behavior,
route-selector adequacy, serving behavior, deployment behavior, or runtime
claim is promoted.

### Policy Optimization Governed-Update Lifecycle

The Policy Optimization refinement keeps the eleven useful legacy
contradictions and guard-priority routes, retires five projection restatements,
and replaces three copied fixture normalizations with independently consumed
result conformance. `AsiStackProofs.PolicyOptimizationRefinement` connects
scope, full training-state binding, update receipt, independent evaluation,
adjudication, bounded lease, and material-change readmission in one versioned
lifecycle. Exact custody covers the target, baseline, objective, data,
feedback, base/candidate checkpoints, optimizer, scheduler, RNG, cache, backup,
descendants, evaluator, rollback, consumer, authority, and version. The
independent consumer reruns the exact six-sample/five-candidate lease probe,
reaches all 63 routes, and rejects 73/73 mutations.

This moves the four public targets to `adequate finite-record invariant`, not to
empirical support. Every digest, inventory, evaluator, causal check, forgetting
test, rollback assertion, monitor, invalidation, and authority field remains
trusted authored input. No optimizer, model, trainer, preference or reward
dataset, natural workload, real update, deployed canary, live rollback,
reproduction, or transfer ran. The refinement establishes neither learning,
reward/evaluator validity, causal target improvement, retained capability,
forgetting control, rollback efficacy, useful throughput, safety, alignment,
readiness, release, SOTA, AGI, ASI, nor a support-state transition.

### Resource Budget Accounting Harness And Negative Cases

The Resource Economics follow-through now combines finite-record Lean
negative-case coverage with deterministic fixture and toy-trace harnesses.
`AsiStackProofs.ResourceEconomics` rejects disabled required safety gates under
the required-gate preservation predicate and rejects high-risk insufficient
verification-budget work that tries to remain an ordinary dispatch.
It now also mirrors the public four-route costed selector fixture at
tenth-cost granularity: the bounded transform route is eligible, the failed
verification and hidden-residual lower-cost controls are rejected, and the
selected route is lowest-cost among the modeled eligible routes.
The costed-route validator checks that this finite Lean fixture stays aligned
with the public JSON/result fixture for route constructors, costs, selection,
negative controls, eligibility fields, and selector-trace expectations. The
Resource workflow trace validator now also checks finite dispatch events whose
costs, review minutes, verification minutes, high-risk-first order, protected
overhead, residual ownership, and non-claim guards align with the public
workflow trace summary. The load-stability probe checks a finite synthetic
10-task burst workload against the Lean load-smoothing fixture, including zero
selected overrun, residualized deferrals, and review-erasure rejection. The
Resource flagship replay now adds an aggregate invariant:
`resourceFlagshipLaneAggregateFixture` carries 10 command replays, 26 tracked
artifacts, 3 accepted narrow transitions, 5 no-promotion decisions, preserved
negative controls, residuals, non-claims, and the no-core-promotion/no-new-transition
boundary; `python3 scripts/validate_resource_flagship_lane.py`
recomputes the same aggregate from the public result record.
The bounded governance-tax trade-off model adds
`resourceGovernanceTaxTradeoffFixture`, which records three valid modeled
scenarios, five expected-invalid controls, two governed selections, one
allowed low-risk shortcut, protected-gate deletion rejection, residual-pricing
requirement, reviewer-burden pricing, and no support-state or chapter-core
promotion; `python3 scripts/validate_resource_governance_tax_tradeoff.py`
recomputes the same finite summary from the public result record.
`AsiStackProofs.SimulationFidelity` rejects simulation evidence without a
declared scope and rejects promoted experiment results that exceed declared
fidelity support. The deterministic generation-mode baseline harness still
serves as paired budget-accounting coverage because every valid generation-mode
scenario must carry a matching `resource_budget_record`. The chapter also uses
`python3 scripts/validate_resource_budget_ledgers.py`, a deterministic ledger
harness over Resource Budget Record decisions for low-risk dispatch, high-risk
escalation, protected-overhead dispatch, displaced-cost residualization,
review-capacity hoarding, evidence refs, and support-state non-promotion;
`python3 scripts/validate_capacity_smoothing.py`, a deterministic toy trace
harness for bounded regeneration arithmetic, priority deferral, scope reduction,
overload rejection, and no-promotion boundaries;
`python3 scripts/validate_resource_workload_quality_probe.py`, a local
five-sample route-selection measurement for one repository review task with a
cheaper invalid no-op control; `python3
scripts/validate_resource_load_stability_probe.py`, a finite synthetic
load-smoothing selector with residualized deferrals and review-erasure
rejection; and
`python3 scripts/validate_simulation_transfer_boundaries.py`, a deterministic
simulation-transfer harness over 3 valid and 6 expected-invalid fixtures for
fidelity declaration, resource bills, capacity bottlenecks, omissions,
approximation liberties, instrumentation effects, transfer decisions, residual
or downgrade behavior, unbounded world-transfer rejection, and support-state
non-promotion.

This keeps `resource-economics-and-token-budgets` in the `useful but too
narrow` class. The Lean modules now have mixed finite-record depth rather than
pure projection hooks, and the harnesses are deterministic fixture accounting,
local repository timing, toy trace, aggregate replay, and claim-transport
checks. They do not implement a budget scheduler, measure real load stability,
measure real verification tax beyond the bounded synthetic trade-off, reproduce
KV-cache or serving-memory behavior, measure cost-quality economics beyond the
scoped repository task, establish runtime budget enforcement, run a simulator,
prove simulator adequacy, validate physical feasibility, prove route-search
completeness, or validate open-world transfer.

### Evidence State Transition Lifecycle Envelope

The Evidence States follow-through increment strengthened
`AsiStackProofs.EvidenceStates` and the support-state transition harness without
changing support states. The Lean module now includes terminal `deprecated` and
`refuted` support states, a finite `EvidenceTransitionRecord`, terminal-effect
and downgrade predicates, and a finite `EvidenceTransitionRouteFor` decision
surface over requested transitions, claim records, scope boundaries,
support-state effects, review, evidence bundles, negative evidence, downgrade
triggers, terminal effects, changelog refs, and non-claim boundaries. The
theorems show that terminal states are not promotion targets, terminal
transitions require negative evidence, accepted modeled downgrades require both
negative evidence and a downgrade trigger, and missing or mismatched transition
ingredients route to explicit modeled outcomes.

The paired harness increment adds synthetic downward-demotion and
terminal-refutation fixtures plus expected-invalid controls for reasonless
demotion and unsupported refutation. The route increment adds the third
Evidence States proof target,
`lean:evidence.support_state.transition_lifecycle_route`. These pieces keep
the earlier Evidence States targets in the `adequate finite-record invariant`
class for narrow record discipline only.

The claim-state transition increment adds
`lean:evidence.claim_state.transition_bridge` and
`python3 scripts/validate_claim_state_transition_bridge.py`. It models a
bounded source-mapping failure narrowing a claim, a failed replay downgrading
support, and a counterexample producing terminal refutation, while rejecting
controls for missing negative evidence, missing trigger records, laundering an
upward support-state move as narrowing, missing non-claim boundaries, and
claimed live-core movement. This additional target is `useful but too narrow`
because it is still synthetic record discipline rather than a live chapter-core
claim decision or independent review of the ladder's epistemic soundness. It
does not demote, refute, deprecate, or promote any live Appendix C claim, prove
source interpretation, prove evidence-bundle completeness, prove reviewer
independence, prove changelog completeness, prove deployed belief-revision
behavior, or establish that a real claim decision is correct.

### Benchmark Ratchet Decision Envelope

The Benchmark Ratchets follow-through increment strengthens
`AsiStackProofs.BenchmarkRatchets` without changing proof targets or support
states. The exact 29-declaration surface retains three decision consequences
and adds a registered-to-closed instrument lifecycle with arbitrary-run identity,
zero-authority, and stage/outcome coherence; exact accepted-trace receipt
accounting and composition; rejected-event noninterference; contamination
quarantine across arbitrary suffixes; saturation-to-floor routing;
missing-evidence rejection; three reachable outcomes; absorbing closure; and a
same-aggregate-pass-count/opposite-admissibility counterexample ruling out an
exact classifier over that summary alone.

The independent consumer recompiles the module, executes six clean transitions,
checks all seven trace splits, explores 19 reachable states through 114
transitions, checks 12 quarantine suffixes, reaches saturated-floor and
contamination-quarantine outcomes, and rejects 15 lifecycle plus 11 semantic
mutations. This
moves all three targets to `adequate finite-record invariant` for the authored
lifecycle only. It still does not run a benchmark, execute a hidden holdout,
validate construct quality, detect contamination, test transfer, or establish
model-quality, readiness, anti-Goodhart, benchmark-quality, or capability
claims.

### Artifact Steward Lifecycle, Contribution, And Federation Envelopes

The Artifact Steward follow-through increments strengthened
`AsiStackProofs.ArtifactStewardAgents`; all seven public targets are now
implemented without changing support states. The module includes a finite `StewardLifecycleRoute`,
`StewardLifecycleDecision`, and `StewardLifecycleRouteFor` decision function
over tainted events, sunset criteria, autonomy escalation, charter approval,
treasury spending, and treasury-policy boundaries. The new theorems check that
tainted unreviewed events route to quarantine, sunset criteria without an open
review route to sunset review, autonomy escalation without charter approval
routes to approval, and treasury spending outside policy routes to approval.

The earlier follow-through increment added finite
`StewardContributionLedgerReview` and `StewardFederationContractReview` decision
surfaces. The contribution route theorems check that missing authorship credit
routes to ledger repair, collapsed contribution scores cannot drive governance
effects, support-state changes without evidence-transition records request
evidence transition, and complete separated non-promoting ledgers can be
accepted. The federation route theorems check that missing work contracts request
contract repair, federated workers cannot inherit project authority, external
federation spend without approval routes to approval, and complete scoped
federation records can dispatch only with evidence-bundle requirements.

The current refinement adds `StewardDispatchContract` and
`StewardReleaseReview` transition systems. Their safety predicates are
preserved over arbitrary-length finite runs: dispatch readiness requires a
complete modeled work contract, and external-review readiness requires a
complete modeled release packet. Seventeen closed boundary cases derive exact
repair, refusal, or approval states, while complete packets witness both
readiness states. The independent lifecycle validator checks seventeen exact
mutations and the complete three-valid/23-invalid result denominator. Neither
transition system contains a worker-execution or publication state.

This keeps `artifact-steward-agents-and-living-project-governance` at `useful
but too narrow`. Four assumption-restating work-contract, protected-action,
release-gate, and sunset declarations remain retired; the stronger reachable
models now replace the two planned targets. The module still does not
implement a steward bot, event-intake scanner, workflow-injection defense,
treasury executor, governance runner, contribution-ledger service,
project-federation harness, sunset execution workflow, release runner, or
behavioral steward loop.

### Reference Trace Harness And Route Envelope

The Integrated Reference Architecture follow-through increment strengthened the
chapter through both executable fixture coverage and Lean proof depth. The new
`python3 scripts/validate_reference_trace.py` harness checks two valid and six
expected-invalid deterministic reference-trace fixtures for parent artifact
continuity, authority-chain and authority-delta visibility, layer coverage from
intent through SCF, artifact count, evidence and residual deltas, validation
command refs, source-note refs, blocked-path stop conditions, promotion
blockers, non-promoting support effects, and explicit non-claims.

`AsiStackProofs.ReferenceArchitecture` also retains a finite
`ReferenceTraceRoute`, `ReferenceTraceRouteReview`, and
`ReferenceTraceRouteFor` decision function. The new theorems check that missing
parent artifacts route to parentage repair, missing authority deltas route to
authority-delta repair, missing residual deltas route to residual preservation,
missing required governance gates block the trace, and missing validation
commands require validation.

The later `AsiStackProofs.IntegratedReferenceTrace` replacement adds a partial
fourteen-layer transition model, general accepted-step and accepted-trace
authority/parent/state invariants, exact completion and containment traces, and
a source-anchored independently encoded consumer. That consumer accepts four
of eighteen cases, rejects fourteen invalid cases and fifteen targeted
mutations, and distinguishes attempted/net/acknowledged effects, open
residuals, exact rollback, quarantine, terminal receipts, and support state.
The obsolete theorem-per-fixture bridge is retired with frozen lineage.

This keeps `integrated-reference-architecture` at `useful but too narrow`. The
model and consumer still do not supply checked encoders/decoders for live
schemas, concurrent or distributed semantics, an independently operated or
deployed runtime replay, semantic payload preservation, verifier independence,
complete effect discovery, model or benchmark quality, reproduction, transfer,
or chapter-core promotion.

### Claim Ledger And Proof-Carrying Claim Record Envelopes

The fourth follow-through increment strengthened `AsiStackProofs.ClaimLedger` and `AsiStackProofs.ProofCarryingClaims` without changing support states. `AsiStackProofs.ClaimLedger` now includes a finite `BeliefRevisionRecord`, `LedgerEffect`, and `BeliefRevisionRecordValid` envelope. Those theorems check that valid modeled revision records preserve claim identity, prior and new support-state fields, revision reasons, history references, and non-claim boundaries; that accepted modeled promotions require evidence refs, handled contradiction state, and a recorded support-state increase; and that open contradictions block promotion with a blocked ledger effect.

The 2026-07-01 follow-through increment added a third `ClaimLedger` proof
target and a finite `ClaimLedgerRevisionRoute`,
`ClaimLedgerRevisionReview`, and `ClaimLedgerRevisionRouteFor` envelope. The
new route theorems check that missing claim identity is rejected, missing
support-state records request support-state repair, unsupported promotion
requests evidence-transition material, open-contradiction promotion is blocked,
non-promotional open contradictions request contradiction handling, missing
history refs preserve revision history, missing non-overwrite attestations
preserve attestation requirements, incomplete surface synchronization requests
surface repair, split records without child history preserve split history,
downgrades without reasons request downgrade reasons, required residuals
without refs request residual records, missing non-claim boundaries preserve
boundary requirements, and complete modeled revisions can accept.

`AsiStackProofs.ProofCarryingClaims` now includes finite verifier-result and claim-validity-effect records. The new theorems check that valid modeled proof-carrying claim records preserve requested tier, interpretation mapping, interpretation confidence, justification artifact, formal scope, limitations, support-state effect, and non-claims; that a passed modeled verifier result carries verifier artifact refs; that a passed modeled verifier result without verifier artifact refs is rejected; that failed, timed-out, or mismatched modeled verifier results require a non-promotional claim-validity effect; and that a negative verifier result cannot produce a scoped update.

This historical increment kept both `claim-ledgers-and-belief-revision` and `spinoza-verification-and-proof-carrying-claims` in the `useful but too narrow` class. Later reachable refinements supersede that disposition for all four Claim Ledger targets and all five Proof-Carrying Claims/Tribunal targets: those nine targets are now adequate finite-record invariants, while both chapter support states remain `argument`. None establishes open-domain claim extraction, contradiction-detection quality, semantic-equivalence checking, deployed surface synchronization, substantive belief revision, verifier integrations, citation accuracy, theorem validity, reviewer competence, or verifier quality.

The Tribunal follow-through increments strengthen the folded
`AsiStackProofs.Tribunal` side of `spinoza-verification-and-proof-carrying-claims`
without changing proof targets or support states. The module includes derived
negative-case theorems showing that a high-risk accepted verdict is invalid when
adversarial probes or reviewer-independence records are missing, that accepted
prior-review reuse over unchanged evidence is invalid without an
unchanged-evidence guard, and that an action-requiring verdict is invalid when
required actions or constraint effects are missing.

The module now also includes a finite `TribunalReviewRoute`,
`TribunalReviewLifecycle`, and `TribunalReviewRouteFor` decision function. The
new route theorems check that missing review rejects the record, high-risk probe
gaps route to adversarial probing, high-risk independence gaps route to
independent review, changed evidence blocks prior-review reuse, unrecorded
dissent routes to dissent preservation, action verdicts missing records route to
action constraints, support-state changes without evidence-transition records
route to evidence review, and complete bounded review can accept within scope.

This moves `AsiStackProofs.Tribunal` further into mixed finite-record depth. The
new theorems improve tribunal record and lifecycle-route discipline, but they
still do not establish reviewer independence, adversarial-probe quality,
prior-review semantic adequacy, verdict correctness, action enforcement, appeal
quality, human adjudication quality, or deployed tribunal behavior.

### Alignment Constitutional Lifecycle Envelope

The Alignment follow-through increments add three finite envelopes. The first is
`ConstitutionalChangeDecision` plus
`protected_predicate_weakening_without_reviewer_routes_to_review`, which shows
that a modeled protected predicate weakening with no independent reviewer must
route to `blockedForReview`. The second is
`ConstitutionalTransitionDecision` plus
`protected_migration_without_rollback_routes_to_review`,
`accepted_transition_cannot_drop_protected_predicate`, and
`detected_conflict_without_route_preserves_residual`, which model phase, source
and target versions, protected-predicate change and preservation, independent
review, rollback availability, conflict routing, self-modification weakening,
and routed outcome.

The third increment adds `ConstitutionalLifecycleRoute`,
`ConstitutionalLifecycleReview`, and `ConstitutionalLifecycleRouteFor` over
predicate records, normative sources, operational tests, protected scopes,
conflict behavior, review routes, migration policies, self-modification rules,
agency-rights links, material usability, high-impact action status, pre-effect
review, rollback paths, correction paths, independent reviewer records,
evidence-transition records, and non-claim boundaries. The new route theorems
send missing lifecycle fields to explicit record requests, high-impact actions
without pre-effect review, rollback, or correction paths to blocking routes,
high-impact actions without independent reviewer records to reviewer-gap
routing, support-promotion attempts without evidence transitions to transition
review, and missing non-claim boundaries to boundary preservation.

The later predicate-refinement and contestable-amendment increments make the
seven targets adequate for narrow finite-record semantics. The 73-declaration
surface now includes distinct proposal, review, ratification, affected-party
appeal, and appeal-review roles, exact predicate rollback, monotone dissent and
adverse history, batch composition, and terminal closure. This does not prove
moral correctness, predicate translation adequacy, legitimate standing or
ratification, material rights usability, reviewer competence, deployed
constitutional alignment, effect-complete rollback, runtime conflict
resolution, or runtime self-modification safety.

### Corrigibility Agency Control Envelope

The Corrigibility follow-through increments add three finite envelopes. The first
is `AgencyActionDecision` plus
`high_impact_action_without_usable_review_routes_to_review`, which shows that a
modeled high-impact action with no usable review path must route to
`blockedForReview`. The second is `AgencyControlDecision` plus
`high_impact_action_without_pre_effect_review_blocks`,
`low_risk_unbounded_delegation_routes_to_narrowing`, and
`denied_action_without_accountable_principal_preserves_audit`, which model
phase, affected-party notice, bounded delegation, pre-effect review, appeal,
interrupt availability, rollback availability, denied-action state,
accountable-principal recording, and routed outcome.

The former third envelope—`AgencyCorrectionRoute`,
`AgencyCorrectionLifecycle`, and `AgencyCorrectionRouteFor`—was a chain of
twelve hand-authored literal fixture normalizations with no live theorem or
runtime consumers. Those declarations and their now-unconsumed route types were
physically retired after their terminal replacement dispositions were recorded.
The shared `AsiStackProofs.SafetyCriticalLifecycle` transition model now owns
the affected-party, material-notice, pre-effect-review, approval, bounded-
delegation, correction-path, rollback-path, and accountable-principal admission
obligations. Its independently implemented checker exercises accepted and
rejected traces plus per-obligation deletion countermodels instead of preserving
one theorem per literal record.

`AsiStackProofs.Corrigibility` retains four derived/decomposed generic route
consequences and now adds a twenty-theorem versioned correction-control
lifecycle. Its five-event witness records material notice, independent review,
bounded control, affected-party-representative challenge, and accountable
correction; arbitrary-run custody/non-authority/narrowing, exact composition,
and seven independent rejecting controls give the model a reachable consumer.
The chapter remains in `needs richer state-machine or review semantics` because
the remaining deficit is semantic and deployed: the replacement does not prove
human dignity, affected-party standing, notice comprehension, manipulation
resistance, runtime corrigibility, institutional review quality, consent
quality, material usability of real interfaces, approval-service quality,
correction outcome truth, deployed rollback or shutdown behavior, or deployed
high-impact approval behavior.

### Governance Rights Preservation Envelope

The Governance Rights follow-through increments began with two finite route
envelopes. The first is `ForkGovernanceDecision` plus
`constrained_fork_without_audit_path_routes_to_review`, which shows that a
modeled constrained fork with no preserved audit path must route to
`blockedForReview`. The second is `GovernanceRightsDecision` plus
`constrained_fork_without_safety_obligations_routes_to_review`,
`redaction_without_appeal_path_routes_to_review`, and
`missing_exit_capability_preserves_exit_residual`, which model phase,
constrained-fork status, audit-path preservation, safety-obligation
preservation, redaction state, redaction-reason recording, appeal availability,
exit requirement, exit-capability preservation, protected-right removal, and
routed outcome.

The former projection-only third envelope—`GovernanceRightLifecycleRoute`,
`GovernanceRightLifecycle`, and `GovernanceRightLifecycleRouteFor`—also reduced
twelve literal records independently and had no live consumers. Those
declarations and their unconsumed route types were physically retired with
frozen lineage. `AsiStackProofs.SafetyCriticalLifecycle` now owns the protected-
predicate, audit-material, appeal, exit/export, fork-review, fork-obligation,
dissent, durable-receipt, and correction-path admission obligations through a
shared transition model and executable deletion countermodels. The separate
Theseus receipt bridge remains because an actual validator, result artifact,
and rejecting controls consume its narrower import boundary.

`AsiStackProofs.GovernanceRights` now contains 46 declarations: the seven
retained generic and Theseus-bridge consequences plus a 39-declaration reachable
exercise. One nine-event witness moves from independent review through audit
delivery, affected-party redaction appeal, separate appeal review, redress,
portable-state export, separate fork review, exact obligation binding,
replacement-receipt verification, and closure. Arbitrary accepted runs preserve
case, holder, custodian, source, destination, fork, and the exact eight-field
rights bundle; never widen authority or assign legal validity, action authority,
support, or external effects; monotonically accumulate appeal, remedy, adverse,
fork-obligation, and replacement history; compose exactly; and reject all event
kinds after closure. The independent validator reconstructs the complete trace,
all ten splits, twenty-one lifecycle controls, and nine terminal rejections.
This is adequate only for authored finite-record semantics. It does not prove
legal rights, legitimate standing, reviewer competence or institutional
independence, material audit, appeal, or redress, export fidelity, fork safety,
successor behavior, deployed enforcement, support, or safety.

### Self-Improvement Lifecycle And Transition Route Envelope

The Self-Improvement follow-through increments add three finite envelopes. The
first is `ImprovementBoundaryDecision` plus
`authority_widening_without_review_route_is_blocked`, which shows that a modeled
proposed change widening authority with no explicit review route must route to
`blockedForReview`. The second is `SelfImprovementLifecycleDecision` plus
`protected_lifecycle_change_without_independent_evaluator_blocks_review` and
`canary_without_open_monitor_window_rolls_back`, which model phase, protected
invariant touch/preservation, evaluator independence, rollback availability,
monitor-window state, authority widening, and lifecycle route.

The third is `SelfImprovementTransitionRouteReview` plus a finite
`SelfImprovementTransitionRouteFor` route function. The derived theorems check
missing proposals, missing invariant declarations, missing evidence bundles,
unpreserved invariants, sole self-evaluation, missing independent evaluators,
authority/security/resource boundary deltas, missing governance approval,
missing rollback, stale gates, missing residual escrow, closed canary monitors,
complete canary review, and complete promotion review.

The later eight-stage refinement makes the three targets adequate only for
narrow finite-record semantics. It does not prove evaluator independence in
practice, useful improvement, runtime self-improvement safety, rollback
execution, verification-budget preservation, boundary-delta adequacy, monitor
quality, stale-gate replay, recursive composition, or production phase-gate
completion.

### Value Conflict Lifecycle Envelope

The Value Conflict follow-through increments add three finite envelopes. The
first is `ValueConflictDecision` plus
`unresolved_high_stakes_conflict_without_revisit_path_is_blocked`, which shows
that a modeled high-stakes unresolved conflict with no recorded revisit path
must route to `blockedForReview`. The second is
`ValueConflictReviewDecision` plus
`high_stakes_unresolved_conflict_without_residual_blocks`,
`bounded_decision_without_dissent_preserves_residual`, and
`unresolved_conflict_without_authority_narrowing_routes_to_narrowing`, which
model review phase, high-stakes status, unresolved conflict, stakeholder
disagreement, review presence, residual uncertainty, dissent preservation,
bounded decision state, authority narrowing, reversibility, revisit path,
deprecated-premise state, and review route.

The third increment adds `ValueConflictLifecycleRoute`,
`ValueConflictLifecycleReview`, and `ValueConflictLifecycleRouteFor` over
conflict records, value axes, stakeholder records, stakes, reversibility,
authority boundaries, evidence requirements, review routes, high-stakes review,
residual uncertainty, bounded decisions, dissent preservation, authority
narrowing, expiry or revisit records, support-promotion requests,
evidence-transition records, and non-claim boundaries. The new route theorems
send missing lifecycle fields to explicit record requests, high-stakes
conflicts without review or residual uncertainty to blocking routes, bounded
decisions without dissent payloads to dissent-preservation routes, unresolved
conflicts without authority narrowing to authority narrowing, support-promotion
attempts without evidence transitions to transition review, and missing
non-claim boundaries to boundary preservation.

The fourth increment adds a fixed three-slot `StakeholderProfile`, scalar
support aggregation, and a profiled bounded-lease receipt. Two concrete profiles
retain the same support count while assigning support and dissent to different
recorded parties. The module proves that support count is non-injective, that no
count-only decoder recovers every profile, and that an accepted profiled receipt
preserves the supplied stakeholder profile and dissent payload exactly. A valid
receipt closes, while aggregate-equivalent dissent substitution and missing
recorded standing are rejected. The independent consumer enumerates all eight
Boolean support profiles and reconstructs those information-loss and custody
controls.

The fifth increment joins those profile and lease semantics in a five-event
`ContestableLeaseState` lifecycle. It carries exact profile and dissent custody
through independent review, bounded issuance, appeal by a supplied standing-
recorded party, separately held appeal review, redress, and expiry; proves
non-increasing authority, zero support/effects, monotone appeal and adverse
history, arbitrary-run preservation, batch composition, open-appeal
non-expiry, and terminal closure; and rejects twelve role, identity, profile,
authority, and boundary mutations. The independent consumer reconstructs all
five events, all six batch splits, and five terminal rejections.

The seven targets are therefore adequate only as authored finite-record
invariants. This does not settle moral uncertainty, classify values
automatically, establish stakeholder completeness or legitimate standing and
representation, prove reviewer competence or institutional independence,
validate a material escalation/redress process, execute authority narrowing in
runtime, or show that any deployed policy preserves dissent.

The sixth increment replaces the folded Governance Rights projection gap with
a nine-event `GovernanceRightExerciseState` lifecycle. It orders independent
review, audit delivery, affected-party redaction appeal, separate appeal
review, redress, portable-state export, independent fork review, exact fork-
obligation binding, replacement-receipt verification, and right-holder
closure. Accepted arbitrary runs preserve case, holder, custodian,
source/destination, fork, and eight-field rights-bundle identity; never widen
authority or assign legal validity, support, or external effects; preserve
monotone appeal, remedy, adverse, obligation, and replacement history; compose
across batches; and become terminal after closure. The independent consumer
recompiles all 46 declarations, reconstructs all nine events and ten splits,
and rejects twenty-one lifecycle controls plus all nine terminal event kinds.

The Governance Rights targets are adequate only for this authored finite-
record discipline. They do not establish legal rights, legitimate standing,
reviewer competence or institutional independence, material audit or redress,
export fidelity, fork safety, successor behavior, deployed enforcement,
support, or safety.

### Readiness Lifecycle Boundary Envelope

The Readiness Gates follow-through increment strengthened
`AsiStackProofs.ReadinessGates` without changing support states. The module now
includes finite records for readiness transition review, quarantine routing
review, stale-gate reuse review, and lifecycle-state transitions over
candidate, shadow, canary, qualified, default-ready, quarantined, retired, and
superseded states. The derived negative cases show that a promoted decision
with failed required gates is rejected, an accepted stronger transition missing
fresh evidence, residual escrow, fallback, or expiry records is rejected, a
quarantined target cannot use ordinary routing or diagnostic routing without
fallback, expired or architecture-stale gates cannot be reused for promotion
without rerun or residual records, default readiness cannot skip regression or
authority-scope records, quarantined lifecycle transitions cannot keep ordinary
routing, supersession requires a supersession record and residual escrow,
retirement requires a receipt and residual escrow, and retired states cannot
emit new allowed lifecycle transitions. The readiness lifecycle probe bridge
adds fixture-summary fields for candidate-to-shadow, shadow-to-canary,
default-ready, quarantine-with-fallback, supersession-with-residual, and
retirement-with-receipt paths plus rejected negative controls, support-state
non-promotion, and non-claim boundaries.

This moves the three `readiness-gates-residual-escrow-and-quarantine` targets to
`adequate finite-record invariant`. The reachable model now proves exact
rejection noninterference, arbitrary-run identity and non-authority
preservation, exact composition, absorbing terminal closure, and one exact
six-event witness. The class applies only to the encoded authored lifecycle: it
does not run a readiness engine, validate evaluator or gate quality, store
residual ledgers, enforce live quarantine routing, govern organizational
terminal states, execute effect-complete rollback, replay MoECOT, establish
benchmark quality, or prove current readiness.

### Proof Envelope Artifact Authority Envelope

The Proof Envelope follow-through increment strengthened
`AsiStackProofs.ProofEnvelope` without changing proof targets or support
states. The module now includes finite proof-artifact review records for
artifact lane, verifier result, artifact refs, verifier command, semantic
adequacy, limitations, non-claims, consumer requirements, Lean-proof claim,
external theorem ids, support-state effect, and accepted evidence transition.
The derived negative cases reject implemented proof targets missing module or
build records, non-Lean artifacts presented as Lean proofs, support-state
promotion without accepted transition plus adequacy and boundary records, and
external-theorem references without artifact refs, resolved theorem ids, or
non-claim boundaries.

This keeps `executable-specifications-and-lean-proof-envelope` in the
`adequate finite-record invariant` class only for narrow proof-envelope
discipline. It does not inspect the filesystem, discover missing proof
opportunities, judge semantic adequacy, verify external theorem content,
validate source interpretation, or promote any chapter support state.

### Prototype Phase Route Envelope

The Prototype Roadmap follow-through increments strengthened
`AsiStackProofs.PrototypeRoadmap` and the chapter's executable fixture surface
without changing support states. The module now includes a finite
`PrototypePhaseRoute`, `PrototypePhaseGateReview`, and `PrototypePhaseRouteFor`
decision function over phase proposal state, source-matrix readiness,
artifact-graph readiness, claim-ledger readiness, authority controls,
acceptance gates, evidence refs, evidence-transition records, residual closure,
evaluator independence, support promotion requests, irreversible authority
requests, and self-improvement phase status.

The derived theorems check that missing source-matrix readiness rejects a phase
route, self-improvement without an independent evaluator is rejected, failed
acceptance gates keep a phase research-only, support-promotion requests without
an evidence-transition record are rejected, and accepted non-promoting phases
can route to integration. The fixture-bridge increment adds finite route
coverage for the public-safe prototype phase-gate fixture summary: the complete
summary can be accepted, missing non-claim boundaries reject the bridge, and
accepted summaries preserve no support-state promotion and no phase-completion
claim.

This keeps `prototype-roadmap` in the `useful but too narrow` class. The route
envelope and fixture bridge are stronger finite state models for build-order
discipline, and `python3 scripts/validate_prototype_phase_gates.py` now runs the
planned phase-acceptance and dependency-gate fixture tests. They still do not
execute a prototype phase, validate a deployed build-controller, run benchmarks,
prove evaluator quality, complete a roadmap milestone, or promote any chapter
support state.

### Project Theseus Public Task-Bundle Import Bridge

The Theseus public task-bundle increment adds a fourth
`AsiStackProofs.TheseusReference` proof target without moving a support state.
The Lean fixture bridge models only the public-safe summary boundary for
`theseus_public_task_bundle_import_2026_07_03_local`: seven source report
digests, 64 public BigCodeBench metadata-only tasks, zero public training rows,
zero exported public prompts/tests/solutions/traces/scores/candidate code, zero
external inference calls, 12 operator gates, 18 benchmark gates, 19 residuals,
zero task-level regressions, visible artifact gaps, a dirty-checkout boundary,
and explicit no-clean-live-replay and no-promotion records. The validator adds
expected-invalid controls for clean-live-replay overclaim, public training-row
leakage, public prompt export, support-promotion overclaim, hidden task
regression, hidden artifact-gap rows, and benchmark-gate failure.

This moves `project-theseus-as-report-first-implementation-reference` out of the
pure artifact-import placeholder class, but only into `needs executable tests
first`. The import is a better public boundary and replay-readiness surface; it
still does not prove report truth, model quality, benchmark superiority,
generation speed, useful-solution-per-second improvement, clean live Theseus
replay, self-evolution safety, support-state promotion, or chapter-core
promotion.

### Project Theseus Crosswalk and Work-Board Metadata Boundaries

The Theseus crosswalk and work-board metadata increment adds two
`AsiStackProofs.TheseusReference` proof targets without moving a support state.
The book-to-Theseus crosswalk target models a public-safe pointer boundary for
53 pointer rows, 20 backlog cards, 134 source-sync review decisions, and the
expected rejection of source-sync failure, public-safety failure,
clean-live-replay overclaim, and chapter-core-promotion overclaim. The
work-board metadata target models a stale snapshot boundary for 130 durable task
rows, 412 event rows, 133 evidence rows, five SQLite tables, zero public
training rows, zero external inference calls, and the expected rejection of
clean-live-replay, private-payload, public-training-row, and
chapter-core-promotion overclaims.

Both targets are `useful but too narrow`. They improve the public evidence
surface by making the imported pointer and metadata boundaries executable, but
they do not prove artifact truth beyond the imported records, clean live Project
Theseus replay, current board state, current dashboard state, model quality,
unattended safety, deployed behavior, support-state promotion, or chapter-core
promotion.

### Project Theseus Accelerator Parity Manifest Import

The accelerator parity manifest increment adds one
`AsiStackProofs.TheseusReference` proof target without moving a support state.
The Lean fixture bridge models only the sanitized public-safe summary boundary:
7 of 7 surfaces, 7 MLX report summaries, 4 Metal report summaries, 4 artifact
manifests, 4 scheduler-canary surfaces, zero hard failures, zero public training
rows, zero external inference calls, no teacher use, locked model promotion,
locked production routing, and explicit rejection of full CUDA/MLX/Metal parity,
production-routing, model-promotion, and chapter-core-promotion overclaims.

This target is `useful but too narrow`. It improves the public evidence surface
by making accelerator-substrate import boundaries executable, but it does not
prove accelerator parity, deployed scheduler behavior, model quality, benchmark
performance, clean live Project Theseus replay, support-state promotion, or the
Project Theseus chapter core claim.

## Result

The proof envelope is traceable and useful, but most targets should not be treated as adequate formalizations of their full chapter boundaries yet. The proof-depth classifier now makes that limitation measurable: many theorem declarations remain direct/projection-style, but all five safety-critical modules now have at least one derived/decomposed finite-record theorem plus explicit projection-only limitation prose. The highest-leverage next steps are deterministic behavior harnesses for execution/context/routing/compression chapters, empirical baselines for efficiency/generation/substrate chapters, and richer lifecycle or review models for governance and agency chapters. Stack Boundaries, Efficient ASI, Compact Generative Systems, Human Intent, Command Contracts, Cognitive Compilation, Virtual Context ABI, Verification Bandwidth, Labor OS, Stable Capability Fields, Capability Replacement, Security Kernel, Authority, Planning, Evidence States, Benchmark Ratchets, Claim Ledger, Proof-Carrying Claims, Alignment, Corrigibility, Governance Rights, Self-Improvement, Value Conflict, Readiness Gates, Proof Envelope, Artifact Steward Agents, and Prototype Roadmap now have stronger finite-record envelopes; Stack Boundaries now has a finite trace-level unauthorized external-handoff rejection theorem; Efficient ASI now has finite negative-case theorems for lower-cost authorized quality-preserving candidates and open-obligation promotion without residual records; Compact Generative Systems now has finite negative-case theorems for missing residual records, lossy exactness overclaim, mismatched reconstruction, failed-verification promotion, ungrounded semantic nodes, unaccounted hierarchy updates, and a compact-admission route for missing source artifacts, compression boundaries, residuals, reconstruction evidence, fallback paths, verifier costs, semantic provenance, hierarchy migration, evidence transitions, and non-claim boundaries; Command Contracts now has finite negative-case theorems for missing required command fields and accepted hidden overrides; Open Research Agenda now has finite negative-case theorems for source-derived claims without source records and accepted new-source assignments to nonexistent chapters; Proof-Carrying Claims now has finite negative-case theorems for missing verifier artifact refs and negative verifier results that try to produce scoped updates; Tribunal now has finite negative-case theorems for missing probes or reviewer-independence records, prior-review reuse without unchanged-evidence guard, and action verdicts without required-action or constraint records plus a finite lifecycle-route envelope for missing review, high-risk probe/independence gaps, changed evidence reuse, unrecorded dissent, action constraints, evidence-transition requirements, and complete bounded review; Alignment has a constitutional lifecycle-route depth increment, Value Conflict has a value-conflict lifecycle-route depth increment, Corrigibility has an agency-correction lifecycle-route depth increment, Governance Rights has a governance-right lifecycle-route depth increment, while Self-Improvement has an additional transition-route depth increment, Cognitive Compilation has a semantic-lowering route envelope, Virtual Context ABI has context-admission and certificate-lifecycle route envelopes, Context Transactions has a materialization/deletion-closure route envelope, Verification Bandwidth has a verification-adequacy route envelope, Labor OS has a job-execution route envelope, Planning has finite dispatch-route, plan-graph admission, scheduler-state, and runtime-replan delta bridges for valid modeled dispatchable records and bounded replan records, Artifact Steward Agents has contribution-ledger and federation-contract route envelopes, and Prototype Roadmap has a finite phase-route envelope; Stable Capability Fields now has a finite lifecycle-state transition relation over shadow, canary, qualified, default, deprecated, retired, and quarantined records, with negative cases for missing default evidence, regression floor, authority ceiling, rollback readiness, incident closure, deprecation notice, and retirement receipt; Capability Replacement now also has a bounded identity-sequence bridge over canary and rollback, with preserved field identity, failed-monitor default blocking, prior restoration, authority preservation, residual ownership, rejected sequence controls, and no support-state promotion; Runtime Adapters now has a synthetic permission harness plus finite negative-case, dispatch-route, and effect-replay theorems for missing parent-job permission, unrejected high-impact calls without approval, mismatched effect leases, expired effect leases, unsandboxed effect leases, rollback-required calls without rollback handles, missing permission or expired approval effect replays, missing no-mutation evidence, inexact rollback, missing receipts, repository/network side effects, support-state effects, and complete rollback-exact public-safe replay acceptance; Artifact Graphs now has a synthetic replay/audit consistency harness plus finite negative-case theorems for produced artifacts missing trace refs, incomplete or blocked provenance, receipt-faithfulness fixture boundaries, repository receipt audit/challenge boundaries, live attestation boundaries, randomized local attestation boundaries, and epistemic-TCB fixture boundaries against verifier-trust laundering; Procedural Memory now has a synthetic loop-qualification harness plus finite negative-case theorems for missing closure artifacts and failed-regression promotion attempts; Routing Heads now has a synthetic route-lease harness plus finite negative-case theorems for selected routes missing authority/readiness, runtime-core promotions missing evidence, unavailable-text-only runtime claims attempting promotion, and a finite routing-decision lifecycle route for missing capability requests, registry gaps, authority/readiness failures, stale leases, missing cost-quality records, overprivileged selections, rejected-candidate evidence gaps, residual-owner gaps, and non-claim-boundary gaps; Artifact Compression now has finite negative-case theorems for failed-probe/no-fallback use and missing metadata promotion plus a finite admission lifecycle route for preserved-artifact, manifest, use-envelope, access-pattern, admission-state, decoder-readiness, exact-replay, failed-probe, fallback-artifact, residual-metadata, utility-evidence, evidence-transition, and non-claim-boundary gaps; Circle Contracts now has finite negative-case theorems for missing receipt-boundary fields, promoted downstream claims without contract readiness, stale or unsupported consumer gates, and replay passing without replay artifacts; Search Substrates now has finite negative-case theorems for missing adoption fields, unproven qualified states, qualified states without passing evidence, unmeasured or blocked consumer-axis reliance, incomplete canary evidence packets, and a finite substrate-adoption trace bridge for exploratory, structural-only, consumer-blocked, and retired/refuted states; Coil Attention Memory now has finite negative-case theorems for hidden aliasing, structure-only retrieval-quality promotion, recurrence admission without budget/exit/fallback records, and stale reads without residual escrow; Cyclic Mixers now has finite negative-case theorems for missing claim partitions, missing baselines or tradeoff metrics, residue/winding alias gaps, incomplete tradeoff packets, and hardware mismatches without refusal paths; Living Book now has finite negative-case theorems for missing drafting artifacts, unsynced structural updates, release readiness without validation/changelog/residual records, and derived artifacts without source/review/support-state boundaries; Project Theseus now has finite negative-case theorems for dashboard-only implementation claims, accepted promotions with missing or failing gates, incomplete imported bundles, replay-readiness gaps, private-payload/support-overclaim publication boundaries, a public report-bundle audit bridge, a public task-bundle import bridge that rejects clean-replay overclaims, a book-to-Theseus crosswalk pointer boundary, and a stale work-board metadata import boundary; Readiness Gates now has a finite lifecycle-transition relation for candidate, shadow, canary, qualified, default-ready, quarantined, retired, and superseded records, plus finite negative cases for failed promoted gates, incomplete stronger transitions, quarantined route misuse, stale-gate reuse without rerun/residual records, default-readiness regression/authority gaps, ordinary-route quarantine misuse, supersession without a record, retirement without a receipt, and transition attempts from retired state; Proof Envelope now has finite negative-case theorems for missing module/build records, non-Lean proof laundering, support promotion without transition/adequacy/boundary records, and unresolved external-theorem references; Personal Compute Hives now has finite negative-case theorems for missing bound approval and missing federation-lease boundaries; Fast Generation now has deterministic baseline-accounting fixtures plus finite negative-case theorems for missing accepted-output/verifier-cost evidence, failed acceptance without fallback or residual handling, high-risk fast-mode review omissions, a finite admission-lifecycle route for mode, context, risk, quality, verifier, acceptance, baseline, output, cost, fallback, residual, override, budget, evidence-transition, and non-claim-boundary gaps, and a finite Project Theseus generation-mode import fixture bridge for the public no-promotion summary, and a finite task-bundle fixture bridge for public-safe candidate/baseline quality preservation, deterministic cost-accounting improvement, latency-only negative-control rejection, and support-promotion blocking; Policy Optimization now has finite negative-case theorems for missing holdout/contamination checks, reward-proxy promotion without target evaluation, and authority-expanding updates without approval or rollback; and Resource Economics now has deterministic paired budget-accounting, budget-ledger, capacity-smoothing toy-trace coverage, a finite four-route costed selector bridge, finite workflow-trace and load-smoothing bridges, an aggregate Resource flagship replay invariant, and finite negative cases for budget-gate deletion, insufficient-budget dispatch, missing simulation scope, and fidelity overclaim that remain too narrow for deployed scheduler, real load, serving, simulator-adequacy, transfer, or economic claims. No increment moves a chapter support state.

The 2026-07-02 proof-depth increment adds finite intent-admission route coverage for hidden overrides, unresolved ambiguity, preservation gaps, authority gaps, re-contract triggers, and non-claim boundaries, plus finite replacement-lifecycle route coverage for identity mismatch, stale evidence, regression floors, canaries, monitor windows, rollback handles, irreversible-effect ownership, residual ownership, deprecation, retirement, and non-claim boundaries. The 2026-07-03 replacement sequence increment adds a bounded identity-under-replacement bridge over the same trace-probe result. These close the named finite-record proof-depth gaps for Human Intent and Capability Replacement, but they do not close deployed parser, authority-extraction, replacement-execution, monitor-window, regression-quality, or rollback-execution blockers.

The 2026-07-03 Resource Economics increment adds the bounded governance-tax
trade-off bridge over a deterministic synthetic fixture. It is useful for
idea-depth accounting, but remains too narrow for real verification-tax,
scheduler, route-quality, economic-optimality, or support-state claims.

No Appendix C support state changes were made.
