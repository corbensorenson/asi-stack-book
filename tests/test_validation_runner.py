"""Runner behavior is tested independently of the book's domain validators."""

import ast
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_validation_registry as runner
import validation_runtime as runtime
from validation_runtime import execute


class PhaseFiveTests(unittest.TestCase):
    def test_harness_changes_must_match_the_reviewed_registry(self):
        import run_phase5_harnesses as phase
        rows = phase.read_json(phase.REGISTRY)
        registry = phase.read_json(phase.VALIDATION)
        child = next(u for u in registry["units"] if "scripts/" + u["script"] == rows[0]["script"])
        owner = next(u for u in registry["units"] if u["script"] == "run_phase5_harnesses.py")
        self.assertEqual(child["execution"]["timeout_seconds"], phase.load_registry()[0]["timeout_seconds"])
        for target, key, value in [
            (rows[0], "command", rows[0]["command"] + " --write"),
            (child["execution"], "network", "required"),
            (child["execution"], "review_state", "unreviewed"),
            (child["execution"], "side_effects", "owned_tracked_outputs"),
            (owner["execution"], "capabilities", []),
            (owner, "input_artifacts", []),
        ]:
            with self.subTest(key=key), patch.dict(target, {key: value}), \
                    patch.object(phase, "read_json", side_effect=[rows, registry]), \
                    self.assertRaises(ValueError):
                phase.load_registry()


class FixtureIsolationTests(unittest.TestCase):
    def test_git_fixture_does_not_inherit_another_checkout(self):
        import run_governed_repository_change_slice as fixture
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            unrelated = root / "outside"
            unrelated.mkdir()
            (unrelated / "keep").write_text("unchanged")
            env = {"GIT_DIR": str(unrelated / ".git"), "GIT_WORK_TREE": str(unrelated),
                   "GIT_INDEX_FILE": str(unrelated / "index"), "GIT_CONFIG_COUNT": "1",
                   "GIT_CONFIG_KEY_0": "commit.gpgSign", "GIT_CONFIG_VALUE_0": "true"}
            with patch.dict(os.environ, env):
                repo = fixture.init_repo(root)
                self.assertTrue((repo / ".git/index").exists())
                self.assertEqual(fixture.changed_paths(repo), [])
            self.assertEqual(list(unrelated.iterdir()), [unrelated / "keep"])
            self.assertEqual((unrelated / "keep").read_text(), "unchanged")

    def test_repository_timeout_keeps_logs_only(self):
        import validate_governed_repository_change_slice as check
        def timeout(command, **kwargs):
            self.assertEqual(command[:2], [sys.executable, "-B"])
            self.assertNotIn("--write-result", command)
            (Path(command[-1]) / "temporary").write_text("discard")
            kwargs["log"].write_text("last step")
            kwargs["stderr_log"].write_text("timed out")
            return {"status": "timed_out", "log_truncated": False, "diagnostic_id": "timeout"}

        with tempfile.TemporaryDirectory() as tmp, patch.object(check, "ROOT", Path(tmp).resolve()), \
                patch.object(check, "execute_guarded", side_effect=timeout):
            with self.assertRaisesRegex(RuntimeError, "timeout"):
                check.replay()
            directory, = (check.ROOT / "build").iterdir()
            self.assertEqual({p.name for p in directory.iterdir()}, {"result.log", "stderr.log", "execution.json"})
            self.assertEqual((directory / "result.log").read_text(), "last step")


class DisposableReplayTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        (self.root / "scripts").mkdir()
        self.log = self.root / "run.log"
        self.script = self.root / "scripts/check.py"
        self.record = self.root / "record.json"
        self.record.write_bytes(b"kept")
        self.enterContext(patch.object(runner, "ROOT", self.root))

    def replay(self, source, timeout=5):
        self.script.write_text("from pathlib import Path\np = Path('record.json')\n" + source)
        return runner.replay_in_copy({"script": "check.py", "args": []},
                                     ["scripts/check.py", "record.json"], log=self.log,
                                     timeout=timeout, max_log_bytes=1024)

    def test_required_absence_before_and_after_replay(self):
        self.script.write_text("pass")
        private = self.root / "private"
        unit = {"script": "check.py", "args": [], "execution": {"absent_inputs": ["private"]}}

        def replay():
            runner.replay_in_copy(unit, ["scripts/check.py", "private"], log=self.log,
                                  timeout=5, max_log_bytes=1024)

        with patch.object(runner, "execute_guarded") as execute:
            private.symlink_to(self.root / "missing")
            with self.assertRaises(ValueError):
                replay()
            private.unlink()
            private.mkdir()
            with self.assertRaisesRegex(ValueError, "requires absence"):
                replay()
            execute.assert_not_called()
            private.rmdir()

            def new_directory(*args, **kwargs):
                private.mkdir()
                return {"status": "passed"}

            execute.side_effect = new_directory
            with self.assertRaisesRegex(ValueError, "requires absence"):
                replay()
            self.assertTrue(private.is_dir())
            self.assertFalse((self.root / "build/.book-rehearsal").exists())

    def test_fixture_transport_and_local_proxy_exceptions_are_scoped(self):
        self.script.write_text("pass")
        for contract, allowed in [({}, ""), ({"network": "loopback"}, ""),
                                  ({"capabilities": ["local_git_fixture"]}, "file")]:
            with patch.dict(os.environ, GIT_ALLOW_PROTOCOL="https", HTTP_PROXY="example"), \
                    patch.object(runner, "execute_guarded", return_value={"status": "passed"}) as execute:
                runner.replay_in_copy({"script": "check.py", "args": [], "execution": contract},
                                      ["scripts/check.py"], log=self.log, timeout=5, max_log_bytes=1024)
                env = execute.call_args.kwargs["environment"]
                self.assertEqual(env["GIT_ALLOW_PROTOCOL"], allowed)
                if "network" in contract:
                    self.assertNotIn("HTTP_PROXY", env)
                    self.assertEqual(env["no_proxy"], "127.0.0.1,localhost")

    def test_fixture_capabilities_cannot_escape_staging(self):
        from validate_validation_registry import execution_errors
        registry = json.loads(runner.REGISTRY.read_bytes())
        local = next(row for row in registry["units"] if row.get("execution", {}).get("network") == "loopback")
        local["execution"]["network"] = "none"
        local["execution"].pop("disposable_copy")
        errors = execution_errors(registry)
        self.assertTrue(any("loopback requires" in msg for msg in errors))
        self.assertTrue(any("fixture" in msg for msg in errors))

    def test_cli_refuses_missing_admission_guard_before_dispatch(self):
        registry = json.loads(runner.REGISTRY.read_bytes())
        check = next(row for row in registry["units"] if row["script"] == "validate_p5_natural_task_admission.py")
        del check["execution"]["absent_inputs"]
        path = self.root / "registry.json"
        path.write_text(json.dumps(registry))
        errors = io.StringIO()
        with patch.object(runner, "REGISTRY", path), patch.object(runner, "run_selected") as launch, \
                patch.object(sys, "argv", ["runner", "--tier", "deep"]), contextlib.redirect_stderr(errors):
            with self.assertRaises(SystemExit):
                runner.main()
            launch.assert_not_called()
        self.assertIn("absence guard", errors.getvalue())

    def test_identical_rebuild_preserves_source_and_late_drift_fails(self):
        original = self.record.stat()
        result = self.replay("p.write_bytes(p.read_bytes())")
        self.assertEqual(result["status"], "passed")
        self.assertGreaterEqual(result["peak_sampled_bytes"], result["staged_bytes"])
        self.assertEqual(self.record.stat().st_mtime_ns, original.st_mtime_ns)
        self.assertEqual(self.record.stat().st_ino, original.st_ino)
        for action in ("p.write_bytes(b'rebuilt')", "Path('extra').touch()",
                       "p.unlink()", "p.rename('renamed')"):
            with self.subTest(action=action):
                self.log.unlink()
                self.assertEqual(self.replay(action)["diagnostic_id"], "replay_drift")
                self.assertEqual(self.record.read_bytes(), b"kept")
                self.assertFalse((self.root / "build/.book-rehearsal").exists())
        self.log.unlink()
        def concurrent_change(*args, **kwargs):
            self.record.write_bytes(b"edited")
            return {"status": "passed"}
        with patch.object(runner, "execute_guarded", side_effect=concurrent_change):
            self.assertEqual(self.replay("pass")["diagnostic_id"], "replay_drift")
        self.assertEqual(self.record.read_bytes(), b"edited")

    def test_failure_timeout_and_size_refusal_leave_no_workspace(self):
        for ending, status in [("raise SystemExit(2)", "failed"), ("import time; time.sleep(30)", "timed_out")]:
            with self.subTest(status=status):
                self.log.unlink(missing_ok=True)
                result = self.replay("p.write_bytes(b'temporary')\nprint('started', flush=True)\n" + ending, 2)
                self.assertEqual(result["status"], status)
                self.assertIn("started", self.log.read_text())
                self.assertEqual(self.record.read_bytes(), b"kept")
                self.assertFalse((self.root / "build/.book-rehearsal").exists())
        with self.record.open("wb") as stream:
            stream.truncate(16 * 1024 * 1024 + 1)
        with self.assertRaisesRegex(ValueError, "oversized"):
            self.replay("pass")
        self.record.unlink()
        self.record.symlink_to(self.script)
        with self.assertRaises(ValueError):
            self.replay("pass")
        self.assertFalse((self.root / "build/.book-rehearsal").exists())

    def test_frozen_setup_cannot_substitute_commands_or_implementations(self):
        manifest = "experiments/post_v2_1_evidence_program/setup_manifest.json"
        saved = Path(runner.REGISTRY).parents[1] / manifest
        target = self.root / manifest
        target.parent.mkdir(parents=True)
        data = json.loads(saved.read_bytes())
        with patch("repository_custody.historical_files", return_value={manifest: saved.read_bytes()}):
            target.write_bytes(saved.read_bytes())
            with self.assertRaisesRegex(ValueError, "implementation drift"):
                runner.prepare_frozen_preflight(self.root, {}, {})
            data["preflight_commands"][-1] = "python3 scripts/run_post_v2_1_p3.py"
            target.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "command drift"):
                runner.prepare_frozen_preflight(self.root, {}, {})

    def test_historical_overwriters_always_use_disposable_copies(self):
        registry = json.loads(runner.REGISTRY.read_bytes())
        names = {"validate_post_v2_1_evidence_setup.py", "validate_qcsa_reference_implementation.py",
                 "validate_qcsa_evaluation_corpus.py", "validate_qcsa_evaluation_setup_freeze.py",
                 "validate_qcsa_evaluation.py", "validate_qcsa_vertical_reference.py",
                 "validate_p5_effect_complete_reference.py", "validate_p5_stateful_service_reference.py",
                 "validate_p5_natural_service_campaign_qualification.py",
                 "validate_p5_u1_governed_repository_change.py", "validate_p5_natural_task_admission.py"}
        rows = {unit["script"]: unit for unit in registry["units"] if unit["script"] in names}
        self.assertEqual(set(rows), names)
        for unit in rows.values():
            contract = runner.execution_contract(registry, unit)
            self.assertTrue(contract["disposable_copy"])
            self.assertFalse(runner.diagnostic_eligible(contract))
        with patch.dict(rows["validate_qcsa_evaluation.py"]["execution"], {"disposable_copy": False}):
            with self.assertRaisesRegex(ValueError, "source checkout"):
                runner.nested_validators(registry, rows["validate_qcsa_evaluation.py"])


