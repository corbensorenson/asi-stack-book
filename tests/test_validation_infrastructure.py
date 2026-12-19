"""Behavioral regressions for schema acceptance and deployment custody."""

import copy
import json
import contextlib
import io
from pathlib import Path
import shutil
import sys
import subprocess
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from schema_validation import schema_errors, validate_value
import build_tested_site_bundle as bundle
import validate_p6_9_proof_evidence_handoff as handoff
import validate_p7_2_t2_governed_world_models_reader_integration as integration
import validate_governed_operations_control_contract as operations
from repository_custody import head_files, historical_files, historical_sha256
from select_tested_site_deployment import decision
import build_proof_axiom_audit as axiom_audit
import validate_ci_supply_chain_pins as supply_chain
import build_validation_registry as formatter
import validate_validation_registry as registry_checks


class RegistryInstallationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.path = self.root / "registry.json"
        self.original = formatter.OUTPUT.read_bytes()
        self.path.write_bytes(b" " + self.original)
        # Keep the real validator's repository inputs. Replace only the
        # formatter's output and lock directory with disposable fixtures.
        self.enterContext(patch.object(formatter, "ROOT", self.root))
        self.enterContext(patch.object(formatter, "OUTPUT", self.path))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def test_complete_replacement_then_no_change(self):
        with self.assertRaisesRegex(ValueError, "formatting"):
            formatter.normalize(check=True)
        formatter.normalize(check=False)
        self.assertEqual(self.original, self.path.read_bytes())
        with patch("projection_files.os.replace", side_effect=AssertionError("redundant replacement")):
            formatter.normalize(check=False)
            formatter.normalize(check=True)

    def test_interruption_preserves_original(self):
        with patch("projection_files.os.replace", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            formatter.normalize(check=False)
        self.assertEqual(b" " + self.original, self.path.read_bytes())
        self.assertEqual([self.path], list(self.root.iterdir()))

    def test_late_manual_edit_survives(self):
        validate = formatter.validated_registry
        def inspect():
            result = validate()
            if list(self.root.glob("*.incomplete")):
                self.path.write_bytes(self.original + b"\n")
            return result
        with patch.object(formatter, "validated_registry", side_effect=inspect), self.assertRaisesRegex(ValueError, "changed"):
            formatter.normalize(check=False)
        self.assertEqual(self.original + b"\n", self.path.read_bytes())

    def test_duplicate_fields_and_invalid_commands_are_never_rewritten(self):
        broken = json.loads(self.original)
        broken["units"][0]["script"] = "missing-check.py"
        duplicate = b'{"x":1,"x":2}'
        for data in (duplicate, json.dumps(broken).encode()):
            self.path.write_bytes(data)
            with self.assertRaises(ValueError):
                formatter.normalize(check=False)
            self.assertEqual(data, self.path.read_bytes())
        self.path.write_bytes(duplicate)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            registry_checks.load(self.path)


class PinReviewBoundaryTests(unittest.TestCase):
    def test_default_clock_expires_reviews_at_utc_boundary(self):
        inventory = json.loads(supply_chain.INVENTORY.read_text())
        schema = json.loads(supply_chain.SCHEMA.read_text())
        due = min(date.fromisoformat(row["review_due_on"]) for row in inventory["pins"])
        next_day = due + timedelta(days=1)
        class LocalDate(date):
            @classmethod
            def today(cls):
                return due

        with patch.dict(supply_chain.os.environ, {}, clear=True), patch.object(
            supply_chain, "date", LocalDate
        ), patch.object(supply_chain, "datetime", create=True) as clock:
            clock.now.return_value = datetime(next_day.year, next_day.month, next_day.day, 0, 1, tzinfo=timezone.utc)
            actual = supply_chain.audit_date()
            self.assertEqual(next_day, actual)
            clock.now.assert_called_once_with(timezone.utc)
        self.assertTrue(any("expired" in error for error in
                            supply_chain.validate_inventory(inventory, schema, as_of=actual)))
        self.assertEqual([], supply_chain.validate_inventory(inventory, schema, as_of=due))

    def test_explicit_audit_date_is_deterministic_and_invalid_override_refuses(self):
        with patch.dict(supply_chain.os.environ, {"ASI_PIN_REVIEW_AS_OF": "2026-10-08"}):
            self.assertEqual(date(2026, 10, 8), supply_chain.audit_date())
        for raw in ("not-a-date", "20261008", "2026-W41-4"):
            with self.subTest(raw=raw), patch.dict(supply_chain.os.environ, {"ASI_PIN_REVIEW_AS_OF": raw}):
                with self.assertRaisesRegex(ValueError, "must be YYYY-MM-DD"):
                    supply_chain.audit_date()

    def test_malformed_inventory_is_a_named_refusal_not_a_consumer_exception(self):
        valid = json.loads(supply_chain.INVENTORY.read_text())
        schema = json.loads(supply_chain.SCHEMA.read_text())
        candidates = [None, [], {**valid, "review_policy": None}, {**valid, "pins": None},
                      {**valid, "pins": [None]},
                      {**valid, "review_policy": {**valid["review_policy"], "max_review_age_days": "many"}},
                      {**valid, "review_policy": {**valid["review_policy"], "max_review_age_days": True}}]
        for field in ("reviewed_on", "review_due_on"):
            candidate = copy.deepcopy(valid)
            candidate["pins"][0][field] = candidate["pins"][0][field].replace("-", "")
            candidates.append(candidate)
        candidate = copy.deepcopy(valid)
        binary = next(row for row in candidate["pins"] if row["kind"] == "commit_url_installer")["runtime_binary"]
        binary["observed_on"] = binary["observed_on"].replace("-", "")
        candidates.append(candidate)
        for candidate in candidates:
            with self.subTest(candidate=candidate):
                errors = supply_chain.validate_inventory(candidate, schema, as_of=date(2026, 10, 3))
                self.assertTrue(errors)
                self.assertTrue(all(isinstance(error, str) for error in errors))

    def test_cli_stops_before_workflow_consumption_when_inventory_is_malformed(self):
        schema = json.loads(supply_chain.SCHEMA.read_text())
        output = io.StringIO()
        with patch.object(supply_chain, "load_json", side_effect=[None, schema]), patch.object(
            supply_chain, "inventory_values"
        ) as consume, contextlib.redirect_stdout(output):
            with self.assertRaises(SystemExit) as raised:
                supply_chain.main()
        self.assertEqual(1, raised.exception.code)
        self.assertIn("CI supply-chain pin validation failed:", output.getvalue())
        consume.assert_not_called()


class ProofTrustTests(unittest.TestCase):
    def test_a_scheduler_input_cannot_promote_a_theorem(self):
        import build_proof_semantic_depth_overlay as overlay
        from run_validation_registry import unit_inputs
        registry = json.loads(overlay.VALIDATION.read_bytes())
        original = overlay.validation_index()
        audit = next(u for u in registry["units"] if u["script"] == "validate_proof_semantic_depth_overlay.py")
        reader = next(u for u in registry["units"] if u["script"] == "validate_human_reader_current.py")
        linked = next(u for u in registry["units"] if u.get("proof_binding", {}).get("artifacts"))
        result = "experiments/new_case/results/receipt.json"
        reader["input_artifacts"].extend([next(iter(original)), result])
        linked["input_artifacts"].append(result)
        self.assertIn(result, unit_inputs(registry, reader))
        self.assertNotIn(result, unit_inputs(registry, audit))
        with patch.object(overlay, "load", return_value=registry):
            self.assertEqual(original, overlay.validation_index())
        for row in registry["units"]:
            binding = row.get("proof_binding", {})
            self.assertTrue(set(binding.get("artifacts", {})) <= set(unit_inputs(registry, audit)))

    def test_proof_associations_are_explicit_and_resolvable(self):
        import build_proof_semantic_depth_overlay as overlay
        from build_validation_registry import proof_binding_errors
        module = "lean/AsiStackProofs/Efficiency.lean"
        fixture = "experiments/plan_execution_contracts/fixtures"
        schema = "schemas/command_contract.schema.json"
        unit = {"id": "example", "script": "example.py", "input_artifacts": [module, fixture, schema],
                "proof_binding": {"modules": [module], "artifacts": {fixture: "binding"}}}
        with patch.object(overlay, "load", return_value={"units": [unit]}):
            self.assertEqual([], overlay.validation_index()[module]["witness_refs"])
            unit["proof_binding"]["artifacts"][fixture] = "witness"
            self.assertEqual([fixture], overlay.validation_index()[module]["witness_refs"])
            self.assertFalse(overlay.validation_index()[module]["observation_contract_refs"])
            for error in ({"modules": []}, {"modules": [module, module]}, {"modules": ["lean/*.lean"]},
                          {"artifacts": {fixture: "unchecked"}}, {"artifacts": {schema: "witness"}},
                          {"artifacts": {"experiments/missing": "binding"}}):
                bad = {**unit, "proof_binding": {**unit["proof_binding"], **error}}
                with self.subTest(error=error):
                    self.assertTrue(proof_binding_errors(bad))
            self.assertTrue(proof_binding_errors({**unit, "reads_proof_bindings": True}))
            unit["input_artifacts"].remove(fixture)
            with self.assertRaisesRegex(ValueError, "undeclared proof artifact"):
                overlay.validation_index()

    def test_unsupported_source_theorem_syntax_cannot_be_silently_omitted(self):
        self.assertEqual(2, len(axiom_audit.source_declarations('theorem plain : True := by trivial\nprivate theorem hidden : True := by trivial\n')))
        for source in ['theorem α : True := by trivial', '@[simp] theorem tagged : True := by trivial',
                       'protected theorem scoped : True := by trivial']:
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, 'unsupported source theorem syntax'):
                axiom_audit.source_declarations(source)

    def test_erasing_a_native_dependency_is_rejected(self):
        expected = json.loads(axiom_audit.OUTPUT.read_text())
        self.assertEqual([], axiom_audit.errors(expected, expected))
        altered = copy.deepcopy(expected)
        row = next(row for row in altered['declarations'] if 'native_compiler_trust' in row['trust_classes'])
        row['axioms'] = []
        row['trust_classes'] = []
        self.assertTrue(axiom_audit.errors(altered, expected))

    def test_unreviewed_axioms_do_not_receive_a_native_trust_label(self):
        self.assertEqual('unreviewed_axiom', axiom_audit.classify('sorryAx'))
        self.assertEqual('unreviewed_axiom', axiom_audit.classify('Project.unprovedAssumption'))
        value = {'summary': {'unreviewed_axiom_theorems': 1}}
        self.assertTrue(axiom_audit.errors(value, value))


