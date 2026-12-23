#!/usr/bin/env python3
"""Validate the tested-build to no-rebuild deployment workflow boundary."""

from __future__ import annotations

import sys
import shlex
from pathlib import Path
import yaml


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / ".github" / "workflows" / "build-pages-artifact.yml"
DEPLOY = ROOT / ".github" / "workflows" / "publish.yml"

PUBLICATION_SOURCE_CHECKS = (
    "python3 scripts/validate_book.py",
    "python3 scripts/validate_publication.py",
    "python3 scripts/validate_public_status_consistency.py",
    "python3 scripts/validate_source_appendices.py",
    "python3 scripts/validate_source_evidence_audit.py",
    "python3 scripts/validate_outline_consistency.py",
    "python3 scripts/validate_human_reader_current.py",
    "python3 scripts/validate_p7_1c_reader_prose_quality.py",
    "python3 scripts/validate_claim_atom_registry.py",
)

BUNDLE_COMMANDS = (
    "python3 scripts/build_tested_site_bundle.py --site _site --output build/pages-tested --with-reader",
    "python3 -ISB atlas/tests/pages_budget.py build/pages-tested/site",
    "python3 -ISB atlas/tests/public_inventory.py _site build/pages-tested/site",
    "python3 -ISB atlas/tests/course_parity.py _site build/pages-tested/site",
    "python3 -ISB atlas/tests/public_offline.py build/pages-tested/site",
    "node atlas/tests/pages.cjs build/pages-tested/site --sweep",
    'python3 scripts/validate_tested_site_bundle.py --bundle build/pages-tested --expected-commit "$GITHUB_SHA"',
)

BUILD_REQUIRED = (
    "name: Build tested Pages artifact",
    *PUBLICATION_SOURCE_CHECKS,
    "python3 scripts/admission_guard.py --run quarto render --to html",
    "python3 scripts/admission_guard.py --run quarto render papers --to html",
    "python3 scripts/validate_paper_library.py --site _site",
    *BUNDLE_COMMANDS,
    "name: pages-tested-${{ github.sha }}",
    "uses: actions/upload-artifact@",
)

DEPLOY_REQUIRED = (
    "workflow_dispatch:",
    "run: python3 scripts/authorize_pages_run.py",
    "ref: ${{ github.sha }}",
    "uses: actions/download-artifact@",
    "run-id: ${{ inputs.tested_run }}",
    "name: pages-tested-${{ github.sha }}",
    'python3 scripts/validate_tested_site_bundle.py --bundle build/pages-tested --expected-commit "${{ github.sha }}"',
    "uses: actions/upload-pages-artifact@",
    "path: build/pages-tested/site",
    "uses: actions/deploy-pages@",
    "--url \"${{ needs.deploy.outputs.page_url }}\"",
)

DEPLOY_FORBIDDEN = (
    "quarto render",
    "lake build",
    "run_validation_registry.py",
    "build_tested_site_bundle.py",
    "sync_scaffold.py",
)


