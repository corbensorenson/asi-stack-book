#!/usr/bin/env python3
"""Validate the first-minute public trust surface.

The trust surface is the compact public contract that tells cold readers what
is actually evidenced, what is still only argued, and what must not be inferred
from the book's internal proof/test/source machinery.
"""

from __future__ import annotations

from build_canonical_public_status import current_claim_errors

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
INDEX = ROOT / "index.qmd"
STATUS = ROOT / "docs" / "v1_0_candidate_status.md"
READER_AUDIT = ROOT / "docs" / "reader_continuity_audit.md"
LIVE_VIEW_STATUS = ROOT / "docs" / "live_human_view_status_ledger.md"
ACTIVE_EVIDENCE_CYCLE = ROOT / "docs" / "v1_x_active_evidence_cycle.md"
PROOF_DEPTH = ROOT / "docs" / "proof_depth_classification.md"
PUBLICATION = ROOT / "docs" / "publication_readiness.md"
CORE_DISPOSITIONS = ROOT / "claim_decisions" / "v1_x_core_claim_dispositions.json"
NO_PROMOTION_DIRS = [
    ROOT / "evidence_transitions" / "v1_x_measured",
    ROOT / "evidence_transitions" / "post_v2",
    ROOT / "evidence_transitions" / "post_v2_1",
    ROOT / "evidence_transitions" / "post_v2_3",
]
NON_CORE_LEDGER = ROOT / "docs" / "non_core_evidence_ledger.md"
PRODUCT_CONTRACTS_DOC = ROOT / "docs" / "product_contracts.md"
PRODUCT_ARTIFACTS_DOC = ROOT / "docs" / "product_projection_artifacts.md"
PRODUCT_CONTRACTS_JSON = ROOT / "products" / "product_contracts.json"
NARRATIVE_SPINE = ROOT / "products" / "narrative_product_spine.json"
PUBLIC_SURFACE_INVENTORY = ROOT / "docs" / "public_status_surface_inventory.md"
NOVELTY_LEDGER = ROOT / "docs" / "contribution_novelty_ledger.md"
OUTLINE = ROOT / "docs" / "book_outline.md"
READER_MANUSCRIPT_README = ROOT / "editions" / "reader_manuscript" / "README.md"
CURRENT_ROLE_MAP = ROOT / "evidence_quality" / "current_chapter_role_map.json"
PREFACE = ROOT / "preface.qmd"
GLOSSARY = ROOT / "appendices" / "B_glossary.qmd"
TEST_SPECS = ROOT / "appendices" / "E_codex_test_specs.qmd"
CHANGELOG = ROOT / "appendices" / "F_changelog.qmd"

EXPECTED_NON_CORE = {
    "circle-calculus-and-proof-carrying-ai-contracts.mechanism.003": "prototype-backed",
    "system-boundaries-and-authority.invariant.001": "synthetic-test-backed",
    "kerc.protected_exact_handle_preservation": "synthetic-test-backed",
    "kerc.interaction_shared_glossary_break_even": "synthetic-test-backed",
    "situated-world-model.finite-pomdp-governed-acquisition-and-consolidation": "synthetic-test-backed",
    "governed-usefulness.held-out-local-policy-effect": "synthetic-test-backed",
    "living-book-methodology.phase5_harness_registry_runner": "synthetic-test-backed",
    "resource-economics.costed_route_budget_slice": "synthetic-test-backed",
    "resource-economics.finite_burst_load_smoothing_selector": "synthetic-test-backed",
    "resource-economics.scoped_workflow_trace_route_selector": "empirical-test-backed",
    "circle-calculus.external_rope_receipt_replay": "prototype-backed",
    "compact-generative-systems.compact_gvr_receipt_slice": "synthetic-test-backed",
    "project-theseus-as-report-first-implementation-reference.artifact_retention_replay_gate_import": "prototype-backed",
    "moral-uncertainty-and-value-conflict.theseus_governance_rights_receipt_suite_import": "prototype-backed",
    "resource-economics.simulation_fidelity_receipt_suite_import": "prototype-backed",
    "resource-economics.theseus_rlds_minari_trace_export_import": "prototype-backed",
    "project-theseus-as-report-first-implementation-reference.module_definition_of_done_gate_import": "prototype-backed",
    "project-theseus-as-report-first-implementation-reference.project_registry_reality_import": "prototype-backed",
    "project-theseus-as-report-first-implementation-reference.assistant_reference_trace_import": "prototype-backed",
    "project-theseus-as-report-first-implementation-reference.accelerator_parity_manifest_import": "prototype-backed",
    "qcsa.plural_facets_exact_fixture_value": "synthetic-test-backed",
    "qcsa.identity_indirection_exact_migration_value": "synthetic-test-backed",
    "qcsa.certificate_authority_fields_exact_value": "synthetic-test-backed",
    "qcsa.migration_compatibility_exact_value": "synthetic-test-backed",
    "qcsa.task_calibration_exact_result": "synthetic-test-backed",
}

