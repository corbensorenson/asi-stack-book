#!/usr/bin/env python3
"""Validate cumulative dependency-safe C6 proof-rationalization transactions."""

from __future__ import annotations

import copy
import hashlib
import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any

import jsonschema

from build_proof_rationalization_registry import current_theorems, normalize
from build_proof_semantic_depth_overlay import statement_key, theorem_graph, validation_index
from repository_custody import historical_bytes


ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "proofs" / "proof_semantic_rationalization_ledger.json"
SCHEMA = ROOT / "schemas" / "proof_semantic_rationalization_ledger.schema.json"
CURRENT_OVERLAY = ROOT / "proofs" / "proof_semantic_depth_overlay.json"
HISTORICAL = ROOT / "proofs" / "proof_rationalization_registry.json"
MANIFEST = ROOT / "proofs" / "proof_manifest.json"
TRIAGE = ROOT / "proofs" / "proof_triage.json"
STATUS = ROOT / "roadmap_records" / "post_v2_3_maintenance_transfer_and_publication_status.json"
ROADMAP = ROOT / "docs" / "post_v2_3_maintenance_transfer_and_publication_roadmap.md"
THEOREM_START = re.compile(r"(?m)^theorem\s+([A-Za-z_][A-Za-z0-9_']*)\b")
DECL_START = re.compile(
    r"(?m)^(?:theorem|def|abbrev|structure|inductive|class|instance|namespace|end)\b"
)
EXPECTED_ACTION_IDS = [
    "C6-R1-scalable-oversight-same-model-duplicate",
    "C6-R2-bibliography-source-evidence-projection",
    "C6-R3-bibliography-chapter-assignment-projection",
    "C6-R4-benchmark-readiness-projection",
    "C6-R5-benchmark-saturation-projection",
    "C6-R6-policy-promotion-evidence-projection",
    "C6-R7-policy-reward-proxy-projection",
    "C6-R8-policy-authority-expansion-projection",
    "C6-R9-scf-qualification-projection",
    "C6-R10-scf-identity-projection",
    "C6-R11-scf-forward-route-projection",
    "C6-R12-scf-canary-readiness-projection",
    "C6-R13-scf-qualified-readiness-projection",
    "C6-R14-scf-deprecation-notice-projection",
    "C6-R15-scf-retirement-receipt-projection",
    "C6-R16-evidence-support-requirement-projection",
    "C6-R17-evidence-terminal-negative-projection",
    "C6-R18-evidence-downgrade-negative-trigger-projection",
    "C6-R19-evidence-bundle-summary-projection",
    "C6-R20-claim-ledger-summary-projection",
    "C6-R21-accepted-transition-summary-projection",
    "C6-R22-claim-state-negative-evidence-projection",
    "C6-R23-claim-state-no-live-movement-projection",
    "C6-R24-claim-state-nonclaim-projection",
    "C6-R25-runtime-adapter-permission-projection",
    "C6-R26-runtime-adapter-approval-projection",
    "C6-R27-runtime-adapter-lease-scope-projection",
    "C6-R28-runtime-adapter-rollback-projection",
    "C6-R29-runtime-adapter-adversarial-summary-projection",
    "C6-R30-substrate-adoption-fields-projection",
    "C6-R31-substrate-non-core-projection",
    "C6-R32-substrate-qualified-evidence-projection",
    "C6-R33-substrate-axis-summary-projection",
    "C6-R34-substrate-no-promotion-summary-projection",
    "C6-R35-artifact-steward-work-contract-projection",
    "C6-R36-artifact-steward-treasury-projection",
    "C6-R37-artifact-steward-release-projection",
    "C6-R38-artifact-steward-sunset-projection",
    "C6-R39-coil-memory-alias-projection",
    "C6-R40-coil-memory-quality-projection",
    "C6-R41-cyclic-mixer-partition-projection",
    "C6-R42-cyclic-mixer-promotion-projection",
    "C6-R43-efficiency-minimum-route-projection",
    "C6-R44-efficiency-residual-projection",
    "C6-R45-failure-authority-projection",
    "C6-R46-failure-detector-summary-projection",
    "C6-R47-intent-handoff-summary-projection",
    "C6-R48-planning-scheduler-summary-projection",
    "C6-R49-planning-replan-summary-projection",
    "C6-R50-living-manifest-artifact-projection",
    "C6-R51-living-structural-sync-projection",
    "C6-R52-planforge-dispatchable-conjunction-projection",
    "C6-R53-proof-envelope-implemented-target-projection",
    "C6-R54-proof-envelope-nonoperational-routing-projection",
    "C6-R55-prototype-phase-unlock-projection",
    "C6-R56-prototype-accepted-promotion-projection",
    "C6-R57-security-secret-authorization-projection",
    "C6-R58-policy-admitted-record-projection",
    "C6-R59-policy-reward-governance-projection",
    "C6-R60-circle-receipt-boundary-projection",
    "C6-R61-circle-public-consumer-no-promotion-projection",
    "C6-R62-theseus-artifact-surface-projection",
    "C6-R63-theseus-gate-promotion-projection",
    "C6-R64-safety-promotion-step-scope-rewrite",
    "C6-R65-substrate-qualified-record-scope-rewrite",
    "C6-R66-policy-lease-summary-fixture-rebinding",
    "C6-R67-policy-reward-only-fixture-rebinding",
    "C6-R68-policy-rollback-fixture-rebinding",
    "C6-R69-efficiency-no-efficiency-claim-request-stays-idle",
    "C6-R70-efficiency-missing-task-contract-requests-contract",
    "C6-R71-efficiency-missing-quality-predicate-requests-predicate",
    "C6-R72-efficiency-missing-selected-route-requests-route-record",
    "C6-R73-efficiency-missing-candidate-set-requests-candidate-set",
    "C6-R74-efficiency-missing-lower-cost-comparisons-requests-comparisons",
    "C6-R75-efficiency-missing-cost-classes-requests-cost-ledger",
    "C6-R76-efficiency-incomplete-visible-costs-request-complete-costs",
    "C6-R77-efficiency-missing-verification-result-requests-verification",
    "C6-R78-efficiency-failed-quality-blocks-efficiency-claim",
    "C6-R79-efficiency-authority-bypass-blocks-efficiency-claim",
    "C6-R80-efficiency-missing-residuals-request-residual-record",
    "C6-R81-efficiency-missing-fallback-route-requests-fallback",
    "C6-R82-efficiency-missing-hidden-cost-audit-requests-audit",
    "C6-R83-efficiency-missing-benchmark-or-trace-requests-trace",
    "C6-R84-efficiency-missing-negative-controls-requests-controls",
    "C6-R85-efficiency-promotion-request-without-efficiency-evidence-transition-requests-transition",
    "C6-R86-efficiency-efficiency-claim-without-nonclaim-boundary-preserves-boundary",
    "C6-R87-efficiency-complete-efficiency-claim-admission-allows-claim-record",
    "C6-R88-efficiency-efficiency-route-search-probe-fixture-valid",
    "C6-R89-efficiency-efficiency-route-search-probe-rejects-invalid-savings",
    "C6-R90-efficiency-efficiency-route-search-probe-preserves-no-promotion-boundary",
    "C6-R91-evidence-no-requested-transition-allows-no-change",
    "C6-R92-evidence-missing-claim-record-rejects-evidence-transition",
    "C6-R93-evidence-missing-scope-boundary-requests-scope-boundary",
    "C6-R94-evidence-missing-support-state-effect-requests-effect-record",
    "C6-R95-evidence-mismatched-support-state-effect-blocks-transition",
    "C6-R96-evidence-upward-transition-without-review-requests-review",
    "C6-R97-evidence-source-derived-without-source-note-requests-required-evidence",
    "C6-R98-evidence-synthetic-test-backed-without-test-run-requests-required-evidence",
    "C6-R99-evidence-downward-transition-without-negative-evidence-requests-negative-evidence",
    "C6-R100-evidence-downward-transition-without-trigger-requests-downgrade-trigger",
    "C6-R101-evidence-terminal-refutation-with-wrong-effect-requests-terminal-effect",
    "C6-R102-evidence-terminal-refutation-without-negative-evidence-requests-negative-evidence",
    "C6-R103-evidence-terminal-refutation-without-changelog-requests-changelog",
    "C6-R104-evidence-transition-without-nonclaims-preserves-nonclaim-boundary",
    "C6-R105-evidence-complete-synthetic-test-backed-transition-accepts",
    "C6-R106-evidence-claim-state-transition-bridge-fixture-valid",
    "C6-R107-retire-curated-reader-blocked-candidate-fixture-routes-to-accessibility-review",
    "C6-R108-retire-circle-public-consumer-gate-fixture-accepted",
]
_residual_audit = json.loads(
    (ROOT / "proofs" / "c6_remaining_stronger_model_audit.json").read_text(encoding="utf-8")
)
EXPECTED_ACTION_IDS.extend(
    f"C6-R{sequence}-retire-theseus-repository-mirror-{record['name'].replace('_', '-')}"
    for sequence, record in enumerate(
        (
            row
            for row in _residual_audit["records"]
            if row.get("recommended_action") == "retire_repository_fixture_mirror"
        ),
        start=109,
    )
)
EXPECTED_ACTION_IDS.extend(
    f"C6-R{sequence}-retire-summary-fixture-mirror-{record['name'].replace('_', '-')}"
    for sequence, record in enumerate(
        (
            row
            for row in _residual_audit["records"]
            if row.get("recommended_action") == "retire_summary_fixture_mirror"
        ),
        start=152,
    )
)
EXPECTED_ACTION_IDS.append(
    "C6-R160-rewrite-complete-failure-record-as-inverse-route-property"
)
EXPECTED_LEVELS = {
    "P0": 46,
    "P1": 981,
    "P2": 340,
    "P3": 1230,
    "P4": 283,
    "P5": 273,
    "P6": 0,
}
EXPECTED_DISPOSITIONS = {
    "retain": 3153,
}
EXPECTED_TARGETS = {
    "lean:bibliography.plan.operational_invariant": (
        "A source-derived claim with neither a source note nor an ingested artifact "
        "fails the finite source-evidence predicate."
    ),
    "lean:bibliography.plan.failure_blocks_promotion": (
        "An accepted new-source assignment to a nonexistent chapter fails the finite "
        "assignment predicate."
    ),
    "lean:benchmarks.ratchet.operational_invariant": (
        "Every arbitrary finite ratchet run preserves instrument, dataset, harness, "
        "claim, authority, evidence-policy, support, and effect custody plus stage/outcome "
        "coherence; every accepted trace accounts for exactly one receipt per event and "
        "composes across batches; clean evidence reaches only a non-authorizing "
        "independent-review candidate."
    ),
    "lean:benchmarks.ratchet.failure_blocks_promotion": (
        "The finite ratchet lifecycle quarantines suspected contamination, preserves "
        "quarantine across arbitrary finite suffixes, routes saturated clean instruments "
        "to regression-floor status, rejects missing transfer or preserved-evidence "
        "records without state change, makes closure absorbing, and proves that an "
        "aggregate pass count cannot exactly classify modeled promotion admissibility."
    ),
    "lean:benchmarks.ratchet.fixture_bridge": (
        "An independent benchmark anti-Goodhart consumer computes two valid fixtures "
        "and five rejected controls, recompiles the exact 29-declaration Lean surface, "
        "executes clean, saturated, and contaminated witnesses, checks all seven "
        "clean-trace splits, explores 19 reachable states through 114 transitions, "
        "checks 12 quarantine suffixes, and rejects 15 lifecycle plus 11 semantic "
        "mutations; executable totals remain separate from quantified Lean semantics."
    ),
    "lean:scf.field_identity.operational_invariant": (
        "A lifecycle review with a mismatched field identity routes to explicit "
        "replacement rejection."
    ),
    "lean:scf.lifecycle.route_envelope": (
        "A structured SCF lifecycle review routes identity, evidence, lease, evaluator, "
        "authority, incident, rollback, and regression failures away from default; "
        "accepted finite lifecycle events advance and record receipts, rejected events "
        "preserve exact state, and arbitrary runs preserve exact field/evaluator/authority/"
        "regression/rollback identity and cannot assign support or external-effect authority."
    ),
    "lean:scf.lifecycle.trace_fixture_bridge": (
        "An independent SCF lifecycle consumer computes two contiguous valid traces and "
        "six rejected controls; separately, arbitrary formal runs compose exactly, retired "
        "and quarantined states absorb every suffix, and exact closed witnesses reach "
        "retirement and quarantine. Executable totals and no-promotion flags are not "
        "copied into Lean."
    ),
    "lean:evidence.support_state.operational_invariant": (
        "A reachable lifecycle freezes exact atom and proposition/obligation/predicate "
        "projections, derives non-aggregating target evidence, preserves negative "
        "evidence and non-claims, and cannot assign support, move related claims, or "
        "create external effects."
    ),
    "lean:evidence.support_state.transition_lifecycle_route": (
        "Six reachable stages preserve three claim projections and route state-specific "
        "evidence, adverse-transition, review, decision, handoff, replay, substitution, "
        "and authority failures to explicit outcomes; an independent consumer reaches "
        "every declared route."
    ),
    "lean:substrates.search.operational_invariant": (
        "A substrate adoption record missing a baseline reference, measured target, "
        "or falsification criterion fails the finite adoption-fields predicate."
    ),
    "lean:substrates.search.failure_blocks_promotion": (
        "A substrate record marked qualified without passing evidence fails the finite "
        "core-adoption predicate."
    ),
    "lean:substrates.search.adoption_trace_bridge": (
        "A reachable formal substrate-adoption classifier derives four accepted "
        "non-promoting states and eight exact rejecting controls from concrete trace "
        "inputs; consumer permission is reserved to measured-positive routes, while "
        "failed controls, theorem spillover, missing fallback, support promotion, and "
        "incomplete boundaries reject."
    ),
    "lean:artifact_stewards.work_contract.operational_invariant": (
        "A reachable steward dispatch model derives contract repair, refusal, or "
        "approval when objective, authority, tool, verification, budget, rollback, "
        "or non-claim boundaries are missing; arbitrary-length runs reach dispatch "
        "readiness only from a complete modeled contract."
    ),
    "lean:artifact_stewards.treasury_boundary.failure_blocks_promotion": (
        "A finite steward lifecycle decision with requested treasury spend outside "
        "policy routes to approval."
    ),
    "lean:artifact_stewards.release_gate.operational_invariant": (
        "A reachable steward release model derives repair, refusal, or approval when "
        "artifact, test, evidence, changelog, residual, approval, no-promotion, or "
        "non-claim records are missing; arbitrary-length runs reach external-review "
        "readiness only from a complete modeled packet."
    ),
    "lean:artifact_stewards.sunset_review.failure_blocks_promotion": (
        "A finite steward lifecycle decision with sunset criteria met and no open "
        "review routes to sunset review."
    ),
    "lean:coil_memory.alias_boundary.operational_invariant": (
        "A reused cyclic slot with missing residue or winding and no visible alias "
        "residual fails the finite alias-boundary predicate."
    ),
    "lean:coil_attention.coverage_not_quality.failure_blocks_promotion": (
        "A retrieval-quality record that promotes from sparse coverage and freshness "
        "while semantic-quality evidence is absent fails the finite quality-promotion "
        "predicate."
    ),
    "lean:cyclic_mixers.structural_not_quality.operational_invariant": (
        "A cyclic mixer review missing any structural, quality, runtime, memory, or "
        "parameter partition fails the finite structural-claim predicate."
    ),
    "lean:cyclic_mixers.baseline_required.failure_blocks_promotion": (
        "A promoted cyclic substrate missing baseline references or tradeoff metrics "
        "fails the finite promotion predicate."
    ),
    "lean:efficiency.minimum_viable.operational_invariant": (
        "The executable finite selector returns only a listed eligible route whose complete "
        "seven-class modeled total is no greater than every eligible candidate; cheaper "
        "unauthorized and failed-quality routes cannot displace the bounded minimum."
    ),
    "lean:efficiency.minimum_viable.failure_blocks_promotion": (
        "A promoted result with open obligations and no residual record causes the "
        "finite residual-promotion predicate to fail."
    ),
    "lean:efficiency.claim_admission_lifecycle_route": (
        "A reachable nine-stage route-economy lifecycle requires scoped request "
        "identities, complete resource and hidden-cost accounting, protected capacity, "
        "fallback, actual spend, useful-outcome and resource-bill separation, "
        "verification, residual and recovery records, reconciliation, evidence "
        "transition, and closure without support or external-effect authority."
    ),
    "lean:efficiency.route_search.probe_fixture_bridge": (
        "Python and Lean agree on the selected position and modeled cost "
        "for both valid lists. The two valid traces contain eight candidate rows "
        "and the six rejected controls contain seven. The separate lifecycle "
        "covers cost, verification, fallback, residuals and reconciliation "
        "without granting authority. Neither check measures efficiency or "
        "establishes search completeness."
    ),
    "lean:failure.invariant_violation.failure_blocks_promotion": (
        "A finite incident whose authority exceeds its ceiling routes to explicit "
        "authority review."
    ),
    "lean:failure.taxonomy.detector_probe_bridge": (
        "An independent finite incident consumer validates authority-creep and "
        "Goodhart/evaluator-drift fixtures and rejecting controls, while the retained "
        "Lean failure-record route family covers required-field repair, escalation, "
        "quarantine, residual, learning, normalization, evidence-transition, non-claim, "
        "and closure branches."
    ),
    "lean:intent_execution.handoff_trace.probe_fixture_bridge": (
        "An independent finite handoff consumer validates accepted and missing-approval "
        "traces plus rejecting controls, while the retained Lean dispatch route family "
        "covers contract, objective, authority, override, approval, artifact, "
        "verification, residual, and ready branches."
    ),
    "lean:planning.scheduler_state.probe_fixture_bridge": (
        "An independent finite scheduler-state consumer validates scheduler and "
        "local-repair traces, actual-edge PlanForge graph decisions and transports, "
        "and rejecting controls; graph-bound admission requires both lifecycle "
        "admissibility and an exact verified graph artifact before applying the "
        "planning transition."
    ),
    "lean:planning.runtime_replan.delta_audit_bridge": (
        "An independent finite runtime-replan consumer validates local-repair and "
        "blocked-authority traces plus rejecting controls, while the retained Lean delta "
        "route family rejects authority widening, stop erasure, and blocked-authority "
        "dispatch and accepts a complete bounded audit."
    ),
    "lean:living_book.methodology.operational_invariant": (
        "A finite manifest review with a present chapter but missing outline targets "
        "or claim placeholders is rejected."
    ),
    "lean:living_book.methodology.failure_blocks_promotion": (
        "A finite structural update marked valid while either the scaffold or proof "
        "manifest is unsynchronized is rejected."
    ),
    "lean:planforge.dag.operational_invariant": (
        "An executable finite plan graph verifies node bounds and strict topological "
        "order over its actual edge list; every dependency path strictly increases and "
        "therefore cannot cycle. A five-field summary has a valid/invalid admission "
        "collision that no exact summary-only classifier can recover, while the complete "
        "edge-carrying transport round-trips, is injective, and preserves admission."
    ),
    "lean:proofs.envelope.operational_invariant": (
        "An exact formal-artifact authority lease preserves target, proposition, verifier, "
        "consumer, implementation, environment, expiry, support, and effect custody over "
        "arbitrary runs; artifact versions increase only on explicit change; a ten-event "
        "witness invalidates, re-verifies, rebinds, reissues, and revokes."
    ),
    "lean:proofs.envelope.failure_blocks_promotion": (
        "Lease issuance rejects mismatched identity, missing artifact, adequacy, consumer, "
        "limitation, or non-claim boundaries, expiry, support promotion, or external-effect "
        "authority; rejected events are noninterfering, revoked states absorb suffixes, "
        "thin summaries cannot recover boundary-sensitive issue decisions, and complete "
        "transport preserves steps."
    ),
    "lean:roadmap.phases.operational_invariant": (
        "Strict finite dependency order and a dependency-aware execution lifecycle "
        "preserve exact phase, plan, dependency, artifact, authority, and gate custody "
        "across arbitrary runs; only a complete non-promoting trace reaches integration."
    ),
    "lean:roadmap.phases.failure_blocks_promotion": (
        "Missing dependency completion, rollback, evaluator, acceptance, debt-retirement, "
        "evidence-transition, or non-claim gates reject without state change; integration, "
        "evidence review, and rollback are terminal under arbitrary finite suffixes."
    ),
    "lean:security.scif.operational_invariant": (
        "The finite authority-use route denies secret substitution when the execution "
        "boundary is unauthorized or lacks substitution permission."
    ),
    "lean:circle_contracts.receipt_requires_boundary.operational_invariant": (
        "A finite proof-contract receipt missing theorem references, deterministic "
        "fields, or an explicit non-claim boundary is rejected from downstream use."
    ),
    "lean:theseus.reference.report_contract.operational_invariant": (
        "A finite implementation-reference claim that lacks both a report and a "
        "config-or-tool reference, or relies on dashboard prose alone, is rejected."
    ),
}
PLANNED_TARGETS = set()
EXPECTED_RELATIONS = {
    "retire_exact_same_model_duplicate": "exact_same_model_normalized_statement",
    "retire_projection_after_counterexample_consumer_migration": (
        "premise_restatement_replaced_by_derived_counterexample_gate"
    ),
    "retire_projection_after_decision_model_consumer_migration": (
        "premise_restatement_replaced_by_derived_decision_gate"
    ),
    "retire_projection_after_public_target_narrowing": (
        "premise_restatement_retired_after_target_scope_reduction"
    ),
    "retire_unconsumed_projection": (
        "premise_restatement_removed_without_public_target_change"
    ),
    "retire_projection_after_validator_route_family_rebinding": (
        "summary_projection_replaced_by_route_family_validation"
    ),
    "rewrite_scope_language": "statement_preserved_under_precise_theorem_name",
    "retire_legacy_fixture_theorem_after_reachable_refinement_rebinding": (
        "legacy_fixture_statement_replaced_by_reachable_refinement_and_independent_consumer"
    ),
    "retire_redundant_authored_fixture_witness": (
        "fixture_witness_subsumed_or_rebound_to_quantified_results_and_independent_consumer"
    ),
    "retire_repository_import_fixture_mirror": (
        "copied_repository_summary_rebound_to_executable_validator_and_immutable_result"
    ),
    "retire_summary_fixture_mirror": (
        "summary_fixture_mirror_retired_keep_executable_and_route_evidence_separate"
    ),
    "rewrite_as_inverse_route_property": (
        "authored_fixture_witness_replaced_by_quantified_inverse_route_property"
    ),
}
EXPECTED_MIGRATION_COUNTS = {
    action_id: (
        6
        if action_id == "C6-R91-evidence-no-requested-transition-allows-no-change"
        else (
            1
            if action_id.startswith("C6-R") and "-retire-theseus-repository-mirror-" in action_id
            else int(action_id in {
        "C6-R2-bibliography-source-evidence-projection",
        "C6-R3-bibliography-chapter-assignment-projection",
        "C6-R4-benchmark-readiness-projection",
        "C6-R5-benchmark-saturation-projection",
        "C6-R9-scf-qualification-projection",
        "C6-R10-scf-identity-projection",
        "C6-R16-evidence-support-requirement-projection",
        "C6-R19-evidence-bundle-summary-projection",
        "C6-R20-claim-ledger-summary-projection",
        "C6-R21-accepted-transition-summary-projection",
        "C6-R22-claim-state-negative-evidence-projection",
        "C6-R30-substrate-adoption-fields-projection",
        "C6-R31-substrate-non-core-projection",
        "C6-R33-substrate-axis-summary-projection",
        "C6-R35-artifact-steward-work-contract-projection",
        "C6-R36-artifact-steward-treasury-projection",
        "C6-R37-artifact-steward-release-projection",
        "C6-R38-artifact-steward-sunset-projection",
        "C6-R39-coil-memory-alias-projection",
        "C6-R40-coil-memory-quality-projection",
        "C6-R41-cyclic-mixer-partition-projection",
        "C6-R42-cyclic-mixer-promotion-projection",
        "C6-R43-efficiency-minimum-route-projection",
        "C6-R44-efficiency-residual-projection",
        "C6-R45-failure-authority-projection",
        "C6-R46-failure-detector-summary-projection",
        "C6-R47-intent-handoff-summary-projection",
        "C6-R48-planning-scheduler-summary-projection",
        "C6-R49-planning-replan-summary-projection",
        "C6-R50-living-manifest-artifact-projection",
        "C6-R51-living-structural-sync-projection",
        "C6-R52-planforge-dispatchable-conjunction-projection",
        "C6-R53-proof-envelope-implemented-target-projection",
        "C6-R54-proof-envelope-nonoperational-routing-projection",
        "C6-R55-prototype-phase-unlock-projection",
        "C6-R56-prototype-accepted-promotion-projection",
        "C6-R57-security-secret-authorization-projection",
        "C6-R60-circle-receipt-boundary-projection",
        "C6-R62-theseus-artifact-surface-projection",
        "C6-R69-efficiency-no-efficiency-claim-request-stays-idle",
        "C6-R88-efficiency-efficiency-route-search-probe-fixture-valid",
            })
        )
    )
    for action_id in EXPECTED_ACTION_IDS
}
for action_id in {
    "C6-R152-retire-summary-fixture-mirror-benchmark-antigoodhart-fixture-bridge-has-expected-controls",
    "C6-R155-retire-summary-fixture-mirror-human-oversight-degradation-fixture-bridge",
    "C6-R157-retire-summary-fixture-mirror-scf-lifecycle-trace-probe-fixture-valid",
    "C6-R160-rewrite-complete-failure-record-as-inverse-route-property",
}:
    EXPECTED_MIGRATION_COUNTS[action_id] = 1


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def theorem_blocks(text: str) -> dict[str, dict[str, str]]:
    declarations = list(DECL_START.finditer(text))
    rows: dict[str, dict[str, str]] = {}
    for match in THEOREM_START.finditer(text):
        end = next(
            (candidate.start() for candidate in declarations if candidate.start() > match.start()),
            len(text),
        )
        block = text[match.start():end]
        signature = normalize(block.split(":= by", 1)[0])
        rows[match.group(1)] = {
            "block": block,
            "signature": signature,
            "statement_sha256": sha256_bytes(statement_key(signature).encode("utf-8")),
        }
    return rows