def validation_gate_errors(build: str, deploy: str, validation: str) -> list[str]:
    """A PR artifact or a skipped job can never substitute for this invocation."""
    from validate_release_reproducibility import check_tier

    def load(source):
        return yaml.load(source, Loader=yaml.BaseLoader)

    def mandatory(step):
        return not {"if", "continue-on-error"}.intersection(step)

    try:
        caller, publisher, reusable = map(load, (build, deploy, validation))
        jobs = caller["jobs"]
        producer = jobs["build"]
        job = reusable["jobs"]["validation"]
        steps = job["steps"]
        runs = [s for s in steps if "scripts/run_validation_registry.py" in s.get("run", "")]
        checked = [s for s in steps if s.get("id") == "checked"]
        events = caller["on"]
        checkout, = (s for s in producer["steps"] if s.get("uses", "").startswith("actions/checkout@"))
        valid = (
            events == {"push": {"branches": ["main"]}, "workflow_dispatch": ""}
            and caller["permissions"] == reusable["permissions"] == {"contents": "read"}
            and set(jobs) == {"validation", "build"}
            and jobs["validation"] == {"uses": "./.github/workflows/validate-pr.yml"}
            and producer["needs"] == "validation" and "continue-on-error" not in producer
            and producer["if"].strip() == (
                "github.ref == 'refs/heads/main' && needs.validation.result == 'success' && "
                "needs.validation.outputs.revision == github.sha")
            and mandatory(checkout) and checkout["with"] == {"fetch-depth": "0"}
            and set(reusable["on"]) == {"pull_request", "workflow_call"}
            and reusable["on"]["workflow_call"]["outputs"]["revision"]["value"] ==
                "${{ jobs.validation.outputs.revision }}"
            and job["outputs"]["revision"] == "${{ steps.checked.outputs.revision }}"
            and len(checked) == len(runs) == 1 and steps.index(checked[0]) > steps.index(runs[0])
            and mandatory(checked[0]) and mandatory(job) and mandatory(runs[0])
            and checked[0]["run"].strip().splitlines() == [
                'test "$(git rev-parse HEAD)" = "$GITHUB_SHA"',
                'echo "revision=$GITHUB_SHA" >> "$GITHUB_OUTPUT"']
            and set(publisher['on']) == {'workflow_dispatch'}
            and set(publisher['on']['workflow_dispatch']['inputs']) == {'approved_sha','tested_run'}
            and publisher["jobs"]["deploy"]["if"].strip() == (
                "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && "
                "github.run_attempt == 1 && inputs.approved_sha == github.sha")
        )
        if valid:
            return check_tier("pr", reusable)
    except (yaml.YAMLError, KeyError, TypeError, ValueError, AttributeError) as error:
        return [f"invalid PR-to-build handoff: {error}"]
    return ["require the full PR tier for this main SHA and trusted deployment source"]


def validate_text(build: str, deploy: str) -> list[str]:
    errors: list[str] = []
    for fragment in BUILD_REQUIRED:
        if fragment not in build:
            errors.append(f"tested-build workflow missing: {fragment}")
    for fragment in DEPLOY_REQUIRED:
        if fragment not in deploy:
            errors.append(f"deployment workflow missing: {fragment}")
    for fragment in DEPLOY_FORBIDDEN:
        if fragment in deploy:
            errors.append(f"deployment workflow must not rebuild or revalidate source: {fragment}")
    if deploy.find("validate_tested_site_bundle.py") > deploy.find("upload-pages-artifact@"):
        errors.append("deployment must verify the downloaded bundle before Pages upload")
    errors.extend(workflow_selection_errors(build, deploy))
    errors.extend(validation_gate_errors(build, deploy, BUILD.with_name("validate-pr.yml").read_text()))
    return errors


