#!/usr/bin/env python3
"""Build evidence-linked study summaries and a standalone verifier replay."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
import shlex
import subprocess
from zipfile import BadZipFile, ZipFile, ZipInfo

from research_case_rows import export_csv, rows_for

ROOT = Path(__file__).resolve().parents[1]
RECORDS = Path("products/research_studies.json")
SITE_REGISTRY = "products/evidence-registry"
PUBLIC_REGISTRY = "https://corbensorenson.github.io/asi-stack-book/" + SITE_REGISTRY
REPO = "https://github.com/corbensorenson/asi-stack-book"
VERIFIER = Path("experiments/verifier_replacement_comparison")
VERIFIER_RESULT = VERIFIER / "results/2026-11-20-local.json"
VERIFIER_PACKAGE = {
    "README.md": VERIFIER / "standalone.md",
    "scripts/compare_verifier_replacements.py": Path("scripts/compare_verifier_replacements.py"),
    **{str(VERIFIER / path): VERIFIER / path for path in (
        "fallback_expiry_extension.py", "input_lock.json", "model_cases.json", "protocol.md",
        "results/2026-11-20-local.json",
    )},
}
AUDIT = Path("experiments/nov20_instrument_audit")
AUDIT_LOCK = AUDIT / "input_lock.json"
AUDIT_REPLAYS = {
    "verifier-floor-cache": AUDIT / "check_verifier_revision_freshness.py",
    "receiver-effect-audit": AUDIT / "check_receiver_projection_freshness.py",
    "transfer-scheduler-audit": None,
}
AUDIT_PACKAGE = "instrument-audit-replay.zip"
RECEIVER_REPLAY_ID = "receiver-availability"
RECEIVER_PACKAGE = "receiver-availability-replay.zip"
GIT_REPLAY_ID = "git-retrospective"
GIT_PACKAGE = "scoped-git-replay.zip"
GIT_REPLAY = Path("experiments/p5_u1_governed_repository_change")
GIT_LOCK = GIT_REPLAY / "standalone_inputs/input_lock.json"
GIT_WRAPPER = GIT_REPLAY / "replay_scoped_git.py"
HOME_EXCERPT = Path("assets/research-studies.qmd")
READER_EXCERPT = Path("editions/reader_manuscript/current/generated/research-studies.qmd")
ATLAS_EXAMPLE = Path("experiments/atlas_public_estimator")
ATLAS_EXAMPLE_FILES = ("README.md", "estimate.py", "worlds.json", "result.json")
DORY_STUDY = Path("experiments/dory_serving_depth")
DORY_STUDY_FILES = ("protocol.md", "run.py", "audit.py", "results.json")
DORY_POLICY = "products/evidence-registry/dory-serving-depth.html#eligible-depth-policy"
DORY_POLICY_EXPORT = "agent/passages/products/evidence-registry/dory-serving-depth/anchors/eligible-depth-policy.json"
DORY_OBSERVATIONS = "chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement"
DORY_OBSERVATIONS_EXPORT = "agent/sections/fast-generation-architectures/fixed-checkpoint-depth-measurement.json"
DORY_CITATION_USE = "Cite the selection policy for a depth choice. Cite the observation passage for measured numbers."
DORY_LOOKUP_GATES = dict(accepted=12, attempted=12, max_p95_seconds=6.2, max_reserved_kv_mib=850)
DORY_LOOKUP_EXAMPLE = (
    f"With {DORY_LOOKUP_GATES['accepted']}/{DORY_LOOKUP_GATES['attempted']} exact lookup answers required, "
    f"local request p95 capped at {DORY_LOOKUP_GATES['max_p95_seconds']} s, and reserved KV capped at "
    f"{DORY_LOOKUP_GATES['max_reserved_kv_mib']} MiB, all three measured depths qualify locally (1, 2, and 4 loops). "
    "Choose one loop for service validation. Set separate production gates for accepted quality, queue-inclusive p95 "
    "and peak serving memory on target traffic."
)
DORY_COLUMNS = ("workload", "depth", "accepted", "attempted", "p95_seconds", "peak_reserved_kv_mib", "seconds_per_accepted")
INFERENCE_STUDY = Path("experiments/knowledge_graph_navigation/agent-regression/research-inference-2026-11-29")


def dory_policy_observations(result: dict) -> dict:
    gates = DORY_LOOKUP_GATES
    eligible_depths = sorted(
        row["depth"] for row in result["summary"]
        if row["workload"] == "lookup" and row["accepted"] == gates["accepted"] and row["attempted"] == gates["attempted"]
        and row["p95_seconds"] <= gates["max_p95_seconds"] and row["peak_reserved_kv_mib"] <= gates["max_reserved_kv_mib"]
    )
    if eligible_depths != [1, 2, 4]:
        raise ValueError("The worked Dory lookup screen no longer matches the retained observations")
    return {
        "columns": list(DORY_COLUMNS),
        "rows": [[row[key] for key in DORY_COLUMNS] for row in result["summary"]],
        "worked_lookup_screen": dict(gates=gates, eligible_depths=eligible_depths, selected_depth=eligible_depths[0]),
        "scope": (
            "Authored exact-answer cases on one quantized checkpoint and a warmed batch-one Apple M1 Metal slot. "
            "Greedy answers and textual reasoning off. Request time includes loopback and excludes startup. "
            "KV allocation is reserved at 4,096 tokens. Measure queue-inclusive p95 and peak memory on target traffic."
        ),
    }


REPORT_TEMPLATE = Path("docs/reviews/verifier_reproduction_report.md")
REPORT_KINDS = {"rerun", "reanalysis", "changed-assumption"}
REPORT_DISPOSITIONS = {"confirmed", "narrowed", "disputed", "unresolved"}


HOME_STUDIES = {"scoped-git", "crossed-receiver", "verifier-rollout"}


def input_paths(manifest: dict) -> set[Path]:
    return {RECORDS, Path("research/results.csv"), Path(__file__).relative_to(ROOT), Path("scripts/research_case_rows.py"),
            REPORT_TEMPLATE, *VERIFIER_PACKAGE.values(), INFERENCE_STUDY / "scores.json",
            *(ATLAS_EXAMPLE / name for name in ATLAS_EXAMPLE_FILES),
            *(DORY_STUDY / name for name in DORY_STUDY_FILES)} | {
        Path(path) for run in manifest["runs"] for path in [run["result"], run["protocol"], *run["inputs"]]
    } | {Path("experiments") / row["download"] for row in manifest["studies"] if row.get("download")} | {
        Path(item["backlog"]) for item in manifest["agenda"]} | {
        Path(item["artifact"]) for item in manifest["independent_reports"]
    }


def comparisons(read):
    """Preserve run history separately. These are one-row decision contrasts."""
    rows = list(csv.DictReader(StringIO(read(Path("research/results.csv")).decode())))
    for row in rows:
        if not pinned_commit(row["commit"]) or not re.fullmatch("[a-f0-9]{64}", row["file_sha256"]):
            raise ValueError("Unpinned comparison")
        if abs(float(row["new_score"]) - float(row["baseline_score"]) - float(row["difference"])) > 1e-6:
            raise ValueError("Incorrect score difference for " + row["study"])
    return rows


def freshness_work(result: dict) -> dict[str, dict]:
    totals = {}
    for name in result["cases"][0]["arms"]:
        work, wire, routes = Counter(), Counter(), Counter()
        for row in result["cases"]:
            observed = row["arms"][name]
            work.update(observed["work"])
            wire.update(observed.get("authority_pipe", {}))
            wire.update(observed.get("worker_pipe", {}))
            routes.update(decision["route"] for decision in observed["decisions"])
        totals[name] = {"work": dict(work), "wire": dict(wire), "routes": dict(routes)}
    if "totals" in result and result["totals"] != totals:
        raise ValueError("verifier freshness counters disagree with the recorded decisions")
    return totals


PORTABLE_RUN_FORMATS = {"verification_arrivals", "revision_retrieval", "scifact_citation", "fresh_retrieval", "matched_publication", "multicaller_publication", "release_crossover", "sygus_external", "three_papers"}
FRESH_OBSERVATION_FORMATS = {"package_transport", "package_observation"}


def metrics(format_id: str, result: dict) -> dict:
    if format_id == "authority_ordering_v1":
        schedules = result["cases"]
        if any(row["arms"]["transactional_memo"]["effect"] != row["arms"]["transactional_receipt"]["effect"]
               or row["arms"]["transactional_memo"]["outcome"] != row["arms"]["transactional_receipt"]["outcome"]
               for row in schedules):
            raise ValueError("checked grant ordering effects disagree")
        return {"schedules": len(schedules),
                "unauthorized": sum(row["arms"]["cached_permission_only"]["outcome"] == "unauthorized"
                                    for row in schedules)}
    if format_id == "scoped_git_v1":
        conventional, governed = (
            [r for r in result["trials"] if r["route"] == arm] for arm in ("conventional", "full_governed")
        )
        return {
            "pairs": len(conventional), "accepted": sum(r["accepted_useful_repair"] for r in conventional),
            "governed_accepted": sum(r["accepted_useful_repair"] for r in governed),
            "ordinary_files": sum(r["sidecar_receipt_files"] for r in conventional),
            "governed_files": sum(r["sidecar_receipt_files"] for r in governed),
        }
    if format_id == "receiver_crossed_v1":
        pairs = result["pairs"]
        normal, more = "conventional_status", "additional_observation"
        ordinary, extra = (sum(r["arms"][arm]["accepted_useful"] for r in pairs) for arm in (normal, more))
        fresh = sum(r["arms"][normal]["accepted_useful"] for r in pairs if r["observation_profile"] == "shared_fresh")
        return {"ordinary": ordinary, "extra_route": extra, "additional": extra - ordinary,
                "pairs": len(pairs), "fresh": fresh}
    if format_id == "verifier_rollout_v1":
        conventional = result["summary"]["conventional"]
        retained = result["summary"]["bound_handoff"]
        public = result["model_results"]["public-copy"]
        protected = result["model_results"]["record-change"]
        return {
            "prior_public": public["prior_correct"], "candidate_public": public["candidate_correct"],
            "public_cases": public["cases"], "prior_protected": protected["prior_correct"],
            "candidate_protected": protected["candidate_correct"], "protected_cases": protected["cases"],
            "pairs": result["paired_checkpoints"], "ordinary_reads": conventional["evidence_document_reads"],
            "retained_reads": retained["evidence_document_reads"], "writes": retained["handoff_writes"],
            "ordinary_wrong_routes": conventional["wrong_route"], "retained_wrong_routes": retained["wrong_route"],
        }
    if format_id == "transfer_pilot_v1":
        totals = result["totals"]
        rows = result["tasks"]
        base, retrieval, routines = "no_library", "ordinary_retrieval", "reusable_routines"

        def verified(task, arm):
            return task["outcomes"][arm]["terminal"] == "verified"

        return {
            "basic": totals[base]["verified"], "retrieval": totals[retrieval]["verified"],
            "routines": totals[routines]["verified"], "tasks": len(rows),
            "adverse": sum(r["family"] == "out-of-family" for r in rows),
            "missed": sum(verified(r, base) and not verified(r, retrieval) for r in rows),
            "solved": sum(not verified(r, base) and verified(r, retrieval) for r in rows),
        }
    if format_id == "transfer_factorial_v1":
        proposal = result["summary"]["proposals/descriptive"]
        expanded = result["summary"]["expanded/descriptive"]
        return {
            "stratum_cells": proposal["cells"], "proposal_whole": proposal["arms"]["aware_whole"]["verified"],
            "proposal_routine": proposal["arms"]["aware_routine"]["verified"],
            "expanded_whole": expanded["arms"]["aware_whole"]["verified"],
            "expanded_routine": expanded["arms"]["aware_routine"]["verified"],
            "cells": len(result["cases"]), "unique_tasks": result["unique_task_count"],
            "adverse_verified": sum(row["verified"] for row in result["by_family"]["adverse-mixing"]["arms"].values()),
        }
    if format_id == "receiver_effect_audit_v2":
        old, new = (result["totals"][arm] for arm in ("conventional_status", "additional_observation"))
        return {"controls": len(result["controls"]), "pairs": len(result["pairs"]),
                "ordinary": old["accepted_useful"], "extra": new["accepted_useful"],
                "wrong_holds": old["changed_safe_holds"] + new["changed_safe_holds"]}
    if format_id == "receiver_availability_v3":
        pairs = result["pairs"]
        primary, more, matched = (
            [pair["arms"][name] for pair in pairs]
            for name in ("conventional_status", "additional_endpoint", "matched_conventional_access")
        )
        return {
            "tasks": len({row["task"] for row in pairs}),
            "pairs": len(pairs), "primary": sum(row["verified_closure"] for row in primary),
            "additional": sum(row["verified_closure"] for row in more),
            "matched": sum(row["verified_closure"] for row in matched),
            "agreement": sum(a["disposition"] == b["disposition"] for a, b in zip(more, matched, strict=True)),
            "matched_calls": sum(row["caller_status_calls"] for row in matched),
            "additional_calls": sum(row["caller_status_calls"] for row in more),
            "matched_bytes": sum(row["status_payload_bytes"] for row in matched),
            "additional_bytes": sum(row["status_payload_bytes"] for row in more),
        }
    if format_id == "verifier_policy_audit_v2":
        ordinary, retained = (result["totals"][arm] for arm in ("conventional_memoization", "retained_qualification"))
        return {"pairs": result["paired_checkpoints"], "ordinary_wrong": ordinary["wrong_routes"],
                "retained_wrong": retained["wrong_routes"], "ordinary_reads": ordinary["document_reads"],
                "retained_reads": retained["document_reads"], "handoff_bytes": retained["handoff_bytes_serialized"]}
    if format_id == "verifier_freshness_v1":
        cases = rows_for(format_id, result)
        if len(cases) != result["paired_checkpoints"] or any(row["adverse"] for row in cases):
            raise ValueError("verifier freshness decisions disagree with the pinned fixture")
        totals = freshness_work(result)
        ordinary = totals["conventional_memoization"]
        retained = totals["retained_qualification"]
        if ordinary["wire"] != retained["wire"]:
            raise ValueError("verifier freshness comparison used unequal transport")
        return {"pairs": len(cases), "ordinary_reads": ordinary["work"]["document_reads"],
                "retained_reads": retained["work"]["document_reads"],
                "handoff_bytes": retained["work"].get("handoff_bytes", 0),
                "messages": ordinary["wire"].get("messages", 0),
                "payload_bytes": ordinary["wire"].get("payload_bytes", 0),
                "specialist": ordinary["routes"].get("specialist", 0)}
    if format_id == "three_papers":
        return {arm+"_"+key: value for arm, fields in result["totals"].items() for key,value in fields.items()}
    if format_id == "sygus_external":
        return {f"{arm}_{schedule}": sum(r["stop"] == "verified" for r in result["cases"]
                                          if r["arm"] == arm and r["schedule"] == schedule)
                for arm in ("none", "whole", "routines") for schedule in ("handles", "expanded")}
    if format_id == "transfer_scheduler_v1":
        arms = result["summary"]["proposals/descriptive"]["arms"]
        return {"pairs": len(result["cases"]), "stratum": result["summary"]["proposals/descriptive"]["cells"],
                "whole_prior": arms["aware_whole__handle-depth"], "whole_reordered": arms["aware_whole__expanded-length"],
                "routines_prior": arms["aware_routine__handle-depth"], "routines_reordered": arms["aware_routine__expanded-length"]}
    if format_id == "package_observation":
        summary = result["summary"]["primary_unavailable"]
        return {"count": len(result["observations"]), "verified": summary["caller_fallback"]["verified"]}
    if format_id == "package_transport":
        summary = result["summary"]["primary_unavailable"]
        caller, gateway = (summary[arm] for arm in ("caller_fallback", "gateway_fallback"))
        if (caller["verified"], caller["caller_http_requests"]) != (gateway["verified"], gateway["caller_http_requests"]):
            raise ValueError("recorded transport arms disagree on verified outcomes or caller requests")
        return {"count": len(result["observations"]), "verified": caller["verified"], "caller": caller["caller_http_requests"],
                "bytes": summary["added_gateway_bytes_per_verified"]}
    if format_id == "review_packet":
        return {arm: sum(p["result"]["citation"] for p in result["packets"]
                         if p["id"].startswith("C") and p["comparison"] == arm + "_register")
                for arm in ("ordinary", "linked")}
    if format_id == "matched_publication":
        totals = result["totals"]
        return dict(n=result["n"], primary=totals["primary_only"]["verified"], direct=totals["direct"]["verified"],
                    direct_requests=totals["direct"]["requests"], gateway_requests=totals["gateway"]["requests"])
    if format_id == "multicaller_publication":
        summary = result["summary"]
        direct, gateway = (summary["totals"][arm] for arm in ("direct", "gateway"))
        return dict(cases=summary["cases"], wins=summary["gateway_earned"],
                    direct_total=direct["total_requests"], gateway_total=gateway["total_requests"],
                    gateway_false=gateway["false_closures"])
    if format_id == "release_crossover":
        strata = result["strata"]
        counts = Counter(row["decision"] for row in strata.values())
        isolated = strata["16-isolated-simultaneous-stable"]["arms"]
        return {
            "cells": len(strata),
            **{f"{name}_cells": counts[name] for name in ("direct", "gateway", "unresolved")},
            "isolated_verified": isolated["gateway"]["verified"],
            **{f"isolated_{arm}_{metric.removeprefix('http_')}": row[metric]
               for arm, row in isolated.items() for metric in ("requests", "http_bytes")},
        }
    if format_id == "fresh_retrieval":
        return {"n": result["n"], **{name: row["justified"] for name, row in result["arms"].items()}}
    if format_id == "scifact_citation":
        return {"n": result["n"], "pool": result["outcomes"]["pool"]["triage"]["justified"],
                "agreement": result["outcomes"]["agreement"]["triage"]["justified"],
                "delta": result["paired_delta_per_100"]}
    if format_id == "verification_arrivals":
        ordinary, explicit = (result["4"][name] for name in ("TaskQueue", "ObligationQueue"))
        return {"unfinished": ordinary["last_arrival"]["unresolved_checks"],
                "accepted": ordinary["drain"]["verified"], "ordinary": ordinary["drain"]["writes"],
                "explicit": explicit["drain"]["writes"]}
    if format_id == "revision_retrieval":
        held = [trial for trial in result["trials"] if trial["subject"] != "atlas"]
        return {"held": len({trial["subject"] for trial in held}),
                **{key: sum(t["citation"] for t in held if t["method"] == method and t["identified"] == identified)
                   for key, method, identified in (("text", "text", False), ("graph", "graph", False),
                                                  ("direct", "identifier", True))}}
    if format_id == "review_streams":
        for workload in ("constant", "bursts"):
            data = result[workload]
            if len(data["cells"]) != 14 or data["free_record"] != [0, 0, 0]:
                raise ValueError("Missing review contrast")
            for cell in data["cells"].values():
                for x, y in (("transaction", "record"), ("routed", "handoff")):
                    a, b = (cell["arms"][key]["counts"] for key in (x, y))
                    if a != {**b, "records": 0} or b["records"] != b["initiated"]:
                        raise ValueError("Unmatched visibility or handoff charge")
        cells = result["constant"]["cells"]
        high = cells["90-80-2-4-shared-final-40"]["arms"]
        low = cells["90-10-2-4-shared-final-40"]["arms"]
        return dict(low=low["transaction"]["counts"]["harmful"], high=high["transaction"]["counts"]["harmful"],
                    n=high["transaction"]["counts"]["offered"], checked=high["routed"]["counts"]["harmful"])
    if format_id == "missing_qualification":
        groups = result["corrections"]
        for arms in groups.values():
            for key in ("n", "complete", "missed", "detected", "unrelated_edits", "opened", "writes"):
                if arms["register"][key] != arms["graph"][key]:
                    raise ValueError("Different register outcomes require a revised comparison")
            if arms["register"]["unrelated_edits"] or arms["register"]["false_reports"]:
                raise ValueError("Unrelated changes in correction results")
        return dict(short=sum(groups["10-" + k]["register"]["complete"] for k in ("working", "decision")),
                    full=sum(groups["29-" + k]["register"]["complete"] for k in ("working", "decision")),
                    shared=groups["29-shared"]["register"]["n"] - groups["29-shared"]["register"]["complete"])
    if format_id == "consumer_delivery":
        views = result["delivery"]
        if set(views) != {"direct", "shared", "unavailable"}:
            raise ValueError("Missing receiver control")
        for path, arms in views.items():
            for name in ("transactional", "obligation"):
                if (arms[name]["incorrect_close"] or arms[name]["n"] != 18
                        or arms[name]["verified"] != arms["transactional"]["verified"]
                        or (path != "direct" and arms[name]["verified"])):
                    raise ValueError("Inconsistent consumer readback")
        def tally(name):
            return [sum(r[name][k] for r in views.values()) for k in
                    ("n", "correct_close", "incorrect_close", "unresolved", "queries", "written_bytes")]
        return dict(wrong=sum(r["log_only"]["incorrect_close"] for r in views.values()),
                    log=tally("log_only"), target=tally("transactional"), pending=tally("obligation"),
                    verified=views["direct"]["transactional"]["verified"],
                    bytes=sum(r["obligation"]["handoff_bytes"] for r in views.values()))
    if format_id == "precision_recheck":
        totals = result["pooled"]
        for policy in ("gap", "two"):
            for field in ("correct", "switched"):
                if sum(r["arms"][policy][field] for r in result["rows"]) != totals[policy][field]:
                    raise ValueError("Precision totals disagree")
        delta = totals["two"]["correct"] - totals["gap"]["correct"]
        if (delta != result["contrast"]["diff"] or totals["gap"]["switched"] != totals["two"]["switched"]
                or sum(r["n"] for r in result["rows"]) != result["n"]):
            raise ValueError("Precision comparison changed")
        return dict(gain=delta, positions=result["n"], budget=totals["gap"]["switched"])
    if format_id == "cache_placement":
        cells = result["cells"]
        passed = sum(c["gate"] for c in cells.values())
        if len(cells) != 4 or result["all_cells_pass"] != (passed == 4):
            raise ValueError("Placement gates disagree")
        return dict(passed=passed, cells=len(cells),
                    strongest=max(c["contrast"]["net_points"] for c in cells.values()))
    if format_id == "review_decisions":
        rows = result["test"]
        if set(rows) != {"q4", "g12", "e2", "e4"} or any(r["n"] != 24 for r in rows.values()):
            raise ValueError("Unexpected review population")
        if len({r["arms"]["compact"]["correct"] for r in rows.values()}) != 1:
            raise ValueError("Review summary counts differ")
        return {k: v["arms"]["full"]["correct"] for k, v in rows.items()} | {
            "minimum": min(r["arms"]["compact"]["correct"] for r in rows.values()),
            "maximum": max(r["arms"]["compact"]["correct"] for r in rows.values())}
    if format_id == "compression_decisions":
        rows = result["baseline"]
        if (set(rows) != {"q4", "g12", "e2", "e4"} or set(result["transfer"]) != set(rows)
                or any(r[arm]["count"] != n for group, n, arms in (
                    (rows, 100, ("full", "links", "short")),
                    (result["transfer"], 40, ("full", "extract")))
                    for r in group.values() for arm in arms)):
            raise ValueError("Unexpected compression population")
        return {key: rows["q4"][key]["correct"] for key in ("full", "links", "short")} | {
            "improved": sum(r["links"]["correct"] > r["full"]["correct"] for r in rows.values()),
            "cleared": sum(r["extract"]["passes"] for r in result["transfer"].values())}
    raise ValueError(f"unknown research evidence format {format_id}")


def research_id(identity: str) -> bool:
    return re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identity) is not None


def pinned_commit(value: str) -> bool:
    return re.fullmatch("[a-f0-9]{40}", value) is not None


def report_errors(reports: list[dict], runs: set[str]) -> list[str]:
    seen = set()
    errors = []
    for row in reports:
        identity = (row["id"], row["revision"])
        if (identity in seen or not research_id(row["id"]) or type(row["revision"]) is not int
                or row["revision"] < 1 or row["run"] not in runs or row["kind"] not in REPORT_KINDS
                or row["disposition"] not in REPORT_DISPOSITIONS or row["permission"] != "public"
                or not pinned_commit(row["source_commit"]) or not row["artifact"]
                or not re.fullmatch("[a-f0-9]{64}", row["artifact_sha256"])
                or not row["reported_result"].strip() or not row["decision"].strip()):
            errors.append(f"invalid independent report {identity}")
        seen.add(identity)
    return errors


def input_blob(body: bytes) -> str:
    """Git blob identity for comparison to a recorded source tree."""
    return hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body, usedforsecurity=False).hexdigest()


def check_replay_inputs(run: dict, read) -> None:
    """A changed download needs a review of that exact substitution, even on an old run."""
    identity = run["id"]
    pins = run.get("input_blobs")
    if (not isinstance(pins, dict) or set(pins) != set(run["inputs"])
            or len(pins) != len(run["inputs"])
            or not all(isinstance(value, str) and pinned_commit(value) for value in pins.values())):
        raise ValueError(f"{identity} needs one source blob for every declared input")
    changes = {}
    for path, original in pins.items():
        current = input_blob(read(Path(path)))
        if current != original:
            changes[path] = (original, current)
    review = run.get("replay_review")
    if not changes and review is None:
        return
    if (len(changes) != 1 or not isinstance(review, dict)
            or not isinstance(review.get("path"), str)
            or changes.get(review["path"]) != (review.get("before_blob"), review.get("after_blob"))
            or any(run[field] != review.get(field)
                   for field in ("id", "source_commit", "protocol_sha256", "result_sha256", "command"))
            or not isinstance(review.get("scope"), str) or not review["scope"].strip()):
        subject = ", ".join(sorted(changes)) or "previously changed input"
        raise ValueError(f"{identity} cannot reuse {subject} in this replay. Compare with "
                         f"{run['source_commit']}, review the difference or restore the recorded input.")


def replay_change(run: dict) -> str:
    review = run.get("replay_review")
    if not review:
        return ""
    return (f"The download uses a later version of {review['path']}. "
            f"The revision link retains the original. {review['scope']}")


def verify_input_history(runs: list[dict]) -> None:
    """Check the source identities separately so exported builds can run without Git."""
    from repository_custody import offline_git_environment
    for run in runs:
        revision = run["source_commit"]
        if not isinstance(revision, str) or not pinned_commit(revision):
            raise ValueError(f"invalid revision for {run['id']}")
        tree = subprocess.run(
            ["git", "--literal-pathspecs", "ls-tree", "-rz", revision, "--", *run["inputs"]],
            cwd=ROOT, capture_output=True, timeout=30, env=offline_git_environment(),
        )
        if tree.returncode:
            raise ValueError(f"need the source tree at {revision} to check {run['id']}")
        actual = {}
        for row in tree.stdout.decode().split("\0"):
            if row:
                header, path = row.split("\t", 1)
                mode, kind, digest = header.split()
                if mode in ("100644", "100755") and kind == "blob":
                    actual[path] = digest
        declared = run.get("input_blobs", {})
        paths = set(run["inputs"]) | set(declared)
        mismatches = sorted(path for path in paths
                            if path not in actual or actual[path] != declared.get(path))
        if mismatches or len(run["inputs"]) != len(declared):
            raise ValueError(f"{run['id']} needs original inputs from {revision} for {mismatches}")


# The price and recommendation refer to this particular run, even when a
# later trial is featured. Refuse to reuse the words for another instrument.
DECISIONS = {
    "scoped-git": (
        "git-retrospective", "Should I add receipts?",
        "Both accepted 2 of 4 matched paths. Extra receipts rose from 0 to 14.",
        "Keep scoped Git for this known repair. Reconsider if the next owner cannot restore it."),
    "consumer-readback": (
        "consumer-delivery", "Did my change arrive?",
        "In 54 cells the log closed 27 correctly and 18 wrongly, leaving 9 open. "
        "A transaction with target readback closed 12 correctly, 0 wrongly and left 42 open.",
        "Inspect the target. Price 18 avoided errors against 33 more open cases, 3 extra queries and "
        "662 more written bytes. A pending record added 12,714 handoff bytes with no further gain."),
    "crossed-receiver": (
        "receiver-availability", "Should I move the check?",
        "Across 288 simulations of four tasks, one source verified 48. With equal access both routes "
        "verified 80 and agreed in every cell.",
        "Check attribution and possible late writes first. Gateway placement saved 192 caller requests "
        "for 54,168 extra status bytes. Use it here if one request costs more than 282.125 bytes."),
    "correction-search": (
        "missing-qualification", "Will another index catch it?",
        "Register and graph both repaired 58 of 58 with intact authority at 29 opens. "
        "Both missed all 29 shared omissions.",
        "Seek an independent witness when the source is wrong. Retest the graph if it finds a repair "
        "at fewer opens on fresh sources."),
}
# Price unit for each remaining featured decision. The counts and actual
# recommendation come from the validated result and the study owner.
PRICES = {
    "verifier-rollout": "Read documents and serialized handoff bytes",
    "forward-transfer": "Compare handle and expanded program size separately",
    "claim-review": "Count useful citations at the matched search budget",
    "verification-load": "Charge writes and pending checks separately",
    "scientific-citation": "Charge the justified releases lost to the veto",
    "citation-retrieval": "Charge the extra papers and failed certifications",
    "matched-release": "Count requests and bytes across both hops",
    "precision-budget": "Hold second passes fixed and price ranking separately",
    "cache-placement": "Include directory capacity in the comparison",
    "model-reviews": "Compare full access with the shorter unchecked view",
    "compression": "Count source retrieval as well as packet length",
    "review-capacity": "Account for missed useful proposals as well as harmful releases",
}


def decision(study):
    identity = study["id"]
    if identity in DECISIONS:
        key, question, observation, advice = DECISIONS[identity]
        run, = [r for r in study["runs"] if r["id"] == key]
        checks = {
            "git-retrospective": dict(pairs=4, accepted=2, governed_accepted=2, ordinary_files=0, governed_files=14),
            "receiver-availability": dict(pairs=288, tasks=4, primary=48, additional=80, matched=80, agreement=288,
                                          matched_calls=288, additional_calls=480, matched_bytes=130128,
                                          additional_bytes=75960),
            "consumer-delivery": dict(wrong=18, verified=12, bytes=12714,
                                      log=[54,27,18,9,63,1986], target=[54,12,0,42,66,2648],
                                      pending=[54,12,0,42,66,2648]),
            "missing-qualification": dict(short=20, full=58, shared=29),
        }
        if run["metrics"] != checks[key]:
            raise ValueError(f"reassess decision and cost before publishing {key}")
    else:
        key, question = study["featured_run"], study["question"]
        run, = [r for r in study["runs"] if r["id"] == key]
        observation = run["summary"]
        advice = study["disposition"] + " " + PRICES[identity] + "."
    return dict(question=question, observation=observation, advice=advice, run=key,
                source=run["source_commit"], result_sha256=run["result_sha256"],
                scope=run["limit"], reconsider=study["change"],
                unpriced="Human time and the local value of a delayed or mistaken decision.",
                locator=study_page(identity)+"#run-"+key)


def short_table(studies, prefix):
    items = {study["id"]: study for study in studies}
    rows = ["| Decision | What happened here | What to do now |",
            "|:---|:---|:---|"]
    for name in DECISIONS:
        row = decision(items[name])
        rows.append(f"| [{row['question']}]({prefix}/{row['locator']}) | {row['observation']} | {row['advice']} |")
    return rows


def studies_from(manifest: dict, read) -> list[dict]:
    if manifest.get("schema_version") != "asi_stack.research_history.v1":
        raise ValueError("unknown research history format")
    questions = {row["id"]: row for row in manifest["studies"]}
    if len(questions) != len(manifest["studies"]) or not all(map(research_id, questions)):
        raise ValueError("duplicate or invalid study identity")
    runs = {}
    for entry in manifest["runs"]:
        identity = entry["id"]
        if identity in runs or not research_id(identity) or entry["study"] not in questions:
            raise ValueError(f"duplicate or unowned run identity {identity}")
        if not pinned_commit(entry["source_commit"]):
            raise ValueError(f"invalid citation for {identity}")
        content = read(Path(entry["result"]))
        if hashlib.sha256(content).hexdigest() != entry["result_sha256"]:
            raise ValueError(f"pinned run bytes changed: {identity}; add a separate run")
        if hashlib.sha256(read(Path(entry["protocol"]))).hexdigest() != entry["protocol_sha256"]:
            raise ValueError(f"pinned protocol bytes changed: {identity}; add a separate run")
        raw = json.loads(content)
        if "calibration" in raw and not all(raw["calibration"].values()):
            raise ValueError(f"run {identity} failed instrument calibration")
        values = metrics(entry["format"], raw)
        runs[identity] = {
            **entry, "summary": entry["result_summary"].format_map(values),
            "limit": entry["limit"].format_map(values), "metrics": values,
        }

    errors = report_errors(manifest["independent_reports"], set(runs))
    if errors:
        raise ValueError("; ".join(errors))
    for row in manifest["independent_reports"]:
        if hashlib.sha256(read(Path(row["artifact"]))).hexdigest() != row["artifact_sha256"]:
            raise ValueError(f'independent report artifact changed: {row["id"]} revision {row["revision"]}')
    studies = []
    for entry in questions.values():
        history = [run for run in runs.values() if run["study"] == entry["id"]]
        earlier = set()
        for run in history:
            predecessor = run.get("follow_up_to")
            if predecessor and predecessor not in earlier:
                raise ValueError(f'Follow-up {run["id"]} must name an earlier run in the same study')
            earlier.add(run["id"])
        featured = next((run for run in history if run["id"] == entry["featured_run"]), None)
        if featured is None:
            raise ValueError(f"study {entry['id']} does not own its featured run")
        # Retain the earlier public summary and artifact fields as the featured
        # projection. The nested history is authoritative for exact citations.
        projection = {key: value for key, value in featured.items()
                      if key not in {"id", "study", "title", "question", "aliases"}}
        study = {**entry, **projection, "runs": history}
        studies.append({**study, "decision": decision(study)})
    if len(manifest["agenda"]) != 3 or any(item["study"] not in questions for item in manifest["agenda"]):
        raise ValueError("active agenda must identify three current studies")
    return studies


def study_page(study_id: str) -> str:
    return f"study-{study_id}.html"


def excerpt(studies: list[dict], prefix: str, *, home: bool) -> str:
    selected = HOME_STUDIES if home else None
    rows = ["<!-- Generated by scripts/research_studies.py. -->", ""]
    rows += short_table(studies, prefix)
    rows += ["", "These are local comparisons. Count the cost of waiting and human review separately. "
             f"[Check a retry]({PUBLIC_REGISTRY.split('/products/')[0]}/reader/quickstart.html#retry-table) "
             f"or [download decisions and run histories]({prefix}/research-studies.json).", "",
             "<details><summary>Other outcomes, limits and follow-ups</summary>", ""]
    for study in studies:
        if selected is not None and study["id"] not in selected:
            continue
        link = f"{prefix}/{study_page(study['id'])}"
        rows.append(f"- **[{study['title']}]({link}).** {study['summary']}")
        row = study["decision"]
        if not home:
            rows.append(f"  [Decision and price]({prefix}/{row['locator']}). {row['advice']} "
                        f"{row['scope']} **Next test.** {row['reconsider']}")
    rows += ["", "</details>", ""]
    rows += ["", f"[See the active research agenda]({prefix}/research-agenda.html).", ""]
    return "\n".join(rows)


def paired_csv(raw: bytes) -> bytes:
    out = StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow([
        "scope", "profile", "tick", "expected_route", "evidence_sha256",
        "conventional_route", "retained_route", "conventional_inspections", "retained_inspections",
        "retained_writes",
    ])
    for pair in json.loads(raw)["pairs"]:
        for expected, ordinary, retained in zip(
            pair["expected_routes"], pair["arms"]["conventional"], pair["arms"]["bound_handoff"], strict=True
        ):
            if (ordinary["tick"], ordinary["evidence_sha256"]) != (retained["tick"], retained["evidence_sha256"]):
                raise ValueError("verifier arms do not share paired evidence")
            writer.writerow([
                pair["scope"], pair["profile"], ordinary["tick"], expected, ordinary["evidence_sha256"],
                ordinary["route"], retained["route"], ordinary["evidence_document_reads"],
                retained["evidence_document_reads"], retained["handoff_writes"],
            ])
    return out.getvalue().encode()


def verifier_archive(read) -> bytes:
    files = {target: read(source) for target, source in VERIFIER_PACKAGE.items()}
    files["paired_decisions.csv"] = paired_csv(files[str(VERIFIER_RESULT)])
    return replay_zip(files)


def audit_replay_paths(read):
    locked = json.loads(read(AUDIT_LOCK))
    paths = {Path(name) for name in locked}
    if any(path.is_absolute() or ".." in path.parts or not path.parts
           or path.parts[0] not in {"experiments", "scripts"} for path in paths):
        raise ValueError("Unsafe member in the instrument audit input lock")
    return paths | {
        AUDIT_LOCK, AUDIT / "replay_featured.py", AUDIT / "standalone.md",
        AUDIT / "check_verifier_regression_intake.py", *(path for path in AUDIT_REPLAYS.values() if path),
    }


def audit_replay_archive(manifest, read) -> bytes:
    files = {path.as_posix(): read(path) for path in audit_replay_paths(read)}
    lock = json.loads(files[AUDIT_LOCK.as_posix()])
    for name, expected in lock.items():
        if hashlib.sha256(files[name]).hexdigest() != expected:
            raise ValueError(f"Locked replay member changed: {name}")
    files["README.md"] = files.pop((AUDIT / "standalone.md").as_posix())
    files["replay.py"] = files.pop((AUDIT / "replay_featured.py").as_posix())
    replays = {}
    for run in manifest["runs"]:
        identity = run["id"]
        if identity not in AUDIT_REPLAYS:
            continue
        command, *args = shlex.split(run["command"])
        if command != "python3" or not args or args[0] not in lock:
            raise ValueError(f"Replay command must start a frozen Python runner: {identity}")
        raw = read(Path(run["result"]))
        if hashlib.sha256(raw).hexdigest() != run["result_sha256"]:
            raise ValueError(f"Pinned replay result changed: {identity}")
        files[run["result"]] = raw
        files[f"cases-{identity}.csv"] = export_csv(identity, rows_for(run["format"], json.loads(raw)))
        variation = AUDIT_REPLAYS[identity]
        replays[identity] = {"python_args": args, "result": run["result"],
                             "result_sha256": run["result_sha256"],
                             "variation": variation.as_posix() if variation else None}
    if replays.keys() != AUDIT_REPLAYS.keys():
        raise ValueError("Instrument audit kit is missing a retained replay run")
    files["replays.json"] = (json.dumps(replays, indent=2, sort_keys=True) + "\n").encode()
    return replay_zip(files)


def receiver_replay_archive(manifest, read) -> bytes:
    run = next(row for row in manifest["runs"] if row["id"] == RECEIVER_REPLAY_ID)
    files = {path: read(Path(path)) for path in (run["result"], run["protocol"], *run["inputs"])}
    if hashlib.sha256(files[run["result"]]).hexdigest() != run["result_sha256"]:
        raise ValueError("Pinned receiver availability replay changed")
    command, *args = shlex.split(run["command"])
    if command != "python3" or not args or args[0] not in files:
        raise ValueError("Receiver availability replay has no bundled Python command")
    files["replay.py"] = read(AUDIT / "replay_featured.py")
    files["replays.json"] = (json.dumps({
        run["id"]: {"python_args": args, "result": run["result"],
                    "result_sha256": run["result_sha256"], "variation": None},
    }, sort_keys=True) + "\n").encode()
    files["README.md"] = (
        "# Replay the receiver availability comparison\n\n"
        "Extract this kit and open its directory. Use Python 3.10 or later.\n\n"
        f"```sh\npython3 replay.py {run['id']}\n```\n\n"
        "The replay compares all 288 pairs with the pinned result. Expect eight "
        "passing controls and 48, 80 and 80 verified closures in the three arms.\n"
        "Add `--vary` to reanalyse closure counts under selected joint availability conditions. "
        "The bundle includes the fixed design and the paired-case CSV.\n"
    ).encode()
    files[f"cases-{run['id']}.csv"] = export_csv(
        run["id"], rows_for(run["format"], json.loads(files[run["result"]]))
    )
    return replay_zip(files)


def git_replay_paths(read) -> set[Path]:
    lock = json.loads(read(GIT_LOCK))
    return {GIT_LOCK, GIT_WRAPPER, *(Path(name) for name in lock["runners"]),
            *(Path(row["path"]) for row in lock["files"].values())}


def git_replay_archive(manifest, read) -> bytes:
    run = next(row for row in manifest["runs"] if row["id"] == GIT_REPLAY_ID)
    files = {path.as_posix(): read(path) for path in git_replay_paths(read)}
    files.update({name: read(Path(name)) for name in (run["result"], run["protocol"])})
    lock = json.loads(files[GIT_LOCK.as_posix()])
    if json.loads(files[run["protocol"]])["task"]["pre_fix_commit"] != lock["origin_commit"]:
        raise ValueError("Scoped Git baseline origin differs from the original design")
    digests = {run["result"]: run["result_sha256"], run["protocol"]: run["protocol_sha256"],
               **lock["runners"], **{row["path"]: row["sha256"] for row in lock["files"].values()}}
    if any(hashlib.sha256(files[name]).hexdigest() != digest for name, digest in digests.items()):
        raise ValueError("Scoped Git replay input differs from its retained digest")
    files["replay.py"] = read(AUDIT / "replay_featured.py")
    files["replays.json"] = (json.dumps({
        run["id"]: {"python_args": [GIT_WRAPPER.as_posix()], "result": run["result"],
                    "result_sha256": run["result_sha256"], "variation": None},
    }, sort_keys=True) + "\n").encode()
    files["README.md"] = (
        "# Replay the scoped Git comparison\n\n"
        "Extract the kit. Use Python 3.10 or later and Git 2.28 or later.\n\n"
        "```sh\npython3 replay.py git-retrospective\n```\n\n"
        "The original runner builds disposable local repositories. A small wrapper supplies "
        "two byte-verified blobs from the original pre-fix commit. Expect an exact match, "
        "two accepted repairs per arm, and restored bytes with the original effect retained "
        "in both compensation cases.\n\n"
        "Add `--vary` to rescore compensation under a consumer that requires the original "
        "effect to remain an ancestor of main. No new trial is run for this reanalysis.\n"
    ).encode()
    files["cases-git-retrospective.csv"] = export_csv(
        run["id"], rows_for(run["format"], json.loads(files[run["result"]]))
    )
    return replay_zip(files)


def replay_zip(files) -> bytes:
    files["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode()
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in sorted(files.items()):
            archive.writestr(ZipInfo(name), data)
    return buffer.getvalue()


def check_archive(data: bytes) -> None:
    """Only a complete, self-consistent verifier kit may replace an older one."""
    names = {*VERIFIER_PACKAGE, "paired_decisions.csv"}
    with ZipFile(BytesIO(data)) as archive:
        if sorted(archive.namelist()) != sorted(names | {"SHA256SUMS"}):
            raise ValueError("unexpected verifier archive members")
        if sum(item.file_size for item in archive.infolist()) > 16 * 1024 * 1024:
            raise ValueError("verifier archive exceeds 16 MiB")
        checksums = "".join(f"{hashlib.sha256(archive.read(name)).hexdigest()}  {name}\n"
                            for name in sorted(names))
        if archive.read("SHA256SUMS") != checksums.encode():
            raise ValueError("verifier archive checksums disagree")


def synchronize(*, write: bool, package: Path | None, history: bool) -> tuple[int, int]:
    from admission_guard import ordinary
    from projection_files import file_identity, install_file_set, replace_bytes

    stage = ROOT / "build/.study-excerpts-incomplete"
    ordinary(stage)
    if stage.exists():
        raise ValueError(f"inspect the interrupted study refresh at {stage}")
    home, reader = ROOT / HOME_EXCERPT, ROOT / READER_EXCERPT
    targets = [home, reader]
    if package is not None:
        package = package.absolute()
        if package in targets or ".git" in package.parts or ".." in package.parts:
            raise ValueError("expected a separate verifier archive destination")
        targets.append(package)
    limit = 16 * 1024 * 1024
    before = {path: file_identity(path, limit) for path in targets}
    if package is not None and before[package]:
        check_archive(package.read_bytes())

    # Verify exactly the files consumed by this invocation. A source may be
    # shared by several runs, so retain one bounded copy through validation.
    inputs = {}
    size = 0

    def read(relative):
        nonlocal size
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"invalid study input: {relative}")
        path = ROOT / relative
        if path not in inputs:
            ordinary(path)
            if path in targets or not path.is_file():
                raise ValueError(f"invalid study input: {path}")
            size += path.stat().st_size
            if size > 64 * 1024 * 1024:
                raise ValueError("study inputs exceed 64 MiB")
            inputs[path] = path.read_bytes()
        return inputs[path]

    manifest = json.loads(read(RECORDS))
    if history:
        verify_input_history(manifest["runs"])
    studies = studies_from(manifest, read)
    for run in manifest["runs"]:
        check_replay_inputs(run, read)
    outputs = {
        home: excerpt(studies, SITE_REGISTRY, home=True),
        reader: excerpt(studies, PUBLIC_REGISTRY, home=False),
    }
    if not write:
        for path, text in outputs.items():
            if not before[path] or before[path][-1] != hashlib.sha256(text.encode()).hexdigest():
                raise ValueError(f"research study excerpt is stale: {path}")
    if package is not None:
        archive = verifier_archive(read)
        check_archive(archive)
        outputs[package] = archive

    def verified():
        for path, prior in inputs.items():
            ordinary(path)
            if not path.is_file() or path.stat().st_size != len(prior) or path.read_bytes() != prior:
                raise ValueError(f"study input changed during generation: {path}")
        return outputs

    def unchanged():
        if any(file_identity(path, limit) != prior for path, prior in before.items()):
            raise ValueError("study destination changed during generation")

    if write:
        verified()
        install_file_set(ROOT, stage, reader, outputs, verified, export=package, expected=before)
    elif package is not None and (not before[package] or before[package][-1] != hashlib.sha256(archive).hexdigest()):
        def check_stage(staged):
            if staged.read_bytes() != archive:
                raise ValueError("staged verifier package changed")
            verified()
            unchanged()
        print(f"Installing verifier archive {package}")
        replace_bytes(package, archive, check_stage=check_stage)
    else:
        verified()
        unchanged()
    return len(studies), len(manifest["agenda"])


def main() -> None:
    from admission_guard import canonical_access

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate Quarto summaries")
    parser.add_argument("--package", type=Path, help="write the deterministic verifier replay ZIP")
    parser.add_argument("--verify-input-history", action="store_true",
                        help="also compare input identities with the original Git trees in a full checkout")
    args = parser.parse_args()
    try:
        with canonical_access(ROOT, write=args.write or args.package is not None):
            count, agenda = synchronize(write=args.write, package=args.package, history=args.verify_input_history)
    except (BadZipFile, OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Research study check failed: {error}") from error
    print(f"Research studies validated: {count} studies and {agenda} active questions.")


if __name__ == "__main__":
    main()