def schema_errors(ledger: dict[str, Any]) -> list[str]:
    try:
        jsonschema.Draft202012Validator(load(SCHEMA)).validate(ledger)
    except jsonschema.ValidationError as exc:
        return [f"schema: {exc.message}"]
    return []


def validation_errors(ledger: dict[str, Any], *, check_files: bool = True, git_show=historical_bytes) -> list[str]:
    out = schema_errors(ledger)
    if out or not check_files:
        return out

    baseline = ledger["classification_baseline"]
    actions = ledger["actions"]
    if [row["action_id"] for row in actions] != EXPECTED_ACTION_IDS:
        out.append("action sequence or identity drifted")
    if [row["sequence"] for row in actions] != list(range(1, 161)):
        out.append("action sequence numbers drifted")

    try:
        baseline_overlay_bytes = git_show(baseline["commit"], baseline["overlay_path"])
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        return out + [f"immutable classification baseline cannot be read: {exc}"]
    if sha256_bytes(baseline_overlay_bytes) != baseline["overlay_sha256"]:
        out.append("classification-baseline overlay digest drifted")
    baseline_overlay = json.loads(baseline_overlay_bytes)
    baseline_rows = {
        row["theorem_id"]: row for row in baseline_overlay.get("records", [])
    }
    if len(baseline_rows) != baseline["live_theorem_count"]:
        out.append("classification-baseline theorem denominator drifted")
    if sum(row.get("disposition") != "retain" for row in baseline_rows.values()) != baseline[
        "rewrite_or_retire_count"
    ]:
        out.append("classification-baseline action denominator drifted")

    module_cache: dict[str, dict[str, dict[str, str]]] = {}
    module_bytes_cache: dict[str, bytes] = {}
    for action in actions:
        if action["semantic_relation"] != EXPECTED_RELATIONS[action["action"]]:
            out.append(f"{action['action_id']}: action and semantic relation disagree")
        module = action["module_path"]
        retired_id = action["retired_theorem_id"]
        replacement_id = action["replacement_theorem_id"]
        if retired_id.split("::", 1)[0] != module:
            out.append(f"{action['action_id']}: participants are not bound to one module")
            continue
        if replacement_id is not None and replacement_id.split("::", 1)[0] != module:
            out.append(f"{action['action_id']}: participants are not bound to one module")
            continue
        if module not in module_cache:
            try:
                module_bytes_cache[module] = git_show(baseline["commit"], module)
            except (ValueError, OSError, subprocess.SubprocessError) as exc:
                out.append(f"{action['action_id']}: baseline module cannot be read: {exc}")
                continue
            module_cache[module] = theorem_blocks(module_bytes_cache[module].decode("utf-8"))
        if sha256_bytes(module_bytes_cache[module]) != action["baseline_module_sha256"]:
            out.append(f"{action['action_id']}: baseline module digest drifted")
        retired_name = retired_id.split("::", 1)[1]
        retired_block = module_cache[module].get(retired_name)
        if action["action"] in {
            "rewrite_scope_language",
            "rewrite_as_inverse_route_property",
        } and replacement_id is not None:
            current_module_blocks = theorem_blocks(
                (ROOT / module).read_text(encoding="utf-8")
            )
            replacement_block = current_module_blocks.get(
                replacement_id.split("::", 1)[1]
            )
        else:
            replacement_block = (
                module_cache[module].get(replacement_id.split("::", 1)[1])
                if replacement_id is not None
                else None
            )
        if retired_block is None or (
            replacement_id is not None and replacement_block is None
        ):
            out.append(f"{action['action_id']}: baseline theorem block is missing")
            continue
        if sha256_bytes(retired_block["block"].encode("utf-8")) != action["retired_block_sha256"]:
            out.append(f"{action['action_id']}: retired block digest drifted")
        if retired_block["statement_sha256"] != action["retired_statement_sha256"]:
            out.append(f"{action['action_id']}: retired statement digest drifted")
        if replacement_id is None:
            if (
                action["replacement_block_sha256"] is not None
                or action["replacement_statement_sha256"] is not None
            ):
                out.append(f"{action['action_id']}: null replacement carries replacement digests")
        else:
            if sha256_bytes(replacement_block["block"].encode("utf-8")) != action[
                "replacement_block_sha256"
            ]:
                out.append(f"{action['action_id']}: replacement block digest drifted")
            if replacement_block["statement_sha256"] != action["replacement_statement_sha256"]:
                out.append(f"{action['action_id']}: replacement statement digest drifted")

        retired_row = baseline_rows.get(retired_id)
        replacement_row = (
            baseline_rows.get(replacement_id)
            if replacement_id is not None
            and action["action"] not in {
                "rewrite_scope_language",
                "rewrite_as_inverse_route_property",
            }
            else None
        )
        if retired_row is None or (
            replacement_id is not None
            and action["action"] not in {
                "rewrite_scope_language",
                "rewrite_as_inverse_route_property",
            }
            and replacement_row is None
        ):
            out.append(f"{action['action_id']}: classification baseline lacks a participant")
            continue
        if action["action"] == "retire_exact_same_model_duplicate":
            expected_disposition = "retire_duplicate"
        elif action["action"] == "rewrite_scope_language":
            expected_disposition = "rewrite_scope_language"
        elif action["action"] in {
            "retire_legacy_fixture_theorem_after_reachable_refinement_rebinding",
            "retire_redundant_authored_fixture_witness",
            "retire_repository_import_fixture_mirror",
            "retire_summary_fixture_mirror",
            "rewrite_as_inverse_route_property",
        }:
            expected_disposition = "rewrite_with_stronger_model"
        else:
            expected_disposition = "retire_narrow_projection"
        if retired_row.get("disposition") != expected_disposition:
            out.append(f"{action['action_id']}: baseline retirement disposition drifted")
        if replacement_row is not None and replacement_row.get("disposition") != "retain":
            out.append(f"{action['action_id']}: replacement was not retained at baseline")
        if action["dependency_check"]["retired_theorem_dependency_refs"] != retired_row.get(
            "theorem_dependency_refs"
        ):
            out.append(f"{action['action_id']}: baseline dependency custody drifted")
        if retired_row.get("theorem_dependency_refs") != []:
            out.append(f"{action['action_id']}: retired theorem had theorem dependencies")
        if action["dependency_check"]["retired_theorem_consumer_refs"] != retired_row.get(
            "theorem_consumer_refs"
        ):
            out.append(f"{action['action_id']}: baseline consumer custody drifted")

        if len(action["target_migrations"]) != EXPECTED_MIGRATION_COUNTS[action["action_id"]]:
            out.append(f"{action['action_id']}: target migration count drifted")

        if action["action"] == "retire_exact_same_model_duplicate":
            if statement_key(retired_block["signature"]) != statement_key(
                replacement_block["signature"]
            ):
                out.append(f"{action['action_id']}: exact duplicate statements differ")
        elif action["action"] == "retire_projection_after_counterexample_consumer_migration":
            if "exact " not in retired_block["block"]:
                out.append(f"{action['action_id']}: retired theorem is not the audited projection")
            if (
                not any(token in replacement_block["block"] for token in ("have ", "cases ", "rcases "))
                or not any(token in replacement_block["block"] for token in ("rw [", "exact "))
            ):
                out.append(f"{action['action_id']}: replacement lacks derived counterexample steps")
        elif action["action"] == "retire_projection_after_decision_model_consumer_migration":
            if "exact " not in retired_block["block"]:
                out.append(f"{action['action_id']}: retired theorem is not the audited projection")
            ratchet_derivation = (
                "unfold RatchetDecisionAccepted" in replacement_block["block"]
                and "rw [" in replacement_block["block"]
            )
            steward_route_derivation = (
                "unfold StewardLifecycleRouteFor" in replacement_block["block"]
                and "simp [" in replacement_block["block"]
            )
            failure_route_derivation = (
                "unfold FailureIncidentRouteFor" in replacement_block["block"]
                and "simp [" in replacement_block["block"]
            )
            if not (
                ratchet_derivation
                or steward_route_derivation
                or failure_route_derivation
            ):
                out.append(f"{action['action_id']}: replacement lacks decision-model derivation")
        elif action["action"] in {
            "retire_projection_after_public_target_narrowing",
            "retire_unconsumed_projection",
            "retire_projection_after_validator_route_family_rebinding",
        }:
            if replacement_id is not None or replacement_block is not None:
                out.append(f"{action['action_id']}: null-replacement retirement invented a replacement")
            if (
                "exact " not in retired_block["block"]
                and "rcases valid with" not in retired_block["block"]
            ):
                out.append(f"{action['action_id']}: retired theorem is not a direct projection")
        elif action["action"] == "rewrite_scope_language":
            if replacement_id is None or replacement_block is None:
                out.append(f"{action['action_id']}: scope rewrite lacks a replacement")
            elif statement_key(retired_block["signature"]) != statement_key(
                replacement_block["signature"]
            ):
                out.append(f"{action['action_id']}: scope rewrite changed the proposition")
        elif action["action"] == "retire_legacy_fixture_theorem_after_reachable_refinement_rebinding":
            if replacement_id is not None or replacement_block is not None:
                out.append(f"{action['action_id']}: legacy fixture retirement invented a same-model replacement")
            expected_refinement_validator = (
                "scripts/validate_resource_economics_refinement.py"
                if module == "lean/AsiStackProofs/Efficiency.lean"
                else (
                    "scripts/validate_evidence_transition_refinement.py"
                    if module == "lean/AsiStackProofs/EvidenceStates.lean"
                    else "scripts/validate_policy_optimization_refinement.py"
                )
            )
            if expected_refinement_validator not in action["validation_refs"]:
                out.append(f"{action['action_id']}: reachable refinement validator is not bound")
        elif action["action"] == "retire_redundant_authored_fixture_witness":
            if replacement_id is not None or replacement_block is not None:
                out.append(
                    f"{action['action_id']}: redundant fixture retirement invented a replacement theorem"
                )
            if not any(
                ref.startswith("scripts/") and ref.endswith(".py")
                for ref in action["validation_refs"]
            ):
                out.append(
                    f"{action['action_id']}: independent executable consumer is not bound"
                )
        elif action["action"] == "retire_repository_import_fixture_mirror":
            if replacement_id is not None or replacement_block is not None:
                out.append(
                    f"{action['action_id']}: repository mirror retirement invented a replacement theorem"
                )
            if not any(
                ref.startswith("scripts/validate_theseus_") and ref.endswith(".py")
                for ref in action["validation_refs"]
            ):
                out.append(
                    f"{action['action_id']}: Project Theseus executable validator is not bound"
                )
        elif action["action"] == "retire_summary_fixture_mirror":
            if replacement_id is not None or replacement_block is not None:
                out.append(
                    f"{action['action_id']}: summary mirror retirement invented a replacement theorem"
                )
            if not any(
                ref.startswith("scripts/validate_") and ref.endswith(".py")
                for ref in action["validation_refs"]
                if ref != "scripts/validate_proof_semantic_rationalization_ledger.py"
            ):
                out.append(
                    f"{action['action_id']}: independent executable validator is not bound"
                )
        elif action["action"] == "rewrite_as_inverse_route_property":
            if replacement_id is None or replacement_block is None:
                out.append(f"{action['action_id']}: inverse route rewrite lacks replacement")
            elif (
                "FailureRecurrenceRouteFor review" not in replacement_block["signature"]
                or "closeFailureRecord" not in replacement_block["signature"]
                or "nonClaimBoundaryRecorded = true" not in replacement_block["signature"]
                or "by_cases" not in replacement_block["block"]
            ):
                out.append(
                    f"{action['action_id']}: replacement is not the quantified close-route inverse"
                )
        else:
            out.append(f"{action['action_id']}: unsupported action kind")

    current_rows = current_theorems()
    current_ids = {row["theorem_id"] for row in current_rows}
    _, current_consumers = theorem_graph(current_rows)
    for action in actions:
        if action["retired_theorem_id"] in current_ids:
            out.append(f"{action['action_id']}: retired theorem remains live")
        if (
            action["replacement_theorem_id"] is not None
            and action["replacement_theorem_id"] not in current_ids
        ):
            out.append(f"{action['action_id']}: replacement theorem is not live")
        if current_consumers.get(action["retired_theorem_id"], []):
            out.append(f"{action['action_id']}: retired theorem has a current Lean consumer")

    overlay = load(CURRENT_OVERLAY)
    summary = overlay.get("summary", {})
    if summary.get("current_theorem_count") != 3153:
        out.append("current theorem denominator drifted")
    if summary.get("semantic_level_counts") != EXPECTED_LEVELS:
        out.append("current semantic-level counts drifted")
    if summary.get("disposition_counts") != EXPECTED_DISPOSITIONS:
        out.append("current disposition counts drifted")
    if sum(value for key, value in EXPECTED_DISPOSITIONS.items() if key != "retain") != 0:
        out.append("expected remaining-action denominator is internally inconsistent")
    if ledger["summary"]["remaining_action_counts"] != {
        "retire_without_replacement": 0,
        "rewrite_as_inverse_route_property": 0,
    }:
        out.append("ledger remaining-action family counts drifted")
    if summary.get("duplicate_group_count") != 0:
        out.append("same-model exact duplicate group remains")
    meta_validator_ref = "scripts/validate_proof_semantic_rationalization_ledger.py"
    binding_index = validation_index()
    for module in {action["module_path"] for action in actions}:
        if meta_validator_ref in binding_index.get(module, {}).get("validator_refs", []):
            out.append(f"{module}: proof-custody meta-audit inflated implementation binding")

    bibliography_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/BibliographyPlan.lean"
    ]
    if len(bibliography_rows) != 2:
        out.append("BibliographyPlan must retain exactly the two derived counterexample theorems")
    if any(row.get("depth_class") != "derived_or_decomposed" for row in bibliography_rows):
        out.append("BibliographyPlan retained a direct projection")

    benchmark_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/BenchmarkRatchets.lean"
    ]
    if len(benchmark_rows) != 29:
        out.append("BenchmarkRatchets must retain exactly twenty-nine decision, lifecycle, and information-loss declarations")
    if any(row.get("depth_class") == "direct_or_projection" for row in benchmark_rows):
        out.append("BenchmarkRatchets retained a direct projection")

    policy_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/PolicyOptimization.lean"
    ]
    if len(policy_rows) != 11:
        out.append("PolicyOptimization must retain exactly eleven declarations")
    retired_policy_names = {
        "promoted_policy_update_records_holdouts_probes_regressions_and_rollback",
        "reward_proxy_promotion_requires_target_evaluation",
        "authority_expanding_policy_update_requires_approval_and_rollback",
        "policy_update_lease_probe_fixture_valid",
        "policy_update_lease_probe_rejects_reward_only_proxy",
        "policy_update_lease_probe_preserves_rollback_boundary",
    }
    if retired_policy_names & {row["name"] for row in policy_rows}:
        out.append("PolicyOptimization retained an executed narrow projection")

    scf_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/StableCapabilityFields.lean"
    ]
    if len(scf_rows) != 26:
        out.append("StableCapabilityFields must retain exactly twenty-six declarations")
    retired_scf_names = {
        "replacement_requires_field_qualification",
        "allowed_transition_preserves_field_identity",
        "allowed_transition_must_be_forward_or_quarantine",
        "canary_transition_requires_evidence_and_rollback",
        "qualified_transition_requires_evidence_and_regression_floor",
        "deprecated_transition_requires_notice",
        "retirement_transition_requires_receipt",
        "scf_lifecycle_trace_probe_fixture_valid",
        "scf_lifecycle_trace_probe_preserves_no_promotion_boundary",
        "scf_lifecycle_trace_probe_rejects_unsafe_transitions",
    }
    if retired_scf_names & {row["name"] for row in scf_rows}:
        out.append("StableCapabilityFields retained an executed narrow projection")

    evidence_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/EvidenceStates.lean"
    ]
    if len(evidence_rows) != 6:
        out.append("EvidenceStates must retain exactly six foundational declarations")
    retired_evidence_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/EvidenceStates.lean"
    }
    if retired_evidence_names & {row["name"] for row in evidence_rows}:
        out.append("EvidenceStates retained an executed premise or summary projection")

    runtime_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/RuntimeAdapters.lean"
    ]
    retired_runtime_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/RuntimeAdapters.lean"
    }
    if retired_runtime_names & {row["name"] for row in runtime_rows}:
        out.append("RuntimeAdapters retained an executed premise or summary projection")

    substrate_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/SearchSubstrates.lean"
    ]
    retired_substrate_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/SearchSubstrates.lean"
    }
    if len(substrate_rows) != 19:
        out.append("SearchSubstrates must retain exactly nineteen declarations")
    if retired_substrate_names & {row["name"] for row in substrate_rows}:
        out.append("SearchSubstrates retained an executed premise or summary projection")
    substrate_names = {row["name"] for row in substrate_rows}
    if "unproven_qualified_substrate_rejected" in substrate_names:
        out.append("SearchSubstrates retained the misleading pre-rewrite theorem name")
    if "unproven_qualified_record_contradicts_noncore_invariant" not in substrate_names:
        out.append("SearchSubstrates precise qualified-record theorem is missing")
    required_substrate_routes = {
        "consumer_permission_routes_are_exact",
        "rejection_routes_never_permit_a_consumer",
        "valid_exploratory_registration_route_derived",
        "valid_structural_only_receipt_route_derived",
        "valid_consumer_axis_blocked_route_derived",
        "valid_negative_control_retirement_route_derived",
        "invalid_missing_baseline_route_rejected",
        "invalid_missing_falsification_route_rejected",
        "invalid_theorem_spillover_route_rejected",
        "invalid_unmeasured_axis_route_rejected",
        "invalid_failed_negative_control_promotion_route_rejected",
        "invalid_missing_fallback_route_rejected",
        "invalid_support_promotion_route_rejected",
        "invalid_missing_non_claim_boundary_route_rejected",
    }
    if not required_substrate_routes <= substrate_names:
        out.append("SearchSubstrates reachable classifier route family is incomplete")

    safety_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/SafetyCriticalLifecycle.lean"
    ]
    safety_names = {row["name"] for row in safety_rows}
    if len(safety_rows) != 21:
        out.append("SafetyCriticalLifecycle must retain exactly twenty-one declarations")
    if "successful_support_promotion_was_ready" in safety_names:
        out.append("SafetyCriticalLifecycle retained the misleading pre-rewrite theorem name")
    if "accepted_promote_support_step_requires_model_promotion_ready" not in safety_names:
        out.append("SafetyCriticalLifecycle precise transition theorem is missing")

    steward_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/ArtifactStewardAgents.lean"
    ]
    retired_steward_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/ArtifactStewardAgents.lean"
    }
    if len(steward_rows) != 37:
        out.append("ArtifactStewardAgents must expose exactly thirty-seven declarations")
    if retired_steward_names & {row["name"] for row in steward_rows}:
        out.append("ArtifactStewardAgents retained an executed premise projection")
    required_steward_names = {
        "dispatch_ready_requires_complete_work_contract",
        "steward_dispatch_step_preserves_contract_safety",
        "steward_dispatch_run_ready_requires_complete_contract",
        "complete_work_contract_reaches_dispatch_ready",
        "release_review_ready_requires_complete_packet",
        "steward_release_step_preserves_packet_safety",
        "steward_release_run_ready_requires_complete_packet",
        "complete_release_packet_reaches_external_review_ready",
    }
    missing_steward_names = required_steward_names - {row["name"] for row in steward_rows}
    if missing_steward_names:
        out.append(
            "ArtifactStewardAgents missing reachable readiness invariants: "
            + ", ".join(sorted(missing_steward_names))
        )
    steward_source = (ROOT / "lean/AsiStackProofs/ArtifactStewardAgents.lean").read_text(
        encoding="utf-8"
    )
    for removed_model_name in [
        "StewardWorkContractReview",
        "DispatchedContractHasRequiredBoundary",
        "StewardProtectedActionReview",
        "MissingApprovalBlocksProtectedAction",
        "StewardReleaseGateReview",
        "PublishedReleaseRequiresEvidenceGate",
        "StewardSunsetReview",
        "SunsetCriteriaBlocksOrdinaryWork",
    ]:
        if removed_model_name in steward_source:
            out.append(f"ArtifactStewardAgents retained dead projection model {removed_model_name}")

    coil_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/CoilAttentionMemory.lean"
    ]
    retired_coil_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/CoilAttentionMemory.lean"
    }
    required_coil_names = {
        "reused_cyclic_slot_without_winding_or_residual_rejected",
        "structure_only_retrieval_quality_promotion_rejected",
        "recurrence_without_budget_exit_or_fallback_rejected",
        "stale_read_admitted_as_fresh_without_residual_rejected",
        "residue_collision_addresses_are_distinct",
        "residue_only_projection_collides",
        "residue_only_projection_is_not_injective",
        "no_residue_only_decoder_recovers_every_cyclic_address",
        "complete_address_encoding_round_trips",
        "complete_address_encoding_is_injective",
        "memory_lifecycle_rejected_event_is_noninterfering",
        "memory_lifecycle_step_preserves_identity_and_authority",
        "memory_lifecycle_step_preserves_custody",
        "memory_custody_transitive",
        "run_memory_lifecycle_preserves_custody",
        "memory_lifecycle_step_preserves_invariant",
        "run_memory_lifecycle_preserves_invariant",
        "memory_lifecycle_step_recurrence_monotone",
        "run_memory_lifecycle_recurrence_monotone",
        "memory_lifecycle_step_preserves_stage_coherence",
        "run_memory_lifecycle_preserves_stage_coherence",
        "stale_path_containment_survives_one_step",
        "stale_path_containment_survives_arbitrary_suffix",
        "stale_path_excludes_fresh_consumption",
        "stale_detection_excludes_fresh_consumption_after_any_suffix",
        "closed_memory_lifecycle_step_is_absorbing",
        "closed_memory_lifecycle_suffix_is_absorbing",
        "run_memory_lifecycle_append",
        "same_residue_different_winding_is_not_fresh",
        "stale_classification_blocks_fresh_consumption",
        "recurrence_at_budget_is_rejected_noninterferingly",
        "fresh_trace_reaches_bounded_recurrence_closure",
        "third_recurrence_step_is_rejected_without_state_change",
        "stale_alias_trace_uses_fallback_and_closes",
    }
    coil_names = {row["name"] for row in coil_rows}
    if len(coil_rows) != 34 or coil_names != required_coil_names:
        out.append("CoilAttentionMemory must retain the exact 34-declaration negative-case and lifecycle surface")
    if retired_coil_names & {row["name"] for row in coil_rows}:
        out.append("CoilAttentionMemory retained an executed premise projection")

    cyclic_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/CyclicMixers.lean"
    ]
    retired_cyclic_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/CyclicMixers.lean"
    }
    required_cyclic_names = {
        "cyclic_mixer_claim_missing_claim_partition_rejected",
        "cyclic_substrate_promotion_without_baselines_or_tradeoffs_rejected",
        "cyclic_alias_diagnostic_without_winding_or_visible_residual_rejected",
        "cyclic_adoption_without_complete_tradeoff_packet_rejected",
        "hardware_mismatch_without_refusal_path_rejected",
        "cyclic_candidate_rejected_event_is_noninterfering",
        "cyclic_candidate_step_preserves_custody",
        "cyclic_candidate_custody_transitive",
        "run_cyclic_candidate_preserves_custody",
        "cyclic_candidate_step_preserves_invariant",
        "run_cyclic_candidate_preserves_invariant",
        "run_cyclic_candidate_append",
        "reference_cyclic_candidate_reaches_canary_eligibility",
        "reference_cyclic_candidate_preserves_zero_authority",
        "reference_regression_retires_through_fallback",
        "missing_baseline_matrix_rejects_without_state_change",
        "incomplete_tradeoff_partition_rejects_without_state_change",
        "hardware_mismatch_without_refusal_rejects_without_state_change",
        "canary_admission_without_fallback_rejects_without_state_change",
        "retired_candidate_is_absorbing_one_step",
        "retired_candidate_is_absorbing_for_any_suffix",
        "structural_summary_collides_across_canary_eligibility",
        "no_structural_summary_classifier_recovers_canary_eligibility",
    }
    if len(cyclic_rows) != 23 or {row["name"] for row in cyclic_rows} != required_cyclic_names:
        out.append("CyclicMixers must retain the exact 23-declaration negative-case and canary-lifecycle surface")
    if retired_cyclic_names & {row["name"] for row in cyclic_rows}:
        out.append("CyclicMixers retained an executed premise projection")

    efficiency_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/Efficiency.lean"
    ]
    retired_efficiency_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/Efficiency.lean"
    }
    efficiency_level_counts = Counter(
        row.get("semantic_level")
        for row in overlay.get("records", [])
        if row.get("module_path") == "lean/AsiStackProofs/Efficiency.lean"
    )
    if len(efficiency_rows) != 10:
        out.append("Efficiency must retain exactly ten bounded selector properties")
    if efficiency_level_counts != Counter({"P1": 4, "P2": 3, "P3": 3}):
        out.append("Efficiency semantic levels must remain four P1, three P2, and three P3")
    if retired_efficiency_names & {row["name"] for row in efficiency_rows}:
        out.append("Efficiency retained an executed premise projection")

    failure_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/FailureModes.lean"
    ]
    retired_failure_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/FailureModes.lean"
    }
    if len(failure_rows) != 21:
        out.append("FailureModes must retain exactly twenty-one declarations")
    if retired_failure_names & {row["name"] for row in failure_rows}:
        out.append("FailureModes retained an executed premise projection")

    intent_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/IntentToExecution.lean"
    ]
    retired_intent_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/IntentToExecution.lean"
    }
    if len(intent_rows) != 9:
        out.append("IntentToExecution must retain exactly nine route declarations")
    if retired_intent_names & {row["name"] for row in intent_rows}:
        out.append("IntentToExecution retained an executed premise or summary projection")

    planning_rows = [
        row
        for row in current_rows
        if row["module_path"] == "lean/AsiStackProofs/Planning.lean"
    ]
    retired_planning_names = {
        action["retired_theorem_id"].split("::", 1)[1]
        for action in actions
        if action["module_path"] == "lean/AsiStackProofs/Planning.lean"
    }
    if len(planning_rows) != 53:
        out.append("Planning must retain exactly fifty-three declarations")
    if retired_planning_names & {row["name"] for row in planning_rows}:
        out.append("Planning retained an executed premise or summary projection")

    rationalized_module_expectations = {
        "lean/AsiStackProofs/LivingBook.lean": (
            39,
            {
                "manifest_chapter_missing_outline_targets_or_claim_placeholders_rejected",
                "structural_update_marked_valid_without_sync_artifacts_rejected",
                "number_manifest_preserves_length",
                "number_manifest_preserves_stable_id_order",
                "number_manifest_derives_consecutive_ordinals",
                "manifest_change_rejected_event_is_noninterfering",
                "run_manifest_change_preserves_custody",
                "run_manifest_change_preserves_invariant",
                "run_manifest_change_append",
                "reference_manifest_change_reaches_accepted_current",
                "reference_manifest_change_has_no_support_or_publication_authority",
                "missing_proof_manifest_sync_rejects_without_state_change",
                "duplicate_stable_ids_reject_structure_sync_without_state_change",
                "failed_render_rejects_validation_without_state_change",
                "accepted_manifest_change_is_absorbing_for_any_suffix",
                "rolled_back_manifest_change_is_absorbing_for_any_suffix",
                "manifest_thin_summary_collides_across_acceptance",
                "no_manifest_thin_summary_classifier_recovers_acceptance",
            },
        ),
        "lean/AsiStackProofs/PlanForge.lean": (
            18,
            {
                "dispatchable_plan_graph_orders_member_edges",
                "dependency_precedence_blocks_self_dependency",
                "verified_plan_graph_dependency_paths_strictly_increase",
                "verified_plan_graph_excludes_dependency_cycles",
                "diamond_plan_graph_has_reachable_join",
                "self_dependency_graph_is_rejected",
                "reverse_dependency_graph_is_rejected",
                "out_of_bounds_graph_is_rejected",
                "no_thin_plan_graph_classifier_recovers_both_decisions",
                "complete_plan_graph_transport_is_injective",
                "complete_plan_graph_transport_preserves_admission",
            },
        ),
        "lean/AsiStackProofs/ProofEnvelope.lean": (
            28,
            {
                "implemented_target_missing_module_or_build_rejected",
                "non_operational_target_not_implemented",
                "initial_issue_trace_reaches_active_lease",
                "complete_proof_lease_trace_reissues_changed_artifact_then_revokes",
                "run_proof_lease_preserves_custody",
                "run_proof_lease_preserves_non_authority",
                "artifact_change_invalidates_active_lease",
                "revoked_proof_lease_is_absorbing",
                "no_thin_proof_lease_classifier_recovers_boundary_state",
                "complete_proof_lease_transport_is_injective",
                "complete_proof_lease_transport_preserves_step",
            },
        ),
        "lean/AsiStackProofs/PrototypeRoadmap.lean": (
            37,
            {
                "failed_acceptance_gates_keep_phase_research_only",
                "phase_milestone_cannot_promote_claim_without_evidence_artifacts",
                "support_promotion_without_evidence_transition_rejected",
                "run_prototype_phase_execution_preserves_invariant",
                "reference_prototype_phase_execution_reaches_integrated",
                "reference_prototype_promotion_reaches_evidence_review",
                "promotion_without_evidence_transition_rejects_review_handoff",
                "integrated_prototype_phase_is_absorbing_for_any_suffix",
                "no_prototype_phase_thin_summary_classifier_recovers_integration",
            },
        ),
        "lean/AsiStackProofs/SecurityKernel.lean": (
            56,
            {
                "complete_authority_transaction_trace_reaches_exact_revoked_state",
                "authority_transaction_same_count_descendant_substitution_is_rejected",
                "no_exact_revocation_admission_classifier_from_count_only",
                "missing_secret_substitution_permission_denies_authority_use",
                "unauthorized_boundary_denies_authority_use",
            },
        ),
    }
    for module, (expected_count, required_names) in rationalized_module_expectations.items():
        module_rows = [row for row in current_rows if row["module_path"] == module]
        names = {row["name"] for row in module_rows}
        if len(module_rows) != expected_count:
            out.append(f"{module}: expected {expected_count} retained declarations")
        if not required_names <= names:
            out.append(f"{module}: retained route-family binding drifted")
        retired_names = {
            action["retired_theorem_id"].split("::", 1)[1]
            for action in actions
            if action["module_path"] == module
        }
        if retired_names & names:
            out.append(f"{module}: retained an executed projection")

    dead_model_names = {
        "lean/AsiStackProofs/PrototypeRoadmap.lean": {
            "PhaseUnlockReview",
            "PhaseUnlockValid",
        },
        "lean/AsiStackProofs/SecurityKernel.lean": {
            "ExecutionBoundary",
            "SecretHandle",
            "SecretSubstitutionAllowed",
        },
    }
    for module, names in dead_model_names.items():
        source = (ROOT / module).read_text(encoding="utf-8")
        for name in names:
            if name in source:
                out.append(f"{module}: retained dead projection model {name}")

    manifest_rows = {
        row["tag"]: row
        for row in load(MANIFEST).get("records", [])
    }
    for target, expected in EXPECTED_TARGETS.items():
        if manifest_rows.get(target, {}).get("formal_target") != expected:
            out.append(f"proof target did not migrate to the counterexample gate: {target}")
        expected_status = "planned" if target in PLANNED_TARGETS else "implemented"
        if manifest_rows.get(target, {}).get("status") != expected_status:
            out.append(f"proof target status did not reconcile after migration: {target}")
    triage_rows = {row["tag"]: row for row in load(TRIAGE).get("records", [])}
    for target, expected in EXPECTED_TARGETS.items():
        if triage_rows.get(target, {}).get("formal_target") != expected:
            out.append(f"proof triage did not migrate to the counterexample gate: {target}")
        expected_status = "planned" if target in PLANNED_TARGETS else "implemented"
        if triage_rows.get(target, {}).get("target_status") != expected_status:
            out.append(f"proof triage status did not reconcile after migration: {target}")
    for action in actions:
        for migration in action["target_migrations"]:
            tag = migration["target_ref"].removeprefix("proof-target:")
            expected = EXPECTED_TARGETS.get(tag, migration["new_target_text"])
            for relative_path in migration["consumer_paths"]:
                if relative_path in {
                    "proofs/proof_manifest.json",
                    "proofs/proof_triage.json",
                }:
                    continue
                path = ROOT / relative_path
                if expected not in path.read_text(encoding="utf-8"):
                    out.append(f"{relative_path} lacks migrated target {migration['target_ref']}")

    historical = load(HISTORICAL)
    if len(historical.get("baseline_theorems", [])) != 1151:
        out.append("frozen historical theorem denominator changed")
    if len(historical.get("baseline_targets", [])) != 298:
        out.append("frozen historical target denominator changed")

    status = load(STATUS)["quality_uplift_program"]["post_review_convergence"][
        "c6_current_semantic_overlay"
    ]
    if status.get("rationalization_ledger_path") != str(LEDGER.relative_to(ROOT)):
        out.append("status does not bind the cumulative rationalization ledger")
    if (
        status.get("theorem_count") != 3153
        or status.get("executed_retirement_count") != 157
        or status.get("executed_scope_rewrite_count") != 2
        or status.get("remaining_action_count") != 0
    ):
        out.append("status does not report the cumulative post-transaction denominator")
    roadmap = ROADMAP.read_text(encoding="utf-8")
    roadmap_flat = " ".join(roadmap.split())
    for phrase in [
        "fourth replaced the authored all-green Failure Modes witness",
        "1,219 live theorem declarations",
        "zero C6 actions remaining",
        "`proofs/proof_semantic_rationalization_ledger.json`",
    ]:
        if phrase not in roadmap_flat:
            out.append(f"roadmap does not report the cumulative transaction: {phrase}")
    if ledger["support_state_effect"] != "none" or ledger["release_effect"] != "none":
        out.append("rationalization transactions changed support or release state")
    return out