def workflow_selection_errors(build: str, deploy: str) -> list[str]:
    """Inspect executable step ownership; a matching comment cannot be a gate."""
    errors = []
    try:
        build_value, deploy_value = yaml.safe_load(build), yaml.safe_load(deploy)
        steps = deploy_value["jobs"]["deploy"]["steps"]
        build_steps = build_value["jobs"]["build"]["steps"]
        by_id = {step.get("id"): (index, step) for index, step in enumerate(steps) if step.get("id")}
        selection = by_id["selection"]
        final_selection = by_id["final-selection"]
        deployment = by_id["deployment"]
        auth_index, auth = by_id["authorization"]
        if (auth_index >= selection[0] or "if" in auth or "continue-on-error" in auth
                or auth["run"] != "python3 scripts/authorize_pages_run.py"
                or auth["env"] != {"TESTED_RUN":"${{ inputs.tested_run }}",
                                   "APPROVED_SHA":"${{ inputs.approved_sha }}","GH_TOKEN":"${{ github.token }}"}):
            return ["must authorize the selected build before promotion"]
    except (yaml.YAMLError, KeyError, TypeError, AttributeError) as error:
        return [f"deployment selection structure is invalid: {error}"]
    source_steps = [step for step in build_steps if step.get("name") == "Validate book publication sources"]
    expected_sources = [shlex.split(command) for command in PUBLICATION_SOURCE_CHECKS]
    expected_sources.append(["python3", "scripts/validate_tested_artifact_deployment.py"])
    try:
        source_commands = [shlex.split(line) for line in source_steps[0].get("run", "").splitlines() if line.strip()] if len(source_steps) == 1 else []
    except ValueError:
        source_commands = []
    if (source_commands != expected_sources or not source_steps or "if" in source_steps[0]
            or source_steps[0].get("continue-on-error", False)):
        errors.append("publication source checks must execute unconditionally and require failures")
    if deploy_value.get("concurrency", {}).get("cancel-in-progress") is not False:
        errors.append("a late older completion must not cancel an active current deployment")
    for _, step in (selection, final_selection):
        command = step.get("run", "")
        if not command.startswith("python3 scripts/select_tested_site_deployment.py ") or '--candidate "${{ github.sha }}"' not in command or '--github-output "$GITHUB_OUTPUT"' not in command:
            errors.append("selection must invoke the exact candidate/main selector and publish its decision")
    if not selection[0] < final_selection[0] < deployment[0]:
        errors.append("candidate selection and final selection must precede deployment")
    if final_selection[1].get("if") != "steps.selection.outputs.eligible == 'true'":
        errors.append("final selection must be conditioned on initial eligibility")
    if deployment[1].get("if") != "steps.final-selection.outputs.eligible == 'true'":
        errors.append("deployment must consume the final eligibility decision")
    preparation = [index for index, step in enumerate(steps) if
                   any(action in step.get("uses", "") for action in ("download-artifact@", "upload-pages-artifact@"))
                   or "validate_tested_site_bundle.py" in step.get("run", "")]
    if len(preparation) != 3 or any(not selection[0] < index < final_selection[0] or steps[index].get("if") != "steps.selection.outputs.eligible == 'true'" for index in preparation):
        errors.append("download, verification and upload must all occur between eligibility checks")
    if deploy_value["jobs"].get("attest", {}).get("if") != "needs.deploy.outputs.page_url != ''":
        errors.append("a skipped deployment must not imply an attestation")
    errors.extend(handoff_errors(deploy_value["jobs"], steps, by_id))
    render_steps = [step for step in build_steps if step.get("name") == "Render clean HTML"]
    guarded_renders = [
        ["python3", "scripts/admission_guard.py", "--run", "quarto", "render", "--to", "html"],
        ["python3", "scripts/admission_guard.py", "--run", "quarto", "render", "editions/reader_manuscript/current", "--to", "html"],
        ["python3", "scripts/admission_guard.py", "--run", "quarto", "render", "papers", "--to", "html"],
    ]
    try:
        lines = [shlex.split(line) for line in render_steps[0].get("run", "").splitlines() if line.strip()] if len(render_steps) == 1 else []
        actual = [line for line in lines if "quarto" in line and "render" in line]
    except ValueError:
        actual = []
    if (actual != guarded_renders or not render_steps or "if" in render_steps[0]
            or render_steps[0].get("continue-on-error", False)):
        errors.append("canonical renders must hold the source read lease and require failures")
    bundles = [step for step in build_steps if step.get("name") == "Build and verify tested artifact"]
    if (len(bundles) != 1 or "if" in bundles[0] or bundles[0].get("continue-on-error", False)
            or tuple(bundles[0].get("run", "").strip().splitlines()) != BUNDLE_COMMANDS):
        errors.append("require the complete, unconditional tested bundle and reader checks in order")
    browser_steps = [step for step in build_steps if "validate_live_human_view_browser.js" in step.get("run", "")]
    expected_browser = [
        ["node", "scripts/validate_live_human_view_browser.js", "--strict", "--all-chapters", "--all-viewports"],
        ["python3", "scripts/validate_live_human_view_browser_report.py", "--site", "_site"],
    ]
    try:
        commands = [shlex.split(line) for line in browser_steps[0]["run"].splitlines() if line.strip()] if len(browser_steps) == 1 else []
    except ValueError:
        commands = []
    if (commands != expected_browser or browser_steps[0].get("continue-on-error", False)
            or "if" in browser_steps[0]):
        errors.append("publication must require the strict complete browser producer then its current-report consumer")
    elif any(index <= build_steps.index(browser_steps[0]) for index, step in enumerate(build_steps)
             if "build_tested_site_bundle.py" in step.get("run", "") or "upload-artifact@" in step.get("uses", "")
             and step.get("if") != "always()"):
        errors.append("browser report acceptance must precede bundling and artifact upload")
    return errors