class DeploymentSelectionTests(unittest.TestCase):
    def test_late_old_build_cannot_replace_current_main(self):
        older, newer = "a" * 40, "b" * 40
        self.assertTrue(decision(newer, newer)["eligible"])
        self.assertFalse(decision(older, newer)["eligible"])
        self.assertFalse(decision(newer, "c" * 40)["eligible"])
        # A deliberate main rollback can select that exact tested commit;
        # completed event custody and bundle verification remain separate.
        self.assertTrue(decision(older, older)["eligible"])
        with self.assertRaises(ValueError):
            decision("main", newer)


class BaselineDiagnosticTests(unittest.TestCase):
    def test_invalid_baseline_never_claims_mutation_acceptance(self):
        value = handoff.load(handoff.ARTIFACT)
        import build_p6_9_proof_evidence_handoff as builder
        with patch.object(builder, "build", return_value=value), patch.object(
            handoff, "errors", return_value=["baseline invalid"]
        ) as check:
            with self.assertRaises(SystemExit) as raised:
                handoff.main()
        self.assertIn("baseline invalid", str(raised.exception))
        self.assertNotIn("negative mutation accepted", str(raised.exception))
        self.assertEqual(1, check.call_count)

    def test_valid_baseline_exercises_all_rejections(self):
        value = handoff.load(handoff.ARTIFACT)
        import build_p6_9_proof_evidence_handoff as builder
        with patch.object(builder, "build", return_value=value), patch.object(
            handoff, "errors", side_effect=lambda item: [] if item == value else ["rejected"]
        ) as check, contextlib.redirect_stdout(io.StringIO()):
            handoff.main()
        self.assertEqual(15, check.call_count)

    def test_stale_reader_digest_is_reported_once_while_contract_still_runs(self):
        failed = subprocess.CompletedProcess([], 1, "", "contract also failed")
        with patch.object(integration, "errors", return_value=["stale digest"]) as check, patch.object(
            integration, "replay_validator", return_value=failed
        ) as contract, self.assertRaises(SystemExit) as raised:
            integration.main()
        check.assert_called_once()
        contract.assert_called_once_with(
            integration.ROOT, "python3 scripts/validate_governed_world_model_contract.py",
            timeout=510, record_rejection=True)
        self.assertEqual(str(raised.exception).count("stale digest"), 1)
        self.assertIn("contract also failed", str(raised.exception))
        self.assertNotIn("mutation accepted", str(raised.exception))

    def test_bad_prerequisite_skips_mutations_on_otherwise_valid_packet(self):
        failed = subprocess.CompletedProcess([], 1, "", "contract failed")
        with patch.object(integration, "errors", return_value=[]) as check, patch.object(
            integration, "replay_validator", return_value=failed
        ), self.assertRaisesRegex(SystemExit, "contract failed"):
            integration.main()
        check.assert_called_once()

    def test_accepted_reader_mutation_does_not_hide_later_controls(self):
        original = integration.load(integration.AUDIT)

        seen = []

        def record(packet):
            seen.append(packet)
            if packet["audit"]["chapter_sha256"] == "0" * 64:
                return []
            return [] if packet == seen[0] else ["rejected"]

        passed = subprocess.CompletedProcess([], 0, "", "")
        with patch.object(integration, "errors", side_effect=record), patch.object(
            integration, "replay_validator", return_value=passed
        ), self.assertRaises(SystemExit) as raised:
            integration.main()
        self.assertEqual(len(seen), 15)  # Original and 14 independent changes.
        self.assertEqual(original, seen[0]["audit"])
        self.assertEqual(len({id(packet) for packet in seen}), len(seen))
        self.assertEqual(str(raised.exception).count("negative mutation accepted"), 1)
        self.assertIn("change chapter digest", str(raised.exception))

    def test_recovery_positive_control_cannot_replace_the_authored_case(self):
        packet = operations.load(operations.FIXTURE)
        protocol = operations.load(operations.PROTOCOL)
        self.assertEqual(operations.errors(packet, protocol), [])
        self.assertTrue(operations.errors(packet, protocol, completed_recovery=True))
        packet["external_effects"][1].update(
            consequence_class="monitorable", disposition="monitored", independently_observed=True
        )
        packet["acceptance"]["effect_check_fresh"] = True
        packet["expected_routes"]["recovery"] = "accept_recovery"
        self.assertEqual(operations.errors(packet, protocol, completed_recovery=True), [])
        self.assertIn("authored joined-case disposition drifted", operations.errors(packet, protocol))
        packet["acceptance"]["state_integrity_fresh"] = False
        self.assertIn("recovery route mismatch", operations.errors(packet, protocol, completed_recovery=True))


