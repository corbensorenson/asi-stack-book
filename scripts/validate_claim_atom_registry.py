#!/usr/bin/env python3
"""Validate P1 claim coverage without confusing generated candidates for review."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import jsonschema

from build_claim_atom_registry import build


ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "evidence_quality/claim_atom_registry.json"
QUEUE_PATH = ROOT / "evidence_quality/prose_claim_candidate_queue.json"
REVIEWS_PATH = ROOT / "evidence_quality/claim_atom_reviews.json"
STATUS_PATH = ROOT / "roadmap_records/post_v2_3_claim_proof_and_sota_challenge_status.json"
STRUCTURE_PATH = ROOT / "book_structure.json"
REGISTRY_SCHEMA = ROOT / "schemas/claim_atom_registry.schema.json"
QUEUE_SCHEMA = ROOT / "schemas/prose_claim_candidate_queue.schema.json"
REVIEWS_SCHEMA = ROOT / "schemas/claim_atom_reviews.schema.json"
CHAPTER_REVIEW_SCHEMA = ROOT / "schemas/claim_chapter_review.schema.json"
POST_ACTIVATION_EXPANSION_IDS = {
    "learning-compute-topology-and-adaptive-process-architecture",
    "ai-work-surfaces-agent-harnesses-and-organizational-absorption",
    "replaceable-cognitive-substrates-beyond-transformer-monoculture",
    "human-factors-and-meaningful-control-in-oversight",
    "governed-world-models-and-reality-grounding",
    "white-box-evidence-interpretability-and-activation-governance",
    "governed-operations-incident-command-and-graceful-degradation",
    "governed-model-training-distributed-optimization-and-scaling",
    "privacy-data-rights-and-information-flow-governance",
    "perception-sensor-fusion-and-observation-trust",
    "embodied-agency-real-time-control-and-physical-safety",
    "human-ai-organizations-delegation-and-accountability",
    "multi-agent-dynamics-collective-intelligence-and-systemic-risk",
    "inner-alignment-mesa-optimization-and-learned-objective-integrity",
    "dangerous-capability-domains-and-misuse-uplift",
    "societal-resilience-and-misuse-defense",
    "open-weight-release-and-post-release-control",
    "content-authenticity-watermarking-and-synthetic-media-integrity",
    "military-ai-autonomous-weapons-and-strategic-stability",
    "confidential-and-verifiable-ai-computation",
    "human-ai-symbiosis-neurotechnology-and-cognitive-sovereignty",
    "relational-dimension-compilation-and-polyadic-cognition",
    "adjudicated-persistence-and-the-adaptive-commit-boundary",
    "cognitive-method-transfer-and-qualification",
    "reflexive-model-world-systems",
}
POST_ACTIVATION_FORMAL_TARGETS = {"lean:corrigibility.agency.generic_countermodel_routes"}
POST_ACTIVATION_ATOM_IDS = {
    "context-transactions-snapshots-mounts-and-taint.invariant.018",
    "context-transactions-snapshots-mounts-and-taint.mechanism.019",
    "fast-generation-architectures.invariant.019",
    "fast-generation-architectures.mechanism.019",
    "resource-economics-and-token-budgets.invariant.019",
    "resource-economics-and-token-budgets.mechanism.019",
}

def challenge_errors(packet: dict, atoms: dict, transitions: dict) -> list[str]:
    """Keep each objection tied to the version, decision and unresolved work it addresses."""
    problems = []
    seen = set()
    owner = packet.get("chapter_id")
    items = packet.get("scope_challenges", [])
    if not isinstance(items, list):
        return [f"{owner}: expected a list of scope challenges"]
    for entry in items:
        if not isinstance(entry, dict) or any(
            not isinstance(entry.get(name), str) for name in ("id", "atom_id", "transition_path")
        ):
            problems.append(f"{owner}: malformed scope challenge reference")
            continue
        key = entry["id"]
        if not key or key in seen:
            problems.append(f"{owner}: duplicate or missing scope challenge")
        seen.add(key)
        atom = atoms.get(entry.get("atom_id"))
        if not atom or atom["chapter_id"] != owner or entry.get("owner") != owner:
            problems.append(f"{key}: scope challenge needs the claim owner")
            continue
        if hashlib.sha256(atom["proposition"].encode()).hexdigest() != entry.get("proposition_sha256"):
            problems.append(f"{key}: reread the changed proposition")
        if entry.get("support_state_effect") != "none":
            problems.append(f"{key}: an objection cannot change support")
        for field in ("accepted_scope", "objection", "origin", "reviewer_scope",
                      "missing_evidence", "decision", "revisit"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                problems.append(f"{key}: scope challenge needs {field}")
        reference = transitions.get(entry.get("transition_path"))
        if reference is None:
            problems.append(f"{key}: scope challenge needs the reviewed transition")
            continue
        decision, digest = reference
        if (entry.get("transition_sha256") != digest
                or entry.get("transition_id") != decision.get("transition_id")
                or decision.get("claim_id") != atom["atom_id"]
                or decision.get("new_support_state") != atom.get("support_state")
                or decision.get("transition_validity_state") != "review_accepted"
                or decision.get("review_status") != "accepted"):
            problems.append(f"{key}: check the exact decision and claim before carrying this objection forward")
    return problems


def challenge_transitions(packets: dict) -> dict:
    # Never follow a path supplied by a review. Match existing public decision files.
    wanted = {
        entry["transition_path"]
        for packet in packets.values() if isinstance(packet.get("scope_challenges"), list)
        for entry in packet["scope_challenges"]
        if isinstance(entry, dict) and isinstance(entry.get("transition_path"), str)
    }
    references = {}
    if wanted:
        for path in (ROOT / "evidence_transitions").glob("*/*.json"):
            name = path.relative_to(ROOT).as_posix()
            if name in wanted and not path.is_symlink() and not path.parent.is_symlink():
                raw = path.read_bytes()
                references[name] = json.loads(raw), hashlib.sha256(raw).hexdigest()
    return references


def accepted_upward_states() -> dict[str, str]:
    states: dict[str, str] = {}
    for path in (ROOT / "evidence_transitions").rglob("*.json"):
        try:
            row = load(path)
        except Exception:
            continue
        if row.get("review_status") == "accepted" and row.get("transition_effect") == "upward":
            states[str(row.get("claim_id"))] = str(row.get("new_support_state"))
    return states


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def chapters(structure: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        chapter
        for part in structure["parts"]
        for chapter in part["chapters"]
        if chapter.get("id") not in POST_ACTIVATION_EXPANSION_IDS
    ]


def expected_role_counts(structure: dict[str, Any]) -> Counter[str]:
    result: Counter[str] = Counter()
    for chapter in chapters(structure):
        chapter_id = chapter["id"]
        for role in ("core", "problem", "insufficiency", "minimum", "beyond_sota"):
            if f"{chapter_id}.{role if role == 'core' else role + '.001'}" not in POST_ACTIVATION_ATOM_IDS:
                result[role] += 1
        for role, field in (
            ("mechanism", "mechanism"),
            ("interface", "interfaces"),
            ("invariant", "invariants"),
            ("failure_mode", "failure_modes"),
        ):
            for ordinal, _ in enumerate(chapter.get(field, []), 1):
                if f"{chapter_id}.{role}.{ordinal:03d}" not in POST_ACTIVATION_ATOM_IDS:
                    result[role] += 1
        for row in chapter.get("proof_targets", []):
            if row.get("tag") not in POST_ACTIVATION_FORMAL_TARGETS:
                result["formal_target"] += 1
    return result


def errors(
    data: dict[str, Any],
    *,
    check_generation: bool = True,
    check_schemas: bool = True,
    accepted_states: dict[str, str] | None = None,
) -> list[str]:
    out: list[str] = []
    registry = data["registry"]
    queue = data["queue"]
    reviews = data["reviews"]
    review_packets = data["review_packets"]
    status = data["status"]
    structure = data["structure"]
    if check_schemas:
        for name, value, schema in (
            ("registry", registry, data["registry_schema"]),
            ("queue", queue, data["queue_schema"]),
            ("reviews", reviews, data["reviews_schema"]),
        ):
            try:
                jsonschema.Draft202012Validator(schema).validate(value)
            except jsonschema.ValidationError as exc:
                out.append(f"{name} schema: {exc.message}")
        for path, packet in review_packets.items():
            try:
                jsonschema.Draft202012Validator(data["chapter_review_schema"]).validate(packet)
            except jsonschema.ValidationError as exc:
                out.append(f"{path} schema: {exc.message}")

    chapter_rows = chapters(structure)
    chapter_ids = [row["id"] for row in chapter_rows]
    manifest = {row["id"]: row for row in chapter_rows}
    atoms = registry.get("atoms", [])
    candidates = queue.get("candidates", [])
    atom_ids = [row.get("atom_id") for row in atoms]
    candidate_ids = [row.get("candidate_id") for row in candidates]
    by_id = {row.get("atom_id"): row for row in atoms}
    if len(atom_ids) != len(set(atom_ids)):
        out.append("atom IDs are duplicated")
    if len(candidate_ids) != len(set(candidate_ids)):
        out.append("prose candidate IDs are duplicated")

    role_counts = Counter(row.get("role") for row in atoms if row.get("role") != "prose")
    expected = expected_role_counts(structure)
    if role_counts != expected:
        out.append(f"structured role coverage drifted: expected {dict(expected)}, got {dict(role_counts)}")
    if registry.get("summary", {}).get("atom_count") != len(atoms):
        out.append("registry atom summary does not match exact rows")
    if queue.get("summary", {}).get("candidate_count") != len(candidates):
        out.append("prose candidate summary does not match exact rows")
    if registry.get("summary", {}).get("prose_candidate_count") != len(candidates):
        out.append("registry and prose queue candidate counts disagree")
    if set(row.get("chapter_id") for row in atoms) != set(chapter_ids):
        out.append("atom registry does not cover exactly the manifest chapter set")
    if set(row.get("chapter_id") for row in candidates) != set(chapter_ids):
        out.append("prose queue does not cover exactly the manifest chapter set")

    packet_chapters = [packet.get("chapter_id") for packet in review_packets.values()]
    if len(packet_chapters) != len(set(packet_chapters)):
        out.append("chapter semantic-review packets duplicate ownership")
    unknown_packet_chapters = sorted(set(packet_chapters) - set(chapter_ids))
    if unknown_packet_chapters:
        out.append(f"chapter review packets name unknown chapters: {unknown_packet_chapters}")
    completed_sweeps = 0
    atoms_by_chapter: dict[str, list[dict[str, Any]]] = {chapter_id: [] for chapter_id in chapter_ids}
    candidates_by_chapter: dict[str, list[dict[str, Any]]] = {chapter_id: [] for chapter_id in chapter_ids}
    if accepted_states is None:
        accepted_states = accepted_upward_states()
    for atom in atoms:
        atoms_by_chapter.setdefault(str(atom.get("chapter_id")), []).append(atom)
    for candidate in candidates:
        candidates_by_chapter.setdefault(str(candidate.get("chapter_id")), []).append(candidate)
    transitions = challenge_transitions(review_packets)
    for path, packet in review_packets.items():
        out.extend(challenge_errors(packet, by_id, transitions))
        chapter_id = packet.get("chapter_id")
        sweep = packet.get("semantic_sweep", {})
        if any(not str(atom_id).startswith(f"{chapter_id}.") for atom_id in packet.get("atom_reviews", {})):
            out.append(f"{path}: atom review escapes chapter ownership")
        if any(not str(candidate_id).startswith(f"{chapter_id}.prose.") for candidate_id in packet.get("prose_candidate_dispositions", {})):
            out.append(f"{path}: prose disposition escapes chapter ownership")
        current_candidate_ids = {
            str(row.get("candidate_id"))
            for row in candidates_by_chapter.get(chapter_id, [])
        }
        lineage_rows = packet.get("prose_review_lineage", [])
        retired_dates = {row.get("retired_candidate_id"): row.get("recorded_on", "") for row in lineage_rows}
        retired_ids: set[str] = set()
        for lineage in lineage_rows:
            retired_id = str(lineage.get("retired_candidate_id", ""))
            if retired_id in retired_ids:
                out.append(f"{path}: prose review lineage duplicates retired ID {retired_id}")
            retired_ids.add(retired_id)
            if not retired_id.startswith(f"{chapter_id}.prose."):
                out.append(f"{path}: retired prose review escapes chapter ownership")
            normalized = re.sub(
                r"[^a-z0-9]+",
                " ",
                str(lineage.get("retired_sentence", "")).casefold(),
            ).strip()
            expected_id = f"{chapter_id}.prose.{hashlib.sha256(normalized.encode('utf-8')).hexdigest()[:12]}"
            if retired_id != expected_id:
                out.append(f"{path}: retired prose ID does not match its preserved sentence: {retired_id}")
            if retired_id in current_candidate_ids:
                out.append(f"{path}: current prose candidate is incorrectly recorded as retired: {retired_id}")
            for replacement_id in lineage.get("replacement_candidate_ids", []):
                later_retirement = retired_dates.get(replacement_id, "") > lineage.get("recorded_on", "")
                if replacement_id not in current_candidate_ids and not later_retirement:
                    out.append(f"{path}: prose lineage replacement is missing or lacks a later retirement: {replacement_id}")
            preserved = lineage.get("preserved_disposition", {})
            if preserved.get("state") == "duplicate_of_atom":
                target = preserved.get("target_atom_id")
                if not target or target not in by_id:
                    out.append(f"{path}: retired duplicate prose review lacks a valid preserved target atom")
        if packet.get("review_state") == "completed":
            completed_sweeps += 1
            structured_count = sum(row.get("role") != "prose" for row in atoms_by_chapter.get(chapter_id, []))
            prose_count = len(candidates_by_chapter.get(chapter_id, []))
            if sweep.get("structured_atoms_reviewed") != structured_count:
                out.append(f"{path}: completed structured review count differs from registry")
            if sweep.get("prose_candidates_adjudicated") != prose_count:
                out.append(f"{path}: completed prose review count differs from queue")
            if sweep.get("unowned_material_claims") != 0:
                out.append(f"{path}: completed sweep retains unowned material claims")
            if any(row.get("review_state") == "machine_candidate" for row in atoms_by_chapter.get(chapter_id, [])):
                out.append(f"{path}: completed sweep retains machine candidate atoms")
            if any(row.get("review_state") == "pending_materiality_adjudication" for row in candidates_by_chapter.get(chapter_id, [])):
                out.append(f"{path}: completed sweep retains pending prose candidates")

    for chapter_id in chapter_ids:
        core_id = f"{chapter_id}.core"
        core = by_id.get(core_id)
        if not core:
            out.append(f"{core_id}: missing core atom")
            continue
        chapter = manifest[chapter_id]
        if core.get("proposition") != chapter.get("core_claim"):
            out.append(f"{core_id}: proposition differs from manifest")
        if core.get("owner") != chapter_id:
            out.append(f"{core_id}: owner differs from canonical chapter")
        if core.get("claim_label") != chapter.get("claim_label") or core.get("support_state") != chapter.get("evidence_level"):
            out.append(f"{core_id}: label/support differs from manifest")

    placeholders = ("semantic_review_required", "generated assumption placeholder", "semantic review must confirm")
    for atom in atoms:
        atom_id = str(atom.get("atom_id", ""))
        if atom.get("owner") != atom.get("chapter_id"):
            out.append(f"{atom_id}: duplicate or noncanonical owner")
        proposition = str(atom.get("proposition", "")).strip().casefold()
        falsifier = str(atom.get("falsifier", "")).strip().casefold()
        counter = str(atom.get("strongest_counterclaim", "")).strip().casefold()
        if not falsifier or falsifier == proposition or falsifier == counter:
            out.append(f"{atom_id}: falsifier is blank or tautological")
        lanes = [row.get("lane") for row in atom.get("required_lanes", [])]
        if len(lanes) != len(set(lanes)):
            out.append(f"{atom_id}: duplicate evidence lanes")
        if atom.get("support_state") not in {"unsupported", "argument", "deprecated", "refuted"} and accepted_states.get(atom_id) != atom.get("support_state"):
            out.append(f"{atom_id}: support promotion lacks an accepted transition in P1")
        if atom.get("review_state") != "machine_candidate":
            blob = json.dumps(atom, ensure_ascii=False).casefold()
            for placeholder in placeholders:
                if placeholder in blob:
                    out.append(f"{atom_id}: reviewed atom retains placeholder {placeholder!r}")
            if atom.get("proposition_type") == "untyped":
                out.append(f"{atom_id}: reviewed material claim remains untyped")

    allowed_candidate_states = {"pending_materiality_adjudication", "material_atom", "nonmaterial_explanation", "duplicate_of_atom", "editorial_or_question", "historical_or_source_report"}
    for row in candidates:
        if row.get("review_state") not in allowed_candidate_states:
            out.append(f"{row.get('candidate_id')}: invalid materiality disposition")
        if row.get("review_state") != "pending_materiality_adjudication" and not str(row.get("disposition_rationale") or "").strip():
            out.append(f"{row.get('candidate_id')}: adjudicated prose candidate lacks rationale")
        if row.get("review_state") == "material_atom" and row.get("candidate_id") not in by_id:
            out.append(f"{row.get('candidate_id')}: material prose claim has no atom")
        if row.get("review_state") == "duplicate_of_atom":
            target = row.get("target_atom_id")
            if not target or target not in by_id:
                out.append(f"{row.get('candidate_id')}: duplicate disposition lacks a valid target atom")

    atom_review_counts = Counter(row.get("review_state") for row in atoms)
    prose_review_counts = Counter(row.get("review_state") for row in candidates)
    summary = registry.get("summary", {})
    if summary.get("review_state_counts") != dict(sorted(atom_review_counts.items())):
        out.append("atom review-state summary drifted")
    if summary.get("prose_review_state_counts") != dict(sorted(prose_review_counts.items())):
        out.append("prose review-state summary drifted")
    program = status.get("p1_claim_atom_program", {})
    exact_status = {
        "structured_atom_count": len(atoms),
        "structured_machine_candidate_count": atom_review_counts.get("machine_candidate", 0),
        "prose_candidate_count": len(candidates),
        "pending_prose_candidate_count": prose_review_counts.get("pending_materiality_adjudication", 0),
        "chapter_dossier_count": len(review_packets),
        "semantic_chapter_sweep_completed_count": completed_sweeps,
    }
    for key, value in exact_status.items():
        if program.get(key) != value:
            out.append(f"P1 machine status drifted: {key} expected {value}, got {program.get(key)}")
    p1_state = next((row.get("state") for row in status.get("priorities", []) if row.get("id") == "P1"), None)
    m1_state = next((row.get("state") for row in status.get("milestones", []) if row.get("id") == "M1"), None)
    completed = p1_state == "completed" or m1_state == "completed" or program.get("state") == "completed"
    if completed:
        if atom_review_counts.get("machine_candidate", 0) or prose_review_counts.get("pending_materiality_adjudication", 0):
            out.append("P1 completion launders unreviewed structured atoms or prose candidates")
        if program.get("semantic_chapter_sweep_completed_count") != 64:
            out.append("P1 completion lacks 64 semantic chapter sweeps")
        if any(row.get("review_state") not in {"semantically_reviewed", "campaign_frozen", "terminally_adjudicated"} for row in atoms):
            out.append("P1 completion retains an unreviewed material atom")
    elif (p1_state, m1_state, program.get("state")) != ("in_progress", "in_progress", "in_progress"):
        out.append("P1/M1/program must move together while claim atomization is in progress")
    if program.get("support_state_effect") != "none" or summary.get("support_state_effect") != "none":
        out.append("P1 invented a support-state effect")

    if check_generation:
        try:
            expected_registry, expected_queue, expected_report, expected_dossiers = build()
        except Exception as exc:  # noqa: BLE001 - exact diagnostic belongs in validator output
            out.append(f"claim-atom regeneration failed: {exc}")
        else:
            if registry != expected_registry or queue != expected_queue:
                out.append("generated registry or queue is stale")
            report_path = ROOT / "docs/claim_atom_registry.md"
            if not report_path.exists() or report_path.read_text(encoding="utf-8") != expected_report:
                out.append("readable claim registry is stale")
            for chapter_id, body in expected_dossiers.items():
                path = ROOT / "evidence_quality/claim_dossiers" / f"{chapter_id}.md"
                if not path.exists() or path.read_text(encoding="utf-8") != body:
                    out.append(f"{chapter_id}: claim dossier is stale")
                    break
    return out


def snapshot() -> dict[str, Any]:
    return {
        "registry": load(REGISTRY_PATH),
        "queue": load(QUEUE_PATH),
        "reviews": load(REVIEWS_PATH),
        "status": load(STATUS_PATH),
        "structure": load(STRUCTURE_PATH),
        "registry_schema": load(REGISTRY_SCHEMA),
        "queue_schema": load(QUEUE_SCHEMA),
        "reviews_schema": load(REVIEWS_SCHEMA),
        "chapter_review_schema": load(CHAPTER_REVIEW_SCHEMA),
        "review_packets": {
            path: load(ROOT / path)
            for path in load(REVIEWS_PATH).get("review_files", [])
        },
    }


def generation_errors() -> list[str]:
    out: list[str] = []
    try:
        expected_registry, expected_queue, expected_report, expected_dossiers = build()
    except Exception as exc:  # noqa: BLE001 - exact diagnostic belongs in validator output
        return [f"claim-atom regeneration failed: {exc}"]
    if load(REGISTRY_PATH) != expected_registry or load(QUEUE_PATH) != expected_queue:
        out.append("generated registry or queue is stale")
    report_path = ROOT / "docs/claim_atom_registry.md"
    if not report_path.exists() or report_path.read_text(encoding="utf-8") != expected_report:
        out.append("readable claim registry is stale")
    for chapter_id, body in expected_dossiers.items():
        path = ROOT / "evidence_quality/claim_dossiers" / f"{chapter_id}.md"
        if not path.exists() or path.read_text(encoding="utf-8") != body:
            out.append(f"{chapter_id}: claim dossier is stale")
            break
    return out


def main() -> None:
    from admission_guard import canonical_access
    from source_refresh import check_stages

    with canonical_access(ROOT):
        check_stages(ROOT, "claim-census", "scaffold")
        validate_current()


def validate_current() -> None:
    import current_support
    views = current_support.current_support()
    if any(r["claim_id"] != r["parent"] for r in views.values() if r["relation"] == "atom"):
        raise ValueError("indirect support cannot be used as an exact atom")
    failures = generation_errors()
    base = snapshot()
    accepted_states = accepted_upward_states()
    failures.extend(
        errors(
            base,
            check_generation=False,
            accepted_states=accepted_states,
        )
    )

    def check_negative(label: str) -> None:
        if not errors(
            base,
            check_generation=False,
            check_schemas=False,
            accepted_states=accepted_states,
        ):
            failures.append(f"negative mutation accepted: {label}")

    atoms = base["registry"]["atoms"]
    base["registry"]["atoms"] = [row for row in atoms if row["atom_id"] != "asi-is-a-stack-not-a-model.core"]
    check_negative("missing core atom")
    base["registry"]["atoms"] = atoms

    first_atom = atoms[0]
    old_owner = first_atom["owner"]
    first_atom["owner"] = "the-efficient-asi-hypothesis"
    check_negative("owner laundering")
    first_atom["owner"] = old_owner

    old_falsifier = first_atom["falsifier"]
    first_atom["falsifier"] = ""
    check_negative("blank falsifier")
    first_atom["falsifier"] = first_atom["proposition"]
    check_negative("tautological falsifier")
    first_atom["falsifier"] = old_falsifier

    first_atom["required_lanes"].append(dict(first_atom["required_lanes"][0]))
    check_negative("duplicate lane")
    first_atom["required_lanes"].pop()

    old_support = first_atom["support_state"]
    first_atom["support_state"] = "empirical-test-backed"
    check_negative("unsupported P1 promotion")
    first_atom["support_state"] = old_support

    old_review_state = first_atom["review_state"]
    review_counts = base["registry"]["summary"]["review_state_counts"]
    old_candidate_count = review_counts.get("machine_candidate")
    old_status_candidate_count = base["status"]["p1_claim_atom_program"]["structured_machine_candidate_count"]
    first_atom["review_state"] = "machine_candidate"
    review_counts["semantically_reviewed"] -= 1
    review_counts["machine_candidate"] = 1
    base["status"]["p1_claim_atom_program"]["structured_machine_candidate_count"] = 1
    check_negative("completion with candidates")
    first_atom["review_state"] = old_review_state
    review_counts["semantically_reviewed"] += 1
    if old_candidate_count is None:
        review_counts.pop("machine_candidate", None)
    else:
        review_counts["machine_candidate"] = old_candidate_count
    base["status"]["p1_claim_atom_program"]["structured_machine_candidate_count"] = old_status_candidate_count

    prose_candidates = base["queue"]["candidates"]
    base["queue"]["candidates"] = prose_candidates[:-1]
    check_negative("missing prose candidate")
    base["queue"]["candidates"] = prose_candidates

    scope_index = next(
        (
            index
            for index, row in enumerate(atoms)
            if row.get("review_state") == "machine_candidate"
        ),
        0,
    )
    scope_atom = atoms[scope_index]
    old_scope_state = scope_atom["review_state"]
    old_population = scope_atom["scope"]["population"]
    scope_atom["review_state"] = "semantically_reviewed"
    scope_atom["scope"]["population"] = "semantic_review_required"
    check_negative("reviewed scope placeholder")
    scope_atom["review_state"] = old_scope_state
    scope_atom["scope"]["population"] = old_population

    base["registry"]["summary"]["atom_count"] += 1
    check_negative("summary inflation")
    base["registry"]["summary"]["atom_count"] -= 1

    program = base["status"]["p1_claim_atom_program"]
    old_effect = program["support_state_effect"]
    program["support_state_effect"] = "promotion"
    check_negative("support-effect invention")
    program["support_state_effect"] = old_effect

    lineage_path = "evidence_quality/claim_reviews/artifact-graphs-audit-logs-and-replay.json"
    lineage = base["review_packets"][lineage_path]["prose_review_lineage"][0]
    old_sentence = lineage["retired_sentence"]
    lineage["retired_sentence"] += " changed"
    check_negative("retired prose hash laundering")
    lineage["retired_sentence"] = old_sentence

    old_replacements = lineage["replacement_candidate_ids"]
    lineage["replacement_candidate_ids"] = [
        "artifact-graphs-audit-logs-and-replay.prose.000000000000"
    ]
    check_negative("noncurrent prose lineage replacement")
    lineage["replacement_candidate_ids"] = old_replacements
    if failures:
        raise SystemExit("Claim-atom registry validation failed:\n - " + "\n - ".join(failures))
    print(
        f"Claim-atom registry passed: {len(base['registry']['atoms'])} structured atoms, "
        f"{len(base['queue']['candidates'])} prose candidates, {len(base['review_packets'])} generated dossiers, "
        "P1/M1 complete at the activation baseline, no support effect, and 13 rejecting mutations."
    )


if __name__ == "__main__":
    main()