def main() -> None:
    ledger = load(LEDGER)
    # Share immutable Git objects across the controls in this invocation only.
    # Every changed commit or path still requires a fresh lookup.
    read_snapshot = lru_cache(maxsize=32)(historical_bytes)
    failures = validation_errors(ledger, git_show=read_snapshot)
    if failures:
        raise SystemExit("Proof ledger baseline failed. Controls skipped.\n - " + "\n - ".join(failures))
    mutations: list[tuple[str, dict[str, Any]]] = []

    def mutate(label: str, fn: Any) -> None:
        candidate = copy.deepcopy(ledger)
        fn(candidate)
        mutations.append((label, candidate))

    mutate("baseline commit substitution", lambda c: c["classification_baseline"].__setitem__("commit", "0" * 40))
    mutate("overlay digest substitution", lambda c: c["classification_baseline"].__setitem__("overlay_sha256", "0" * 64))
    mutate("action deletion", lambda c: c["actions"].pop())
    mutate("action reordering", lambda c: c["actions"].reverse())
    mutate("retired identity substitution", lambda c: c["actions"][1].__setitem__("retired_theorem_id", c["actions"][1]["replacement_theorem_id"]))
    mutate("replacement identity substitution", lambda c: c["actions"][2].__setitem__("replacement_theorem_id", c["actions"][2]["retired_theorem_id"]))
    mutate("statement substitution", lambda c: c["actions"][1].__setitem__("retired_statement_sha256", "0" * 64))
    mutate("dependency laundering", lambda c: c["actions"][1]["dependency_check"]["retired_theorem_dependency_refs"].append("theorem:x"))
    mutate("consumer laundering", lambda c: c["actions"][2]["dependency_check"]["retired_theorem_consumer_refs"].append("theorem:x"))
    mutate("target migration erasure", lambda c: c["actions"][1].__setitem__("target_migrations", []))
    mutate(
        "decision semantic laundering",
        lambda c: c["actions"][3].__setitem__(
            "semantic_relation",
            "premise_restatement_replaced_by_derived_counterexample_gate",
        ),
    )
    mutate("remaining denominator inflation", lambda c: c["summary"].__setitem__("remaining_action_count", 148))
    mutate("support promotion", lambda c: c.__setitem__("support_state_effect", "promotion"))
    mutate(
        "null replacement laundering",
        lambda c: c["actions"][10].__setitem__(
            "replacement_theorem_id",
            c["actions"][0]["replacement_theorem_id"],
        ),
    )
    mutate(
        "scope-rewrite proposition substitution",
        lambda c: c["actions"][63].__setitem__(
            "replacement_statement_sha256", "0" * 64
        ),
    )
    mutate(
        "refinement rebinding erasure",
        lambda c: c["actions"][65].__setitem__(
            "validation_refs",
            [
                ref
                for ref in c["actions"][65]["validation_refs"]
                if ref != "scripts/validate_policy_optimization_refinement.py"
            ],
        ),
    )

    for label, candidate in mutations:
        if not validation_errors(candidate, git_show=read_snapshot):
            failures.append(f"negative mutation accepted: {label}")
    if failures:
        raise SystemExit(
            "Proof semantic-rationalization ledger validation failed:\n - "
            + "\n - ".join(failures)
        )
    print(
        "Proof semantic-rationalization ledger passed: 157 dependency-safe "
        "retirements, two exact scope rewrites, ninety-four public-target migrations, "
        f"{ledger['summary']['current_live_theorem_count']:,} theorems at transaction close, "
        f"{load(CURRENT_OVERLAY)['summary']['current_theorem_count']:,} in the current overlay, "
        f"{len(mutations)} rejecting mutations, no support or release effect."
    )


if __name__ == "__main__":
    main()
