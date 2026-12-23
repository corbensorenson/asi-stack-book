#!/usr/bin/env python3
"""Concise contributor commands over the existing validation authority."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import shlex
import tempfile

from run_validation_registry import base_unit, execution_contract, select_units
from validation_projection_plan import plan, projection_owners
from repository_custody import offline_git_environment
from validation_runtime import capability_error, execute_guarded, identity
from build_knowledge_graph_companion import input_paths as knowledge_graph_inputs
from build_tested_site_bundle import file_rows
import book_semantic_diff


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "validation/registry.json"

# These are reviewed post-render interfaces, not a second publication pipeline.
# The actual commands must still exist, unchanged, in the canonical workflow.
HTML_RENDER = "python3 scripts/admission_guard.py --run quarto render --to html"
HTML_INTERFACES = {
    "build_human_reader_public_site.py": ["--site", "_site", "--check"],
    "validate_paper_library.py": ["--site", "_site"],
    "finalize_public_reading_routes.py": ["--site", "_site", "--check"],
    "validate_product_projections.py": ["--site", "_site"],
    "validate_release_channels.py": ["--site", "_site", "--require-clean"],
    "validate_public_status_consistency.py": ["--site", "_site", "--require-clean"],
    "validate_live_human_view.py": [],
    "validate_short_courses.py": ["--site", "_site"],
    "check_inference_routes.cjs": ["_site"],
    "check_inference_labs.cjs": ["_site"],
    "validate_public_reading_routes_browser.js": ["_site"],
    "validate_live_human_view_browser.js": ["--strict", "--all-chapters", "--all-viewports"],
    "validate_live_human_view_browser_report.py": ["--site", "_site"],
}


def html_check_path(script: str) -> str:
    directory = "tests" if script in {"check_inference_routes.cjs", "check_inference_labs.cjs"} else "scripts"
    return f"{directory}/{script}"


def html_plan(root: Path, site: Path, *, local: bool) -> dict:
    if error := capability_error("module:yaml"):
        raise ValueError(error)
    import yaml
    from validate_tested_artifact_deployment import BUNDLE_COMMANDS
    workflow = root / ".github/workflows/build-pages-artifact.yml"
    workflow_bytes = workflow.read_bytes()
    data = yaml.safe_load(workflow_bytes)
    checks = []
    found = set()
    # The source gate can invoke the same validators with different arguments.
    # Locate the actual render, retaining checks later in that same run block.
    commands = [(step, line.strip()) for step in data["jobs"]["build"]["steps"]
                for line in step.get("run", "").splitlines() if line.strip()]
    boundaries = [i for i, (_, command) in enumerate(commands) if command == HTML_RENDER]
    if len(boundaries) != 1:
        raise ValueError("canonical workflow needs exactly one main HTML render")
    boundary = boundaries[0]
    render_step = commands[boundary][0]
    if "if" in render_step or render_step.get("continue-on-error", False):
        raise ValueError("main HTML render is conditional or ignores failure")
    # These checks consume the assembled reader, not the supplied Quarto tree.
    # Verify the whole block before excluding it from a local HTML-only run.
    bundle = commands[-1][0]
    if (bundle.get("name") != "Build and verify tested artifact" or "if" in bundle
            or bundle.get("continue-on-error", False)
            or tuple(bundle.get("run", "").strip().splitlines()) != BUNDLE_COMMANDS):
        raise ValueError("missing or changed tested bundle checks in canonical workflow")
    for step, line in commands[boundary + 1:-len(BUNDLE_COMMANDS)]:
        tokens = shlex.split(line, comments=True)
        if not tokens:
            continue
        if len(tokens) < 2 or tokens[0] not in {"python3", "node"}:
            raise ValueError(f"unreviewed post-render command: {line}")
        script = Path(tokens[1]).name
        if (script in {"build_human_reader_public_site.py", "finalize_public_reading_routes.py"}
                and tokens == ["python3", f"scripts/{script}", "--site", "_site"]):
            continue  # The corresponding --check invocation is required below.
        if script not in HTML_INTERFACES:
            if script not in {"admission_guard.py", "build_canonical_public_status.py",
                              "build_product_projections.py", "build_release_channels.py"}:
                raise ValueError(f"workflow has an unreviewed HTML check interface: {script}")
            continue
        if "if" in step or step.get("continue-on-error", False):
            raise ValueError(f"required HTML check is conditional or ignores failure: {script}")
        runtime = "node" if script.endswith((".js", ".cjs")) else "python3"
        if (script in found or tokens[0] != runtime or tokens[1] != html_check_path(script)
                or tokens[2:] != HTML_INTERFACES[script]):
            raise ValueError(f"HTML interface drifted in canonical workflow: {script}; review the adapter")
        found.add(script)
        args = [str(site) if value == "_site" else value for value in tokens[2:]
                if not (local and value == "--require-clean")]
        if "_site" not in tokens[2:]:
            args.extend(["--site", str(site)])
        if script == "build_human_reader_public_site.py":
            # CI checks immediately after installation. Local previews already
            # include the later dictionary and search projections.
            args.append("--finalized")
        checks.append({"script": script, "workflow_step": step["name"], "args": args,
                       "runtime": runtime, "timeout_seconds": 900 if runtime == "node" else 180,
                       "side_effects": "ignored_outputs" if runtime == "node" else "read_only",
                       "capabilities": ["unix_process_groups", "tool:node"] if runtime == "node" else ["python", "unix_process_groups", "tool:git", "module:yaml", "module:jsonschema"]})
    if found != set(HTML_INTERFACES):
        raise ValueError(f"canonical workflow is missing reviewed HTML checks: {sorted(set(HTML_INTERFACES) - found)}")
    return {"schema_version": "asi_stack.html_check_plan.v1", "workflow": str(workflow),
            "workflow_sha256": hashlib.sha256(workflow_bytes).hexdigest(), "site": str(site),
            "mode": "local_diagnostic" if local else "clean_tested_commit_required", "checks": checks,
            "scope": "Post-render checks taken from the canonical Pages workflow; no rendering, installations, uploads, deployments or derivative-format work. Local mode relaxes only the two clean-commit status requirements."}


def html_files(site: Path) -> dict[str, str]:
    files = {row["path"]: row["sha256"] for row in file_rows(site)}
    if "index.html" not in files:
        raise ValueError("rendered HTML index.html is missing")
    return files


def product_input_paths(root: Path) -> list[str]:
    # Resolve from the builder's source declarations. A supplied site can be
    # stale, and its install manifest also contains virtual status digests.
    from build_product_projections import ProductInputs, ROOT as product_root
    if root.resolve() != product_root:
        raise ValueError("product input inventory belongs to a different checkout")
    return [path.relative_to(product_root).as_posix() for path in ProductInputs(None).data]


def html_inputs(root: Path, checks: list[dict]) -> dict:
    from validate_chapter_consolidation_sequence import RETIRED_CHAPTER_STUBS
    # Capture the manuscripts and explicit runtime interfaces in addition to
    # the complete site bytes. This is a declared-input check, not a whole-Git
    # snapshot assertion or proof of render provenance.
    inputs = ["book_structure.json", "validation/registry.json", "assets/styles.scss",
              "assets/skip-link.html", "assets/reading-mode.html", "assets/search-navigation.html",
              "assets/reader-overlays.html",
              "index.qmd", "preface.qmd", "docs/external_review_status.md",
              "docs/project_improvements.md", "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md",
              "_quarto.yml", "assets/filters/chapter-freshness.lua", "scripts/chapter_freshness.py",
              ".github/workflows/build-pages-artifact.yml",
              "editions/reader_manuscript/current/conclusion_claim_crosswalk.json",
              "scripts/validate_tested_artifact_deployment.py",
              "scripts/book.py", "scripts/validation_runtime.py", "scripts/schema_validation.py", "scripts/admission_guard.py",
              "scripts/build_product_projections.py", "scripts/generated_directory.py", "scripts/projection_files.py",
              "scripts/book_semantic_diff.py", "scripts/book_rehearsal.py", "scripts/repository_custody.py",
              "scripts/build_tested_site_bundle.py", "scripts/build_release_channels.py",
              "scripts/build_canonical_public_status.py", "schemas/product_projection_manifest.schema.json",
              "schemas/canonical_public_status.schema.json", "schemas/narrative_product_spine.schema.json",
              "scripts/scifact_certification.py", "scripts/agent_reading.py",
              "assets/quarto-evidence-search.js",
              *product_input_paths(root),
              *knowledge_graph_inputs(lambda name: (root / name).read_bytes()),
              *[html_check_path(row["script"]) for row in checks],
              *[path.relative_to(root).as_posix() for pattern in (
                  "inference/*.qmd", "training/*.qmd", "tests/test_training_course.py",
                  "tests/test_inference*.py", "experiments/training_journeys/**/*",
                  "experiments/inference_lab/**/*", "experiments/inference_research/**/*",
              ) for path in root.glob(pattern) if path.is_file() and "__pycache__" not in path.parts],
              "scripts/validate_chapter_consolidation_sequence.py",
              *[f"chapters/{name}.html" for name in RETIRED_CHAPTER_STUBS],
              "scripts/sync_scaffold.py", "scripts/source_refresh.py", "scripts/implementation_readings.py", "scripts/claim_questions.py",
              "evidence_quality/claim_identity_graph.json", "schemas/book_structure.schema.json",
              "scripts/validate_source_evidence_audit.py", "scripts/sync_chapter_source_crosswalks.py",
              "scripts/sync_paper_library.py", "papers/paper_library.json", "papers/_quarto.yml",
              "papers/search-navigation.html", "papers/manuscript-presentation.lua",
              "papers/styles.scss", "papers/library-filter.js",
              *[path.relative_to(root).as_posix() for path in (root / "appendices").glob("*.qmd")],
              *[path.relative_to(root).as_posix() for path in (root / "papers").glob("*.qmd")],
              *[path.relative_to(root).as_posix() for path in (root / "sources/source_notes").glob("*.md")],
              *[path.relative_to(root).as_posix() for path in (root / "chapters").glob("*.qmd")],
              *[path.relative_to(root).as_posix() for path in (root / "editions/reader_manuscript/current").glob("*.qmd")]]
    result = identity(root, sorted(set(inputs)))
    rendered = root / "editions/reader_manuscript/current/_book"
    if rendered.exists() or rendered.is_symlink():
        if rendered.is_symlink():
            raise ValueError("rendered reader input must not be a link")
        result.update({f"editions/reader_manuscript/current/_book/{path}": value for path, value in html_files(rendered).items()})
    return result


def check_html(result: dict, root: Path, site: Path, *, diagnostics: Path | None = None,
               check_resources=None, environment=None) -> dict:
    before = html_files(site)
    input_before = html_inputs(root, result["checks"])
    if input_before.get(".github/workflows/build-pages-artifact.yml") != result["workflow_sha256"]:
        raise ValueError("workflow changed after planning")
    build = root / "build"
    if build.is_symlink():
        raise ValueError("diagnostics directory must not be a link")
    build.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="book-html-check-", dir=diagnostics or build))
    records = []
    halted = False
    for row in result["checks"]:
        missing = [f"{name}: {error}" for name in row["capabilities"] if (error := capability_error(name))]
        record = dict(row)
        if halted:
            record.update(status="not_run", diagnostic_id="fail_fast_stop")
        elif missing:
            record.update(status="not_run", diagnostic_id="missing_capability", reason="; ".join(missing))
            halted = True
        else:
            command = ["node" if row["runtime"] == "node" else sys.executable,
                       str(root / html_check_path(row["script"])), *row["args"]]
            if row["script"] == "validate_live_human_view_browser.js":
                command.extend(["--report", str(output / "browser.json")])
            elif row["script"] == "validate_live_human_view_browser_report.py":
                command.extend(["--report", str(output / "browser.json")])
            print(f"Checking {row['script']} from {row['workflow_step']}", flush=True)
            try:
                outcome = execute_guarded(
                    command, source_root=root, cwd=root, log=output / f"{row['script']}.log",
                    timeout=row["timeout_seconds"], check_resources=check_resources, environment=environment,
                )
                record.update(outcome)
                record["command"] = record.pop("inner_command", command)
            except OSError as error:
                record.update(status="failed", diagnostic_id="execution_error", reason=str(error))
            halted = record["status"] != "passed"
        records.append(record)
    site_unchanged = html_files(site) == before
    input_error = None
    try:
        after = html_inputs(root, result["checks"])
        changed = sorted(name for name in input_before.keys() | after.keys()
                         if input_before.get(name) != after.get(name))
    except (OSError, ValueError, KeyError, TypeError) as error:
        # A removed input or broken manifest must not discard completed logs.
        changed = None
        input_error = str(error)
    unchanged = site_unchanged and changed == []
    report = {"schema_version": "asi_stack.html_check_run.v1", "status": "pass" if not halted and unchanged else "fail",
              "plan": result, "units": records, "site_sha256": before, "input_sha256": input_before,
              "site_unchanged": site_unchanged, "changed_inputs": changed, "input_recheck_error": input_error,
              "declared_inputs_and_site_unchanged": unchanged,
              "scope": "Post-render repository checks only; no clean build provenance, CI success, release approval or support movement is inferred."}
    path = output / "report.json"
    path.write_text(json.dumps(report, indent=2) + "\n")
    if diagnostics is not None:
        for row in records:
            if row["status"] != "passed":
                print(row["script"], row.get("reason") or row.get("diagnostic_id") or row["status"], file=sys.stderr)
                log = output / f"{row['script']}.log"
                if log.exists():
                    print(log.read_bytes()[-3000:].decode(errors="replace"), file=sys.stderr)
                break
        if not unchanged:
            print("Site or declared inputs changed", changed, input_error, file=sys.stderr)
        return report
    print(f"HTML checks: {report['status']}; report {path}", flush=True)
    return report


def changed_paths(base: str) -> list[str]:
    # Accept Git revisions as structured argv, never as shell text. Resolve a
    # user-supplied base before diffing both the index and working tree.
    commit = subprocess.run(["git", "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}"],
                            cwd=ROOT, capture_output=True, check=True, timeout=30, env=offline_git_environment()).stdout.decode().strip()
    result = subprocess.run(["git", "diff", "--no-renames", "--name-only", "-z", commit, "--"],
                            cwd=ROOT, capture_output=True, check=True, timeout=30, env=offline_git_environment())
    return [path.decode("utf-8") for path in result.stdout.split(b"\0") if path]


def delegate(tier: str, names: list[str], report: str) -> None:
    command = [sys.executable, str(ROOT / "scripts/run_validation_registry.py"), "--tier", tier,
               "--report", str(ROOT / "build" / report)]
    for name in names:
        command.extend(["--select", name])
    # Replace the wrapper: the runner owns budgets, logs, process groups and
    # truthful exit codes without an extra unbounded parent subprocess.
    os.execv(sys.executable, command)


def local_site(root: Path, directory: Path) -> Path:
    site = directory if directory.is_absolute() else root / directory
    if site.is_symlink() or any(parent.is_symlink() for parent in site.parents):
        raise ValueError("rendered site must not traverse a symlink")
    site = site.resolve()
    if site != root / "_site" and (not site.is_relative_to(root / "build") or site == root / "build"):
        raise ValueError("rendered site must be _site or a directory below ignored build/")
    return site


def dependency_reviews(root: Path, today: date) -> dict:
    """Use the inventory's actual review dates, independent of replay date overrides."""
    from validate_ci_supply_chain_pins import validate_inventory

    inventory = json.loads((root / "ci/dependency_pin_inventory.json").read_bytes())
    schema = json.loads((root / "schemas/ci_dependency_pin_inventory.schema.json").read_bytes())
    issues = validate_inventory(inventory, schema, as_of=today)
    due = []
    for row in inventory["pins"]:
        deadline = date.fromisoformat(row["review_due_on"])
        age = (today - date.fromisoformat(row["reviewed_on"])).days
        state = ("expired" if today > deadline else
                 "due_soon" if age >= inventory["review_policy"]["warning_age_days"] else "within_window")
        due.append({"id": row["id"], "due": deadline.isoformat(), "state": state})
    return {"as_of_utc": today.isoformat(), "deadlines": due, "inventory_issues": issues}