class NestedContractTests(unittest.TestCase):
    def test_governance_replay_uses_child_limits_and_stops_on_infrastructure_error(self):
        import validate_p7_book_evidence_reconciliation as governance
        registry = json.loads(runner.REGISTRY.read_bytes())
        children = {u["script"]: u["execution"]["timeout_seconds"] for u in registry["units"]
                    if not u["args"] and "scripts/" + u["script"] in governance.LIVE_GOVERNANCE_CHECKS}
        with patch.object(governance, "replay_python", return_value=Mock(returncode=0)) as replay:
            self.assertEqual(governance.governance_failures(), [])
            calls = replay.call_args_list
            self.assertEqual([c.args[1] for c in calls[:-2]], list(governance.LIVE_GOVERNANCE_CHECKS))
            self.assertEqual([c.kwargs["timeout"] for c in calls[:-2]],
                             [children[Path(c.args[1]).name] for c in calls[:-2]])
            self.assertEqual(calls[-1].args[1:], ("scripts/build_reader_edition.py", ["--check"]))
            replay.reset_mock()
            replay.side_effect = RuntimeError("timed_out")
            with self.assertRaisesRegex(RuntimeError, "timed_out"):
                governance.governance_failures()
            replay.assert_called_once()

    def test_all_children_are_checked_before_launch_and_get_their_own_budget(self):
        import validate_claim_family_bundle_coverage as coverage
        registry = json.loads(runner.REGISTRY.read_bytes())
        original = json.loads(coverage.RESULT.read_bytes())
        for field, changed in [
            ("validator_path", "other/" + Path(original["bundles"][-1]["validator_path"]).name),
            ("validator_path", original["bundles"][0]["validator_path"]),
            ("result_path", original["bundles"][0]["result_path"]),
            ("receipt_path", "../outside"),
        ]:
            value = copy.deepcopy(original)
            value["bundles"][-1][field] = changed
            with self.subTest(field=field, changed=changed), self.assertRaises(ValueError):
                coverage.replay_plan(value, registry)
        parent = next(u for u in registry["units"] if u["script"] == "validate_self_improvement_refinement.py")
        expected = ["python3 scripts/" + name for name in parent["nested_validators"]]
        with patch.object(runner, "validator_receipt") as replay:
            with self.assertRaisesRegex(ValueError, "order or membership"):
                runner.replay_receipts(parent["script"], expected[::-1])
            replay.assert_not_called()
            runner.replay_receipts(parent["script"], expected)
            costs = {u["script"]: u["execution"]["timeout_seconds"] for u in registry["units"]
                     if u["script"] in parent["nested_validators"] and not u["args"]}
            self.assertEqual([call.kwargs["timeout"] for call in replay.call_args_list],
                             [costs[name] for name in parent["nested_validators"]])
            with tempfile.TemporaryDirectory() as tmp:
                parent["execution"]["timeout_seconds"] = sum(costs.values())
                changed = Path(tmp) / "registry.json"
                changed.write_text(json.dumps(registry))
                with patch.object(runner, "REGISTRY", changed), self.assertRaisesRegex(ValueError, "budget"):
                    runner.declared_replays(parent["script"], expected)

    def test_preflight_reuses_four_distinct_verified_outcomes_and_detects_drift(self):
        import validate_post_v2_3_protocol_preflight as check
        actual = json.loads(check.RESULT.read_bytes())
        outcomes = {row["evaluator"]["spec_path"]: row["evaluator"]["outcome"] for row in actual["records"]}

        def replay(root, script, args, **kwargs):
            self.assertEqual(script, check.EVALUATOR)
            self.assertEqual(kwargs["timeout"], 10)
            return Mock(stdout=json.dumps(outcomes[Path(args[1]).relative_to(root).as_posix()]))

        with patch.object(check, "replay_python", side_effect=replay) as child:
            with contextlib.redirect_stdout(io.StringIO()):
                check.main()
            self.assertEqual(child.call_count, 4)
            verified = {}
            self.assertEqual(check.errors_for(actual, verified), [])
            for field, replacement in [("spec_sha256", "0"*64), ("outcome", {}),
                                       ("path", "scripts/other.py"), ("exit_code", 1)]:
                damaged = copy.deepcopy(actual)
                damaged["records"][-1]["evaluator"][field] = replacement
                with self.subTest(field=field):
                    self.assertTrue(check.errors_for(damaged, verified))
            self.assertEqual(child.call_count, 8)
            original_sha = check.sha
            def drift(path):
                return "0"*64 if path.name.endswith(".spec.json") else original_sha(path)
            with patch.object(check, "sha", side_effect=drift):
                self.assertTrue(check.errors_for(actual, verified))
            self.assertEqual(child.call_count, 8)

    def test_integrated_checks_read_sources_twice_and_preserve_saved_evidence(self):
        import validate_p3_integrated_slices as check
        original = check.RESULT.read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            target = root / "result.json"
            target.write_bytes(original)
            sources = root / "evidence_transitions/post_v2_3"
            sources.mkdir(parents=True)
            for name in ("governance_tax_natural_work", "residual_honesty_under_pressure"):
                filename = name + "_no_change.json"
                (sources / filename).write_bytes((check.ROOT / sources.relative_to(root) / filename).read_bytes())
            with patch.object(check, "ROOT", root), patch.object(check, "RESULT", target), \
                    patch.object(sys, "argv", ["fixture", "--write"]), contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                with patch.object(check, "snapshot", wraps=check.snapshot) as reads:
                    check.main()
                    self.assertEqual(reads.call_count, 2)
                self.assertFalse((root / "build/.book-rehearsal").exists())
                initial = check.snapshot()
                with patch.object(check, "snapshot", side_effect=[initial, {}]), \
                        self.assertRaisesRegex(SystemExit, "changed during replay"):
                    check.main()
                self.assertEqual(target.read_bytes(), original)
                with (root / "large").open("wb") as f:
                    f.truncate(16 * 1024 * 1024 + 1)
                with patch.dict(check.SOURCES, {"base_checkpoint": root / "large"}), \
                        self.assertRaisesRegex(ValueError, "oversized"):
                    check.snapshot()

    def test_public_replays_declare_child_inputs_and_capabilities(self):
        registry = json.loads(runner.REGISTRY.read_bytes())
        rows = {unit["script"]: unit for unit in registry["units"] if not unit["args"]}
        for script, unit in rows.items():
            if "nested_validators" not in unit:
                continue
            owner = "run_resource_flagship_lane.py" if script == "validate_resource_flagship_lane.py" else script
            source = (runner.ROOT / "scripts" / owner).read_text()
            consumers = set(re.findall(r"validate_[a-z0-9_]+[.]py", source)) - {script}
            if script == "validate_p7_book_evidence_reconciliation.py":
                consumers.remove("validate_book.py")  # Separate base gate.
            if script == "validate_claim_family_bundle_coverage.py":
                import validate_claim_family_bundle_coverage as coverage
                plan = coverage.replay_plan(json.loads(coverage.RESULT.read_bytes()), registry)
                consumers = {Path(command).name for command, _ in plan}
            if script == "validate_qcsa_evaluation.py":
                prediction = (runner.ROOT / "scripts/run_qcsa_evaluation_predictions.py").read_text()
                consumers.update(re.findall(r"validate_[a-z0-9_]+[.]py", prediction))
            self.assertEqual(consumers, set(unit["nested_validators"]), script)
            inputs = set(runner.unit_inputs(registry, unit))
            parent = runner.execution_contract(registry, unit)
            for child in consumers:
                with self.subTest(parent=script, child=child):
                    contract = runner.execution_contract(registry, rows[child])
                    self.assertEqual(contract["review_state"], "reviewed")
                    self.assertEqual(contract["network"], parent["network"])
                    self.assertFalse(set(contract["capabilities"]) - set(parent["capabilities"]))
                    self.assertFalse(set(runner.unit_inputs(registry, rows[child])) - inputs)
                    self.assertGreater(parent["timeout_seconds"], contract["timeout_seconds"])

    def test_transitive_inputs_capabilities_and_effects_reach_the_parent(self):
        from validate_validation_registry import execution_errors
        registry = json.loads(runner.REGISTRY.read_bytes())
        rows = {unit["script"]: unit for unit in registry["units"] if not unit["args"]}
        parent = rows["validate_p4_c1_semantic_proof_cluster.py"]
        leaf = rows["validate_claim_ledger_revision.py"]
        parent["execution"].update(side_effects="read_only", historical_mode="current")
        leaf["input_artifacts"].append("tests/new-fixture.json")
        leaf["execution"]["capabilities"] = ["python", "unix_process_groups", "tool:fixture-helper"]
        contract = runner.execution_contract(registry, parent)
        self.assertIn("tool:fixture-helper", contract["capabilities"])
        self.assertIn("tests/new-fixture.json", runner.unit_inputs(registry, parent))
        self.assertEqual(contract["side_effects"], "ignored_outputs")
        self.assertEqual(contract["historical_mode"], "mixed")
        for target, key, value in [
            (leaf, "nested_validators", [parent["script"]]),
            (parent, "nested_validators", ["validate_absent.py"]),
            (parent, "nested_validators", [leaf["script"]] * 2),
            (leaf, "args", ["--write"]),
            (leaf["execution"], "review_state", "unreviewed"),
            (leaf["execution"], "network", "unreviewed"),
            (leaf["execution"], "side_effects", "owned_tracked_outputs"),
        ]:
            with self.subTest(key=key), patch.dict(target, {key: value}):
                self.assertTrue(any("nested validator" in error for error in execution_errors(registry)))
                with self.assertRaises(ValueError):
                    runner.execution_contract(registry, parent)

    def test_authority_fixtures_are_available_in_a_declared_checkout(self):
        units = json.loads(runner.REGISTRY.read_bytes())["units"]
        owner = next(row for row in units if row["script"] == "validate_authority_effect_refinement.py")
        inputs = set(owner["input_artifacts"])
        self.assertIn("schemas/governed_repository_change_result.schema.json", inputs)
        fixtures = list(runner.ROOT.glob("experiments/authority_transitions/fixtures/*.json"))
        self.assertEqual(len(fixtures), 6)
        self.assertFalse({file.relative_to(runner.ROOT).as_posix() for file in fixtures} - inputs)