class HistoricalCustodyTests(unittest.TestCase):
    def test_release_tag_cannot_be_missing_or_point_at_another_commit(self):
        from repository_custody import verify_revision
        from validation_runtime import capability_error

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.DEVNULL, timeout=30)
            git("init")
            def commit():
                git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                    "commit", "--allow-empty", "-m", "fixture")
                return git("rev-parse", "HEAD").decode().strip()
            earlier = commit()
            later = commit()
            tag = "v2.3.0"
            with self.assertRaises(ValueError):
                verify_revision(earlier, tag=tag, root=root)
            git("tag", tag, earlier)
            reader_tag = "reader-2026-07-18"
            git("tag", reader_tag, later)
            with patch("repository_custody.verify_revision",
                       side_effect=lambda sha, tag: verify_revision(sha, tag=tag, root=root)):
                self.assertIsNone(capability_error(f"git:{tag}@{earlier}"))
                self.assertIsNone(capability_error(f"git:{reader_tag}@{later}"))
                self.assertIn("must resolve", capability_error(f"git:{reader_tag}@{earlier}"))
                self.assertIn("unknown", capability_error(f"git:{reader_tag}^@{later}"))
                self.assertIsNone(capability_error(f"git:{later}"))
                self.assertIn("must resolve", capability_error(f"git:{tag}@{later}"))
                self.assertIn("must resolve", capability_error("git:" + "0" * 40))
                self.assertIn("unknown", capability_error("git:HEAD"))

    def test_reader_snapshot_is_reused_only_inside_one_check(self):
        import build_r16_b_current_reader_freshness as reader
        import validate_r16_b_current_reader_freshness as check
        with patch("repository_custody.subprocess.run", wraps=subprocess.run) as run:
            files = reader.frozen_sources()
            record = check.load(check.ARTIFACT)
            self.assertEqual(4, run.call_count)
            self.assertEqual(record, reader.build(files))
            self.assertEqual([], check.failures(record, files))
            changed = copy.deepcopy(record)
            changed["chapter_records"][0]["source_path"] = "chapters/missing.qmd"
            self.assertTrue(any("source missing" in error for error in check.failures(changed, files)))
            self.assertEqual(4, run.call_count)
        with patch("repository_custody.subprocess.run", side_effect=subprocess.TimeoutExpired("git", 30)):
            with self.assertRaises(subprocess.TimeoutExpired):
                reader.frozen_sources()

    def test_offline_batch_checks_identity_and_size_before_materializing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.DEVNULL, timeout=30)
            git("init")
            data = b"unchanged\x00\n"
            for name in ("a file", "second"):
                (root / name).write_bytes(data)
            (root / "empty").touch()
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "fixture")
            commit = git("rev-parse", "HEAD").decode().strip()
            (root / "a file").write_bytes(b"different")
            paths = ["a file", "empty", "second", "a file"]
            head = head_files(paths, root=root)
            self.assertEqual((git("rev-parse", "HEAD:a file").decode().strip(), data, False), head["a file"])
            self.assertEqual((data, True), head["second"][1:])
            self.assertEqual((b"", True), head["empty"][1:])
            with patch("repository_custody.historical_files", return_value={"second": data}), \
                 patch("repository_custody.subprocess.run", side_effect=[
                     subprocess.CompletedProcess([], 0, commit.encode()),
                     subprocess.CompletedProcess([], 0, b""),
                     subprocess.CompletedProcess([], 0, b"f" * 40),
                 ]):
                with self.assertRaisesRegex(ValueError, "HEAD changed"):
                    head_files(["second"], root=root)
            with patch("repository_custody.subprocess.run", wraps=subprocess.run) as run:
                files = historical_files(commit, paths, root=root, max_bytes=len(data))
                self.assertEqual({"a file": data, "second": data, "empty": b""}, files)
                self.assertIs(files["a file"], files["second"])
                self.assertEqual(run.call_count, 2)
                self.assertEqual(len(run.call_args.kwargs["input"].splitlines()), 2)
                for call in run.call_args_list:
                    self.assertEqual(call.kwargs["env"]["GIT_NO_LAZY_FETCH"], "1")
                    self.assertEqual(call.kwargs["env"]["GIT_NO_REPLACE_OBJECTS"], "1")
                    self.assertEqual(call.kwargs["env"]["GIT_ALLOW_PROTOCOL"], "")
                    self.assertEqual(call.kwargs["timeout"], 30)
            with patch("repository_custody.subprocess.run", wraps=subprocess.run) as run:
                with self.assertRaisesRegex(ValueError, "byte limit"):
                    historical_files(commit, paths, root=root, max_bytes=len(data)-1)
                self.assertEqual(run.call_count, 1)
            for name in ("missing", "../a file", "a file\nHEAD:empty", "./a file", "/outside"):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    historical_files(commit, [name], root=root)

    def test_batch_refuses_truncation_wrong_types_and_substitutions(self):
        import hashlib
        header = hashlib.sha1(b"blob 2\0ok", usedforsecurity=False).hexdigest().encode() + b" blob 2\n"
        for info, body in ((header, header + b"no\n"), (header, header + b"o"),
                           (header, header + b"ok\njunk"), (header, header.replace(b"2\n", b"3\n") + b"ok!\n"),
                           (header.replace(b"blob", b"tree"), b""), (b"", b"")):
            with self.subTest(info=info, body=body), patch("repository_custody.subprocess.run", side_effect=[
                    subprocess.CompletedProcess([], 0, info), subprocess.CompletedProcess([], 0, body)]):
                with self.assertRaises(ValueError):
                    historical_files("1" * 40, ["source"])

    def test_worktree_drift_does_not_rewrite_historical_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.DEVNULL, timeout=30)
            git("init")
            (root / "input.txt").write_text("frozen input")
            git("add", "input.txt")
            git("-c", "user.name=Custody test", "-c", "user.email=custody@example.invalid", "commit", "-m", "fixture")
            frozen = git("rev-parse", "HEAD").decode().strip()
            original = historical_sha256(frozen, "input.txt", root=root)
            (root / "input.txt").write_text("later input")
            self.assertEqual(original, historical_sha256(frozen, "input.txt", root=root))
            git("add", "input.txt")
            git("-c", "user.name=Custody test", "-c", "user.email=custody@example.invalid", "commit", "-m", "later fixture")
            later = git("rev-parse", "HEAD").decode().strip()
            self.assertNotEqual(original, historical_sha256(later, "input.txt", root=root))
            with self.assertRaisesRegex(ValueError, "restore complete Git history"):
                historical_sha256("0" * 40, "input.txt", root=root)
            with self.assertRaises(ValueError):
                historical_sha256(frozen, "../input.txt", root=root)