def handoff_errors(jobs: dict, steps: list, by_id: dict) -> list[str]:
    """Follow the tested bytes through upload, pending notice and observation."""
    try:
        verified_index, verified = by_id["verified"]
        pending_index, pending = by_id["pending"]
        upload_index, upload = by_id["upload"]
        deploy_index, deployment = by_id["deployment"]
        download_index, = [i for i, step in enumerate(steps) if "download-artifact@" in step.get("uses", "")]
        attest = jobs["attest"]
        crawl, = [s for s in attest["steps"] if "validate_public_status_consistency.py" in s.get("run", "")]
        target, = [s for s in steps if "OBSERVE_URL" in s.get("env", {})]
        command, summary = crawl["run"].replace("\\\n", " ").strip().splitlines()
        tested = "${{ github.sha }}"
        outputs = "${{ steps.verified.outputs.observations }}"
        verify_args = shlex.split(verified["run"])
        observe_args = shlex.split(command)
        valid = (
            download_index < verified_index < upload_index < by_id["final-selection"][0] < pending_index < deploy_index
            and steps[download_index]["with"]["run-id"] == "${{ inputs.tested_run }}"
            and steps[download_index]["with"]["name"] == "pages-tested-" + tested
            and steps[download_index]["with"]["path"] == "build/pages-tested"
            and verify_args == ["python3", "scripts/validate_tested_site_bundle.py", "--bundle", "build/pages-tested",
                                "--expected-commit", tested, "--github-output", "$GITHUB_OUTPUT"]
            and upload["with"]["path"] == "build/pages-tested/site"
            and upload["with"]["name"] == deployment["with"]["artifact_name"]
            and pending["if"] == deployment["if"]
            and pending["env"]["TESTED_PAGES"] == jobs["deploy"]["outputs"]["observations"] == outputs
            and pending["env"]["UPLOAD_ID"] == "${{ steps.upload.outputs.artifact_id }}"
            and all(x in pending["run"] for x in ("GITHUB_STEP_SUMMARY", "Publication uncertain", "UPLOAD_ID"))
            and steps.index(target) > deploy_index and target["if"] == deployment["if"]
            and target["env"]["OBSERVE_URL"] == "${{ steps.deployment.outputs.page_url }}"
            and "exit 1" in target["run"]
            and jobs["deploy"]["outputs"]["page_url"] == "${{ steps.deployment.outputs.page_url }}"
            and all([s["with"]["ref"] for s in group if "actions/checkout@" in s.get("uses", "")] == [tested]
                    for group in (steps, attest["steps"]))
            and attest["needs"] == "deploy" and 1 <= attest["timeout-minutes"] <= 30
            and "if" not in crawl
            and crawl["env"]["TESTED_PAGES"] == "${{ needs.deploy.outputs.observations }}"
            and observe_args == ["python3", "scripts/validate_public_status_consistency.py", "--url",
                                 "${{ needs.deploy.outputs.page_url }}", "--require-clean", "--attempts", "12",
                                 "--retry-delay", "10", "--require-handoff"]
            and "GITHUB_STEP_SUMMARY" in summary
            and not any(s.get("continue-on-error", False) for s in (
                steps[download_index], verified, upload, pending, deployment, target, crawl, attest, jobs["deploy"]))
        )
    except (ValueError, IndexError, KeyError, TypeError, AttributeError):
        valid = False
    return [] if valid else ["expected one verified upload, pending publication notice and bounded observation"]


