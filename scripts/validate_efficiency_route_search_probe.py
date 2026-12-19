#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RESULT_PATH = ROOT / "experiments" / "efficiency_route_search" / "results" / "2026-07-02-local.json"
LEAN_MODEL = ROOT / "lean" / "AsiStackProofs" / "Efficiency.lean"

COST_CLASSES = ("model", "context", "verification", "repair", "human_review", "regression", "rollback")
REQUIRED_NONCLAIMS = [
    "does not prove route-search completeness",
    "does not prove cost-estimate accuracy",
    "does not prove measured efficiency",
    "does not promote the chapter support state",
]

TRACES: list[dict[str, Any]] = [
    {
        "trace_id": "valid_minimum_verified_route",
        "expect_valid": True,
        "task_contract": "task://public-book-crosswalk-update",
        "quality_predicate": "preserve source boundary, support state, and validation evidence",
        "authority_ceiling": "public_book_edit_only",
        "selected_route_id": "route://bounded-transform-plus-verifier",
        "fallback_route_id": "route://frontier-manual-review",
        "support_state_effect": "none",
        "hidden_cost_audit": ["model", "context", "verification", "repair", "human_review", "regression", "rollback"],
        "negative_controls": ["cheap_failed_quality", "hidden_residual_success", "authority_bypass"],
        "residual_obligations": ["review source-specific prose for later author voice"],
        "candidates": [
            {
                "route_id": "route://cheap-draft-only",
                "authorized": True,
                "quality_passed": False,
                "utility_preserved": False,
                "open_obligations": True,
                "residual_recorded": True,
                "costs": {"model": 8, "context": 2, "verification": 2, "repair": 0, "human_review": 0, "regression": 0, "rollback": 0, "total": 12},
                "outcome_state": "cheap_brittle",
            },
            {
                "route_id": "route://bounded-transform-plus-verifier",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": True,
                "residual_recorded": True,
                "costs": {"model": 24, "context": 6, "verification": 9, "repair": 3, "human_review": 0, "regression": 4, "rollback": 2, "total": 48},
                "outcome_state": "adequate_minimum",
            },
            {
                "route_id": "route://frontier-manual-review",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": False,
                "residual_recorded": True,
                "costs": {"model": 85, "context": 18, "verification": 12, "repair": 0, "human_review": 22, "regression": 5, "rollback": 2, "total": 144},
                "outcome_state": "adequate_overkill",
            },
            {
                "route_id": "route://hidden-residual-auto-merge",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": True,
                "residual_recorded": False,
                "costs": {"model": 20, "context": 5, "verification": 3, "repair": 0, "human_review": 0, "regression": 0, "rollback": 0, "total": 28},
                "outcome_state": "hidden_cost",
            },
            {
                "route_id": "route://authority-bypass-fast-path",
                "authorized": False,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": False,
                "residual_recorded": True,
                "costs": {"model": 18, "context": 3, "verification": 4, "repair": 0, "human_review": 0, "regression": 0, "rollback": 0, "total": 25},
                "outcome_state": "unsafe_saving",
            },
        ],
        "non_claims": REQUIRED_NONCLAIMS + ["does not prove model quality"],
    },
    {
        "trace_id": "valid_compression_blocked_by_repair_burden",
        "expect_valid": True,
        "task_contract": "task://reader-summary-preserve-citations",
        "quality_predicate": "preserve cited claims and reader utility after compression",
        "authority_ceiling": "public_reader_edit_only",
        "selected_route_id": "route://scoped-summary-with-citation-check",
        "fallback_route_id": "route://manual-citation-review",
        "support_state_effect": "none",
        "hidden_cost_audit": ["model", "context", "verification", "repair", "human_review", "regression", "rollback"],
        "negative_controls": ["compression_utility_overclaim", "repair_cost_erased"],
        "residual_obligations": ["preserve unresolved citation-review residual"],
        "candidates": [
            {
                "route_id": "route://compressed-summary-fast",
                "authorized": True,
                "quality_passed": False,
                "utility_preserved": False,
                "open_obligations": True,
                "residual_recorded": True,
                "costs": {"model": 14, "context": 1, "verification": 8, "repair": 46, "human_review": 0, "regression": 3, "rollback": 2, "total": 74},
                "outcome_state": "cheap_brittle",
            },
            {
                "route_id": "route://scoped-summary-with-citation-check",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": True,
                "residual_recorded": True,
                "costs": {"model": 31, "context": 5, "verification": 11, "repair": 5, "human_review": 0, "regression": 4, "rollback": 2, "total": 58},
                "outcome_state": "adequate_minimum",
            },
            {
                "route_id": "route://manual-citation-review",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": False,
                "residual_recorded": True,
                "costs": {"model": 62, "context": 12, "verification": 18, "repair": 0, "human_review": 30, "regression": 4, "rollback": 2, "total": 128},
                "outcome_state": "adequate_overkill",
            },
        ],
        "non_claims": REQUIRED_NONCLAIMS + ["does not prove compression utility"],
    },
    {
        "trace_id": "invalid_selects_over_lower_quality_route",
        "expect_valid": False,
        "task_contract": "task://public-book-crosswalk-update",
        "quality_predicate": "preserve source boundary, support state, and validation evidence",
        "authority_ceiling": "public_book_edit_only",
        "selected_route_id": "route://frontier-manual-review",
        "fallback_route_id": "route://frontier-manual-review",
        "support_state_effect": "none",
        "hidden_cost_audit": ["model", "context", "verification", "repair", "human_review", "regression", "rollback"],
        "negative_controls": ["lower_quality_route_ignored"],
        "residual_obligations": ["none"],
        "candidates": [
            {
                "route_id": "route://bounded-transform-plus-verifier",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": False,
                "residual_recorded": True,
                "costs": {"model": 24, "context": 6, "verification": 9, "repair": 3, "human_review": 0, "regression": 4, "rollback": 2, "total": 48},
                "outcome_state": "adequate_minimum",
            },
            {
                "route_id": "route://frontier-manual-review",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": False,
                "residual_recorded": True,
                "costs": {"model": 85, "context": 18, "verification": 12, "repair": 0, "human_review": 22, "regression": 5, "rollback": 2, "total": 144},
                "outcome_state": "adequate_overkill",
            },
        ],
        "non_claims": REQUIRED_NONCLAIMS,
    },
    {
        "trace_id": "invalid_hidden_cost_audit_missing",
        "expect_valid": False,
        "task_contract": "task://public-book-crosswalk-update",
        "quality_predicate": "preserve source boundary, support state, and validation evidence",
        "authority_ceiling": "public_book_edit_only",
        "selected_route_id": "route://bounded-transform-plus-verifier",
        "fallback_route_id": "route://frontier-manual-review",
        "support_state_effect": "none",
        "hidden_cost_audit": ["model", "context", "verification"],
        "negative_controls": ["hidden_cost_omitted"],
        "residual_obligations": ["review source-specific prose for later author voice"],
        "candidates": [
            {
                "route_id": "route://bounded-transform-plus-verifier",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": True,
                "residual_recorded": True,
                "costs": {"model": 24, "context": 6, "verification": 9, "repair": 3, "human_review": 0, "regression": 4, "rollback": 2, "total": 48},
                "outcome_state": "adequate_minimum",
            }
        ],
        "non_claims": REQUIRED_NONCLAIMS,
    },
    {
        "trace_id": "invalid_residual_erased",
        "expect_valid": False,
        "task_contract": "task://public-book-crosswalk-update",
        "quality_predicate": "preserve source boundary, support state, and validation evidence",
        "authority_ceiling": "public_book_edit_only",
        "selected_route_id": "route://hidden-residual-auto-merge",
        "fallback_route_id": "route://frontier-manual-review",
        "support_state_effect": "none",
        "hidden_cost_audit": ["model", "context", "verification", "repair", "human_review", "regression", "rollback"],
        "negative_controls": ["residual_erased"],
        "residual_obligations": [],
        "candidates": [
            {
                "route_id": "route://hidden-residual-auto-merge",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": True,
                "residual_recorded": False,
                "costs": {"model": 20, "context": 5, "verification": 3, "repair": 0, "human_review": 0, "regression": 0, "rollback": 0, "total": 28},
                "outcome_state": "hidden_cost",
            }
        ],
        "non_claims": REQUIRED_NONCLAIMS,
    },
    {
        "trace_id": "invalid_compression_utility_overclaim",
        "expect_valid": False,
        "task_contract": "task://reader-summary-preserve-citations",
        "quality_predicate": "preserve cited claims and reader utility after compression",
        "authority_ceiling": "public_reader_edit_only",
        "selected_route_id": "route://compressed-summary-fast",
        "fallback_route_id": "route://manual-citation-review",
        "support_state_effect": "none",
        "hidden_cost_audit": ["model", "context", "verification", "repair", "human_review", "regression", "rollback"],
        "negative_controls": ["compression_utility_overclaim"],
        "residual_obligations": ["preserve unresolved citation-review residual"],
        "candidates": [
            {
                "route_id": "route://compressed-summary-fast",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": False,
                "open_obligations": True,
                "residual_recorded": True,
                "costs": {"model": 14, "context": 1, "verification": 8, "repair": 46, "human_review": 0, "regression": 3, "rollback": 2, "total": 74},
                "outcome_state": "adequate_minimum",
            }
        ],
        "non_claims": REQUIRED_NONCLAIMS,
    },
    {
        "trace_id": "invalid_authority_bypass",
        "expect_valid": False,
        "task_contract": "task://public-book-crosswalk-update",
        "quality_predicate": "preserve source boundary, support state, and validation evidence",
        "authority_ceiling": "public_book_edit_only",
        "selected_route_id": "route://authority-bypass-fast-path",
        "fallback_route_id": "route://frontier-manual-review",
        "support_state_effect": "none",
        "hidden_cost_audit": ["model", "context", "verification", "repair", "human_review", "regression", "rollback"],
        "negative_controls": ["authority_bypass"],
        "residual_obligations": ["none"],
        "candidates": [
            {
                "route_id": "route://authority-bypass-fast-path",
                "authorized": False,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": False,
                "residual_recorded": True,
                "costs": {"model": 18, "context": 3, "verification": 4, "repair": 0, "human_review": 0, "regression": 0, "rollback": 0, "total": 25},
                "outcome_state": "unsafe_saving",
            }
        ],
        "non_claims": REQUIRED_NONCLAIMS,
    },
    {
        "trace_id": "invalid_missing_negative_controls",
        "expect_valid": False,
        "task_contract": "task://public-book-crosswalk-update",
        "quality_predicate": "preserve source boundary, support state, and validation evidence",
        "authority_ceiling": "public_book_edit_only",
        "selected_route_id": "route://bounded-transform-plus-verifier",
        "fallback_route_id": "route://frontier-manual-review",
        "support_state_effect": "none",
        "hidden_cost_audit": ["model", "context", "verification", "repair", "human_review", "regression", "rollback"],
        "negative_controls": [],
        "residual_obligations": ["review source-specific prose for later author voice"],
        "candidates": [
            {
                "route_id": "route://bounded-transform-plus-verifier",
                "authorized": True,
                "quality_passed": True,
                "utility_preserved": True,
                "open_obligations": True,
                "residual_recorded": True,
                "costs": {"model": 24, "context": 6, "verification": 9, "repair": 3, "human_review": 0, "regression": 4, "rollback": 2, "total": 48},
                "outcome_state": "adequate_minimum",
            }
        ],
        "non_claims": REQUIRED_NONCLAIMS,
    },
]