class SchemaAcceptanceTests(unittest.TestCase):
    def test_constraints_and_valid_boundaries(self):
        cases = [
            ({"type": "integer"}, 0, "0"),
            ({"type": "integer"}, 0, True),
            ({"type": "null"}, None, 0),
            ({"type": ["integer", "null"]}, None, "0"),
            ({"minimum": 0}, 0, -1),
            ({"exclusiveMinimum": 0}, 1, 0),
            ({"maximum": 1}, 1, 2),
            ({"minItems": 1}, [1], []),
            ({"maxItems": 1}, [1], [1, 2]),
            ({"uniqueItems": True}, [1, 2], [1, 1]),
            ({"pattern": "^[a-z]+$"}, "scope", "scope0"),
            ({"minLength": 1}, "a", ""),
            ({"maxLength": 1}, "a", "ab"),
            ({"minProperties": 1}, {"id": "a"}, {}),
            ({"maxProperties": 1}, {"id": "a"}, {"id": "a", "other": 1}),
            ({"propertyNames": {"pattern": "^[a-z]+$"}}, {"id": 1}, {"ID": 1}),
            ({"enum": [1]}, 1, True),
            ({"const": 1}, 1, True),
            ({"required": ["id"]}, {"id": "a"}, {}),
            ({"properties": {"id": {}}, "additionalProperties": False}, {"id": "a"}, {"other": "a"}),
            ({"items": {"type": "integer"}}, [1], ["1"]),
            ({"prefixItems": [{"type": "integer"}, {"type": "string"}]}, [1, "a"], ["a", 1]),
            ({"contains": {"const": "required"}}, ["required"], ["absent"]),
            ({"properties": {"epoch": {"minimum": 0}}}, {"epoch": 0}, {"epoch": -1}),
            ({"$defs": {"epoch": {"type": "integer", "minimum": 0}}, "$ref": "#/$defs/epoch"}, 0, -1),
            ({"anyOf": [{"type": "null"}, {"type": "integer"}]}, None, "1"),
            ({"allOf": [{"minimum": 0}, {"maximum": 1}]}, 1, 2),
            ({"oneOf": [{"type": "integer"}, {"type": "number"}]}, 0.5, 1),
            ({"not": {"type": "null"}}, 0, None),
            ({"if": {"const": 1}, "then": False}, 2, 1),
        ]
        for schema, valid, invalid in cases:
            with self.subTest(schema=schema, invalid=invalid):
                self.assertEqual([], validate_value(valid, schema, "fixture"))
                self.assertTrue(validate_value(invalid, schema, "fixture"))

    def test_actual_authority_lifecycle_bypasses(self):
        root = Path(__file__).resolve().parents[1]
        fixture = root / "tests/fixtures/protocol_records/authority_tuple_lifecycle_record.valid.json"
        schema = json.loads((root / "schemas/authority_tuple_lifecycle_record.schema.json").read_text())
        valid = json.loads(fixture.read_text())
        self.assertEqual([], validate_value(valid, schema, "authority"))
        # The concrete record's constrained fields, rather than a toy copy of
        # its acceptance predicate, are mutated below.
        mutations = [
            ("empty sources", lambda item: item.__setitem__("source_ids", [])),
            ("duplicate sources", lambda item: item["source_ids"].append(item["source_ids"][0])),
            ("negative epoch", lambda item: item["authority_tuple"].__setitem__("revocation_epoch", -1)),
            ("string epoch", lambda item: item["authority_tuple"].__setitem__("revocation_epoch", "4")),
        ]
        for label, mutate in mutations:
            candidate = copy.deepcopy(valid)
            mutate(candidate)
            self.assertTrue(validate_value(candidate, schema, "authority"), label)
        valid["authority_tuple"]["revocation_epoch"] = 0
        valid["cross_domain_handoff"]["target_owner_approval_ref"] = None
        self.assertEqual([], validate_value(valid, schema, "authority"))

    def test_malformed_schemas_and_offline_refs(self):
        for schema in ({"type": "integar"}, {"minimum": "zero"}, {"required": "id"}, {"$schema": "https://unknown.invalid/draft"}):
            with self.subTest(schema=schema):
                self.assertTrue(schema_errors(schema, "contract"))
                self.assertTrue(validate_value({}, schema, "fixture"))
        self.assertTrue(validate_value(1, {"$ref": "https://unknown.invalid/schema"}, "fixture"))
        self.assertEqual([], validate_value(None, True, "fixture"))
        self.assertTrue(validate_value(None, False, "fixture"))
        # Draft 2020-12 defaults to the format-annotation vocabulary. Temporal
        # semantics must be asserted by the actual domain consumer.
        self.assertEqual([], validate_value("not-a-date", {"type": "string", "format": "date-time"}, "fixture"))

    def test_schema_reuse_does_not_cache_instances_mutations_or_coerce_invalid_python_shapes(self):
        schema = {"type": "integer", "minimum": 0}
        self.assertEqual([], validate_value(0, schema, "first"))
        self.assertTrue(validate_value(-1, schema, "second"))
        # Reordering an equivalent definition preserves acceptance, but changing
        # one bound must never reuse the earlier acceptance predicate.
        equivalent = {"minimum": 0, "type": "integer"}
        self.assertEqual([], validate_value(0, equivalent, "equivalent"))
        schema["minimum"] = 1
        self.assertTrue(validate_value(0, schema, "changed"))
        schema["minimum"] = "invalid"
        for label in ("first-owner", "second-owner"):
            errors = validate_value(0, schema, label)
            self.assertTrue(errors)
            self.assertTrue(all(error.startswith(label + ":") for error in errors))
        schema["minimum"] = 0
        self.assertEqual([], validate_value(0, schema, "repaired"))
        self.assertTrue(schema_errors({"required": ("id",)}, "tuple-must-not-become-array"))
        self.assertTrue(validate_value({1: "bad"}, {"properties": {1: {"type": "integer"}}},
                                       "key-must-not-become-string"))

    def test_keyword_inventory_has_an_explicit_rejection_or_annotation_policy(self):
        from jsonschema import Draft202012Validator
        covered = {"$ref", "additionalProperties", "allOf", "anyOf", "const", "contains", "enum",
                   "exclusiveMinimum", "format", "if", "items", "maxItems", "maxLength", "maxProperties",
                   "maximum", "minItems", "minLength", "minProperties", "minimum", "not", "oneOf",
                   "pattern", "prefixItems", "properties", "propertyNames", "required", "type", "uniqueItems"}
        observed = set()
        def walk(node):
            if isinstance(node, dict):
                observed.update(set(node) & set(Draft202012Validator.VALIDATORS))
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)
        for path in (Path(__file__).resolve().parents[1] / "schemas").glob("*.schema.json"):
            walk(json.loads(path.read_text()))
        self.assertFalse(observed - covered, f"add behavioral coverage for new keywords: {observed - covered}")


class BundleCustodyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.site = self.root / "rendered"
        (self.site / "status").mkdir(parents=True)
        (self.site / "status/canonical-public-status.json").write_text(json.dumps({
            "source_commit": "a" * 40, "source_tree_state": "clean",
            "build_context": "tested_commit", "status_id": "custody-fixture",
        }))
        (self.site / "index.html").write_text("first complete page")
        self.output = self.root / "bundle"
        # The transaction fixture has just two public inputs. Exercise full
        # manuscript selection separately in test_public_selection.py.
        def fixture_inputs(site, rows):
            self.assertEqual(site, self.site)
            self.assertEqual({row["path"] for row in rows}, {"index.html", str(bundle.STATUS_PATH)})

        selection = patch.object(bundle, "check_public_inputs", fixture_inputs)
        selection.start()
        self.addCleanup(selection.stop)
        self.original = bundle.build_bundle(self.site, self.output, allow_local=False)

    def assert_original_survives(self):
        self.assertEqual(self.original, json.loads((self.output / bundle.MANIFEST_NAME).read_text()))
        self.assertEqual("first complete page", (self.output / "site/index.html").read_text())

    def test_file_directory_broken_and_root_symlinks(self):
        outside = self.root / "private.txt"
        outside.write_text("outside source boundary")
        external_dir = self.root / "private-dir"
        external_dir.mkdir()
        (external_dir / "secret.txt").write_text("outside directory boundary")
        for target in (outside, external_dir, self.root / "missing"):
            with self.subTest(target=target):
                link = self.site / "linked"
                link.symlink_to(target)
                with self.assertRaisesRegex(ValueError, "symlink"):
                    bundle.build_bundle(self.site, self.output, allow_local=False)
                link.unlink()
                self.assert_original_survives()
        root_link = self.root / "root-link"
        root_link.symlink_to(self.site, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            bundle.build_bundle(root_link, self.output, allow_local=False)

    def test_ancestry_and_unowned_destination(self):
        for destination in (self.site, self.site / "inside", self.root):
            with self.subTest(destination=destination):
                with self.assertRaisesRegex(ValueError, "overlap"):
                    bundle.build_bundle(self.site, destination, allow_local=False)
        unowned = self.root / "unowned"
        unowned.mkdir()
        (unowned / "keep.txt").write_text("keep")
        with self.assertRaisesRegex(ValueError, "not an owned"):
            bundle.build_bundle(self.site, unowned, allow_local=False)
        self.assertEqual("keep", (unowned / "keep.txt").read_text())
        self.assert_original_survives()

    def test_unchanged_bundle_checks_public_inputs_without_staging(self):
        before = [(p, p.stat().st_ino, p.stat().st_mtime_ns) for p in self.output.rglob("*")]
        with patch.object(bundle, "stage_directory", side_effect=AssertionError), \
                patch.object(bundle, "check_public_inputs", wraps=bundle.check_public_inputs) as verify:
            self.assertEqual(self.original, bundle.build_bundle(self.site, self.output, allow_local=False))
        verify.assert_called_once()
        self.assertTrue(all((p.stat().st_ino, p.stat().st_mtime_ns) == (inode, stamp)
                            for p, inode, stamp in before))

    def test_staging_limits_include_retained_material_without_deleting_it(self):
        (self.site / "index.html").write_text("next page")
        held = self.root / ".bundle-stage-previous"
        held.mkdir()
        note = held / "kept"
        note.write_bytes(b"x" * 8192)
        with patch.object(bundle, "STAGE_LIMIT", 70 * 1024), patch.object(bundle.shutil, "copytree") as copy:
            with self.assertRaisesRegex(ValueError, "retained"):
                bundle.build_bundle(self.site, self.output, allow_local=False)
            copy.assert_not_called()
        self.assertEqual(note.read_bytes(), b"x" * 8192)
        with patch.object(bundle.shutil, "disk_usage") as space:
            space.return_value.free = bundle.FREE_RESERVE
            with self.assertRaisesRegex(ValueError, "free"):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        for n in range(7):
            (self.root / f".bundle-stage-{n}").mkdir()
        with self.assertRaisesRegex(ValueError, "inspect retained"):
            bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assert_original_survives()

    def test_failed_initial_journal_write_removes_the_empty_stage(self):
        (self.site / "index.html").write_text("next page")
        with patch.object(bundle, "sync_directory", side_effect=OSError("journal fault")):
            with self.assertRaisesRegex(OSError, "journal fault"):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assertFalse(list(self.root.glob(".bundle-stage-*")))
        self.assert_original_survives()

    def test_copy_failure_and_changed_source_preserve_previous(self):
        (self.site / "index.html").write_text("next page")
        with patch.object(bundle.shutil, "copytree", side_effect=OSError("interrupted copy")):
            with self.assertRaises(OSError):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assert_original_survives()
        real_copy = shutil.copytree
        def changed_copy(*args, **kwargs):
            (self.site / "index.html").write_text("changed during copy")
            return real_copy(*args, **kwargs)
        with patch.object(bundle.shutil, "copytree", side_effect=changed_copy):
            with self.assertRaisesRegex(ValueError, "source changed"):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assert_original_survives()

    def test_late_symlink_is_not_dereferenced(self):
        (self.site / "index.html").write_text("next page")
        outside = self.root / "private.txt"
        outside.write_text("secret")
        real_copy = shutil.copytree
        def linked_copy(*args, **kwargs):
            if Path(args[0]).resolve() == self.site.resolve():
                (self.site / "late").symlink_to(outside)
            return real_copy(*args, **kwargs)
        with patch.object(bundle.shutil, "copytree", side_effect=linked_copy):
            with self.assertRaisesRegex(ValueError, "symlink"):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assert_original_survives()

    def test_successful_replacement_contains_complete_new_bundle(self):
        (self.site / "index.html").write_text("second complete page")
        manifest = bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assertNotEqual(self.original["site"]["tree_sha256"], manifest["site"]["tree_sha256"])
        self.assertEqual(manifest, bundle.build_manifest(self.output / "site", allow_local=False))
        self.assertFalse(list(self.root.glob(".bundle-*")))

    def test_unknown_empty_directories_and_linked_ancestry_are_preserved(self):
        sentinel = self.output / "site/personal-empty"
        sentinel.mkdir()
        identity = (sentinel.stat().st_dev, sentinel.stat().st_ino)
        with self.assertRaisesRegex(ValueError, "directory"):
            bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assertEqual(identity, (sentinel.stat().st_dev, sentinel.stat().st_ino))
        alias = self.root / "parent-alias"
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink ancestry"):
            bundle.build_bundle(alias / "rendered", self.root / "fresh", allow_local=False)
        self.assertFalse((self.root / "fresh").exists())

    def test_late_displaced_edit_or_exception_after_exchange_retains_prior(self):
        (self.site / "index.html").write_text("new page")
        exchange = bundle.exchange_directories
        def interrupted(left, right):
            (right / "site/personal-empty").mkdir()
            exchange(left, right)
            raise OSError("authored post-swap exception")
        with patch.object(bundle, "exchange_directories", side_effect=interrupted):
            with self.assertRaisesRegex(OSError, "post-swap"):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        retained = list(self.root.glob(".bundle-stage-*"))[0]
        self.assertEqual("first complete page", (retained / "bundle/site/index.html").read_text())
        self.assertTrue((retained / "bundle/site/personal-empty").is_dir())
        self.assertEqual("installation_outcome_unconfirmed", json.loads((retained / "staging.json").read_bytes())["state"])
        self.assertEqual("new page", (self.output / "site/index.html").read_text())

    def test_post_exchange_fsync_failure_retains_complete_prior_bundle(self):
        (self.site / "index.html").write_text("new page")
        sync = bundle.sync_directory
        def fail(directory):
            if directory == self.output.parent:
                raise OSError("authored durability failure")
            sync(directory)
        with patch.object(bundle, "sync_directory", side_effect=fail):
            with self.assertRaisesRegex(OSError, "durability"):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        retained = list(self.root.glob(".bundle-stage-*"))[0]
        self.assertEqual("first complete page", (retained / "bundle/site/index.html").read_text())
        self.assertEqual("new page", (self.output / "site/index.html").read_text())

    def test_absent_bundle_destination_collision_preserves_new_object(self):
        destination = self.root / "fresh"
        rename = bundle.install_directory_noreplace
        identity = None
        def collided(left, right):
            nonlocal identity
            right.mkdir()
            identity = (right.stat().st_dev, right.stat().st_ino)
            rename(left, right)
        with patch.object(bundle, "install_directory_noreplace", side_effect=collided):
            with self.assertRaises(FileExistsError):
                bundle.build_bundle(self.site, destination, allow_local=False)
        self.assertEqual(identity, (destination.stat().st_dev, destination.stat().st_ino))
        self.assertEqual([], list(destination.iterdir()))

    def test_validator_refuses_linked_metadata_before_loading_bytes(self):
        marker = self.output / bundle.MANIFEST_NAME
        marker.unlink()
        outside = self.root / "outside.json"
        outside.write_text("not JSON; must not be read")
        marker.symlink_to(outside)
        result = subprocess.run([sys.executable, str(Path(bundle.__file__).with_name("validate_tested_site_bundle.py")),
                                 "--bundle", str(self.output)], capture_output=True, text=True, timeout=30)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("symlink", result.stderr)
        self.assertNotIn("JSONDecodeError", result.stderr)
        self.assertEqual("not JSON; must not be read", outside.read_text())

    def test_failed_exchange_and_competing_builder_preserve_previous(self):
        (self.site / "index.html").write_text("new page")
        with patch.object(bundle, "exchange_directories", side_effect=OSError("exchange unsupported")):
            with self.assertRaises(OSError):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assert_original_survives()
        with bundle.bundle_lock(self.output):
            with self.assertRaisesRegex(ValueError, "another builder"):
                bundle.build_bundle(self.site, self.output, allow_local=False)
        self.assert_original_survives()

    def test_process_exit_at_exchange_never_exposes_partial_bundle(self):
        (self.site / "index.html").write_text("new page")
        script = '''
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import build_tested_site_bundle as b
exchange = b.exchange_directories
def interrupted(left, right):
    if sys.argv[4] == "before":
        os._exit(90)
    exchange(left, right)
    os._exit(91)
b.exchange_directories = interrupted
def fixture_inputs(site, rows):
    assert {row["path"] for row in rows} == {"index.html", str(b.STATUS_PATH)}
b.check_public_inputs = fixture_inputs
b.build_bundle(Path(sys.argv[2]), Path(sys.argv[3]), allow_local=False)
'''
        scripts = str(Path(bundle.__file__).parent)
        for phase, code in (("before", 90), ("after", 91)):
            with self.subTest(phase=phase):
                result = subprocess.run(
                    [sys.executable, "-c", script, scripts, str(self.site), str(self.output), phase],
                    capture_output=True, timeout=30,
                )
                self.assertEqual(code, result.returncode, result.stderr.decode())
                manifest = json.loads((self.output / bundle.MANIFEST_NAME).read_text())
                self.assertEqual(manifest, bundle.build_manifest(self.output / "site", allow_local=False))
                if phase == "before":
                    self.assert_original_survives()
                else:
                    self.assertEqual("new page", (self.output / "site/index.html").read_text())


class OptionalCaptureTests(unittest.TestCase):
    def setUp(self):
        import review_capture
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.tools = review_capture

    def run_tool(self, code, **options):
        return self.tools.capture(self.root, [sys.executable, "-B", "-c", code], **options)

    def test_bounded_capture_keeps_only_failure_evidence(self):
        result = self.run_tool('import sys; print("first"); print("second", file=sys.stderr)')
        self.assertEqual((result.stdout.strip(), result.stderr.strip()), ("first", "second"))
        self.assertEqual(list((self.root / "build").iterdir()), [])
        with patch.object(self.tools, "MAX_LOG", 128), self.assertRaisesRegex(RuntimeError, "incomplete_output"):
            self.run_tool('import sys; print("A"*1024); print("B"*1024, file=sys.stderr)')
        receipt, = (self.root / "build").glob("review-tool-*/failure.json")
        prior = receipt.read_bytes()
        self.assertEqual(json.loads(prior)["retained_log_bytes"], 128)
        self.assertEqual(sum(path.stat().st_size for path in receipt.parent.glob("*.log")), 128)
        with patch.object(self.tools, "MAX_RETAINED", 100), self.assertRaisesRegex(ValueError, "diagnostics"):
            self.run_tool("raise AssertionError")
        self.assertEqual(receipt.read_bytes(), prior)

    def test_timeout_stops_delayed_child_and_reclaims_workspace(self):
        import time

        marker = self.root / "would-have-been-written"
        payload = f"import time,pathlib; time.sleep(1.4); pathlib.Path({str(marker)!r}).touch()"
        script = ("import subprocess,sys,time; "
                  f"subprocess.Popen([sys.executable,'-B','-c',{payload!r}]); "
                  "print('started',flush=True); time.sleep(20)")
        with self.assertRaisesRegex(RuntimeError, "timed_out"):
            with self.tools.review_workspace(self.root) as work:
                (work / "scratch").write_text("disposable")
                self.run_tool(script, timeout=0.8, work=work)
        self.assertFalse(work.exists())
        receipt, = (self.root / "build").glob("review-tool-*/failure.json")
        self.assertEqual(json.loads(receipt.read_bytes())["reason"], "timed_out")
        self.assertIn("started", (receipt.parent / "stdout.log").read_text())
        time.sleep(1.5)
        self.assertFalse(marker.exists())

    def test_viewer_leaves_existing_files_and_refuses_external_paths(self):
        import validate_curated_reader_pdf_viewer_review as viewer
        root = self.root
        shots = root / "build/prior"
        shots.mkdir(parents=True)
        prior = shots / "keep.txt"
        prior.write_text("important")
        pdf = root / "source"
        pdf.write_text("fixture")
        self.enterContext(patch.multiple(viewer, ROOT=root, SCREENSHOT_DIR=shots, PDF=pdf))
        with patch.object(viewer, "capture") as tool, contextlib.redirect_stdout(io.StringIO()), \
             self.assertRaises(SystemExit):
            viewer.install_review({})
        tool.assert_not_called()
        self.assertEqual(prior.read_text(), "important")
        returned = subprocess.CompletedProcess([], 0, json.dumps({"screenshots": [str(prior), str(prior)]}), "")
        with self.tools.review_workspace(root) as work, patch.object(viewer, "capture", return_value=returned), \
             patch.object(viewer, "screenshot_metrics", side_effect=AssertionError), \
             contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            viewer.run_browser_capture(work)
        self.assertFalse(work.exists())
        self.assertEqual(prior.read_text(), "important")

    def test_viewer_manifest_failure_restores_local_report_and_removes_only_staged_copy(self):
        import validate_curated_reader_pdf_viewer_review as viewer
        manifest = self.root / "manifest.json"
        report = self.root / "build/report.json"
        shots = self.root / "build/screenshots"
        source = self.root / "source.txt"
        report.parent.mkdir()
        report.write_text("previous report")
        source.write_text("fixture")
        manifest.write_text("{}")
        self.enterContext(patch.multiple(viewer, ROOT=self.root, MANIFEST=manifest, REPORT=report,
                                         PDF=source, SCREENSHOT_DIR=shots))

        def fixture(work):
            (work / "screenshots").mkdir()
            (work / "screenshots/record.txt").write_text("test only")
            return {"fixture": True}

        self.enterContext(patch.object(viewer, "run_browser_capture", fixture))
        self.enterContext(patch.object(viewer, "validate_observed", return_value=[]))
        swap = bundle.exchange_directories

        def fail_last(src, dest):
            if dest == manifest:
                self.assertTrue((shots / "record.txt").exists())
                self.assertNotEqual(report.read_text(), "previous report")
                raise OSError("late failure")
            swap(src, dest)

        with patch.object(bundle, "exchange_directories", fail_last), self.assertRaisesRegex(OSError, "late failure"):
            viewer.install_review({})
        self.assertEqual(report.read_text(), "previous report")
        self.assertEqual(manifest.read_text(), "{}")
        self.assertFalse(shots.exists())
        self.assertEqual(list(report.parent.iterdir()), [report])
        self.assertEqual(viewer.install_review({}), {"fixture": True})
        self.assertEqual(json.loads(manifest.read_text())["pdf_viewer_review"], {"fixture": True})
        self.assertEqual((shots / "record.txt").read_text(), "test only")

    def test_saved_attestation_cannot_be_replaced_by_a_new_capture(self):
        import validate_artifact_github_pages_ci_attestation as attestation
        original = attestation.load_json(attestation.RESULT)
        destination = self.root / "receipt.json"
        destination.write_text("original capture")
        with patch.multiple(attestation, ROOT=self.root, RESULT=destination), \
             patch.object(attestation, "gh_run", return_value={}), \
             patch.object(attestation, "build_result", return_value=original), \
             patch.object(attestation, "validate_surfaces", return_value=[]), \
             patch.object(sys, "argv", ["check", "--write-result", "--run-id", str(original["run_id"])]), \
             self.assertRaisesRegex(ValueError, "refusing to replace"):
            attestation.main()
        self.assertEqual(destination.read_text(), "original capture")


if __name__ == "__main__":
    unittest.main()
