"""Rehearse the Pages handoff without contacting a host or publishing."""

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_tested_site_bundle as bundles
import select_tested_site_deployment as selector
import validate_public_status_consistency as remote
import validate_tested_artifact_deployment as workflow


class PublicationObservation(unittest.TestCase):
    base = "https://example.invalid/book/"
    revision = "a" * 40
    chapter = "chapters/one.html"

    def test_checked_revision_must_come_from_complete_current_run(self):
        source = workflow.BUILD.with_name("validate-pr.yml").read_text()
        args = workflow.BUILD.read_text(), workflow.DEPLOY.read_text()
        self.assertFalse(workflow.validation_gate_errors(*args, source))
        for needle, substitute in [
            ("runs-on:", "if: cancelled()\\n    runs-on:"),
            ("--tier pr", "--tier release"),
            ("id: checked", "id: checked\\n        if: always()"),
            ("steps.checked.outputs.revision", "github.sha"),
            ("--ci-runtime", "--ci-runtime || true"),
        ]:
            with self.subTest(mutation=substitute):
                self.assertTrue(workflow.validation_gate_errors(*args, source.replace(needle, substitute)))
        steps = yaml.load(source, Loader=yaml.BaseLoader)["jobs"]["validation"]["steps"]
        command = next(step["run"] for step in steps if step.get("id") == "checked")
        actual = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        for claimed, passes in [("0" * 40, False), (actual, True)]:
            env = dict(os.environ, GITHUB_SHA=claimed, GITHUB_OUTPUT=str(self.output))
            result = subprocess.run(["bash", "-e", "-c", command], cwd=ROOT, env=env)
            self.assertEqual(result.returncode == 0, passes)
            self.assertEqual(self.output.exists(), passes)
        self.assertEqual(self.output.read_text().strip(), f"revision={actual}")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="pages-observation-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.bundle = self.root / "download"
        self.site = self.bundle / "site"
        self.output = self.root / "step-output"
        self.status = dict(status_id="fixture", source_commit=self.revision, source_tree_state="clean",
                           build_context="tested_commit", counts={"chapters": 1}, digests={"input": "test"},
                           chapter_order=[dict(public_path=self.chapter, title="Example")])
        built = self.root / "tested"
        data = {
            "index.html": f'<a class="sidebar-item-text" href="{self.chapter}">1 Example</a>',
            self.chapter: "<h1>Example</h1>Keep the old method.",
            remote.STATUS_PATH: json.dumps(self.status),
        }
        for name, contents in data.items():
            path = built / "site" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents)
        self.manifest = bundles.build_manifest(built / "site", allow_local=False)
        (built / bundles.MANIFEST_NAME).write_text(json.dumps(self.manifest))
        shutil.copytree(built, self.bundle)
        self.upload = self.root / "upload"
        self.jobs = yaml.safe_load(workflow.DEPLOY.read_text())["jobs"]

    def verify(self, expected=None, success=True):
        run = subprocess.run([
            sys.executable, str(ROOT / "scripts/validate_tested_site_bundle.py"),
            "--bundle", str(self.bundle), "--expected-commit", expected or self.revision,
            "--github-output", str(self.output),
        ], capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode == 0, success, run.stderr or run.stdout)
        self.assertEqual(self.output.exists(), success)
        return run.stderr + run.stdout

    def prepare(self):
        self.assertTrue(selector.decision(self.revision, self.revision)["eligible"])
        self.verify()
        self.record = self.output.read_text().removeprefix("observations=")
        self.assertEqual(json.loads(self.record)["tree"], self.manifest["site"]["tree_sha256"])
        shutil.copytree(self.site, self.upload)
        self.assertEqual(bundles.file_rows(self.upload), self.manifest["site"]["files"])
        self.assertFalse(selector.decision(self.revision, "b" * 40)["eligible"])
        self.assertTrue(selector.decision(self.revision, self.revision)["eligible"])
        with redirect_stdout(io.StringIO()):
            self.pages = remote.expected_pages(self.record, self.status)

    def read(self, url):
        self.assertTrue(url.startswith(self.base))
        return (self.upload / (url.removeprefix(self.base) or "index.html")).read_bytes()

    def check(self, fetch=None, attempts=1, delay=0):
        log = io.StringIO()
        with patch.object(remote, "fetch_url", side_effect=fetch or self.read), redirect_stdout(log), \
                patch.object(remote.time, "sleep") as sleep:
            errors = remote.observe(self.base, self.status, require_clean=True, pages=self.pages,
                                    attempts=attempts, delay=delay)
        return errors, log.getvalue(), sleep.call_count

    def test_verified_upload_and_changed_conclusion(self):
        self.prepare()
        self.assertFalse(self.check()[0])
        (self.upload / self.chapter).write_text("<h1>Example</h1>Adopt the new method.")
        errors, log, _ = self.check()
        self.assertIn(self.chapter, errors[0])
        self.assertIn("inconsistent bytes", log)
        self.assertNotIn("matched", log)

    def test_compact_landing_checks_the_chapter_nav_before_and_after_upload(self):
        link = f'<a href="./{self.chapter}"><span>1</span>&nbsp; <span>Example</span></a>'
        nav = '<nav aria-label="Technical chapters">' + link + '</nav>'
        # Neither a featured chapter nor a second menu may supply a missing entry.
        outside = f'<a class="sidebar-item-text" href="{self.chapter}">1 Example</a>'
        page = outside + nav + '<nav aria-label="Other">' + link + '</nav>'
        (self.site / "index.html").write_text(page)
        self.manifest = bundles.build_manifest(self.site, allow_local=False)
        (self.bundle / bundles.MANIFEST_NAME).write_text(json.dumps(self.manifest))
        self.prepare()
        self.assertFalse(self.check()[0])
        for substitute in ("", link + link, link.replace("Example", "Different"),
                           link.replace("./", "/"), link.replace("./", "https://other.invalid/book/")):
            with self.subTest(substitute=substitute):
                bad = page.replace(nav, nav.replace(link, substitute))
                self.assertTrue(remote.landing_navigation_errors(bad, self.base, self.status))

    def test_superseded_and_modified_download(self):
        self.assertIn("does not match requested", self.verify("b" * 40, success=False))
        (self.site / self.chapter).write_text("changed")
        self.assertIn("bundle site differs", self.verify(success=False))

    def test_missing_record_or_expected_chapter(self):
        (self.site / self.chapter).unlink()
        (self.site / "chapters").rmdir()
        marker = self.bundle / bundles.MANIFEST_NAME
        marker.write_text(json.dumps(bundles.build_manifest(self.site, allow_local=False)))
        self.assertIn("missing from tested inventory", self.verify(success=False))
        marker.unlink()
        self.assertIn("must contain", self.verify(success=False))

    def test_missing_or_inconsistent_handoff(self):
        self.prepare()
        record = json.loads(self.record)
        for raw in ["", "null", json.dumps(record | {"commit": "b" * 40}),
                    json.dumps(record | {"pages": {}}), json.dumps(record | {"tree": "?"})]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                remote.expected_pages(raw, self.status)

    def test_revision_unavailable_partial_then_complete(self):
        self.prepare()
        sequence = iter([json.dumps(self.status | {"source_commit": "b" * 40}).encode(),
                         TimeoutError(), b"[]", b"bad json", b"\xff"])

        def read(url):
            if url.endswith(remote.STATUS_PATH):
                item = next(sequence, None)
                if isinstance(item, Exception):
                    raise item
                if item is not None:
                    return item
            return self.read(url)

        errors, log, waits = self.check(read, attempts=6, delay=10)
        self.assertFalse(errors)
        self.assertEqual(waits, 5)
        for term in ("different deployed revision", "unavailable", "inconsistent", "6/6 matched"):
            self.assertIn(term, log)

    def test_missing_chapter_stays_uncertain(self):
        self.prepare()
        (self.upload / self.chapter).unlink()
        errors, log, waits = self.check(attempts=12)
        self.assertEqual(waits, 11)
        self.assertIn("unavailable chapter", errors[0])
        self.assertIn("12/12 uncertain", log)
        for attempts, delay in [(0, 0), (13, 0), (1, -1), (1, 61)]:
            self.assertTrue(self.check(attempts=attempts, delay=delay)[0])

    def test_interruption_leaves_pending_notice(self):
        self.prepare()
        summary = self.root / "summary"
        steps = self.jobs["deploy"]["steps"]
        pending, = [s for s in steps if s.get("id") == "pending"]
        env = dict(os.environ, TESTED_PAGES=self.record, UPLOAD_ID="42", GITHUB_STEP_SUMMARY=str(summary))
        subprocess.run(["bash", "-e", "-c", pending["run"]], check=True, env=env, timeout=10)
        initial = summary.read_text()
        for value in ["Publication uncertain", self.revision, self.manifest["site"]["tree_sha256"], "42"]:
            self.assertIn(value, initial)

        def interrupt(url):
            if url.endswith(self.chapter):
                raise KeyboardInterrupt()
            return self.read(url)

        with self.assertRaises(KeyboardInterrupt):
            self.check(interrupt)
        self.assertEqual(summary.read_text(), initial)
        self.assertNotIn("Observed the tested", initial)

    def test_experiment_resources_require_separate_bundle_approval(self):
        resources = yaml.safe_load((workflow.ROOT / "_quarto.yml").read_bytes())["project"]["resources"]
        copies = bundles.PUBLIC_COPIES
        self.assertEqual(workflow.experiment_copy_errors(resources, copies), [])
        kit = "experiments/last_shift/last_shift.zip"
        self.assertIn(kit, resources)
        self.assertEqual(workflow.experiment_copy_errors(resources, copies - {kit}),
                         [f"experiment missing bundle approval: {kit}"])
        self.assertEqual(workflow.experiment_copy_errors([p for p in resources if p != kit], copies),
                         [f"experiment missing Quarto resource: {kit}"])

    def test_workflow_must_carry_observation_through(self):
        build, deploy = workflow.BUILD.read_text(), workflow.DEPLOY.read_text()
        self.assertEqual(workflow.validate_text(build, deploy), [])
        for text in ("--require-handoff", "TESTED_PAGES: ${{ needs.deploy.outputs.observations }}",
                     "observations: ${{ steps.verified.outputs.observations }}", "Publication uncertain",
                     "timeout-minutes: 30", " --retry-delay 10", "id: pending", "id: verified",
                     "OBSERVE_URL: ${{ steps.deployment.outputs.page_url }}", "ref: ${{ github.sha }}"):
            with self.subTest(text=text):
                self.assertIn(text, deploy)
                self.assertTrue(workflow.validate_text(build, deploy.replace(text, "")))

    def test_loopback_transport_and_partial_upload(self):
        from functools import partial
        from http.server import HTTPServer, SimpleHTTPRequestHandler
        from threading import Thread

        class Quiet(SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        self.prepare()
        with HTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(self.upload))) as server:
            worker = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
            worker.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}/"
                def check():
                    return remote.validate_remote_site(base, self.status, require_clean=True, pages=self.pages)

                self.assertFalse(check())
                (self.upload / self.chapter).unlink()
                self.assertIn("unavailable chapter", check()[0])
                (self.upload / "index.html").write_text("changed")
                self.assertIn("inconsistent bytes at index.html", check()[0])
            finally:
                server.shutdown()
                worker.join(timeout=5)
                self.assertFalse(worker.is_alive())

    def test_success_without_a_destination_stays_uncertain(self):
        steps = self.jobs["deploy"]["steps"]
        check, = [s for s in steps if "OBSERVE_URL" in s.get("env", {})]
        self.assertEqual(check["env"]["OBSERVE_URL"], "${{ steps.deployment.outputs.page_url }}")
        for url in ("", self.base):
            result = subprocess.run(["bash", "-e", "-c", check["run"]], timeout=5,
                                    env=dict(os.environ, OBSERVE_URL=url), text=True, capture_output=True)
            self.assertEqual(result.returncode == 0, bool(url))
            if not url:
                self.assertIn("uncertain", result.stderr)