def negative_controls(build: str, deploy: str) -> list[str]:
    failures: list[str] = []
    controls = {
        "skipped tier": (build.replace("needs: validation", "needs: []"), deploy),
        "wrong SHA": (build.replace("revision == github.sha", "revision != github.sha"), deploy),
        "cancelled tier": (build.replace("result == 'success'", "result == 'cancelled'"), deploy),
        "manual bypass": (build.replace("github.ref ==", "github.event_name == 'workflow_dispatch' || github.ref =="), deploy),
        "foreign source": (build, deploy.replace("run: python3 scripts/authorize_pages_run.py", "run: true")),
        "PR deployment": (build, deploy.replace("workflow_dispatch:", "pull_request:")),
        "missing source check": (build.replace("          python3 scripts/validate_book.py\n", "", 1), deploy),
        "decorative source check": (build.replace("          python3 scripts/validate_book.py", "          echo python3 scripts/validate_book.py", 1), deploy),
        "conditional source checks": (build.replace("      - name: Validate book publication sources\n", "      - name: Validate book publication sources\n        if: 'false'\n", 1), deploy),
        "ignored source check failure": (build.replace("      - name: Validate book publication sources\n", "      - name: Validate book publication sources\n        continue-on-error: true\n", 1), deploy),
        "deploy rebuild": (build, deploy + "\n      - run: quarto render\n"),
        "missing paper-library render": (build.replace("          python3 scripts/admission_guard.py --run quarto render papers --to html\n", "", 1), deploy),
        "unguarded canonical render": (build.replace("python3 scripts/admission_guard.py --run quarto render --to html", "quarto render --to html", 1), deploy),
        "decorative canonical render guard": (build.replace("python3 scripts/admission_guard.py --run quarto render --to html", "echo python3 scripts/admission_guard.py --run quarto render --to html", 1), deploy),
        "missing rendered paper validation": (build.replace("          python3 scripts/validate_paper_library.py --site _site\n", "", 1), deploy),
        "current-run artifact": (build, deploy.replace("run-id: ${{ inputs.tested_run }}", "run-id: ${{ github.run_id }}", 1)),
        "unbound commit": (build, deploy.replace("--expected-commit \"${{ github.sha }}\"", "", 1)),
        "late-run cancellation": (build, deploy.replace("cancel-in-progress: false", "cancel-in-progress: true")),
        "ignored eligibility": (build, deploy.replace("if: steps.final-selection.outputs.eligible == 'true'", "if: always()")),
        "decorative selection": (build, deploy.replace("run: python3 scripts/select_tested_site_deployment.py", "run: echo python3 scripts/select_tested_site_deployment.py")),
        "optional browser": (build.replace("--strict --all-chapters --all-viewports", "--all-chapters --all-viewports"), deploy),
        "missing browser report": (build.replace("          python3 scripts/validate_live_human_view_browser_report.py --site _site\n", ""), deploy),
        "decorative browser report": (build.replace("          python3 scripts/validate_live_human_view_browser_report.py", "          echo python3 scripts/validate_live_human_view_browser_report.py"), deploy),
        "consumer before producer": (build.replace("          node scripts/validate_live_human_view_browser.js --strict --all-chapters --all-viewports\n          python3 scripts/validate_live_human_view_browser_report.py --site _site",
                                                      "          python3 scripts/validate_live_human_view_browser_report.py --site _site\n          node scripts/validate_live_human_view_browser.js --strict --all-chapters --all-viewports"), deploy),
        "conditional browser": (build.replace("      - name: Browser-smoke live Human view\n", "      - name: Browser-smoke live Human view\n        if: 'false'\n"), deploy),
        "ignored browser report failure": (build.replace("      - name: Browser-smoke live Human view\n", "      - name: Browser-smoke live Human view\n        continue-on-error: true\n"), deploy),
    }
    for label, (candidate_build, candidate_deploy) in controls.items():
        if not validate_text(candidate_build, candidate_deploy):
            failures.append(f"negative control was incorrectly accepted: {label}")
    return failures


def experiment_copy_errors(resources: list[str], copies: frozenset[str]) -> list[str]:
    """Catch drift before rendering. Quarto cannot authorize a download by itself."""
    declared = {p for p in resources if p.startswith("experiments/")}
    approved = {p for p in copies if p.startswith("experiments/")}
    return [f"experiment missing bundle approval: {p}" for p in sorted(declared - approved)] + [
        f"experiment missing Quarto resource: {p}" for p in sorted(approved - declared)
    ]


def main() -> None:
    from build_tested_site_bundle import PUBLIC_COPIES

    errors: list[str] = []
    for path in (BUILD, DEPLOY):
        if not path.exists():
            errors.append(f"missing {path.relative_to(ROOT)}")
    if errors:
        fail(errors)
    build = BUILD.read_text(encoding="utf-8", errors="ignore")
    deploy = DEPLOY.read_text(encoding="utf-8", errors="ignore")
    errors.extend(validate_text(build, deploy))
    errors.extend(negative_controls(build, deploy))
    resources = yaml.safe_load((ROOT / "_quarto.yml").read_bytes())["project"]["resources"]
    errors.extend(experiment_copy_errors(resources, PUBLIC_COPIES))
    fail(errors)
    print("Tested-artifact deployment validation passed: mandatory publication source checks, successful-run handoff, exact-main selection, guarded renders, strict browser/report gates, commit binding, no deploy rebuild, and 26 rejecting negative controls.")


def fail(errors: list[str]) -> None:
    if not errors:
        return
    print("Tested-artifact deployment validation failed:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)


if __name__ == "__main__":
    main()