class NestedReceiptTests(unittest.TestCase):
    command = "python3 scripts/validate_example.py"

    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name).resolve()
        self.script = self.root / self.command.split()[1]
        self.script.parent.mkdir()

    def test_current_interpreter_and_portable_receipt(self):
        self.script.write_text("import sys; print(sys.executable); print('done')")
        expected = hashlib.sha256(f"{sys.executable}\ndone\n".encode()).hexdigest()
        with patch.dict("os.environ", {"PATH": "/nonexistent"}):
            self.assertEqual(runtime.validator_receipt(self.root, self.command), {
                "command": self.command, "exit_code": 0, "output_sha256": expected,
            })
        self.assertFalse(list((self.root / "build").iterdir()))

    def test_failed_replays_retain_distinct_bounded_diagnostics(self):
        for reason, code in [
            ("timed_out", "import time; print('started', flush=True); time.sleep(60)"),
            ("incomplete_output", "print('z' * 2000000)"),
            ("unit_rejected", "raise SystemExit(9)"),
        ]:
            self.script.write_text(code)
            with self.assertRaisesRegex(RuntimeError, reason):
                runtime.validator_receipt(self.root, self.command, timeout=2)
        results = {json.loads(p.read_bytes())["reason"]: p.parent / "combined.log"
                   for p in (self.root / "build").glob("validator-replay-*/result.json")}
        self.assertEqual(set(results), {"timed_out", "incomplete_output", "unit_rejected"})
        self.assertEqual(results["incomplete_output"].stat().st_size, 1024 * 1024)
        self.assertIn("started", results["timed_out"].read_text())

    def test_replay_rejects_arguments_and_external_commands(self):
        for command in [self.command + " --write", "python3 ../validate_other.py", "sh scripts/test.sh"]:
            with self.assertRaises(ValueError):
                runtime.validator_receipt(self.root, command)
        self.assertFalse((self.root / "build").exists())

    def test_measured_probe_can_record_an_ordinary_rejection_with_separate_streams(self):
        self.script.write_text("import sys; print('reason', file=sys.stderr); print('result'); sys.exit(7)")
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            observed = runtime.replay_validator(self.root, self.command, record_rejection=True)
        self.assertEqual((observed.returncode, observed.stdout, observed.stderr), (7, "result\n", "reason\n"))
        folder, = (self.root / "build").iterdir()
        self.assertIn(str(folder), errors.getvalue())
        self.assertEqual((folder / "stderr.log").read_text(), "reason\n")
        self.assertEqual((folder / "stdout.log").read_text(), "result\n")
        self.script.write_text("print('z' * 2000000)")
        with self.assertRaisesRegex(RuntimeError, "incomplete_output"):
            runtime.replay_validator(self.root, self.command, record_rejection=True)