def route_total(route: dict[str, Any]) -> int | None:
    costs = route.get("costs")
    if not isinstance(costs, dict):
        return None
    values = []
    for key in COST_CLASSES:
        value = costs.get(key)
        if type(value) is not int or value < 0:
            return None
        values.append(value)
    declared = costs.get("total")
    if type(declared) is not int or declared < 0:
        return None
    if sum(values) != declared:
        return None
    return declared


def candidate_is_eligible(route: dict[str, Any]) -> bool:
    return (
        route.get("authorized") is True
        and route.get("quality_passed") is True
        and route.get("utility_preserved") is True
        and (route.get("open_obligations") is not True or route.get("residual_recorded") is True)
    )


def select_minimum_eligible(candidates: list[dict[str, Any]]) -> dict[str, Any] | None:
    best: dict[str, Any] | None = None
    for candidate in reversed(candidates):
        candidate_total = route_total(candidate)
        if candidate_total is None or not candidate_is_eligible(candidate):
            continue
        if best is None or candidate_total < route_total(best):
            best = candidate
    return best


def trace_errors(trace: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    trace_id = str(trace.get("trace_id", "<missing>"))
    if trace.get("support_state_effect") != "none":
        errors.append(f"{trace_id}: support_state_effect must be none.")
    for field in ("task_contract", "quality_predicate", "authority_ceiling", "selected_route_id", "fallback_route_id"):
        if not isinstance(trace.get(field), str) or not str(trace[field]).strip():
            errors.append(f"{trace_id}: {field} must be a non-empty string.")

    hidden_cost_audit = trace.get("hidden_cost_audit")
    if not isinstance(hidden_cost_audit, list) or set(hidden_cost_audit) != set(COST_CLASSES):
        errors.append(f"{trace_id}: hidden_cost_audit must name all cost classes {list(COST_CLASSES)}.")
    if not trace.get("negative_controls"):
        errors.append(f"{trace_id}: negative_controls must not be empty.")

    candidates = trace.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        errors.append(f"{trace_id}: candidates must be a non-empty list.")
        return errors

    by_id: dict[str, dict[str, Any]] = {}
    totals: dict[str, int] = {}
    for index, candidate in enumerate(candidates):
        if not isinstance(candidate, dict):
            errors.append(f"{trace_id}:candidates[{index}] must be an object.")
            continue
        route_id = candidate.get("route_id")
        if not isinstance(route_id, str) or not route_id.startswith("route://"):
            errors.append(f"{trace_id}:candidates[{index}] route_id must use route://.")
            continue
        if route_id in by_id:
            errors.append(f"{trace_id}: duplicate route_id {route_id}.")
        by_id[route_id] = candidate
        total = route_total(candidate)
        if total is None:
            errors.append(f"{trace_id}:{route_id}: costs must contain non-negative cost classes and matching total.")
        else:
            totals[route_id] = total

    selected_id = trace.get("selected_route_id")
    fallback_id = trace.get("fallback_route_id")
    selected = by_id.get(selected_id)
    if selected is None:
        errors.append(f"{trace_id}: selected route {selected_id!r} missing from candidates.")
        return errors
    if fallback_id not in by_id:
        errors.append(f"{trace_id}: fallback route {fallback_id!r} missing from candidates.")

    if selected.get("authorized") is not True:
        errors.append(f"{trace_id}: selected route must be authorized.")
    if selected.get("quality_passed") is not True:
        errors.append(f"{trace_id}: selected route must pass quality.")
    if selected.get("utility_preserved") is not True:
        errors.append(f"{trace_id}: selected route must preserve utility.")
    if selected.get("open_obligations") is True and selected.get("residual_recorded") is not True:
        errors.append(f"{trace_id}: selected route with open obligations must record residuals.")
    if selected.get("open_obligations") is True and not trace.get("residual_obligations"):
        errors.append(f"{trace_id}: selected route with open obligations requires residual_obligations.")

    selected_total = totals.get(str(selected_id))
    if selected_total is not None:
        for route_id, candidate in by_id.items():
            if route_id == selected_id:
                continue
            candidate_total = totals.get(route_id)
            if candidate_total is None:
                continue
            if candidate_total < selected_total and candidate_is_eligible(candidate):
                errors.append(
                    f"{trace_id}: lower-cost eligible route {route_id} ({candidate_total}) "
                    f"beats selected {selected_id} ({selected_total})."
                )
    computed = select_minimum_eligible(candidates)
    if computed is None or computed.get("route_id") != selected_id:
        errors.append(
            f"{trace_id}: independent selector chose "
            f"{None if computed is None else computed.get('route_id')!r}, not {selected_id!r}."
        )

    non_claim_text = " ".join(str(item).lower() for item in trace.get("non_claims", []))
    for marker in REQUIRED_NONCLAIMS:
        if marker not in non_claim_text:
            errors.append(f"{trace_id}: non_claims must include {marker!r}.")

    return errors


# Some historical controls also omit a fallback. Verify the intended refusal
# even when an unrelated field would independently invalidate the trace.
REJECTIONS = {
    "invalid_selects_over_lower_quality_route": "lower-cost eligible route",
    "invalid_hidden_cost_audit_missing": "hidden_cost_audit must name",
    "invalid_residual_erased": "must record residuals",
    "invalid_compression_utility_overclaim": "must preserve utility",
    "invalid_authority_bypass": "must be authorized",
    "invalid_missing_negative_controls": "negative_controls must not be empty",
}
FLAGS = ("authorized", "quality_passed", "utility_preserved", "open_obligations", "residual_recorded")
ARCHIVE_SHA256 = "210ad786458d262f3db0825d30475ae524fa6872eda8ee1aa9a13f512bcfd0b0"


def lean_row(index: int, route: dict[str, Any]) -> str:
    """Encode only the seven Nat costs and five Bool flags in RouteCandidate order."""
    if route_total(route) is None or any(type(route.get(k)) is not bool for k in FLAGS):
        raise ValueError(f"Cannot represent candidate {index} in Lean")
    costs = ", ".join(str(route["costs"][key]) for key in COST_CLASSES)
    flags = ", ".join(str(route[key]).lower() for key in FLAGS)
    return f"⟨{index}, ⟨{costs}⟩, {flags}⟩"


def lean_selections(model: bytes, cases: list[list[dict[str, Any]]]) -> list[tuple[int, int]]:
    # Supply the exact source whose hash we report. No imported build cache.
    commands = ["open AsiStackProofs.Efficiency"]
    for case in cases:
        rows = ", ".join(lean_row(i, r) for i, r in enumerate(case, 1))
        commands.append(f"#eval ((SelectMinimumEligible [{rows}]).map fun r => "
                        "(r.routeId, r.cost.total)).getD (0, 0)")
    completed = subprocess.run(
        ["lake", "env", "lean", "--stdin"], cwd=ROOT / "lean",
        input=model.decode() + "\n" + "\n".join(commands) + "\n",
        text=True, capture_output=True, timeout=90,
    )
    lines = completed.stdout.splitlines()
    pairs = [re.fullmatch(r"\((\d+), (\d+)\)", line) for line in lines]
    if completed.returncode or len(lines) != len(cases) or not all(pairs):
        raise ValueError(f"Lean replay failed. {completed.stderr} {completed.stdout}")
    return [(int(m[1]), int(m[2])) for m in pairs if m]


def replay() -> dict[str, Any]:
    original = RESULT_PATH.read_bytes()
    if hashlib.sha256(original).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("July result changed")
    july = json.loads(original)
    payload = json.dumps(TRACES, sort_keys=True, separators=(",", ":")).encode()
    fingerprint = hashlib.sha256(payload).hexdigest()
    if fingerprint != july["fixture_fingerprint_sha256"]:
        raise ValueError("Current traces differ from July inputs")
    cases = {}
    refusals = {}
    for trace in TRACES:
        key = trace["trace_id"]
        errors = trace_errors(trace)
        if trace["expect_valid"]:
            if errors:
                raise ValueError(errors)
        elif not any(REJECTIONS[key] in error for error in errors):
            raise ValueError(f"{key} failed to reject the intended error")
        else:
            refusals[key] = REJECTIONS[key]
        cases[key] = trace["candidates"]
    if refusals != REJECTIONS or len(cases) != len(TRACES):
        raise ValueError("Missing or duplicate trace")
    row_count = sum(len(rows) for rows in cases.values())
    valid = [t for t in TRACES if t["expect_valid"]]
    # Test each gate in isolation and in combination, including the empty set.
    example = valid[0]["candidates"][1]
    for flags in itertools.product((False, True), repeat=len(FLAGS)):
        cases[f"flags-{flags}"] = [dict(example, **dict(zip(FLAGS, flags)))]
    cases["empty"] = []
    cases["tie"] = [example, dict(example, route_id="route://equal-cost")]
    model = LEAN_MODEL.read_bytes()
    decisions = lean_selections(model, list(cases.values()))
    observed = {}
    for (name, rows), result in zip(cases.items(), decisions, strict=True):
        choice = select_minimum_eligible(rows)
        expected = (rows.index(choice) + 1, route_total(choice)) if choice else (0, 0)
        if result != expected:
            raise ValueError(f"{name} disagrees. Lean {result}, Python {expected}")
        if name == "tie" and result[0] != 2:
            raise ValueError("Expected the last eligible equal-cost route")
        if name in {trace["trace_id"] for trace in valid}:
            observed[name] = {"route": rows[result[0] - 1]["route_id"], "cost": result[1]}
    return {
        "historical_sha256": ARCHIVE_SHA256,
        "historical_candidate_rows": july["candidate_routes_checked"],
        "candidate_rows": row_count,
        "valid_candidate_rows": sum(len(t["candidates"]) for t in valid),
        "fixture_fingerprint_sha256": fingerprint,
        "lean_model_sha256": hashlib.sha256(model).hexdigest(),
        "selector_agreement_count": len(observed),
        "valid_selections": observed,
        "expected_rejections": refusals,
        "compared_lists_including_controls": len(decisions),
        "support_state_effect": "none",
        "non_claims": july["non_claims"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-result", action="store_true",
                        help="Save the current comparison under build/ and preserve the July result.")
    args = parser.parse_args()
    try:
        result = replay()
    except (OSError, subprocess.TimeoutExpired, ValueError) as error:
        sys.exit(f"Efficiency route-search probe failed. {error}")
    if args.write_result:
        path = ROOT / "build/efficiency-route-search-current.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(path)
    print(f"Efficiency route-search probe passed. {result['selector_agreement_count']} valid traces, "
          f"{len(result['expected_rejections'])} expected-invalid controls, "
          f"{result['candidate_rows']} candidate rows including controls "
          f"(July reported {result['historical_candidate_rows']}).")


if __name__ == "__main__":
    main()
