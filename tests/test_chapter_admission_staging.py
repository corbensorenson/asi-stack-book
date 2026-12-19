"""Candidate isolation/custody tests; these do not approve a real chapter."""

import copy
from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import prepare_chapter_admission as admission
import validate_dynamic_spine as dynamic_spine


class CurrentSourceBoundaryTests(unittest.TestCase):
    def test_public_examples_and_declared_render_inputs_survive_staging(self):
        from book_rehearsal import sources
        registry = json.loads((REPO / "validation/registry.json").read_text())
        paths = set(admission.source_paths(REPO, registry))
        self.assertFalse(set(sources(REPO)) - paths)
        for name in ("scripts/book_rehearsal.py", "tests/test_book_rehearsal.py",
                     "scripts/reader_page_audit.py",
                     "tests/test_research_denominators.py", "tests/test_neural_teaching_replay.py",
                     "experiments/neural_architecture_diagnostics/verify.py",
                     "experiments/neural_architecture_diagnostics/teaching_inputs.json",
                     "experiments/artifact_reality_refinement/replay_checkpoints.py"):
            self.assertIn(name, paths)

    def test_book_and_admission_agree_on_numbered_appendix_references(self):
        import validate_book
        schema = json.loads((REPO / "schemas/book_structure.schema.json").read_text())
        chapter = schema["properties"]["parts"]["items"]["properties"]["chapters"]["items"]
        mapping = chapter["properties"]["claim_source_mappings"]["items"]
        sections = mapping["properties"]["paper_review"]["properties"]["sections"]
        for check in (validate_book.validate_schema_value, admission.validate_value):
            self.assertEqual([], check(["11.4", "A.8", "A.10", "B.2.1"], sections, "sections"))
            for invalid in (["A"], ["A."], ["a.8"], ["AA.10"], ["8-10"], ["A.8", "A.8"]):
                self.assertTrue(check(invalid, sections, "sections"), invalid)

    def test_scaffold_exercise_dependency_is_explicit_even_before_git_add(self):
        registry = json.loads((REPO / "validation/registry.json").read_text())
        helper = "scripts/implementation_readings.py"
        self.assertIn(helper, registry["required_artifacts"])
        units = {row["script"]: row for row in registry["units"]}
        for script in ("sync_scaffold.py", "validate_dynamic_spine.py"):
            self.assertIn(helper, units[script]["input_artifacts"])
            self.assertIn("validation/registry.json", units[script]["input_artifacts"])
        projection = next(row for row in registry["current_projections"]
                          if "appendices/K_implementation_horizons.qmd" in row["outputs"])
        self.assertIn(helper, projection["inputs"])
        self.assertIn("validation/registry.json", projection["inputs"])
        self.assertIn(helper, admission.source_paths(REPO, registry))

    def test_improvement_acceptance_catalog_survives_declared_source_staging(self):
        registry = json.loads((REPO / "validation/registry.json").read_text())
        consumer = next(row for row in registry["units"] if row["script"] ==
                        "validate_post_v2_3_maintenance_transfer_and_publication_roadmap.py")
        catalog = "docs/project_improvements.md"
        self.assertIn(catalog, consumer["input_artifacts"])
        self.assertIn(catalog, admission.source_paths(REPO, registry))
        with tempfile.TemporaryDirectory() as directory:
            staged = Path(directory) / catalog
            admission.copy_file(admission.regular_file(REPO, catalog), staged)
            self.assertEqual((REPO / catalog).read_bytes(), staged.read_bytes())