class CIRuntimeTests(unittest.TestCase):
    def test_wheel_lock_rejects_inconsistent_direct_dependencies_and_sources(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "ci").mkdir()
            for name in ("publication_requirements.txt", "post_v2_requirements.txt"):
                (root / "ci" / name).write_bytes((runner.ROOT / "ci" / name).read_bytes())
            lock = Path("ci/linux_cpu_requirements.lock")
            text = (runner.ROOT / lock).read_text()
            for mutation in (text.replace("numpy==1.26.4", "numpy==1.26.3"),
                             text.replace("--hash=sha256:", "--hash=md5:", 1),
                             text.replace("download-r2.pytorch.org", "example.invalid"),
                             text + text):
                with self.subTest(change=mutation[:30]):
                    (root / lock).write_text(mutation)
                    with self.assertRaises(ValueError):
                        runner.ci_package_pins(root)

    def test_composite_requires_its_own_versions_packages_and_path_export(self):
        import yaml
        import validate_release_reproducibility as release
        action = yaml.load(release.RUNTIME_ACTION.read_text(), Loader=yaml.BaseLoader)
        self.assertEqual([], release.check_runtime(action))
        for index, step in enumerate(action["runs"]["steps"]):
            with self.subTest(step=step["name"]):
                changed = copy.deepcopy(action)
                changed["runs"]["steps"][index]["if"] = "false"
                self.assertTrue(release.check_runtime(changed))
                changed = copy.deepcopy(action)
                target = changed["runs"]["steps"][index]
                if "uses" in step:
                    target["with"] = {}
                else:
                    target["run"] = target["run"].replace("echo ", "# echo ") if "GITHUB_PATH" in target["run"] else ""
                self.assertTrue(release.check_runtime(changed))

    def test_each_registry_job_owns_checkout_setup_and_required_gate(self):
        import yaml
        import validate_release_reproducibility as release
        for tier, path in release.TIER_WORKFLOWS.items():
            workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
            self.assertEqual([], release.check_tier(tier, workflow))
            for mutation in ("shallow", "order", "optional", "wrong-tier", "omitted", "other-job", "stubs"):
                with self.subTest(tier=tier, mutation=mutation):
                    changed = copy.deepcopy(workflow)
                    steps = next(iter(changed["jobs"].values()))["steps"]
                    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                    setup = next(s for s in steps if s.get("uses") == "./.github/actions/validation-runtime")
                    gate = next(s for s in steps if "run_validation_registry.py" in s.get("run", ""))
                    if mutation == "shallow":
                        checkout["with"]["fetch-depth"] = "1"
                    elif mutation == "order":
                        steps.remove(setup)
                        steps.append(setup)
                    elif mutation == "optional":
                        setup["continue-on-error"] = "true"
                    elif mutation == "wrong-tier":
                        gate["run"] = gate["run"].replace(f"--tier {tier}", "--tier other")
                    elif mutation == "omitted":
                        gate["run"] = gate["run"].replace("--ci-runtime", "")
                    elif mutation == "other-job":
                        steps.remove(gate)
                        changed["jobs"]["another"] = {"steps": [gate]}
                    elif mutation == "stubs":
                        gate.pop("env")
                    self.assertTrue(release.check_tier(tier, changed))

    def test_profile_checks_actual_tool_output_and_required_history(self):
        outputs = {"git": "false", "node": "v22.15.0", "quarto": "1.9.38",
                   "lean": "Lean (version 4.31.0, x86_64-unknown-linux-gnu, Release)",
                   "lake": "Lake version 5.0.0-src+68218e8 (Lean version 4.31.0)"}
        packages = runner.ci_package_pins(runner.ROOT)
        self.assertEqual(packages["torch"], "2.7.1+cpu")
        self.assertIn("scipy", packages)

        def simulate(command, *, cwd, log, **kwargs):
            if command[0] in ("lean", "lake"):
                self.assertEqual(cwd, runner.ROOT / "lean")
            log.write_text(outputs[command[0]] + "\n")
            return dict(status="passed", log_truncated=False, diagnostic_id="ok")

        with patch.object(runner, "execute_guarded", side_effect=simulate), \
             patch.object(runner.shutil, "which", return_value="/tool") as which, \
             patch.object(runner.sys, "platform", "linux"), patch.object(runner.sys, "version_info", (3, 11)), \
             patch.object(runner.importlib.metadata, "version", side_effect=packages.__getitem__), \
             patch.object(runner, "historical_bytes") as snapshot:
            self.assertEqual({}, runner.ci_runtime_errors(runner.ROOT))
            outputs.update(git="true", lean="Lean (version 4.31.0-rc1)", node="v20.0.0")
            packages["torch"] = "2.7.1"
            which.side_effect = lambda name: None if name == "lake" else "/tool"
            snapshot.side_effect = ValueError("missing receipt")
            errors = runner.ci_runtime_errors(runner.ROOT)
            self.assertEqual(set(errors), {"git", "history", "package:torch", "lean", "lake", "node"})
            self.assertIn("missing from PATH", errors["lake"])

    def test_ci_refusal_precedes_any_unit_or_report(self):
        for tier in ("pr", "deep", "release"):
            out = io.StringIO()
            with patch.object(sys, "argv", ["runner", "--tier", tier, "--ci-runtime"]), \
                 patch.object(runner, "ci_runtime_errors", return_value={"lean": "wrong compiler"}), \
                 patch.object(runner, "run_selected", side_effect=AssertionError("ran a unit")), \
                 contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as caught:
                runner.main()
            self.assertEqual(1, caught.exception.code)
            self.assertEqual("missing_prerequisite", json.loads(out.getvalue())["diagnostic_id"])


