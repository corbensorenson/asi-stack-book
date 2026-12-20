#!/usr/bin/env python3
"""Build the P1 claim-atom registry and prose-claim adjudication queue.

The manifest supplies the structured claim skeleton. Human/agent semantic
reviews live separately in evidence_quality/claim_atom_reviews.json so generated
artifacts remain reproducible and an unreviewed template cannot masquerade as a
finished claim decomposition.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from admission_guard import canonical_access, ordinary
from projection_files import file_identity, install_file_set
from visual_chapter_source import canonical_chapter_text


ROOT = Path(__file__).resolve().parents[1]
STRUCTURE = ROOT / "book_structure.json"
REVIEWS = ROOT / "evidence_quality/claim_atom_reviews.json"
REGISTRY = ROOT / "evidence_quality/claim_atom_registry.json"
QUEUE = ROOT / "evidence_quality/prose_claim_candidate_queue.json"
REPORT = ROOT / "docs/claim_atom_registry.md"
DOSSIERS = ROOT / "evidence_quality/claim_dossiers"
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
POST_ACTIVATION_PROSE_SECTION_HEADINGS: dict[str, set[str]] = {
    # October 2 current trust description is reviewed by its axiom audit and
    # P7.1c packet. It is outside P1's activation-era prose discovery census.
    "executable-specifications-and-lean-proof-envelope": {
        "Transitive axiom dependencies",
    },
    "human-intent-as-a-formal-input": {
        "Culture and language are part of the intent contract",
    },
    "institutions-international-coordination-and-public-legitimacy": {
        "Competition, liability, insurance, and remedy",
    },
    "security-kernel-and-digital-scifs": {
        "Cryptographic agility and post-quantum migration",
    },
    "model-weight-custody-and-hardware-roots-of-trust": {
        "Post-quantum custody and cryptographic lifetime",
    },
    "ai-deployment-transition-distribution-and-human-agency": {
        "Concentration, bottlenecks, and effective exit",
    },
    "learning-theory-generalization-and-scaling-science": {
        "No-free-lunch, identifiability, and the assumption ledger",
    },
    "physical-compute-infrastructure-energy-and-environmental-constraints": {
        "Beyond digital accelerators: end-to-end substrate accounting",
    },
    "benchmark-ratchets-and-anti-goodhart-evidence": {
        "The language-by-task denominator",
        "LocusBench and Placement Regret",
    },
    "recursive-self-improvement-boundaries": {
        "Non-Self-Ratifying Meta-Compilation",
    },
    "cognitive-compilation-and-semantic-ir": {
        "Placement Before Compilation",
    },
    "durable-semantic-memory-and-knowledge-lattices": {
        "Memory as a Persistence Locus",
    },
    "procedural-memory-and-cognitive-loop-closure": {
        "From Repetition to Adjudicated Procedure",
    },
    "readiness-gates-residual-escrow-and-quarantine": {
        "Realization-Relative Qualification",
    },
    "data-engines-continual-learning-and-unlearning": {
        "Cross-Surface Persistence and Unlearning",
    },
    "resource-economics-and-token-budgets": {
        "Persistence Carrying Cost and Adaptation Debt",
    },
}

SINGLE_ROLES = (
    ("core", "core_claim"),
    ("problem", "problem"),
    ("insufficiency", "insufficient"),
    ("minimum", "minimal_implementation"),
    ("beyond_sota", "beyond_state_of_art"),
)
LIST_ROLES = (
    ("mechanism", "mechanism"),
    ("interface", "interfaces"),
    ("invariant", "invariants"),
    ("failure_mode", "failure_modes"),
)
CLAIM_CUES = re.compile(
    r"\b(should|must|cannot|can only|requires?|required|necessary|sufficient|"
    r"ensures?|guarantees?|prevents?|improves?|reduces?|increases?|outperforms?|"
    r"better than|safer than|faster than|more efficient|scales?|transfers?|"
    r"causes?|leads to|demonstrates?|measures?|proves?|establishes?|shows?)\b",
    re.IGNORECASE,
)
SUPPORT_STATES = {
    "unsupported", "argument", "source-derived", "prototype-backed",
    "synthetic-test-backed", "empirical-test-backed",
    "external-literature-backed", "deprecated", "refuted",
}
LANES = {
    "formal", "executable", "empirical", "causal", "transfer",
    "source-synthesis", "normative",
}


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def dump(data: Any) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def dump_registry(registry: dict[str, Any]) -> str:
    """Keep ordinary JSON and one diffable line per atom without repeated indentation."""
    def compact(value: Any) -> str:
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)

    fields = []
    for key, value in registry.items():
        if key == "atoms":
            body = "[\n" + ",\n".join(compact(atom) for atom in value) + "\n]"
        else:
            body = compact(value)
        fields.append(f"{compact(key)}: {body}")
    return "{\n" + ",\n".join(fields) + "\n}\n"


def chapters(structure: dict[str, Any]) -> list[dict[str, Any]]:
    # The working projection and original P1 receipt have different chapter sets.
    # Supplemental reviews retain their own owners.
    return [
        chapter
        for part in structure["parts"]
        for chapter in part["chapters"]
        if chapter.get("id") not in POST_ACTIVATION_EXPANSION_IDS
    ]


def compact(value: str) -> str:
    return " ".join(value.split()).strip()


def lanes_for(role: str, proposition: str, has_proofs: bool) -> list[str]:
    mapping = {
        "core": ["source-synthesis", "normative", "executable"],
        "problem": ["source-synthesis", "normative"],
        "insufficiency": ["source-synthesis", "transfer"],
        "mechanism": ["executable", "normative"],
        "interface": ["formal", "executable"],
        "invariant": ["formal", "executable"],
        "failure_mode": ["source-synthesis", "executable", "causal"],
        "minimum": ["executable", "normative"],
        "beyond_sota": ["source-synthesis", "empirical", "transfer", "normative"],
        "formal_target": ["formal", "executable"],
        "prose": ["source-synthesis"],
    }
    result = list(mapping[role])
    lower = proposition.casefold()
    if role == "core" and has_proofs:
        result.append("formal")
    if any(word in lower for word in ("improv", "reduc", "increas", "faster", "efficient", "quality", "latency", "cost")):
        result.extend(["empirical", "causal"])
    if any(word in lower for word in ("transfer", "general", "across model", "deployment", "open-world", "sota", "state of the art")):
        result.append("transfer")
    return list(dict.fromkeys(result))


def falsifier_for(role: str, proposition: str) -> str:
    templates = {
        "core": "A reachable counterexample or competent full-attempt result defeats a load-bearing atom, or the complete proposition cannot be operationalized without narrowing.",
        "problem": "The named problem is absent, immaterial, or already closed throughout the declared population and environment.",
        "insufficiency": "A current matched approach supplies every allegedly missing property at the declared scope and cost without importing the proposed mechanism.",
        "mechanism": "The mechanism cannot be implemented with its named boundary, or matched ablation shows the claimed behavior does not depend on it.",
        "interface": "A valid reachable trace crosses the interface while violating the proposition, or a declared consumer accepts the violation.",
        "invariant": "A reachable state or trace satisfies the declared assumptions and violates the proposition.",
        "failure_mode": "No reachable mechanism links the condition to the named failure in the declared scope, or calibrated observation places it below the preregistered materiality threshold.",
        "minimum": "The proposed minimum artifact cannot exercise every named contract element or requires an omitted component to produce an honest receipt.",
        "beyond_sota": "The exact target fails its preregistered comparator, joint-frontier, robustness, or transfer gate.",
        "formal_target": "A checked countermodel satisfies the stated assumptions and negates the target, or the formal model cannot represent the target without changing its meaning.",
        "prose": "Semantic review must define an observation that contradicts this sentence before it can become a material atom.",
    }
    return templates[role]


def type_for(role: str) -> str:
    return {
        "core": "composite",
        "problem": "source-synthesis",
        "insufficiency": "composite",
        "mechanism": "composite",
        "interface": "executable",
        "invariant": "formal",
        "failure_mode": "causal",
        "minimum": "executable",
        "beyond_sota": "composite",
        "formal_target": "formal",
        "prose": "untyped",
    }[role]


def proposition_for(role: str, text: str, title: str) -> str:
    text = compact(text)
    if role == "failure_mode":
        return f"For {title}, a material failure mode is: {text}"
    if role == "minimum":
        return f"The smallest honest implementation boundary for {title} is: {text}"
    return text


def atom_id(chapter_id: str, role: str, ordinal: int, tag: str | None = None) -> str:
    if role == "core":
        return f"{chapter_id}.core"
    if role == "formal_target" and tag:
        suffix = re.sub(r"[^a-z0-9]+", "-", tag.casefold().removeprefix("lean:")).strip("-")
        return f"{chapter_id}.formal.{suffix}"
    return f"{chapter_id}.{role}.{ordinal:03d}"


def default_atom(chapter: dict[str, Any], role: str, ordinal: int, raw: str, *, tag: str | None = None) -> dict[str, Any]:
    chapter_id = chapter["id"]
    proposition = proposition_for(role, raw, chapter["title"])
    required_lanes = lanes_for(role, proposition, bool(chapter.get("proof_targets")))
    current = "research_target" if role == "beyond_sota" else "retain_argument_pending_full_attempt"
    if role == "formal_target":
        current = "unadjudicated_formal_obligation"
    return {
        "atom_id": atom_id(chapter_id, role, ordinal, tag),
        "chapter_id": chapter_id,
        "chapter_title": chapter["title"],
        "owner": chapter_id,
        "role": role,
        "ordinal": ordinal,
        "manifest_pointer": tag or role,
        "proposition": proposition,
        "proposition_type": type_for(role),
        "claim_label": chapter["claim_label"] if role == "core" else "Design rationale",
        "support_state": chapter["evidence_level"] if role == "core" else "argument",
        "current_disposition": current,
        "review_state": "machine_candidate",
        "scope": {
            "population": "semantic_review_required",
            "environment": "semantic_review_required",
            "model": "semantic_review_required",
            "authority": "Corben Sorenson; chapter owner records operational authority",
            "time": "current roadmap campaign; comparator dates must be frozen before outcome work",
            "artifact": chapter["file"],
        },
        "assumptions": ["Semantic review must replace this generated assumption placeholder."],
        "dependencies": [f"{chapter_id}.core"] if role not in {"core", "problem", "insufficiency"} else [],
        "strongest_counterclaim": f"The proposition is unnecessary, false, or too broad in its eventual declared scope: {proposition}",
        "falsifier": falsifier_for(role, proposition),
        "required_lanes": [
            {"lane": lane, "necessity": f"Required by the generated {role} classification; semantic review must confirm or replace this reason."}
            for lane in required_lanes
        ],
        "evidence_refs": {
            "chapter": chapter["file"],
            # Prose ordinals count scanner matches. The source line is in
            # manifest_pointer, and the manifest owns only the chapter.
            "manifest": (
                f"book_structure.json#chapter:{chapter_id}" if role == "prose"
                else f"book_structure.json#chapter:{chapter_id}/{role}:{ordinal}"
            ),
            "source_mappings": f"book_structure.json#chapter:{chapter_id}/claim_source_mappings",
            "proof_targets": f"proofs/proof_manifest.json#chapter:{chapter_id}" if role in {"core", "invariant", "interface", "formal_target"} else None,
            "test_specs": f"appendices/E_codex_test_specs.qmd#chapter:{chapter_id}" if role in {"core", "mechanism", "interface", "invariant", "minimum", "formal_target"} else None,
        },
        "contrary_evidence": [],
        "known_confounds": list(chapter.get("open_evidence_gaps", [])),
        "acceptance_criteria": ["All semantically required lanes pass prospectively frozen, claim-specific gates at the declared scope."],
        "narrowing_criteria": ["Only a strict subset of the population, mechanism, artifact, environment, or load-bearing atoms is established."],
        "refutation_criteria": ["A competent full attempt meets the recorded falsifier or fails a required exact gate."],
        "deprecation_criteria": ["The proposition becomes obsolete, duplicate, superseded, or non-load-bearing and every consumer is migrated."],
        "promotion_ceiling": "argument_until_semantic_review_and_accepted_evidence_transition",
        "reproduction": {
            "command": None,
            "environment_lock": None,
            "artifact_digest": None,
            "evaluator_identity": None,
        },
        "terminal_disposition": None,
        "residual": {
            "owner": chapter_id,
            "next_unblocking_condition": "Complete semantic review, freeze exact scope and gates, then run every applicable lane.",
        },
        "non_claims": [
            "Registry inclusion does not establish the proposition.",
            "Machine-generated typing, scope, lanes, or falsifiers are not a completed semantic review.",
            "No support state changes without a separate accepted evidence-transition record.",
        ],
    }


def apply_review(atom: dict[str, Any], review: dict[str, Any]) -> dict[str, Any]:
    allowed = {
        "proposition", "proposition_type", "claim_label", "support_state",
        "current_disposition", "review_state", "scope", "assumptions",
        "dependencies", "strongest_counterclaim", "falsifier",
        "required_lanes", "evidence_refs", "contrary_evidence",
        "known_confounds", "acceptance_criteria", "narrowing_criteria",
        "refutation_criteria", "deprecation_criteria", "promotion_ceiling",
        "reproduction", "terminal_disposition", "residual", "non_claims",
    }
    unknown = sorted(set(review) - allowed)
    if unknown:
        raise ValueError(f"{atom['atom_id']}: unknown review fields: {unknown}")
    atom.update(review)
    return atom


def strip_nonprose(
    body: str, excluded_section_headings: set[str] | None = None
) -> list[tuple[int, str]]:
    lines = body.splitlines()
    output: list[tuple[int, str]] = []
    excluded_section_headings = excluded_section_headings or set()
    in_front = bool(lines and lines[0].strip() == "---")
    in_fence = False
    in_post_p1_reconciliation = False
    excluded_heading_level: int | None = None
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        heading = re.match(r"^(#{2,6})\s+(.+?)\s*$", stripped)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2)
            if excluded_heading_level is not None and level <= excluded_heading_level:
                excluded_heading_level = None
            if title in excluded_section_headings:
                excluded_heading_level = level
            continue
        if excluded_heading_level is not None:
            continue
        if stripped == "<!-- P7-EVIDENCE-RECONCILIATION:START -->":
            in_post_p1_reconciliation = True
            continue
        if stripped == "<!-- P7-EVIDENCE-RECONCILIATION:END -->":
            in_post_p1_reconciliation = False
            continue
        # P1 is the frozen activation-era claim discovery audit. The generated
        # P7 evidence/disposition packet is a later authoritative projection of
        # those owned atoms, not a source of new activation-era prose claims.
        if in_post_p1_reconciliation:
            continue
        if number == 1 and in_front:
            continue
        if in_front:
            if stripped == "---":
                in_front = False
            continue
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not stripped or stripped.startswith(("#", "|", "<!--", ":::")):
            continue
        stripped = re.sub(r"^[-*+]\s+", "", stripped)
        stripped = re.sub(r"^\d+\.\s+", "", stripped)
        output.append((number, stripped))
    return output


def prose_candidates(chapter: dict[str, Any], manifest_texts: set[str]) -> list[dict[str, Any]]:
    body = canonical_chapter_text(ROOT / chapter["file"])
    result: list[dict[str, Any]] = []
    seen: set[str] = set()
    for line, text in strip_nonprose(
        body, POST_ACTIVATION_PROSE_SECTION_HEADINGS.get(chapter["id"], set())
    ):
        # A link can supply the subject or even the verb of a claim. Keep the
        # visible words and omit the destination before splitting into sentences.
        text = re.sub(r"\[([^\]\n]+)\]\((?:[^()\n]|\([^()\n]*\))*\)", r"\1", text)
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z`*])", text):
            sentence = compact(sentence)
            if len(sentence.split()) < 6 or len(sentence) > 800:
                continue
            cues = sorted({match.group(0).casefold() for match in CLAIM_CUES.finditer(sentence)})
            if not cues:
                continue
            normalized = re.sub(r"[^a-z0-9]+", " ", sentence.casefold()).strip()
            if normalized in manifest_texts or normalized in seen:
                continue
            seen.add(normalized)
            digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:12]
            result.append({
                "candidate_id": f"{chapter['id']}.prose.{digest}",
                "chapter_id": chapter["id"],
                "source": f"{chapter['file']}:{line}",
                "sentence": sentence,
                "cues": cues,
                "review_state": "pending_materiality_adjudication",
                "allowed_dispositions": ["material_atom", "nonmaterial_explanation", "duplicate_of_atom", "editorial_or_question", "historical_or_source_report"],
            })
    return result


def render_challenges(entries: list[dict[str, Any]]) -> list[str]:
    if not entries:
        return []
    lines = ["## Open scope questions", "",
             "A recorded result and a challenge to its interpretation can coexist. "
             "The review below preserves the original decision.", ""]
    for item in entries:
        lines.extend([
            f"### {item['title']}", "",
            f"Claim `{item['atom_id']}` · {item['recorded_on']} · "
            f"[Accepted decision](../../{item['transition_path']})", "",
            f"**What the decision covers.** {item['accepted_scope']}", "",
            f"**Objection.** {item['objection']}", "", item["origin"], "",
            f"**Who can judge it?** {item['reviewer_scope']}", "", item["missing_evidence"], "",
            f"**Disposition.** {item['decision']}", "",
            f"**What would change it?** {item['revisit']}", "",
            f"Review owner · `{item['owner']}` · "
            "[How to submit or revise a challenge](../../docs/living_update_workflow.md#keep-an-objection-with-a-result)", "",
        ])
    lines.extend(["## Chapter propositions", ""])
    return lines


def build() -> tuple[dict[str, Any], dict[str, Any], str, dict[str, str]]:
    structure = load(STRUCTURE)
    review_data = load(REVIEWS)
    chapter_defaults = review_data.get("chapter_defaults", {})
    atom_reviews = review_data.get("atom_reviews", {})
    prose_reviews = review_data.get("prose_candidate_dispositions", {})
    review_paths = {}
    challenges = {}
    for review_file in review_data.get("review_files", []):
        packet = load(ROOT / review_file)
        chapter_id = packet.get("chapter_id")
        if not isinstance(chapter_id, str) or not chapter_id:
            raise ValueError(f"{review_file}: missing chapter_id")
        if chapter_id in chapter_defaults:
            raise ValueError(f"{review_file}: duplicate chapter defaults for {chapter_id}")
        challenges[chapter_id] = packet.get("scope_challenges", [])
        review_paths[chapter_id] = review_file
        chapter_defaults[chapter_id] = packet.get("chapter_defaults", {})
        for atom_id, review in packet.get("atom_reviews", {}).items():
            if atom_id in atom_reviews:
                raise ValueError(f"{review_file}: duplicate atom review {atom_id}")
            atom_reviews[atom_id] = review
        for candidate_id, disposition in packet.get("prose_candidate_dispositions", {}).items():
            if candidate_id in prose_reviews:
                raise ValueError(f"{review_file}: duplicate prose disposition {candidate_id}")
            prose_reviews[candidate_id] = disposition
    all_atoms: list[dict[str, Any]] = []
    all_candidates: list[dict[str, Any]] = []
    dossier_atoms: dict[str, list[dict[str, Any]]] = defaultdict(list)
    known_atom_ids: set[str] = set()
    known_candidate_ids: set[str] = set()

    for chapter in chapters(structure):
        chapter_atoms: list[dict[str, Any]] = []
        manifest_norm: set[str] = set()
        for role, key in SINGLE_ROLES:
            raw = chapter.get(key)
            if isinstance(raw, str) and compact(raw):
                chapter_atoms.append(default_atom(chapter, role, 1, raw))
                manifest_norm.add(re.sub(r"[^a-z0-9]+", " ", compact(raw).casefold()).strip())
        for role, key in LIST_ROLES:
            for ordinal, raw in enumerate(chapter.get(key, []), 1):
                chapter_atoms.append(default_atom(chapter, role, ordinal, str(raw)))
                manifest_norm.add(re.sub(r"[^a-z0-9]+", " ", compact(str(raw)).casefold()).strip())
        for ordinal, row in enumerate(chapter.get("proof_targets", []), 1):
            if row.get("tag") in POST_ACTIVATION_FORMAL_TARGETS:
                continue
            raw = row.get("target", "")
            chapter_atoms.append(default_atom(chapter, "formal_target", ordinal, raw, tag=row.get("tag")))
            manifest_norm.add(re.sub(r"[^a-z0-9]+", " ", compact(raw).casefold()).strip())

        for atom in chapter_atoms:
            if atom["atom_id"] in POST_ACTIVATION_ATOM_IDS:
                continue
            if atom["atom_id"] in known_atom_ids:
                raise ValueError(f"duplicate atom ID: {atom['atom_id']}")
            known_atom_ids.add(atom["atom_id"])
            if chapter["id"] in chapter_defaults:
                atom = apply_review(atom, chapter_defaults[chapter["id"]])
            if atom["atom_id"] in atom_reviews:
                atom = apply_review(atom, atom_reviews[atom["atom_id"]])
            if atom["support_state"] not in SUPPORT_STATES:
                raise ValueError(f"{atom['atom_id']}: invalid support state")
            for lane in atom["required_lanes"]:
                if lane.get("lane") not in LANES:
                    raise ValueError(f"{atom['atom_id']}: invalid lane {lane.get('lane')!r}")
            all_atoms.append(atom)
            dossier_atoms[chapter["id"]].append(atom)

        for prose_ordinal, candidate in enumerate(prose_candidates(chapter, manifest_norm), 1):
            candidate_id = candidate["candidate_id"]
            if candidate_id in known_candidate_ids:
                raise ValueError(f"duplicate prose candidate ID: {candidate_id}")
            known_candidate_ids.add(candidate_id)
            candidate["disposition_rationale"] = None
            candidate["target_atom_id"] = None
            if candidate_id in prose_reviews:
                disposition = prose_reviews[candidate_id]
                candidate["review_state"] = disposition["state"]
                candidate["disposition_rationale"] = disposition["rationale"]
                candidate["target_atom_id"] = disposition.get("target_atom_id")
            all_candidates.append(candidate)
            if candidate["review_state"] == "material_atom":
                if candidate_id not in atom_reviews:
                    raise ValueError(f"{candidate_id}: material prose candidate lacks atom semantic review")
                prose_atom = default_atom(chapter, "prose", prose_ordinal, candidate["sentence"])
                prose_atom["atom_id"] = candidate_id
                prose_atom["manifest_pointer"] = candidate["source"]
                if chapter["id"] in chapter_defaults:
                    prose_atom = apply_review(prose_atom, chapter_defaults[chapter["id"]])
                prose_atom = apply_review(prose_atom, atom_reviews[candidate_id])
                if prose_atom["review_state"] == "machine_candidate":
                    raise ValueError(f"{candidate_id}: material prose atom remains a machine candidate")
                if candidate_id in known_atom_ids:
                    raise ValueError(f"duplicate atom ID: {candidate_id}")
                known_atom_ids.add(candidate_id)
                all_atoms.append(prose_atom)
                dossier_atoms[chapter["id"]].append(prose_atom)

    unknown_reviews = sorted(set(atom_reviews) - known_atom_ids)
    unknown_prose = sorted(set(prose_reviews) - known_candidate_ids)
    if unknown_reviews or unknown_prose:
        raise ValueError(f"stale review IDs: atoms={unknown_reviews[:5]} prose={unknown_prose[:5]}")

    role_counts = Counter(atom["role"] for atom in all_atoms)
    review_counts = Counter(atom["review_state"] for atom in all_atoms)
    candidate_counts = Counter(row["review_state"] for row in all_candidates)
    registry = {
        "schema_version": "asi_stack.claim_atom_registry.v0",
        "roadmap_id": "asi-stack-post-v2-3-claim-proof-sota-challenge-2026-07-14",
        "source_of_truth": "book_structure.json plus evidence_quality/claim_atom_reviews.json",
        "generation_policy": {
            "manifest_roles_included": [role for role, _ in SINGLE_ROLES + LIST_ROLES] + ["formal_target"],
            "codex_tests_are_evidence_refs_not_claims": True,
            "open_evidence_gaps_are_confounds_not_claims": True,
            "prose_only_claims_require_separate_materiality_adjudication": True,
            "machine_candidates_block_P1_completion": True,
            "post_activation_structured_atoms_excluded": sorted(POST_ACTIVATION_ATOM_IDS),
            "post_activation_prose_sections_excluded": {
                chapter_id: sorted(headings)
                for chapter_id, headings in sorted(
                    POST_ACTIVATION_PROSE_SECTION_HEADINGS.items()
                )
            },
        },
        "summary": {
            "chapter_count": len(chapters(structure)),
            "atom_count": len(all_atoms),
            "role_counts": dict(sorted(role_counts.items())),
            "review_state_counts": dict(sorted(review_counts.items())),
            "prose_candidate_count": len(all_candidates),
            "prose_review_state_counts": dict(sorted(candidate_counts.items())),
            "support_state_effect": "none",
        },
        "atoms": all_atoms,
        "non_claims": [
            "Registry generation does not prove, promote, refute, or deprecate any claim.",
            "Machine candidates are a coverage surface, not completed semantic decomposition.",
            "Codex tests, theorem tags, citations, and source IDs remain evidence pointers whose scope must be adjudicated separately.",
        ],
    }
    queue = {
        "schema_version": "asi_stack.prose_claim_candidate_queue.v0",
        "scanner": "modal and outcome-bearing sentence cue scan; candidates require semantic adjudication",
        "summary": {
            "chapter_count": len(chapters(structure)),
            "candidate_count": len(all_candidates),
            "review_state_counts": dict(sorted(candidate_counts.items())),
        },
        "candidates": all_candidates,
        "non_claims": [
            "A scanner candidate is not automatically a material claim.",
            "A sentence omitted by the scanner is not automatically immaterial.",
            "P1 completion requires chapter-level semantic review in addition to this heuristic queue.",
        ],
    }

    total_chapters = sum(len(part["chapters"]) for part in structure["parts"])
    reviewed = len(chapters(structure))
    report_lines = [
        "# Claim-Atom Registry",
        "",
        "Use this index to find a claim, check its review and follow the evidence that could change its status.",
        "",
        f"This [registry](../evidence_quality/claim_atom_registry.json) and its [review files](../evidence_quality/claim_atom_reviews.json) "
        f"cover **{reviewed} of the {total_chapters} current technical chapters**. An empty queue applies only to the scanned material.",
        "",
        f"Looking for one of the other {total_chapters - reviewed} chapters? "
        "Use the [supplemental records and open questions](reader_manuscript_review.md#which-chapters-does-the-claim-registry-cover). "
        "For the current conclusion of any Reader unit, open the [Reader crosswalk](../editions/reader_manuscript/current/conclusion_claim_crosswalk.json). "
        "The [original P1 decision](post_v2_3_claim_proof_and_sota_challenge_roadmap.md) has its own historical scope.",
        "",
        "## Coverage summary",
        "",
        f"- Chapters in this registry: {reviewed}",
        f"- Structured manifest atoms: {len(all_atoms)}",
        f"- Machine candidates awaiting semantic atom review: {review_counts.get('machine_candidate', 0)}",
        f"- Prose-only candidates awaiting materiality adjudication: {candidate_counts.get('pending_materiality_adjudication', 0)}",
        "- Support-state effect: none",
        "",
        "| Role | Atoms |",
        "|---|---:|",
    ]
    report_lines.extend(f"| `{role}` | {count} |" for role, count in sorted(role_counts.items()))
    report_lines.extend([
        "",
        "## Chapter review board",
        "",
        "| Chapter | Structured atoms | Machine candidates | Prose candidates pending | Dossier |",
        "|---|---:|---:|---:|---|",
    ])
    prose_by_chapter = Counter(row["chapter_id"] for row in all_candidates if row["review_state"] == "pending_materiality_adjudication")
    dossiers: dict[str, str] = {}
    for chapter in chapters(structure):
        rows = dossier_atoms[chapter["id"]]
        pending = sum(row["review_state"] == "machine_candidate" for row in rows)
        report_lines.append(f"| {chapter['title']} | {len(rows)} | {pending} | {prose_by_chapter[chapter['id']]} | [Review](../evidence_quality/claim_dossiers/{chapter['id']}.md) |")
        review_path = review_paths.get(chapter["id"], REVIEWS.relative_to(ROOT).as_posix())
        dossier = [
            f"# Claim Dossier: {chapter['title']}", "",
            f"Chapter ID: `{chapter['id']}`", "",
            f"Awaiting review in this chapter — {pending} structured candidates and {prose_by_chapter[chapter['id']]} prose candidates.", "",
            f"Core support state: `{chapter['evidence_level']}`", "",
            f"[Read the chapter](../../{chapter['file']}) · [Check the review](../../{review_path}) · [Compare chapters](../../docs/claim_atom_registry.md)", "",
            *render_challenges(challenges.get(chapter["id"], [])),
            "| Atom | Role | Type | Review | Proposition |",
            "|---|---|---|---|---|",
        ]
        for atom in rows:
            proposition = atom["proposition"].replace("|", "\\|")
            dossier.append(f"| `{atom['atom_id']}` | `{atom['role']}` | `{atom['proposition_type']}` | `{atom['review_state']}` | {proposition} |")
        dossier.extend([
            "", "## Check a proposition", "",
            "Look up its atom ID in the [registry](../claim_atom_registry.json). Compare the scope and falsifier with what the cited test measured. An empty review queue cannot establish support or rule out a missed claim.", "",
            "## Non-claims", "",
            "- This dossier does not establish semantic adequacy, implementation behavior, empirical benefit, transfer, safety, or SOTA status.",
            "- All support movement requires a separate accepted evidence-transition record.", "",
        ])
        dossiers[chapter["id"]] = "\n".join(dossier)
    report_lines.extend([
        "", "## P1 completion boundary", "",
        "A zero count means the listed queue has no pending entries. The scanner can miss a claim or split one across lines. Check the chapter against its semantic review and inspect each material proposition’s scope, assumptions, rival explanation, falsifier, evidence and remaining uncertainty. Only an accepted evidence transition can change support.", "",
    ])
    return registry, queue, "\n".join(report_lines), dossiers


# The compact registry alone occupies about 48 MiB. This covers the queue,
# report and chapter dossiers as well, without copying the whole repository.
MAX_OUTPUT_BYTES = 80 * 1024 * 1024


def candidate() -> tuple[dict[Path, str], str]:
    registry, queue, report, dossiers = build()
    expected = {REGISTRY: dump_registry(registry), QUEUE: dump(queue), REPORT: report}
    for chapter_id, body in dossiers.items():
        if not chapter_id or Path(chapter_id).name != chapter_id or chapter_id in {".", ".."}:
            raise ValueError(f"invalid claim dossier name: {chapter_id}")
        expected[DOSSIERS / f"{chapter_id}.md"] = body
    extra = [str(path.relative_to(ROOT)) for path in DOSSIERS.glob("*.md")
             if path not in expected and path.stem not in POST_ACTIVATION_EXPANSION_IDS]
    if extra:
        raise ValueError(f"unexpected claim dossiers require review: {extra[:10]}")
    summary = (f"{registry['summary']['atom_count']} structured atoms, "
               f"{queue['summary']['candidate_count']} prose candidates, {len(dossiers)} dossiers.")
    return expected, summary


def synchronize(check: bool, *, recover: bool = False) -> None:
    from source_refresh import check_stages
    check_stages(ROOT, "scaffold")
    stage = ROOT / "build/.claim-census-incomplete"
    ordinary(stage)
    ordinary(DOSSIERS)
    if recover:
        from projection_recovery import resume
        expected, summary = candidate()
        count = resume(ROOT, stage, REGISTRY, expected, lambda: candidate()[0], limit=MAX_OUTPUT_BYTES)
        print(f"Resumed {count} claim-atom files. {summary}")
        return
    if stage.exists():
        raise ValueError(f"inspect the interrupted claim registry at {stage} before using --resume")
    paths = [REGISTRY, QUEUE, REPORT, *(p for p in DOSSIERS.glob("*.md")
                                       if p.stem not in POST_ACTIVATION_EXPANSION_IDS)]
    before = {path: file_identity(path, MAX_OUTPUT_BYTES) for path in paths}
    expected, summary = candidate()
    if check:
        stale = [str(path.relative_to(ROOT)) for path, body in expected.items()
                 if not before.get(path) or before[path][-1] != hashlib.sha256(body.encode()).hexdigest()]
        if stale:
            raise SystemExit(f"claim-atom artifacts stale: stale={stale[:10]}")
        print(f"Claim-atom artifacts current: {summary}")
        return
    count = install_file_set(ROOT, stage, REGISTRY, expected, lambda: candidate()[0],
                             expected=before, limit=MAX_OUTPUT_BYTES)
    print(f"Updated {count} claim-atom files. {summary}")


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--resume", action="store_true", help="finish an interrupted matching refresh")
    args = parser.parse_args()
    with canonical_access(ROOT, write=not args.check):
        synchronize(args.check, recover=args.resume)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Claim registry refresh refused: {error}") from error