def html_diagnostic(root: Path, site: Path, report_path: Path) -> dict:
    """Compare a named local run against the selected site. Never execute saved commands."""
    if not report_path.is_absolute():
        report_path = root / report_path
    if (report_path.is_symlink() or any(parent.is_symlink() for parent in report_path.parents)
            or not report_path.resolve().is_relative_to(root / "build") or not report_path.is_file()):
        raise ValueError("supply an ordinary HTML check report under build/")
    raw = report_path.read_bytes()
    report = json.loads(raw)
    if report["schema_version"] != "asi_stack.html_check_run.v1" or report["status"] not in ("pass", "fail"):
        raise ValueError("expected an HTML check run")
    plan = report["plan"]
    if plan["mode"] not in ("local_diagnostic", "clean_tested_commit_required"):
        raise ValueError("unknown HTML check mode")
    current = html_plan(root, site, local=plan["mode"] == "local_diagnostic")
    units = report["units"]
    if not units or len(units) != len(plan["checks"]) or not all(
        all(row.get(k) == v for k, v in step.items()) and row["status"] in ("passed", "failed", "not_run", "timed_out", "cancelled")
        for step, row in zip(plan["checks"], units)
    ):
        raise ValueError("report omits, reorders or changes a planned check")
    outstanding = [
        {"script": row["script"], "status": row["status"], "diagnostic_id": row.get("diagnostic_id")}
        for row in units if row["status"] != "passed" or row.get("exit_code") != 0 or row.get("diagnostic_id") != "ok"
    ]
    unchanged = (report["site_unchanged"] is True and report["changed_inputs"] == []
                 and report["input_recheck_error"] is None and report["declared_inputs_and_site_unchanged"] is True)
    if report["status"] == "pass" and (outstanding or not unchanged):
        raise ValueError("reported pass conflicts with checks or input changes")

    def differences(saved: dict, observed: dict) -> list[str]:
        return sorted(key for key in saved.keys() | observed.keys()
                      if key not in saved or key not in observed or saved[key] != observed[key])

    inputs = html_inputs(root, current["checks"])
    rendered = html_files(site)
    stale_inputs = differences(report["input_sha256"], inputs)
    stale_files = differences(report["site_sha256"], rendered)
    status_file = "status/canonical-public-status.json"
    status = None
    if status_file in rendered:
        status_bytes = (site / status_file).read_bytes()
        if hashlib.sha256(status_bytes).hexdigest() != rendered[status_file]:
            raise ValueError("site status changed during inspection")
        metadata = json.loads(status_bytes)
        status = {key: metadata[key] for key in (
            "source_commit", "source_tree_state", "build_context", "build_timestamp", "deployment_channel")}
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True, timeout=30).strip()
    matches = (report["status"] == "pass" and plan == current and not stale_inputs and not stale_files
               and status is not None and status["source_commit"] == head)
    history = []
    for receipt in sorted((root / "release_records").glob("*.json")):
        release = json.loads(receipt.read_bytes())
        if release.get("release_state") == "pages_deployed":
            history.append({"record": receipt.name, "source_commit": release["source_commit"]})
    return {
        "report_sha256": hashlib.sha256(raw).hexdigest(), "reported_result": report["status"],
        "checked_mode": plan["mode"], "checked_site": plan["site"], "checks": len(units),
        "failed_or_not_run": outstanding, "unchanged_during_run": unchanged,
        "input_recheck_error": report["input_recheck_error"], "changed_inputs_during_run": report["changed_inputs"],
        "checked_status_sha256": report["site_sha256"].get(status_file), "inspected_status_sha256": rendered.get(status_file),
        "same_plan": plan == current, "changed_since_run": {"inputs": stale_inputs, "site": stale_files},
        "checkout_head": head, "inspected_build": status, "local_pass_matches": matches,
        "historical_pages_receipts": history, "remote_attestation": "not_observed",
        "dependency_reviews": dependency_reviews(root, datetime.now(timezone.utc).date()),
        "scope": "Local file comparison only. No remote observation, release authorization or claim support effect.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="Inspect tier capabilities, review gaps and side effects; do not run checks")
    doctor.add_argument("--tier", choices=("pr", "deep", "release"), default="pr")
    doctor.add_argument("--html-report", type=Path, help="Compare one saved HTML check with the specified local site")
    doctor.add_argument("--site", type=Path, help="Site inspected alongside --html-report")
    for name in ("plan", "check"):
        sub = commands.add_parser(name, help="Inspect affected current owners" if name == "plan" else "Run named affected checks after required reviews/rebuilds")
        sub.add_argument("--changed", action="append", default=[], help="Normalized repository-relative changed path; repeatable, including a proposed new file")
        sub.add_argument("--base", help="Git base revision for tracked index/worktree changes; untracked proposals require --changed")
        if name == "check":
            sub.add_argument("--tier", choices=("pr", "deep", "release"), default="deep")
            sub.add_argument("--full", action="store_true", help="Run the full tier instead of a targeted plan")
    projections = commands.add_parser("projections", help="List current rebuild owners or run their existing consumers")
    projections.add_argument("--check", action="store_true", help="Run all named current-projection checks without running rebuild commands")
    history = commands.add_parser(
        "history", help="List reviewed retained-history checks or replay one explicitly selected check",
        description="Use plan and projections for current work. Historical integration scripts and dated "
                    "builders preserve earlier decisions. See docs/repository_map.md#historical-tools. "
                    "Only listed checks can run here.",
    )
    history.add_argument("--select", help="Exact reviewed retained-history unit ID or script")
    semantic = commands.add_parser("semantic-diff", help="Review authored changes to definitions, evidence and measurement scope")
    base_input = semantic.add_mutually_exclusive_group(required=True)
    base_input.add_argument("--base", help="Git revision to compare from")
    base_input.add_argument("--graphs", nargs=2, type=Path, metavar=("BEFORE", "AFTER"),
                            help="Compare two local graph.json.gz files, including record and input changes")
    semantic.add_argument("--head", help="Git revision to compare to; defaults to the working copy")
    owner = semantic.add_mutually_exclusive_group()
    owner.add_argument("--owners", action="store_true", help="List chapter additions, removals, moves and changed fields")
    owner.add_argument("--source", metavar="ID", help="Trace an external source change to its chapter assignments")
    semantic.add_argument("--notice", choices=book_semantic_diff.SOURCE_NOTICES,
                          help="Flag an unverified event for --source without changing the inventory")
    owner.add_argument("--chapter", metavar="ID", help="Compare one chapter’s claim, targets, source assignments and citations")
    semantic.add_argument("--format", choices=("markdown", "json"), default="markdown")
    html = commands.add_parser("html", help="Plan or run the canonical workflow's post-render checks against an existing local site")
    html.add_argument("--site", type=Path, default=Path("_site"))
    html.add_argument("--plan", action="store_true", help="Preview existing workflow checks, budgets and output effects without running them")
    html.add_argument("--local", action="store_true", help="Permit diagnostic dirty-worktree status; this cannot certify a deployable tested commit")
    commands.add_parser("rehearse", help="Render and check a disposable local site using the existing Human Reader render")
    args = parser.parse_args()
    if args.command == "rehearse":
        from book_rehearsal import rehearse
        try:
            rehearse(ROOT, html_plan, html_inputs, check_html)
        except (OSError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            parser.error(str(error))
        return
    if args.command == "semantic-diff":
        try:
            report = book_semantic_diff.review(ROOT, args)
            text = (json.dumps(report, ensure_ascii=False, indent=2) if args.format == "json"
                    else book_semantic_diff.markdown(report))
        except (OSError, EOFError, ValueError, KeyError, TypeError) as error:
            parser.error(str(error))
        print(text)
        return
    if args.command == "html":
        try:
            site = local_site(ROOT, args.site)
        except ValueError as error:
            parser.error(str(error))
        result = html_plan(ROOT, site, local=args.local)
        if args.plan:
            print(json.dumps(result, indent=2))
        else:
            report = check_html(result, ROOT, site)
            if report["status"] != "pass":
                raise SystemExit(1)
        return
    registry_bytes = REGISTRY.read_bytes()
    registry = json.loads(registry_bytes)
    if args.command == "doctor":
        if bool(args.html_report) != bool(args.site):
            parser.error("supply --html-report and --site together")
        inspection = {}
        if args.html_report:
            try:
                inspection["html"] = html_diagnostic(ROOT, local_site(ROOT, args.site), args.html_report)
            except (OSError, ValueError, KeyError, AttributeError, TypeError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
                parser.error(f"cannot compare HTML report: {error}")
        units = select_units(registry, args.tier, [])
        contracts = [execution_contract(registry, unit) for unit in units]
        capabilities = sorted({name for contract in contracts for name in contract["capabilities"]}
                              | set(base_unit(registry)["execution"]["capabilities"]))
        missing = {name: error for name in capabilities if (error := capability_error(name))}
        unreviewed = [unit["id"] for unit, contract in zip(units, contracts) if contract["review_state"] != "reviewed"]
        print(json.dumps({**inspection, "status": "missing_capability" if missing else "incomplete_contract_review" if unreviewed else "preflight_only",
                          "python": sys.executable, "python_version": sys.version.split()[0], "tier": args.tier,
                          "selected_units": len(units), "capabilities": capabilities, "missing": missing,
                          "unreviewed_contract_count": len(unreviewed), "unreviewed_contracts": unreviewed,
                          "side_effect_counts": dict(Counter(contract["side_effects"] for contract in contracts)),
                          "scope": "Capability availability only; unreviewed contracts prevent a complete environment or safe-concurrency assertion."}, indent=2))
        if missing or (inspection and not inspection["html"]["local_pass_matches"]):
            raise SystemExit(1)
        return
    if args.command == "history":
        eligible = [unit for unit in registry["units"] if
                    (contract := execution_contract(registry, unit))["review_state"] == "reviewed" and
                    contract["historical_mode"] in {"retained_commit", "frozen_bytes"} and contract["side_effects"] == "read_only"]
        if args.select:
            matches = [unit for unit in eligible if args.select in {unit["id"], unit["script"]}]
            if not matches:
                parser.error("selection is not a reviewed read-only retained-history check; inspect the named historical owner directly")
            delegate("release", [unit["id"] for unit in matches], "book-history-report.json")
        print(json.dumps({"retained_history_checks": [{"id": unit["id"], "script": unit["script"], "args": unit["args"]} for unit in eligible],
                          "guide": "docs/repository_map.md#historical-tools",
                          "scope": "Reviewed replay commands only; no historical builder --write or terminal receipt rewriting."}, indent=2))
        return
    if args.command == "projections":
        nodes = projection_owners(registry, ROOT)
        if args.check:
            delegate("release", sorted({name for node in nodes for name in node["checks"]}), "book-projection-report.json")
        print(json.dumps({"current_projections": nodes, "scope": "Commands are a preview; manual review boundaries remain required. No writes performed."}, indent=2))
        return
    if args.command == "check" and args.full:
        if args.changed or args.base:
            parser.error("--full does not accept changed-path selection")
        delegate(args.tier, [], "book-full-check-report.json")
    paths = args.changed + (changed_paths(args.base) if args.base else [])
    if not paths:
        parser.error("provide --changed or --base; use check --full for the complete tier")
    result = plan(registry, paths, ROOT)
    result["registry_sha256"] = hashlib.sha256(registry_bytes).hexdigest()
    if args.command == "plan":
        print(json.dumps(result, indent=2))
        return
    allowed = {unit["id"] for unit in select_units(registry, args.tier, [])}
    names = [row["id"] for row in result["checks"] if row["id"] in allowed]
    outside = [row["id"] for row in result["checks"] if row["id"] not in allowed]
    if outside:
        parser.error(f"affected checks exceed --tier {args.tier}: {outside}; select a sufficient tier")
    if not names:
        parser.error("no checks have declared this input; use check --full rather than treating unknown coverage as pass")
    print("Running declared affected checks. Review-required rebuilds are not performed; full CI still gates admission.", flush=True)
    delegate(args.tier, names, "book-targeted-check-report.json")


if __name__ == "__main__":
    try:
        from admission_guard import canonical_access
        with canonical_access(ROOT):
            main()
    except (OSError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        raise SystemExit(f"Contributor command failed: {error}")