REQUIRED_LINKS = [
    "docs/core_claim_disposition_ledger.md",
    "docs/non_core_evidence_ledger.md",
    "docs/contribution_novelty_ledger.md",
    "appendices/C_claim_evidence_matrix.qmd",
    "appendices/G_corben_source_corpus.qmd",
    "appendices/H_external_sources.qmd",
    "docs/external_review_status.md",
    "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md",
]

REQUIRED_NON_CLAIMS = [
    "not a validated ASI implementation",
    "not a deployed safety system",
    "not a benchmark-proven architecture",
    "not a reviewed reader-release manuscript",
    "not proof of novelty",
    "no chapter-core promotion",
    "not exhaustive literature synthesis",
]

FORBIDDEN_OVERCLAIMS = [
    "chapter core claims are synthetic-test-backed",
    "chapter core claims are prototype-backed",
    "chapter core claims are external-literature-backed",
    "validated ASI implementation",
    "deployed safety system",
    "benchmark-proven architecture",
    "approved audiobook",
]


def fail(errors: list[str]) -> None:
    print("Trust-surface validation failed:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def read_json(path: Path) -> object:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def chapter_ids() -> list[str]:
    structure = read_json(ROOT / "book_structure.json")
    if not isinstance(structure, dict):
        raise SystemExit("book_structure.json must contain an object.")
    return [
        str(chapter.get("chapter_id") or chapter.get("id") or "")
        for part in structure.get("parts", [])
        for chapter in part.get("chapters", [])
    ]


def source_count() -> int:
    inventory = read_json(ROOT / "sources" / "source_inventory.json")
    if not isinstance(inventory, list):
        raise SystemExit("sources/source_inventory.json must contain a list.")
    return len(inventory)


def disposition_summary() -> dict[str, int]:
    data = read_json(CORE_DISPOSITIONS)
    if not isinstance(data, dict) or not isinstance(data.get("summary"), dict):
        raise SystemExit("claim_decisions/v1_x_core_claim_dispositions.json missing summary.")
    summary = data["summary"]
    required = {
        "manifest_chapter_core_claims",
        "accepted_core_transition_dispositions",
        "accepted_no_promotion_dispositions",
        "promoted_core_claims",
        "chapter_core_claims_remaining_at_argument",
    }
    missing = sorted(key for key in required if not isinstance(summary.get(key), int))
    if missing:
        raise SystemExit(
            "claim_decisions/v1_x_core_claim_dispositions.json summary missing integer keys: "
            + ", ".join(missing)
        )
    return {key: int(summary[key]) for key in required}


def no_promotion_decision_count() -> int:
    count = 0
    for directory in NO_PROMOTION_DIRS:
        for path in directory.glob("*.json"):
            data = read_json(path)
            if not isinstance(data, dict):
                continue
            if (
                data.get("transition_effect") == "no_change"
                and data.get("support_state_effect") == "blocks_promotion"
                and data.get("transition_validity_state") == "review_accepted"
                and data.get("review_status") == "accepted"
            ):
                count += 1
    return count


def metric(report: str, label: str) -> str:
    pattern = re.compile(rf"^\|\s*{re.escape(label)}\s*\|\s*([^|]+?)\s*\|", re.MULTILINE)
    match = pattern.search(report)
    if not match:
        raise SystemExit(f"docs/reader_continuity_audit.md missing metric: {label}")
    return match.group(1).strip()


def assert_surface(
    errors: list[str],
    *,
    name: str,
    text: str,
    chapters: int,
    sources: int,
    high: str,
    medium: str,
    long_paragraphs: str,
    active_overlays: str,
    dispositions: dict[str, int],
    no_promotion_decisions: int,
) -> None:
    required = [
        "60-Second Trust Surface",
        f"{dispositions['manifest_chapter_core_claims']} per-chapter core-claim dispositions",
        f"{dispositions['accepted_core_transition_dispositions']} accepted no-change transition dispositions",
        f"{dispositions['accepted_no_promotion_dispositions']} accepted no-promotion dispositions",
        f"{dispositions['promoted_core_claims']} promoted core claims",
        f"{sources} public-safe records",
        f"{chapters}/{chapters} chapters",
        "externally positioned",
        "0 explicit external-baseline exceptions",
        "25 accepted non-core upward evidence transitions are recorded in",
        f"alongside {no_promotion_decisions} accepted `blocks_promotion` decisions",
        "Choose the product you need",
    ]
    for needle in required:
        if needle not in text:
            errors.append(f"{name} missing trust-surface text: {needle}")

    for link in REQUIRED_LINKS:
        if link not in text:
            errors.append(f"{name} missing trust-surface link: {link}")

    for phrase in REQUIRED_NON_CLAIMS:
        if phrase not in text:
            errors.append(f"{name} missing non-claim boundary: {phrase}")

    lowered = text.lower()
    for phrase in FORBIDDEN_OVERCLAIMS:
        if phrase.lower() in lowered and f"not a {phrase.lower()}" not in lowered:
            errors.append(f"{name} contains unbounded overclaim phrase: {phrase}")


def main() -> None:
    errors: list[str] = []
    manifest_chapter_ids = chapter_ids()
    chapters = len(manifest_chapter_ids)
    sources = source_count()
    dispositions = disposition_summary()
    reader_audit = read_text(READER_AUDIT)
    live_view_status = read_text(LIVE_VIEW_STATUS)
    active_evidence_cycle = read_text(ACTIVE_EVIDENCE_CYCLE)
    proof_depth = read_text(PROOF_DEPTH)
    high = metric(reader_audit, "High-priority heuristic review chapters")
    medium = metric(reader_audit, "Medium-priority heuristic review chapters")
    long_paragraphs = metric(reader_audit, "Paragraphs at or above 160 words")
    active_overlays = metric(reader_audit, "Active reader overlay operations")
    active_overlay_chapters = metric(live_view_status, "Active reader-overlay chapters")
    selected_evidence_lanes = metric(active_evidence_cycle, "Selected chapter lanes")
    planned_evidence_lanes = metric(active_evidence_cycle, "Planned-only chapter lanes")
    proof_targets = metric(proof_depth, "Proof targets in manifest")
    theorem_declarations = metric(proof_depth, "Theorem declarations classified")
    proof_manifest = read_json(ROOT / "proofs" / "proof_manifest.json")
    if not isinstance(proof_manifest, dict) or not isinstance(proof_manifest.get("status_counts"), dict):
        raise SystemExit("proofs/proof_manifest.json missing status_counts.")
    implemented_proof_targets = int(proof_manifest["status_counts"].get("implemented", -1))
    planned_proof_targets = int(proof_manifest["status_counts"].get("planned", -1))
    no_promotion_decisions = no_promotion_decision_count()

    readme = read_text(README)
    index = read_text(INDEX)
    status = read_text(STATUS)
    publication = read_text(PUBLICATION)
    non_core_ledger = read_text(NON_CORE_LEDGER)

    assert_surface(
        errors,
        name="README.md",
        text=readme,
        chapters=chapters,
        sources=sources,
        high=high,
        medium=medium,
        long_paragraphs=long_paragraphs,
        active_overlays=active_overlays,
        dispositions=dispositions,
        no_promotion_decisions=no_promotion_decisions,
    )

    errors.extend(current_claim_errors("README.md", readme, chapters))
    errors.extend(current_claim_errors("index.qmd", index, chapters))
    readme_current_needles = [
        f"This checkout describes an **{chapters}-chapter** book",
        f"{chapters}/{chapters} chapters are externally positioned",
    ]
    for needle in readme_current_needles:
        if needle not in readme:
            errors.append(f"README.md missing current machine-derived truth: {needle}")

    normalized_index = re.sub(r"\s+", " ", index)
    for needle in (
        f"contain all {chapters} manifest chapters",
        "The chapter theses are design arguments.",
        "docs/publication_readiness.md",
        "status/canonical-public-status.json",
        "versions/index.json",
        "appendices/C_claim_evidence_matrix.qmd",
    ):
        if needle not in normalized_index:
            errors.append(f"index.qmd missing current reader/publication truth: {needle}")
    for phrase in FORBIDDEN_OVERCLAIMS:
        if phrase.lower() in normalized_index.lower():
            errors.append(f"index.qmd contains an overclaim phrase: {phrase}")

    # Independent-reader coverage comes from its owner, not the superseded
    # generated all-chapter manuscript's descriptive sentence.
    current_reader = read_json(ROOT / "editions/reader_manuscript/current/manifest.json")
    current_units = current_reader.get("unit_count")
    if current_reader.get("owner_route_count") != chapters:
        errors.append("current Human Reader route denominator does not cover the technical manifest")
    if "reader/index.html" not in index or not re.search(rf"\b{current_units}-unit\b", index):
        errors.append("homepage narrative entry does not identify the current Human Reader and route")

    obsolete_count_pattern = re.compile(
        r"\b(?:44|54|55|59|61|66|76|80)[- ]chapter(?:s)?\b",
        re.IGNORECASE,
    )
    for name, text in {"README.md": readme, "index.qmd": index}.items():
        matches = sorted(set(obsolete_count_pattern.findall(text)))
        if matches:
            errors.append(
                f"{name} exposes obsolete full-book counts on the current trust surface: "
                + ", ".join(matches)
            )

    product_contracts_doc = read_text(PRODUCT_CONTRACTS_DOC)
    product_artifacts_doc = read_text(PRODUCT_ARTIFACTS_DOC)
    public_surface_inventory = read_text(PUBLIC_SURFACE_INVENTORY)
    novelty_ledger = read_text(NOVELTY_LEDGER)
    outline = read_text(OUTLINE)
    reader_manuscript_readme = read_text(READER_MANUSCRIPT_README)
    preface = read_text(PREFACE)
    glossary = read_text(GLOSSARY)
    test_specs = read_text(TEST_SPECS)
    changelog = read_text(CHANGELOG)
    role_map = read_json(CURRENT_ROLE_MAP)
    product_contracts = read_json(PRODUCT_CONTRACTS_JSON)
    narrative_spine = read_json(NARRATIVE_SPINE)
    narrative_chapters = len(narrative_spine.get("chapters", [])) if isinstance(narrative_spine, dict) else 0
    current_surface_needles = {
        "docs/product_contracts.md": (
            product_contracts_doc,
            f"{chapters}-chapter index preserves canonical order",
        ),
        "docs/product_projection_artifacts.md": (
            product_artifacts_doc,
            f"complete {chapters}-chapter lookup index",
        ),
        "docs/public_status_surface_inventory.md": (
            public_surface_inventory,
            f"active {chapters}-chapter manifest",
        ),
        "docs/contribution_novelty_ledger.md": (
            novelty_ledger,
            f"all {chapters} chapter core claims remain",
        ),
        "docs/book_outline.md": (
            outline,
            f"manifest now contains **{chapters} chapters**",
        ),
        "editions/reader_manuscript/README.md": (
            reader_manuscript_readme,
            f"currently derives all {chapters} chapters",
        ),
        "docs/publication_readiness.md": (
            publication,
            f"Coverage authority: `book_structure.json`, currently {chapters} chapters.",
        ),
    }
    for name, (text_value, needle) in current_surface_needles.items():
        if needle not in text_value:
            errors.append(f"{name} missing current manifest truth: {needle}")

    if f"canonical current {chapters}-chapter living book" not in preface:
        errors.append("preface.qmd retains stale current-book identity")
    if (
        "`relational-dimension-compilation-and-polyadic-cognition`" not in glossary
        or "current distinct argument-level owner" not in glossary
    ):
        errors.append("Appendix B retains stale RDC ownership or deferral status")
    missing_test_spec_ids = [
        chapter_id
        for chapter_id in manifest_chapter_ids
        if f"`{chapter_id}`" not in test_specs
    ]
    if missing_test_spec_ids:
        errors.append(
            "Appendix E is missing manifest chapter IDs: "
            + ", ".join(missing_test_spec_ids[:5])
        )
    if len(changelog.splitlines()) < 100 or "# Changelog" not in changelog:
        errors.append("Appendix F is absent or implausibly empty")

    if not isinstance(role_map, dict):
        errors.append("current chapter role map must contain an object")
    else:
        roles = role_map.get("roles", {})
        expected_role_counts = {
            "thesis-bearing": 11,
            "load-bearing-reference": 59,
            "implementation-case": 7,
            "speculative-research": 12,
        }
        if set(roles) != set(expected_role_counts):
            errors.append("current chapter role vocabulary drifted")
        flattened: list[str] = []
        for role, expected_count in expected_role_counts.items():
            values = roles.get(role, [])
            if not isinstance(values, list) or len(values) != expected_count:
                errors.append(f"current role map {role} count drifted")
                continue
            if len(values) != len(set(values)):
                errors.append(f"current role map {role} duplicates a chapter")
            flattened.extend(str(value) for value in values)
        if (
            len(flattened) != chapters
            or len(flattened) != len(set(flattened))
            or set(flattened) != set(manifest_chapter_ids)
        ):
            errors.append(f"current chapter roles are not an exact {chapters}-chapter partition")
        summary = role_map.get("summary", {})
        if (
            summary.get("total_count") != chapters
            or summary.get("unassigned_count") != 0
            or summary.get("duplicate_assignment_count") != 0
        ):
            errors.append("current chapter role summary disagrees with the manifest")
        for surface_name, surface in {
            "index.qmd": index,
            "docs/book_outline.md": outline,
        }.items():
            for role_label, expected_count in (
                ("Thesis-bearing", 11),
                ("Load-bearing reference", 59),
                ("Implementation case", 7),
                ("Speculative research", 12),
            ):
                if f"{role_label} ({expected_count})" not in surface and (
                    f"| {role_label} | {expected_count} |" not in surface
                ):
                    errors.append(
                        f"{surface_name} missing current role count: "
                        f"{role_label} {expected_count}"
                    )
            if "evidence_quality/current_chapter_role_map.json" not in surface:
                errors.append(f"{surface_name} lacks the current role-map authority")

    if "historical" not in product_artifacts_doc.lower() or "current/manifest.json" not in product_artifacts_doc:
        errors.append("product-projection documentation must distinguish historical candidate selection from the current reader owner")

    if not isinstance(product_contracts, dict):
        errors.append("products/product_contracts.json must contain an object")
    else:
        products = product_contracts.get("products", [])
        architecture = next(
            (
                product
                for product in products
                if isinstance(product, dict) and product.get("id") == "architecture_reference"
            ),
            None,
        )
        expected_status = (
            f"generated_{chapters}_chapter_reference_index_available_"
            "but_not_a_deployed_system_or_approved_release"
        )
        if not isinstance(architecture, dict) or architecture.get("current_status") != expected_status:
            errors.append("products/product_contracts.json has stale architecture-reference breadth")

    for claim_id, state in EXPECTED_NON_CORE.items():
        if claim_id not in non_core_ledger:
            errors.append(f"docs/non_core_evidence_ledger.md missing non-core transition id: {claim_id}")
        if state not in non_core_ledger:
            errors.append(f"docs/non_core_evidence_ledger.md missing non-core transition state: {state}")
    if f"| Accepted non-core upward transitions | {len(EXPECTED_NON_CORE)} narrow transitions. |" not in non_core_ledger:
        errors.append("docs/non_core_evidence_ledger.md missing current non-core-transition boundary")
    if f"| Accepted no-promotion side-lane decisions | {no_promotion_decisions} accepted `blocks_promotion` decisions; no support-state movement. |" not in non_core_ledger:
        errors.append("docs/non_core_evidence_ledger.md missing current blocks-promotion count")

    public_status_needles = [
        "The live Human view is a convenience projection, not a reviewed reader-release manuscript",
        "no chapter core claim support-state promotion",
        "All core chapter support states remain `argument`.",
    ]
    normalized_status = re.sub(r"\s+", " ", status)
    for needle in public_status_needles:
        if needle not in normalized_status:
            errors.append(f"docs/v1_0_candidate_status.md missing boundary text: {needle}")

    if "scripts/validate_trust_surface.py" not in publication:
        errors.append("docs/publication_readiness.md does not name scripts/validate_trust_surface.py")
    if "scripts/validate_trust_surface.py" not in readme:
        errors.append("README.md does not name scripts/validate_trust_surface.py")

    if errors:
        fail(errors)

    print(
        "Trust-surface validation passed: "
        f"{chapters} core claims at argument, "
        f"{len(EXPECTED_NON_CORE)} non-core transitions, "
        f"{high} high-priority reader rows, {medium} medium-priority reader rows."
    )


if __name__ == "__main__":
    main()