class CopyPolicyTests(unittest.TestCase):
    def test_small_copy_preserves_mode_and_is_independent(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "check.py"
            target = Path(temp) / "stage" / "check.py"
            source.write_bytes(b"x" * (128 * 1024 - 1))
            source.chmod(0o755)
            with patch.object(admission.sys, "platform", "darwin"), patch.object(admission.subprocess, "run") as run:
                admission.copy_file(source, target)
                run.assert_not_called()
            self.assertFalse(source.samefile(target))
            self.assertEqual(target.stat().st_mode, source.stat().st_mode)
            self.assertEqual(target.read_bytes(), source.read_bytes())
            target.write_bytes(b"revised")
            self.assertEqual(source.stat().st_size, 128 * 1024 - 1)

    def test_large_copy_uses_clone_only_on_macos_and_recovers_from_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "archive"
            source.write_bytes(b"a" * (128 * 1024))
            for platform in ("darwin", "linux"):
                target = Path(temp) / platform / "archive"
                with self.subTest(platform=platform), patch.object(admission.sys, "platform", platform):
                    with patch.object(admission.subprocess, "run") as run:
                        run.return_value.returncode = 1
                        admission.copy_file(source, target)
                        self.assertEqual(run.call_count, int(platform == "darwin"))
                    self.assertEqual(target.read_bytes(), source.read_bytes())
                    self.assertFalse(source.samefile(target))


class AdmissionStagingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / "repository"
        self.root.mkdir()
        self.patch = self.root / "build/candidate"
        self.patch.mkdir(parents=True)
        self.stage = self.root / "build/stage"
        # Reuse the real shape contract and an existing authored metadata row;
        # synthetic fixture prose is never claimed to pass editorial admission.
        self.structure = json.loads((REPO / "book_structure.json").read_text())
        self.structure["parts"] = [self.structure["parts"][0]]
        self.structure["parts"][0]["chapters"] = [self.structure["parts"][0]["chapters"][0]]
        self.old = self.structure["parts"][0]["chapters"][0]
        self.write(self.root, "book_structure.json", self.structure)
        self.write(self.root, "sources/source_inventory.json", json.loads((REPO / "sources/source_inventory.json").read_text()))
        self.write(self.root, "schemas/book_structure.schema.json", json.loads((REPO / "schemas/book_structure.schema.json").read_text()))
        units = [{"id": f"fixture:{index}", "script": script, "args": [], "execution_tier": "pr"}
                 for index, script in enumerate(sorted(admission.REQUIRED_CHECKS))]
        self.registry = {"tier_order": ["pr", "deep", "release"], "base_gate": {"script": "validate_book.py"},
                         "required_artifacts": ["book_structure.json", "scripts/new-registered-helper.py"], "units": units,
                         "summary": {"required_artifact_count": 2}}
        self.write(self.root, "validation/registry.json", self.registry)
        self.write(self.root, "scripts/run_validation_registry.py", "# synthetic test runner, never executed\n")
        self.write(self.root, "chapters/existing.qmd", "Existing fixture prose\n")
        self.run_git("init", "-q")
        self.run_git("add", ".")
        self.run_git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "Fixture source")
        self.run_git("remote", "add", "origin", "https://example.invalid/book.git")
        # An explicitly registered new file is copied; unknown personal files
        # and ignored private caches are preserved in the source and excluded.
        self.write(self.root, "scripts/new-registered-helper.py", "# registered untracked helper\n")
        self.write(self.root, "personal/unknown.txt", "keep private fixture\n")
        self.write(self.root, "sources/raw/private.txt", "keep ignored fixture\n")
        self.proposal = {"schema_version": admission.PROPOSAL_VERSION, "admission_state": "not_admitted",
                         "manifest_sha256": admission.digest(self.root / "book_structure.json"),
                         "source_inventory_sha256": admission.digest(self.root / "sources/source_inventory.json"),
                         "part_id": self.structure["parts"][0]["id"], "insert_at": 1,
                         "chapter": {"id": "candidate-owner", "title": "Candidate Owner"}}
        self.candidate = copy.deepcopy(self.structure)
        new = copy.deepcopy(self.old)
        new.update(id="candidate-owner", title="Candidate Owner", file="chapters/candidate-owner.qmd")
        self.candidate["parts"][0]["chapters"].append(new)
        self.write_candidate()

    @staticmethod
    def write(root, relative, value):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value) + "\n" if not isinstance(value, str) else value)

    def write_candidate(self):
        self.write(self.patch, "book_structure.json", self.candidate)
        self.write(self.patch, "chapters/candidate-owner.qmd", "---\ntitle: Candidate Owner\n---\n\nAuthored test fixture only.\n")

    def run_git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, capture_output=True, check=True, timeout=30)

    def prepare(self, **options):
        return admission.prepare(self.root, self.proposal, self.patch, self.stage, **options)

    def test_retained_stage_preflights_space_and_does_not_hash_oversized_patch(self):
        with patch.object(admission.shutil, "disk_usage") as usage:
            usage.return_value.free = 4 * admission.GIB
            with self.assertRaisesRegex(ValueError, "4 GiB"):
                self.prepare()
        self.assertFalse(self.stage.exists())
        # Lower the limit in the fixture. Never allocate a multi-gigabyte file.
        with patch.object(admission, "GIB", 8), patch.object(admission, "digest") as read:
            with self.assertRaisesRegex(ValueError, "before staging"):
                self.prepare()
            read.assert_not_called()
        self.assertFalse(self.stage.exists())

    def test_retained_space_is_shared_across_custom_stage_names_and_preserves_failed_work(self):
        build = self.root / "build"
        for parent in ("earlier", "another/group"):
            prior = build / parent
            (prior / "workspace").mkdir(parents=True)
            (prior / "admission.json").write_text('{"status":"incomplete"}')
            (prior / "workspace/keep").write_bytes(b"x" * 2048)
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "large").write_bytes(b"x" * 8192)
        (build / "earlier/workspace/linked").symlink_to(outside)
        self.assertLess(admission.retained_usage(build, self.stage), 8192)
        with patch("validation_runtime.GIB", 1800), patch.object(admission, "copy_file") as copy_file:
            with self.assertRaisesRegex(ValueError, "2 retained admission stages"):
                self.prepare()
            copy_file.assert_not_called()
        self.assertFalse(self.stage.exists())
        self.assertEqual((build / "earlier/workspace/keep").read_bytes(), b"x" * 2048)
        self.stage = build / "another/group/new"
        with self.assertRaisesRegex(ValueError, "nest"):
            self.prepare()

    def test_retained_stage_space_check_is_exclusive_and_separate_from_disposable_work(self):
        with admission.canonical_access(self.root / "build", write=True):
            with self.assertRaisesRegex(ValueError, "lock"):
                self.prepare()
        self.stage = self.root / "build/.book-rehearsal/kept"
        with self.assertRaisesRegex(ValueError, "disposable"):
            self.prepare()
        self.assertFalse(self.stage.exists())

    def test_offline_stage_without_origin_copies_final_sources_once(self):
        self.run_git("remote", "remove", "origin")
        with patch.dict(os.environ, GIT_DIR=str(self.root / "absent"), GIT_ALLOW_PROTOCOL="https",
                        PYTHONPATH=str(self.root / "untrusted")), \
                patch.object(admission, "copy_file", wraps=admission.copy_file) as copy_file, \
                patch.object(admission, "execute_guarded", side_effect=self.successful_report) as execute:
            receipt = self.prepare(validate=True)
        self.assertEqual(receipt["status"], "birth_checks_passed_not_admitted")
        env = execute.call_args.kwargs["environment"]
        self.assertNotIn("GIT_DIR", env)
        self.assertNotIn("PYTHONPATH", env)
        self.assertEqual(env["GIT_ALLOW_PROTOCOL"], "")
        self.assertEqual(env["TMPDIR"], str(self.stage))
        self.assertEqual(admission.git(self.stage / "workspace", "remote"), b"")
        copies = [c.args[1] for c in copy_file.call_args_list]
        self.assertEqual(len(copies), len(set(copies)))
        self.assertEqual(len(copies), len(set(receipt["source_files"]) | set(receipt["patch_files"])))

    def test_retained_validation_budget_stop_keeps_incomplete_receipt(self):
        original = (self.root / "book_structure.json").read_bytes()

        def grow(command, **kwargs):
            with patch("validation_runtime.GIB", 8):
                kwargs["check_resources"]()
            self.fail("retained stage was not monitored")

        with patch.object(admission, "execute_guarded", side_effect=grow), self.assertRaisesRegex(ValueError, "2 GiB"):
            self.prepare(full=True)
        receipt = json.loads((self.stage / "admission.json").read_bytes())
        self.assertEqual(receipt["status"], "incomplete")
        self.assertIn("2 GiB", receipt["error"])
        self.assertEqual(original, (self.root / "book_structure.json").read_bytes())

    def test_disposable_birth_checks_repeat_without_installing_or_accumulating(self):
        original = (self.root / "book_structure.json").read_bytes()
        previous = self.root / "build/previous-review"
        previous.write_text("keep")
        before = set((self.root / "build").rglob("*"))
        def selected(command, **kwargs):
            self.assertEqual(command.count("--select"), len(admission.REQUIRED_CHECKS))
            kwargs["check_resources"]()
            return self.successful_report(command, **kwargs)
        for _ in range(2):
            with patch.object(admission, "execute_guarded", side_effect=selected):
                result = admission.rehearse_candidate(self.root, self.proposal, self.patch)
            self.assertEqual(result["status"], "birth_checks_passed_not_admitted")
            self.assertEqual(result["admission_state"], "not_admitted")
            self.assertTrue(result["workspace_removed"])
            self.assertEqual(len(result["validation_report_sha256"]), 64)
            self.assertGreater(result["working_bytes_at_finish"], 0)
            self.assertEqual(before, set((self.root / "build").rglob("*")))
            self.assertEqual(original, (self.root / "book_structure.json").read_bytes())
            self.assertEqual(previous.read_text(), "keep")

    def test_rehearsal_rejects_missing_report_and_cleans_after_termination(self):
        original = (self.root / "book_structure.json").read_bytes()
        work = self.root / "build/.book-rehearsal"
        # Real child, fixture emits a message but no report.
        self.write(self.root, "scripts/run_validation_registry.py", "print('missing report')\n")
        output = io.StringIO()
        with redirect_stderr(output):
            result = admission.rehearse_candidate(self.root, self.proposal, self.patch)
        self.assertEqual(result["status"], "rejected")
        self.assertIn("missing report", output.getvalue())
        self.assertEqual(result["runner_status"], "passed")
        self.assertEqual(result["reason"], "missing_validation_report")
        self.assertFalse(work.exists())
        with patch.object(admission, "copy_file", side_effect=lambda *_: signal.raise_signal(signal.SIGTERM)):
            with self.assertRaises(KeyboardInterrupt):
                admission.rehearse_candidate(self.root, self.proposal, self.patch)
        self.assertFalse(work.exists())
        self.assertEqual(original, (self.root / "book_structure.json").read_bytes())
        self.assertTrue((self.patch / "chapters/candidate-owner.qmd").is_file())

    def test_rehearsal_refuses_install_or_explicit_output(self):
        for flag in (["--stage", str(self.stage)], ["--install"], ["--full"]):
            argv = ["prepare", "--candidate", str(self.patch), "--proposal", "proposal", "--rehearse", *flag]
            with patch.object(sys, "argv", argv), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as result:
                admission.main()
            self.assertEqual(result.exception.code, 2)
        self.assertFalse(self.stage.exists())

    def successful_report(self, command, **kwargs):
        report_path = Path(command[command.index("--report") + 1])
        report_path.parent.mkdir(parents=True)
        report = {"status": "pass", "registry_drift": False,
                  "registry_sha256": {"validation/registry.json": admission.digest(Path(kwargs["cwd"]) / "validation/registry.json")},
                  "units": [{"unit_id": "base-gate", "status": "passed"}] +
                           [{"unit_id": row["id"], "status": "passed"} for row in self.registry["units"]]}
        report_path.write_text(json.dumps(report))
        return {"status": "passed", "exit_code": 0}

    def test_complete_candidate_is_isolated_and_still_not_admitted(self):
        manifest = (self.root / "book_structure.json").read_bytes()
        stamp = (self.root / "book_structure.json").stat().st_mtime_ns
        receipt = self.prepare()
        self.assertEqual("prepared_unvalidated", receipt["status"])
        self.assertEqual("not_admitted", receipt["admission_state"])
        workspace = self.stage / "workspace"
        self.assertEqual(self.candidate, json.loads((workspace / "book_structure.json").read_text()))
        self.assertTrue((workspace / "scripts/new-registered-helper.py").is_file())
        self.assertFalse((workspace / "personal/unknown.txt").exists())
        self.assertFalse((workspace / "sources/raw/private.txt").exists())
        self.assertEqual(manifest, (self.root / "book_structure.json").read_bytes())
        self.assertEqual(stamp, (self.root / "book_structure.json").stat().st_mtime_ns)
        (workspace / "scripts/new-registered-helper.py").write_text("changed only in staging\n")
        self.assertEqual("# registered untracked helper\n", (self.root / "scripts/new-registered-helper.py").read_text())
        self.assertEqual("keep private fixture\n", (self.root / "personal/unknown.txt").read_text())

    def test_dynamic_spine_over_budget_refuses_before_copy(self):
        output = self.root / "build/oversized"
        with patch.object(dynamic_spine, "budget", side_effect=ValueError("too large")) as budget, \
                patch.object(admission, "copy_file", side_effect=AssertionError), \
                self.assertRaisesRegex(ValueError, "too large"):
            dynamic_spine.copy_source_tree(self.root, output)
        self.assertGreater(budget.call_args.kwargs["incoming"], 0)
        self.assertFalse(output.exists())

    def test_dynamic_spine_stuck_child_retains_diagnostic(self):
        def timeout(command, **kwargs):
            self.assertEqual(command[:2], [sys.executable, "-B"])
            self.assertEqual(kwargs["cwd"], self.patch)
            self.assertEqual(kwargs["timeout"], 180)
            self.assertEqual(kwargs["max_log_bytes"], 1024 ** 2)
            kwargs["log"].write_text("incomplete")
            return {"status": "timeout", "diagnostic_id": "timeout", "log_truncated": False}

        with patch.object(dynamic_spine, "ROOT", self.root), \
                patch.object(dynamic_spine, "execute_guarded", side_effect=timeout), \
                self.assertRaisesRegex(RuntimeError, "timeout"):
            dynamic_spine.run(self.patch, "fixture.py")
        log, = (self.root / "build").glob("dynamic-spine-*/check.log")
        self.assertEqual(log.read_text(), "incomplete")

    def test_dynamic_spine_copy_excludes_unknown_trees_and_rejects_source_drift(self):
        workspace = self.root / "build/dynamic-control"
        dynamic_spine.copy_source_tree(self.root, workspace)
        self.assertTrue((workspace / "scripts/new-registered-helper.py").is_file())
        self.assertFalse((workspace / "personal").exists())
        self.assertFalse((workspace / "sources/raw").exists())
        self.assertFalse((workspace / ".git").exists())
        (workspace / "book_structure.json").write_text("Disposable independent copy.\n")
        self.assertEqual(self.structure, json.loads((self.root / "book_structure.json").read_text()))
        original = admission.copy_file
        def drift(source, target):
            original(source, target)
            if source.name == "book_structure.json":
                source.write_text("Authored concurrent source edit.\n")
        with patch.object(admission, "copy_file", side_effect=drift):
            with self.assertRaisesRegex(ValueError, "declared source changed"):
                dynamic_spine.copy_source_tree(self.root, self.root / "build/dynamic-drift-control")
        self.assertEqual("keep private fixture\n", (self.root / "personal/unknown.txt").read_text())

    def test_unknown_source_incomplete_fields_or_old_owner_change_refuse_before_staging(self):
        original = copy.deepcopy(self.candidate)
        mutations = [lambda row: row["parts"][0]["chapters"][1].pop("publication"),
                     lambda row: row["parts"][0]["chapters"][1]["source_ids"].append("unknown-source"),
                     lambda row: row["parts"][0]["chapters"][0].update(title="Changed old owner"),
                     lambda row: row["parts"][0]["chapters"].reverse(),
                     lambda row: row["parts"][0]["chapters"][1].update(evidence_level="empirical-test-backed")]
        for mutate in mutations:
            self.candidate = copy.deepcopy(original)
            mutate(self.candidate)
            self.write_candidate()
            with self.assertRaises(ValueError):
                self.prepare()
            self.assertFalse(self.stage.exists())

    def test_stale_proposal_or_existing_owner_path_refuse(self):
        self.proposal["manifest_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "stale"):
            self.prepare()
        self.proposal["manifest_sha256"] = admission.digest(self.root / "book_structure.json")
        path = self.root / "chapters/candidate-owner.qmd"
        path.symlink_to(self.root / "missing")
        with self.assertRaisesRegex(ValueError, "repository object"):
            self.prepare()
        self.assertTrue(path.is_symlink())

    def test_candidate_cannot_replace_acceptance_code_or_traverse_links(self):
        self.write(self.patch, "scripts/validate_book.py", "# forged pass\n")
        with self.assertRaisesRegex(ValueError, "checking machinery"):
            self.prepare()
        (self.patch / "scripts/validate_book.py").unlink()
        (self.patch / "linked").symlink_to(self.root / "personal", target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "link"):
            self.prepare()
        self.assertFalse(self.stage.exists())

    def test_birth_patch_cannot_replace_tests_or_evidence_source_release_and_authority_custody(self):
        forbidden = [".gitignore", ".gitattributes", "tests/test_validation_infrastructure.py", "experiments/campaign/fixture.json",
                     "sources/source_inventory.json", "roadmap_records/current.json", "status/config.json",
                     "release_records/release.json", "evidence_transitions/accepted.json",
                     "external_reviews/review.json", "claim_revisions/revision.json", "governance/authority.json",
                     "archive/receipt.json", "_archive/receipt.json", "docs/results/receipt.json",
                     "docs/attempts/receipt.json", "docs/protected/receipt.json"]
        before = (self.root / "book_structure.json").read_bytes()
        for relative in forbidden:
            self.write(self.patch, relative, "Unrelated fixture must never become a birth patch.\n")
            with self.assertRaisesRegex(ValueError, "checking machinery|protected custody"):
                self.prepare()
            self.assertFalse(self.stage.exists())
            self.assertEqual(before, (self.root / "book_structure.json").read_bytes())
            (self.patch / relative).unlink()

    def test_retained_reader_snapshots_are_protected_while_current_route_data_can_be_staged(self):
        for relative in ("editions/reader_manuscript/v1_0/manifest.json",
                         "editions/reader_manuscript/reader_2026_07_26/manifest.json",
                         "editions/reader_manuscript/README.md"):
            self.write(self.patch, relative, "Retained custody fixture\n")
            with self.assertRaisesRegex(ValueError, "protected custody"):
                self.prepare()
            self.assertFalse(self.stage.exists())
            (self.patch / relative).unlink()
        relative = "editions/reader_manuscript/current/conclusion_claim_crosswalk.json"
        self.write(self.patch, relative, "Current-route authored fixture, not semantic acceptance.\n")
        receipt = self.prepare()
        self.assertEqual("prepared_unvalidated", receipt["status"])
        self.assertEqual("not_admitted", receipt["admission_state"])
        self.assertIn(relative, receipt["patch_files"])
        self.assertFalse((self.root / relative).exists())

    def test_source_patch_and_nested_stage_refuse_before_candidate_enumeration(self):
        before = (self.root / "book_structure.json").read_bytes()
        original_patch = self.patch
        for candidate in (self.root, self.root.parent):
            self.patch = candidate
            with patch.object(admission, "patch_paths", side_effect=AssertionError("must not enumerate source/ancestor")):
                with self.assertRaisesRegex(ValueError, "separate candidate patch"):
                    self.prepare()
            self.assertFalse(self.stage.exists())
        self.patch = original_patch
        self.stage = self.patch / "nested-stage"
        with patch.object(admission, "patch_paths", side_effect=AssertionError("must not enumerate overlapping candidate")):
            with self.assertRaisesRegex(ValueError, "fresh staging directory"):
                self.prepare()
        self.assertFalse(self.stage.exists())
        self.assertEqual(before, (self.root / "book_structure.json").read_bytes())

    def test_existing_stage_is_preserved(self):
        self.stage.mkdir()
        sentinel = self.stage / "valuable.txt"
        sentinel.write_text("keep\n")
        with self.assertRaisesRegex(ValueError, "fresh"):
            self.prepare()
        self.assertEqual("keep\n", sentinel.read_text())

    def test_copy_interruption_retains_recognizable_incomplete_stage_and_source(self):
        original = (self.root / "book_structure.json").read_bytes()
        with patch.object(admission, "copy_file", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                self.prepare()
        receipt = json.loads((self.stage / "admission.json").read_text())
        self.assertEqual("incomplete", receipt["status"])
        self.assertEqual("not_admitted", receipt["admission_state"])
        self.assertEqual(original, (self.root / "book_structure.json").read_bytes())

    def test_candidate_change_during_copy_refuses_instead_of_laundering_current_hash(self):
        original_copy = admission.copy_file
        def mutate(source, target):
            original_copy(source, target)
            if source == self.patch / "chapters/candidate-owner.qmd":
                source.write_text("edited while copying\n")
        with patch.object(admission, "copy_file", side_effect=mutate):
            with self.assertRaisesRegex(ValueError, "changed during preparation"):
                self.prepare()
        self.assertEqual("incomplete", json.loads((self.stage / "admission.json").read_text())["status"])

    def test_complete_bounded_report_records_pass_without_canonical_admission(self):
        with patch.object(admission, "execute_guarded", side_effect=self.successful_report):
            receipt = self.prepare(validate=True)
        self.assertEqual("birth_checks_passed_not_admitted", receipt["status"])
        self.assertEqual(self.structure, json.loads((self.root / "book_structure.json").read_text()))

    def test_zero_exit_without_report_is_rejected(self):
        with patch.object(admission, "execute_guarded", return_value={"status": "passed", "exit_code": 0}):
            receipt = self.prepare(validate=True)
        self.assertEqual("rejected", receipt["status"])
        self.assertEqual("not_admitted", receipt["admission_state"])

    def test_missing_units_forged_registry_or_validator_source_rewrite_are_rejected(self):
        for mutation in ("missing_unit", "registry", "source"):
            self.stage = self.root / f"build/stage-{mutation}"
            def forged(command, **kwargs):
                result = self.successful_report(command, **kwargs)
                report_path = Path(command[command.index("--report") + 1])
                report = json.loads(report_path.read_text())
                if mutation == "missing_unit":
                    report["units"].pop()
                elif mutation == "registry":
                    report["registry_sha256"] = {"validation/registry.json": "0" * 64}
                else:
                    self.write(kwargs["cwd"], "chapters/candidate-owner.qmd", "check rewrote its input\n")
                report_path.write_text(json.dumps(report))
                return result
            with patch.object(admission, "execute_guarded", side_effect=forged):
                self.assertEqual("rejected", self.prepare(full=True)["status"])


if __name__ == "__main__":
    unittest.main()