class ExecutionTests(unittest.TestCase):
    def test_nonfinite_budgets_never_spawn(self):
        for seconds in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                execute(["never-start"], cwd=Path.cwd(), log=Path("unused"), timeout=seconds)

    def test_log_links_cannot_truncate_another_file(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "keep"
            target.write_text("original")
            for method in ("hardlink_to", "symlink_to"):
                log = Path(folder) / method
                getattr(log, method)(target)
                with self.assertRaises(OSError):
                    execute([sys.executable, "-c", "pass"], cwd=target.parent, log=log, timeout=5)
                self.assertEqual("original", target.read_text())

    def test_darwin_exited_group_refusal_requires_observed_disappearance(self):
        process = Mock(pid=123456); process.poll.return_value = 0
        with patch.object(runtime.sys, "platform", "darwin"), patch.object(runtime.os, "killpg",
             side_effect=[PermissionError("authored exited-group refusal"), PermissionError("still present"), ProcessLookupError("gone")]) as kill:
            runtime.signal_owned_group(process, 9)
        self.assertEqual([(123456, 9), (123456, 0), (123456, 0)], [call.args for call in kill.call_args_list])

    def test_persistent_live_and_non_darwin_signal_refusals_never_count_as_cleanup(self):
        for platform, alive in (("darwin", False), ("darwin", True), ("linux", False)):
            with self.subTest(platform=platform, alive=alive):
                process = Mock(pid=123456); process.poll.return_value = None if alive else 0
                with patch.object(runtime.sys, "platform", platform), patch.object(runtime.os, "killpg",
                     side_effect=PermissionError("authored persistent refusal")) as kill:
                    with self.assertRaises(PermissionError):
                        runtime.signal_owned_group(process, 9)
                if platform != "darwin" or alive:
                    self.assertEqual(1, kill.call_count)

    def test_cleanup_refusal_retains_log_and_rejects_successful_leader_exit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = runtime.terminate
            def rejected_cleanup(process):
                original(process)  # No actual child is left alive by the fixture.
                raise PermissionError("authored signal refusal")
            with patch.object(runtime, "terminate", side_effect=rejected_cleanup):
                result = execute([sys.executable, "-c", "print('completed leader')"], cwd=root,
                                 log=root / "run.log", timeout=5)
            self.assertEqual(0, result["exit_code"])
            self.assertEqual("failed", result["status"])
            self.assertEqual("cleanup_failed", result["diagnostic_id"])
            self.assertIs(False, result["cleanup_confirmed"])
            self.assertIn("PermissionError", result["cleanup_errors"][0])
            self.assertEqual("completed leader\n", (root / "run.log").read_text())

    def test_timeout_terminates_descendants_and_preserves_log(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "orphan-effect"
            # A 200ms budget can expire before Python starts on a busy host;
            # that observes no descendant and cannot test group termination.
            # Require both processes to start, with an effect delayed beyond
            # the runner's budget, then observe the complete escape window.
            child = f"import time; from pathlib import Path; print('child-ready',flush=True); time.sleep(3); Path({str(marker)!r}).write_text('escaped')"
            parent = f"import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',{child!r}]); print('parent-ready',flush=True); time.sleep(30)"
            result = execute([sys.executable, "-c", parent], cwd=root, log=root / "run.log", timeout=2)
            self.assertEqual("timed_out", result["status"], result)
            retained = (root / "run.log").read_text()
            self.assertIn("parent-ready", retained)
            self.assertIn("child-ready", retained)
            time.sleep(3.1)
            self.assertFalse(marker.exists(), "a descendant survived the timeout")

    def test_output_is_drained_but_retained_log_is_bounded(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = execute([sys.executable, "-c", "print('x' * 200000)"], cwd=root,
                             log=root / "run.log", timeout=5, max_log_bytes=1024)
            self.assertEqual("passed", result["status"])
            self.assertTrue(result["log_truncated"])
            self.assertEqual(1024, (root / "run.log").stat().st_size)

    def test_registered_launches_without_local_limits_are_supervised_in_copies(self):
        # Historical validators may depend on an outer budget. Never silently
        # move those direct launches back to a working-copy execution contract.
        registry = json.loads(runner.REGISTRY.read_bytes())
        for unit in [runner.base_unit(registry), *registry["units"]]:
            contract = runner.execution_contract(registry, unit)
            script = runner.ROOT / "scripts" / unit["script"]
            tree = ast.parse(script.read_bytes(), filename=str(script))
            for call in ast.walk(tree):
                if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
                    continue
                owner = call.func.value
                if not isinstance(owner, ast.Name) or owner.id != "subprocess":
                    continue
                if call.func.attr not in {"run", "call", "check_call", "check_output", "Popen",
                                           "getoutput", "getstatusoutput"}:
                    continue
                if any(kw.arg == "timeout" and not (isinstance(kw.value, ast.Constant)
                                                   and kw.value.value is None) for kw in call.keywords):
                    continue
                with self.subTest(command=unit["script"], line=call.lineno):
                    self.assertTrue(contract.get("disposable_copy"))
                    self.assertGreater(contract["timeout_seconds"], 0)

    def test_nested_python_uses_the_runner_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "probe.py").write_text("import sys; print(sys.prefix)")
            code = "import subprocess; subprocess.run(['python3','-c','import probe'],check=True)"
            other = root / "python3"
            other.write_text("#!/bin/sh\nexit 72\n")
            other.chmod(0o755)
            with patch.dict(os.environ, {"PYTHONDONTWRITEBYTECODE": "", "PATH": str(root)}):
                result = execute([sys.executable, "-c", code], cwd=root, log=root / "run.log", timeout=5)
            self.assertEqual("passed", result["status"])
            self.assertEqual(sys.prefix, (root / "run.log").read_text().strip())
            self.assertFalse((root / "__pycache__").exists())


class AggregateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / "scripts").mkdir()
        for script, code in {"base.py": "pass", "pass.py": "print('ok')", "fail.py": "raise SystemExit(7)"}.items():
            (self.root / "scripts" / script).write_text(code)
        self.registry = {"base_gate": {"script": "base.py"}, "tier_order": ["pr", "deep", "release"],
                         "execution_defaults": {"capabilities": ["python", "unix_process_groups"],
                            "side_effects": "read_only", "review_state": "reviewed", "timeout_seconds": 5,
                            "depends_on": ["base-gate"], "network": "none", "historical_mode": "current"},
                         "units": []}

    def unit(self, identifier, script="pass.py", **execution):
        return {"id": identifier, "script": script, "args": [], "execution_tier": "pr", "execution": execution}

    def run_units(self, units, diagnostic=True):
        with patch.object(runner, "ROOT", self.root), contextlib.redirect_stdout(io.StringIO()):
            return runner.run_selected(self.registry, units, diagnostic=diagnostic, output=self.root / "outputs")

    def test_killing_runner_stops_active_validator_before_it_can_write_again(self):
        # A separate process group outlives a killed parent without a guardian.
        (self.root / "scripts/wait.py").write_text(
            "import os,time\nfrom pathlib import Path\n"
            "Path('ready.tmp').write_text(str(os.getpgrp()))\nPath('ready.tmp').rename('ready')\n"
            "time.sleep(3)\nPath('late').touch()\ntime.sleep(15)\n")
        command = (f"import sys; sys.path.insert(0,{str(Path(runner.__file__).parent)!r}); "
                   "import run_validation_registry as r; r.ROOT=r.Path.cwd(); "
                   f"r.run_selected({self.registry!r}, {[self.unit('wait', 'wait.py')]!r}, "
                   "diagnostic=False, output=r.ROOT/'outputs')")
        process = subprocess.Popen([sys.executable, "-B", "-c", command], cwd=self.root,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        group = None
        try:
            ready = self.root / "ready"
            deadline = time.monotonic() + 10
            while not ready.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(.02)
            self.assertTrue(ready.exists())
            group = int(ready.read_text())
            process.kill()
            process.wait(timeout=5)
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                try:
                    os.killpg(group, 0)
                except ProcessLookupError:
                    group = None
                    break
                except PermissionError:
                    # Darwin can report EPERM while a dead group is reaped.
                    # Only ESRCH above proves it is gone. Keep the deadline.
                    if sys.platform != "darwin":
                        raise
                time.sleep(.02)
            self.assertIsNone(group, "validator still running after the registry was killed")
            self.assertFalse((self.root / "late").exists())
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
            if group is not None and group != os.getpgrp():
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(group, signal.SIGKILL)

    def test_shared_retention_budget_reserves_space_for_the_last_failure(self):
        (self.root / "scripts/noisy.py").write_text("print('x'*5000)\n")
        (self.root / "scripts/fail.py").write_text("print('last failure')\nraise SystemExit(1)")
        with patch.object(runner, "RUN_LOG_BYTES", 300):
            report = self.run_units([self.unit("flood", "noisy.py"), self.unit("last", "fail.py")])
        self.assertEqual(100, report["log_budget_bytes_per_unit"])
        self.assertLessEqual(report["retained_log_bytes"], 300)
        self.assertTrue(report["units"][1]["log_truncated"])
        self.assertEqual("last failure\n", Path(report["units"][2]["log"]).read_text())
        self.assertEqual("fail", report["status"])

    def test_log_directory_must_not_redirect_to_another_tree(self):
        (self.root / "outputs").symlink_to(self.root / "scripts", target_is_directory=True)
        with self.assertRaises(ValueError):
            self.run_units([])
        self.assertFalse((self.root / "scripts/logs").exists())

    def test_fifteen_failures_group_without_counting_an_unstarted_dependency_as_a_run(self):
        # Three scripts per category exercise actual child processes and logs.
        units = []
        for finding in ("invalid_input", "instrument_inadequacy", "stale_projection", "behavioral_failure", "review_expired"):
            for n in range(3):
                name = f"{finding}-{n}.py"
                (self.root / "scripts" / name).write_text(
                    f"import sys\nsys.path.insert(0, {str(Path(runtime.__file__).parent)!r})\n"
                    "from validation_runtime import report_check\n"
                    "print('all checks passed')\n"
                    f"report_check(finding={finding!r}, owner='example', action='Inspect fixture.', "
                    "rejected=4, residuals=1)\nraise SystemExit(7)")
                units.append(self.unit(name, name))
        for n in range(3):
            units.append(self.unit(f"missing-{n}", capabilities=["tool:absent-validation-fixture"]))
        report = self.run_units(units + [self.unit("independent")])
        self.assertEqual("fail", report["status"])
        self.assertEqual((20, 17), (report["selected"], report["started"]))
        self.assertEqual((15, 3), (report["counts"]["failed"], report["counts"]["not_run"]))
        groups = report["failure_groups"]
        self.assertEqual({g["diagnostic_id"] for g in groups}, {
            "invalid_input", "instrument_inadequacy", "stale_projection", "behavioral_failure", "review_expired", "missing_capability"})
        self.assertEqual([3] * 6, [len(g["unit_ids"]) for g in groups])
        self.assertCountEqual([u["id"] for u in units], [k for g in groups for k in g["unit_ids"]])
        for row in report["units"][1:16]:
            self.assertEqual(7, row["exit_code"])
            self.assertEqual(4, row["detail"]["rejected"])
            self.assertEqual(1, row["detail"]["residuals"])
            self.assertIn("all checks passed", Path(row["log"]).read_text())
            self.assertIn("duration_seconds", row)
            self.assertEqual(row["script_sha256"],
                             hashlib.sha256((self.root / "scripts" / row["script"]).read_bytes()).hexdigest())
        self.assertEqual("passed", report["units"][-1]["status"])
        self.assertEqual("not_reported", report["units"][-1]["detail_status"])
        self.assertIsNone(report["units"][-1]["detail"])

    def test_detail_is_optional_and_cannot_override_a_rejection(self):
        event = {"script": "fail.py", "owner": "checks", "action": "Inspect.",
                 "finding": "invalid_input", "rejected": 0, "residuals": 2}
        report = self.run_units([self.unit("bad", "fail.py")])
        unit = report["units"][1]
        path = Path(unit["log"])
        line = lambda data: runtime.DETAIL_PREFIX + json.dumps(data) + "\n"
        for text, reason in [
            (line(dict(event, finding=None)), "inconsistent"),
            (line(dict(event, rejected=True)), "invalid"),
            (line(dict(event, script="other.py")), "invalid"),
            (line(dict(event, finding=["bad"])), "invalid"),
            (line(event) * 2, "ambiguous"),
            (runtime.DETAIL_PREFIX + "{", "unreadable"),
            ("Validation passed.", "not_reported"),
        ]:
            with self.subTest(reason=reason):
                path.write_text(text)
                self.assertEqual((None, reason), runner.unit_detail(unit))
        path.write_text(line(event))
        self.assertEqual((event, "reported"), runner.unit_detail(unit))
        self.assertEqual((None, "truncated"), runner.unit_detail(dict(unit, log_truncated=True)))
        self.assertEqual("failed", unit["status"])
        self.assertEqual("unit_rejected", report["failure_groups"][0]["diagnostic_id"])

    def test_independent_failure_does_not_hide_later_results(self):
        report = self.run_units([self.unit("bad", "fail.py"), self.unit("good"), self.unit("blocked", depends_on=["bad"])])
        self.assertEqual("fail", report["status"])
        self.assertEqual({"passed": 2, "failed": 1, "skipped": 0, "timed_out": 0, "cancelled": 0, "not_run": 1}, report["counts"])
        self.assertEqual("dependency_blocked", report["units"][-1]["diagnostic_id"])
        self.assertEqual(sys.executable, report["units"][1]["command"][0])

    def test_cleanup_failure_remains_failed_in_aggregate_even_with_zero_exit(self):
        original = runtime.terminate
        calls = []
        def rejected_cleanup(process):
            original(process)
            calls.append(process.pid)
            if len(calls) == 2:
                raise PermissionError("authored aggregate cleanup refusal")
        with patch.object(runtime, "terminate", side_effect=rejected_cleanup):
            report = self.run_units([self.unit("cleanup-refused"), self.unit("must-not-run", depends_on=[])])
        self.assertEqual("fail", report["status"])
        self.assertEqual(1, report["counts"]["failed"])
        self.assertEqual("cleanup_failed", report["units"][1]["diagnostic_id"])
        self.assertIs(False, report["units"][1]["cleanup_confirmed"])
        self.assertEqual("not_run", report["units"][2]["status"])
        self.assertEqual("fail_fast_stop", report["units"][2]["diagnostic_id"])

    def test_fail_fast_records_unstarted_units(self):
        report = self.run_units([self.unit("bad", "fail.py"), self.unit("good")], diagnostic=False)
        self.assertFalse(report["units"][-1]["started"])
        self.assertEqual("fail_fast_stop", report["units"][-1]["diagnostic_id"])

    def test_unknown_effects_and_missing_capabilities_are_not_passes(self):
        report = self.run_units([self.unit("unsafe", side_effects="unreviewed", review_state="unreviewed"),
                                 self.unit("unavailable", capabilities=["module:missing_validation_test_dependency"])])
        self.assertEqual(2, report["counts"]["not_run"])
        self.assertEqual("fail", report["status"])
        self.assertEqual("missing_capability", report["units"][-1]["diagnostic_id"])

    def test_only_declared_independent_readers_share_a_wave(self):
        def reader(name, **changes):
            return {**self.unit(name, **changes), "input_artifacts": ["same.txt"]}

        units = [
            reader("left"), reader("after", depends_on=["left"]), reader("right"),
            reader("join", depends_on=["right", "after"]), self.unit("unknown-input"),
            reader("writer", side_effects="ignored_outputs"), reader("mixed", historical_mode="mixed"),
            reader("missing", capabilities=["module:unknown"]), reader("dependent", depends_on=["missing"]),
            reader("omitted", depends_on=["outside"]), reader("unreviewed", review_state="unreviewed"),
        ]
        plan = runner.diagnostic_plan(self.registry, units, {"module:unknown": "absent"})
        self.assertEqual([["left", "right", "mixed"], ["after"], ["join"]], plan["concurrent_readers"])
        self.assertEqual({"unknown-input": "undeclared_inputs", "writer": "unsafe_diagnostic_selection",
                          "missing": "missing_capability", "dependent": "dependency_blocked",
                          "omitted": "dependency_blocked", "unreviewed": "unsafe_diagnostic_selection"},
                         {k: v["reason"] for k, v in plan["excluded"].items()})

    def test_diagnostic_refuses_unresolved_history_and_network_before_start(self):
        units = [self.unit("online", network="required"), self.unit("unknown", network="unreviewed"),
                 self.unit("past", historical_mode="unreviewed"), self.unit("independent")]
        report = self.run_units(units)
        self.assertEqual("fail", report["status"])
        self.assertEqual(["unsafe_diagnostic_selection"] * 3,
                         [r["diagnostic_id"] for r in report["units"] if not r["started"]])
        self.assertEqual("passed", report["units"][-1]["status"])

    def test_base_schema_dependency_blocks_reader_even_if_its_own_script_is_stdlib(self):
        reader = {**self.unit("small"), "input_artifacts": ["data.json"]}
        plan = runner.diagnostic_plan(self.registry, [reader], {"module:referencing": "absent"})
        self.assertEqual([], plan["concurrent_readers"])
        self.assertEqual(["base-gate"], plan["excluded"]["small"]["blocked_by"])

    def test_base_gate_rejects_missing_and_stale_manifest_without_writing(self):
        import sync_proof_manifest as owner
        import validate_book
        path = self.root / "proofs/proof_manifest.json"
        path.parent.mkdir()
        with patch.object(owner, "MANIFEST", path), patch.object(owner, "ROOT", self.root), \
                patch.object(owner, "OUTLINE", self.root / "outline"), \
                patch.object(owner, "parse_outline", return_value=[]), patch.object(owner, "validate_records"):
            with self.assertRaisesRegex(ValueError, "does not exist"):
                validate_book.validate_proof_manifest()
            self.assertFalse(path.exists())
            path.write_text("{}")
            with self.assertRaisesRegex(ValueError, "out of date"):
                validate_book.validate_proof_manifest()
            self.assertEqual("{}", path.read_text())
            self.assertEqual(0, owner.sync_manifest(check=False))
            before = path.read_bytes()
            validate_book.validate_proof_manifest()
            self.assertEqual(before, path.read_bytes())

    def test_selection_is_exact_and_preserves_tier_boundary(self):
        self.registry["units"] = [self.unit("one"), {**self.unit("two"), "execution_tier": "release"}]
        self.assertEqual([self.registry["units"][0]], runner.select_units(self.registry, "pr", ["one"]))
        with self.assertRaises(ValueError):
            runner.select_units(self.registry, "pr", ["two"])

    def test_loaded_registry_drift_stops_later_units_and_preserves_identity(self):
        (self.root / "validation").mkdir()
        path = self.root / "validation/registry.json"
        original = json.dumps(self.registry).encode()
        path.write_bytes(original)
        digest = hashlib.sha256(original).hexdigest()
        (self.root / "scripts/change.py").write_text(
            "from pathlib import Path; Path('validation/registry.json').write_text('{}')")
        with patch.object(runner, "ROOT", self.root), contextlib.redirect_stdout(io.StringIO()):
            report = runner.run_selected(self.registry, [self.unit("change", "change.py"), self.unit("later")],
                                         diagnostic=True, output=self.root / "outputs", loaded_registry_sha256=digest)
        self.assertEqual("fail", report["status"])
        self.assertTrue(report["registry_drift"])
        self.assertEqual({"validation/registry.json": digest}, report["registry_sha256"])
        self.assertEqual("registry_drift", report["units"][-1]["diagnostic_id"])
        self.assertFalse(report["units"][-1]["started"])

    def test_final_unit_registry_deletion_cannot_be_reported_as_pass(self):
        (self.root / "validation").mkdir()
        path = self.root / "validation/registry.json"
        original = json.dumps(self.registry).encode()
        path.write_bytes(original)
        (self.root / "scripts/delete.py").write_text(
            "from pathlib import Path; Path('validation/registry.json').unlink()")
        with patch.object(runner, "ROOT", self.root), contextlib.redirect_stdout(io.StringIO()):
            report = runner.run_selected(self.registry, [self.unit("last", "delete.py")], diagnostic=False,
                                         output=self.root / "outputs", loaded_registry_sha256=hashlib.sha256(original).hexdigest())
        self.assertEqual(2, report["counts"]["passed"])
        self.assertEqual("fail", report["status"])
        self.assertEqual({}, report["registry_sha256_after"])
        self.assertEqual("registry_drift", report["diagnostics"][0]["diagnostic_id"])


if __name__ == "__main__":
    unittest.main()
