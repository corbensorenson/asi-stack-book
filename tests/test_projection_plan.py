"""Dependency invalidation must not rewrite history or invent review authority."""

import copy
from contextlib import redirect_stdout
from io import StringIO
import hashlib
import json
from pathlib import Path
import sys
import shutil
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_canonical_public_status as public
import validate_repeated_prose as repetition
import validate_manim_v2_production_ledger as production
from validation_projection_plan import graph_errors, matches, plan, projection_owners


class ReaderProofSources(unittest.TestCase):
    def test_each_target_and_background_module_has_its_own_identity(self):
        import build_human_reader_current as reader
        with tempfile.TemporaryDirectory() as work, patch.object(reader, "ROOT", Path(work).resolve()):
            library = reader.ROOT / "lean/AsiStackProofs"
            library.mkdir(parents=True)
            for name in ("A", "B", "C", "Planned"):
                (library / (name + ".lean")).write_text(name)
            (reader.ROOT / "python3").touch()
            (reader.ROOT / "local.json").touch()
            owner = {"file": "chapters/example.qmd", "lean_module": "AsiStackProofs.A; AsiStackProofs.B; AsiStackProofs.Planned",
                     "proof_targets": [{"module": "AsiStackProofs.C", "status": "implemented"},
                                       {"module": "AsiStackProofs.Planned", "status": "planned"}],
                     "codex_tests": ["`python3 scripts/../local.json`"]}
            def refs():
                return {row["path"]: row["sha256"] for row in reader.tracked_artifact_refs(owner)}
            original = refs()
            self.assertEqual(set(original), {"lean/AsiStackProofs/" + x + ".lean" for x in "ABC"})
            (library / "C.lean").write_text("changed")
            self.assertEqual({k for k, v in refs().items() if original[k] != v}, {"lean/AsiStackProofs/C.lean"})
            (library / "C.lean").unlink()
            with self.assertRaisesRegex(ValueError, "Missing implemented proof source"):
                refs()

    def test_all_implemented_targets_resolve_in_current_crosswalk(self):
        import build_human_reader_current as reader
        crosswalk = json.loads(reader.CROSSWALK.read_bytes())
        for unit in crosswalk["units"]:
            for owner in unit["owners"]:
                refs = {r["path"]: r["sha256"] for r in owner["artifact_refs"]}
                for edge in owner["proof_edges"]:
                    if edge["status"] == "implemented":
                        path = "lean/" + edge["module"].replace(".", "/") + ".lean"
                        self.assertEqual(refs.get(path), reader.digest(reader.ROOT / path), edge["tag"])


class PublicClaimTests(unittest.TestCase):
    surfaces = ("README.md", "index.qmd", "docs/publication_readiness.md")

    @classmethod
    def setUpClass(cls):
        cls.status = public.build_status()
        cls.n = cls.status["counts"]["chapters"]
        cls.block = public.public_status_summary_block(cls.status)

    def test_allow_author_explanation_before_generated_data(self):
        for path in self.surfaces:
            text = (public.ROOT / path).read_text()
            self.assertIn(self.block, text)
            edited = text.replace(self.block, "A result may support only a narrower finding.\n\n" + self.block)
            self.assertEqual([], public.current_claim_errors(path, edited, self.n))

    def test_require_one_current_visible_block(self):
        for path in self.surfaces:
            text = (public.ROOT / path).read_text()
            for bad in ("", self.block + "\n" + self.block, "## Past release\n" + self.block,
                        "<!--\n" + self.block + "\n-->", "```\n" + self.block + "\n```",
                        self.block.replace("promoted core claims", "decisions"),
                        self.block.replace("0 promoted", "1 promoted"),
                        self.block.replace("`argument`", "`supported`"),
                        self.block.replace(f"/{self.n} at", f"/{self.n + 1} at"),
                        self.block.replace(f"{self.n} chapter-core", f"{self.n + 1} chapter-core")):
                with self.subTest(path=path, bad=bad):
                    self.assertNotEqual(bad, self.block)
                    self.assertTrue(public.current_claim_errors(path, text.replace(self.block, bad), self.n))

    def test_support_comes_from_distribution(self):
        changed = copy.deepcopy(self.status)
        states = changed["claim_state_distribution"]["support_states"]
        states["argument"] -= 1
        states["other"] = 1
        block = public.public_status_summary_block(changed)
        self.assertIn(f"{self.n - 1}/{self.n} at `argument`", block)
        path = self.surfaces[0]
        text = (public.ROOT / path).read_text().replace(self.block, block)
        self.assertTrue(public.current_claim_errors(path, text, self.n))
        self.assertEqual([], public.current_claim_errors(path, text, self.n, self.n - 1))

    def test_contract_requires_live_support_in_deployment_section(self):
        path = "docs/public_status_contract.md"
        text = (public.ROOT / path).read_text()
        self.assertEqual([], public.current_claim_errors(path, text, self.n))
        figure = f"{self.n}/{self.n} chapter-core claims at `argument`"
        self.assertIn(figure, text)
        moved = text.replace(figure, "missing") + "\n## Older release\n" + figure
        self.assertTrue(public.current_claim_errors(path, moved, self.n))

    def test_review_a_caveat_but_stop_on_duplicated_paragraph(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(repetition, "ROOT", Path(folder)):
            chapters = Path(folder) / "chapters"
            chapters.mkdir()
            paragraph = ("## Minimum Viable Implementation\n\n"
                         "A local replay does not prove an independent reader can reproduce the "
                         "same finding from the published inputs alone.\n")
            (chapters / "one.qmd").write_text(paragraph)
            with redirect_stdout(StringIO()) as log:
                repetition.main()
            self.assertIn("Editorial review", log.getvalue())
            self.assertIn("does not prove", log.getvalue())
            (chapters / "two.qmd").write_text(paragraph)
            with redirect_stdout(StringIO()) as log, self.assertRaises(SystemExit) as failure:
                repetition.main()
            self.assertEqual(1, failure.exception.code)
            self.assertIn("Repeated long prose paragraphs found: 1", log.getvalue())


class AcceptedClaimInputs(unittest.TestCase):
    """Exercise public status with disposable copies of already decided records."""

    @classmethod
    def setUpClass(cls):
        registry = public.identities.load(public.identities.REGISTRY)
        cls.atoms = public.identities.canonical_atoms(registry)
        cls.circle = next(row for row in registry["atoms"] if row["atom_id"] == public.ledger.CIRCLE_ID)
        cls.status = public.build_status()

    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        actual = public.ROOT / "evidence_transitions"
        shutil.copytree(actual, self.root / actual.name)
        graph = public.identities
        self.enterContext(patch.object(graph, "ROOT", self.root))
        self.enterContext(patch.object(graph, "canonical_atoms", return_value=self.atoms))
        self.enterContext(patch.object(graph, "REGISTRY", self.root / graph.REGISTRY.relative_to(public.ROOT)))
        # The graph mock supplies the identity inventory. Public status
        # also reads the full review fields for this one scoped decision.
        graph.REGISTRY.parent.mkdir(parents=True, exist_ok=True)
        graph.REGISTRY.write_text(json.dumps({"atoms": [self.circle]}))
        self.enterContext(patch.object(graph, "ADDENDA",
                                       [self.root / p.relative_to(public.ROOT) for p in graph.ADDENDA]))
        self.enterContext(patch.object(public, "TRANSITION_DIRS",
                                      tuple(self.root / p.relative_to(public.ROOT) for p in public.TRANSITION_DIRS)))
        self.path = self.root / "graph.json"
        shutil.copyfile(public.CLAIM_IDENTITY_GRAPH, self.path)
        self.enterContext(patch.object(public, "CLAIM_IDENTITY_GRAPH", self.path))
        self.graph = public.load_json(self.path)
        self.record = next(row for row in self.graph["records"] if row["primary_relation"] == "proxy_for")
        self.measured = next(public.TRANSITION_DIRS[0].glob("*.json"))

    def test_saved_check_cannot_become_a_rebuild(self):
        row = copy.deepcopy(self.circle)
        row["reproduction"]["environment_lock"] = "Fresh external Circle compilation"
        public.identities.REGISTRY.write_text(json.dumps({"atoms": [row]}))
        with self.assertRaisesRegex(ValueError, "saved-result"):
            public.verified_identity()

    def test_circle_scope_rejects_a_parent_and_stale_dossier(self):
        owner = public.ledger
        decision = owner.EXPECTED[owner.CIRCLE_ID]["transition"]
        record = json.loads((self.root / decision).read_bytes())
        with self.assertRaisesRegex(ValueError, "subordinate"):
            owner.check_circle_reproduction(self.circle, dict(record, claim_id=owner.CIRCLE_OWNER + ".core"))
        inputs = list(owner.CIRCLE_SCOPE_INPUTS)
        old = self.root / "dossier.md"
        old.write_text(inputs[1].read_text().replace("checks a saved result", "builds Circle"))
        inputs[1] = old
        with self.assertRaisesRegex(ValueError, "stale Circle"):
            owner.check_circle_reproduction(self.circle, record, tuple(inputs))

    def test_both_denominators_survive_the_same_snapshot(self):
        public.check_supplied_identity(self.status)
        identity, digest, counts = public.verified_identity()
        self.assertEqual((115, (14, 40)), (identity["resolved_transition_count"], counts))
        self.assertEqual(self.status["digests"]["claim_identity_graph_sha256"], digest)

    def test_stale_graph_with_unchanged_totals_stops_the_compiler(self):
        for key, value in (("canonical_parent_id", "unrelated"),
                           ("parent_support_state_effect", "promote"),
                           ("identity_scope", {**self.record["identity_scope"], "maximum_inference": "unlimited"})):
            with self.subTest(key=key), patch.dict(self.record, {key: value}):
                self.path.write_text(json.dumps(self.graph))
                with self.assertRaisesRegex(ValueError, "graph disagrees"):
                    public.build_status()

    def test_unknown_claim_and_latest_decision_drift(self):
        for path, field in ((self.measured, "claim_id"),
                            (self.root / self.record["transition_path"], "scope_boundary")):
            with self.subTest(field=field):
                old = path.read_bytes()
                changed = json.loads(old)
                changed[field] += " changed"
                path.write_text(json.dumps(changed))
                with self.assertRaisesRegex(ValueError, "adjudication drift|graph disagrees"):
                    public.verified_identity()
                path.write_bytes(old)

    def test_rebuilt_identity_cannot_rescue_a_failed_promotion(self):
        decision = public.load_json(self.measured)
        self.assertEqual(decision["transition_effect"], "upward")
        for field, value in (("verification_result", "fail"),
                             ("acceptance_blockers", ["unresolved objection"]),
                             ("negative_results", []), ("artifact_refs", [])):
            with self.subTest(field=field):
                self.measured.write_text(json.dumps({**decision, field: value}))
                self.path.write_text(json.dumps(public.identities.build()))
                with self.assertRaisesRegex(ValueError, "transition|negative_results|artifact_refs"):
                    public.verified_identity()

    def test_duplicate_identity_even_outside_measured_directory(self):
        duplicate = self.root / "evidence_transitions/extra.json"
        data = public.load_json(self.measured)
        for key in ("transition_id", "claim_id"):
            duplicate.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "duplicate accepted " + key):
                public.verified_identity()
            data[key] += ".different"

    def test_one_sided_approval_and_duplicate_fields(self):
        data = public.load_json(self.measured)
        self.measured.write_text(json.dumps(dict(data, review_status="open")))
        with self.assertRaisesRegex(ValueError, "conflicting review states"):
            public.verified_identity()
        self.measured.write_text('{"review_status":"open",' + json.dumps(data)[1:])
        with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
            public.verified_identity()

    def test_supplied_record_does_not_override_source(self):
        for area, field, value in (
                ("claim_identity", "proxy_relation_count", 28),
                ("digests", "claim_identity_graph_sha256", "0" * 64),
                ("transition_counts", "accepted_blocks_promotion_decisions", 41),
                ("transition_counts", "accepted_non_core_upward_transitions", 15)):
            with self.subTest(field=field), patch.dict(self.status[area], {field: value}):
                with self.assertRaisesRegex(ValueError, "supplied status"):
                    public.check_supplied_identity(self.status)


class ClaimProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.registry = json.loads((cls.root / "validation/registry.json").read_text())
        cls.packets = json.loads((cls.root / "evidence_quality/claim_atom_reviews.json").read_text())["review_files"]

    def test_all_registry_commands_require_usable_input_selectors(self):
        from validate_validation_registry import execution_errors
        self.assertEqual([], execution_errors(self.registry))
        for invalid in (None, [], "file", ["."], ["/absolute"], ["../other"], ["." + "/file"], [False]):
            registry = copy.deepcopy(self.registry)
            row = next(u for u in registry["units"] if u["script"] == "validate_chapter_handoffs.py")
            row["input_artifacts"] = invalid
            for state in ("reviewed", "unreviewed"):
                row["execution"]["review_state"] = state
                with self.subTest(inputs=invalid, state=state):
                    self.assertTrue(any(row["id"] in error and "input selector" in error
                                        for error in execution_errors(registry)))

    def test_new_inputs_select_consumers_without_an_existing_file(self):
        for path, script in (
            ("sources/source_notes/new.md", "validate_source_notes.py"),
            ("evidence_transitions/new/decision.json", "validate_v1_x_core_claim_dispositions.py"),
            ("lean/AsiStackProofs/Example.lean", "validate_proof_semantic_depth_overlay.py"),
            ("experiments/theseus_public_task_bundle_import/fixtures/invalid/new.invalid.json",
             "validate_theseus_public_task_bundle_import.py"),
            ("external_reviews/new/next.json", "validate_external_review_intake.py"),
            ("schemas/next.schema.json", "validate_protocol_examples.py"),
            ("release_records/next.json", "validate_v1_release_gate_audit.py"),
            ("tests/fixtures/protocol_records/next.valid.json", "validate_protocol_examples.py"),
            ("experiments/claim_ledger_revision/fixtures/next.json", "validate_claim_ledger_revision.py"),
            ("chapters/new.qmd", "validate_chapter_handoffs.py"),
            ("scripts/repository_custody.py", "validate_residual_ledger_trace.py"),
            ("experiments/circle_public_replay/fixtures/invalid/new.invalid.json", "validate_circle_public_replay.py"),
            ("experiments/runtime_adapter_permissions/fixtures/new.json", "validate_runtime_adapter_permissions.py"),
            ("experiments/metric_provenance/fixtures/invalid_next.json", "validate_metric_provenance.py"),
            ("evidence_transitions/next/result.json", "validate_evidence_transitions.py"),
            ("evidence_transitions/next/result.json", "validate_reference_trace_replay.py"),
            ("scripts/run_resource_live_probe.py", "validate_resource_flagship_lane.py"),
            ("editions/reader_manuscript/v1_0/key_figure_pdf_layout_manifest.json",
             "validate_reader_key_figure_pdf_layout.py"),
            ("assets/research-studies.qmd", "validate_reader_audio_script_probe_manifest.py"),
            ("chapters/new.qmd", "validate_reader_audio_script_reading_flow.py"),
            ("scripts/run_theseus_support_replay_probe.py", "validate_theseus_fast_support_lane.py"),
            ("lean/AsiStackProofs/IntentContracts.lean", "validate_intent_resolution_refinement.py"),
            ("experiments/p4_update_unlearning/checkpoints/next/example.pt",
             "validate_p4_m7_update_unlearning.py"),
            ("sources/source_notes/next.md", "validate_stack_layer_traceability.py"),
            ("lean/AsiStackProofs/ContextTransactionRefinement.lean", "validate_context_transaction_memory_store.py"),
            ("scripts/schema_validation.py", "validate_context_restart_recovery.py"),
            ("scripts/validate_protocol_examples.py", "validate_tribunal_review.py"),
            ("experiments/hive_admission/fixtures/new.json", "validate_hive_admission.py"),
            ("sources/source_notes/ext_new.md", "validate_chapter_external_grounding_status.py"),
            ("papers/reflexive_router_whitepaper.qmd", "validate_reflexive_dispatch_trace.py"),
            ("evidence_transitions/post_v2_3/new.json", "validate_circle_strided_fanout_receipt_slice.py"),
        ):
            with self.subTest(path=path):
                checks = plan(self.registry, [path], self.root)["checks"]
                row, = [check for check in checks if check["script"] == script]
                self.assertIn(path, row["affected_inputs"])
                self.assertEqual("reviewed", row["execution_contract"]["review_state"])

    def test_projection_cannot_lose_its_last_pull_request_check(self):
        import validate_validation_registry as gate
        changed = copy.deepcopy(self.registry)
        units = {u["id"]: u for u in changed["units"]}
        for owner in changed["current_projections"]:
            self.assertIn("pr", {units[c]["execution_tier"] for c in owner["checks"]}, owner["id"])
        units["sync_scaffold:current-check"]["input_artifacts"].remove("_quarto.yml")
        self.assertIn("scaffold: pull request checks omit _quarto.yml", gate.semantic_errors(changed))
        units["validate_proof_depth:003"]["execution_tier"] = "deep"
        self.assertIn("proof-axioms: current projection needs a pull request check",
                      gate.semantic_errors(changed))

    def test_saved_proof_comparison_rejects_source_and_report_drift_without_compiling(self):
        import validate_proof_artifact_audit as audit
        with patch.object(audit.axiom_audit, "build", side_effect=AssertionError), \
             patch.object(audit, "compile_envelope", side_effect=AssertionError):
            audit.check_saved_projection()
            with patch.object(audit.axiom_audit, "identity", return_value={"changed": "input"}):
                with self.assertRaisesRegex(ValueError, "bindings are stale"):
                    audit.check_saved_projection()
            with tempfile.TemporaryDirectory() as temporary:
                report = Path(temporary).resolve() / "audit.md"
                report.write_bytes(audit.REPORT.read_bytes() + b" ")
                with patch.object(audit, "REPORT", report), self.assertRaisesRegex(ValueError, "report is stale"):
                    audit.check_saved_projection()
                self.assertTrue(report.read_bytes().endswith(b" "))

    def test_deep_proof_check_still_queries_the_compiler_and_compiles_envelope(self):
        import validate_proof_artifact_audit as audit
        saved = json.loads(audit.axiom_audit.OUTPUT.read_bytes())
        with patch.object(audit.axiom_audit, "build", return_value=saved) as query, \
             patch.object(audit, "compile_envelope") as compile_envelope:
            report, errors = audit.build_report()
            self.assertEqual(errors, [])
            self.assertEqual(report, audit.REPORT.read_text())
            query.assert_called_once_with()
            compile_envelope.assert_called_once()

    def test_proof_plan_covers_the_actual_compiler_inputs_and_report_sources(self):
        import build_proof_axiom_audit as axioms
        from validation_projection_plan import matches
        rows = {row["id"]: row for row in self.registry["current_projections"]}
        for source in axioms.input_paths():
            self.assertTrue(any(matches(source, selector) for selector in rows["proof-axioms"]["inputs"]), source)
        for path, expected in [
            ("scripts/admission_guard.py", {"proof-axioms", "proof-artifact-audit"}),
            ("proofs/proof_rationalization_registry.json", {"proof-artifact-audit"}),
        ]:
            result = plan(self.registry, [path], self.root)
            owners = {row["id"] for row in result["projections"]}
            self.assertEqual(owners & {"proof-axioms", "proof-artifact-audit"}, expected)
            self.assertIn("validate_proof_artifact_audit.py", {row["script"] for row in result["checks"]})

    def test_browser_only_edits_do_not_invalidate_compiler_inputs(self):
        result = plan(self.registry, ["scripts/book_rehearsal.py"], self.root)
        self.assertNotIn("proof-axioms", {row["id"] for row in result["projections"]})
        checks = {row["script"] for row in result["checks"]}
        self.assertNotIn("validate_proof_artifact_audit.py", checks)
        self.assertIn("validate_product_projections.py", checks)

    def test_audit_consumers_follow_explicit_bindings_and_history_requirements(self):
        from run_validation_registry import diagnostic_plan
        units = self.registry["units"]
        checks = {u["script"]: u for u in units}
        overlay = "validate_proof_semantic_depth_overlay.py"
        ledger = "validate_proof_semantic_rationalization_ledger.py"
        fixture = "experiments/plan_execution_contracts/fixtures/valid_dispatchable_linear_plan.json"
        selected = plan(self.registry, [fixture], self.root)["checks"]
        for name in (overlay, ledger, "validate_command_semantic_refinement.py"):
            self.assertIn(name, {row["script"] for row in selected if fixture in row["affected_inputs"]})
        missing = diagnostic_plan(self.registry, units, {"tool:git": "unavailable"})["excluded"]
        self.assertEqual(missing[checks[ledger]["id"]]["missing"], ["tool:git"])
        self.assertNotIn(checks[overlay]["id"], missing)

    def test_runtime_requirements_distinguish_schema_and_history(self):
        from run_validation_registry import diagnostic_plan, select_units
        units = select_units(self.registry, "release", [])
        ids = {u["script"]: u["id"] for u in units if not u["args"]}
        excluded = diagnostic_plan(self.registry, units, {"module:referencing": "absent"})["excluded"]
        for script in ("validate_protocol_examples.py", "validate_external_review_intake.py",
                       "validate_evidence_cells.py", "validate_context_transaction_sequence_bridge.py",
                       "validate_narrative_running_example.py"):
            self.assertEqual(["module:referencing"], excluded[ids[script]]["missing"])
        trace = ids["validate_residual_ledger_trace.py"]
        unavailable = {"module:bs4": "absent"}
        self.assertNotIn(trace, diagnostic_plan(self.registry, units, unavailable)["excluded"])
        self.assertEqual(["tool:git"], diagnostic_plan(self.registry, units, {"tool:git": "absent"})["excluded"][trace]["missing"])
        self.assertNotIn(ids["validate_chapter_review_burndown.py"], diagnostic_plan(self.registry, units, unavailable)["excluded"])
        self.assertIn(ids["validate_human_reading_paths.py"], excluded)
        self.assertIn(ids["validate_plan_execution_contracts.py"], excluded)
        # These consumers have no direct schema dependency. They still
        # require the structural gate to pass before they can run.
        for key in (trace, ids["validate_chapter_review_burndown.py"], ids["validate_circle_kv_cache_receipt_slice.py"]):
            self.assertEqual({"reason": "dependency_blocked", "blocked_by": ["base-gate"]}, excluded[key])
            self.assertNotIn(key, diagnostic_plan(self.registry, units, {})["excluded"])
        missing = diagnostic_plan(self.registry, units, {"module:PIL": "absent"})["excluded"]
        self.assertEqual(["module:PIL"], missing[ids["validate_x_article_synopsis.py"]]["missing"])

    def test_reader_outputs_match_builder_and_survive_panel_deletion(self):
        import build_human_reader_current as reader
        expected = {path.relative_to(self.root).as_posix() for path in reader.build()[1]}
        panel = "editions/reader_manuscript/current/generated/unit-14-status.qmd"
        original = Path.is_file
        with patch.object(Path, "is_file", lambda p: p != self.root / panel and original(p)):
            result = plan(self.registry, [panel], self.root)
        owners = {p["id"]: p for p in result["projections"]}
        self.assertEqual(expected, set(owners["human-reader-current"]["expanded_outputs"]))
        self.assertEqual([panel], owners["human-reader-current"]["changed_outputs"])
        self.assertIn("public-products", owners)
        for name in ("unit-97-status.qmd", "notes.qmd"):
            extra = panel.replace("unit-14-status.qmd", name)
            self.assertFalse(plan(self.registry, [extra], self.root)["projections"])

    def test_lesson_targets_and_search_navigation(self):
        import validate_human_reader_current as reader

        lesson = "editions/reader_manuscript/current/first-lesson.qmd"
        nav = "editions/reader_manuscript/current/generated/search-navigation.html"
        for change in (lesson, nav):
            result = plan(self.registry, [change], self.root)
            self.assertIn("human-reader-current", {p["id"] for p in result["projections"]})
            self.assertIn("validate_human_reader_current.py", {row["script"] for row in result["checks"]})
        text = (self.root / lesson).read_text()
        self.assertFalse(reader.first_lesson_errors(text))
        for target in ("first-sitting", "teacher-scale", "release-placement",
                       "wide-citation-search", "local-serving-depth"):
            broken = text.replace("{#" + target + "}", "{#missing}")
            self.assertTrue(reader.first_lesson_errors(broken))
            self.assertTrue(reader.first_lesson_errors(text + "\n## Extra {#" + target + "}\n"))

    def test_shared_text_refresh_selects_all_source_and_status_checks(self):
        helper = "scripts/source_refresh.py"
        self.assertIn(helper, self.registry["required_artifacts"])
        affected = plan(self.registry, [helper], self.root)
        self.assertTrue({"scaffold", "source-evidence-audit", "human-view-ledger", "v1-current-status"}
                        <= {row["id"] for row in affected["projections"]})
        ledgers = ("non_infrastructure_measured_slice", "project_theseus_static_import", "release_surface",
                   "live_human_view", "test_harness", "compact_gvr")
        selected = {row["script"] for row in affected["checks"]}
        for script in ["sync_scaffold.py", "validate_v1_status_snapshot.py", "validate_source_evidence_audit.py",
                       "validate_dynamic_spine.py", *(f"validate_{name}_status_ledger.py" for name in ledgers)]:
            self.assertIn(script, selected)

    def test_paper_dependencies_include_downloads_search_and_study_links(self):
        for path in ("papers/source/answerability_atlas_synthesis.pdf",
                     "papers/source/answerability_atlas_synthesis_claim_evidence.json",
                     "products/research_studies.json", "scripts/search_navigation.py",
                     "assets/search-labels.html", "papers/search-navigation.html"):
            with self.subTest(changed=path):
                result = plan(self.registry, [path], self.root)
                owner = next(p for p in result["projections"] if p["id"] == "paper-library")
                self.assertIn("papers/search-navigation.html", owner["expanded_outputs"])
                self.assertIn("sync_paper_library.py", {row["script"] for row in result["checks"]})

    def test_generated_excerpts_have_their_own_rebuild_and_consumer(self):
        import research_studies as studies

        outputs = {p.as_posix() for p in (studies.HOME_EXCERPT, studies.READER_EXCERPT)}
        for changed in [*sorted(outputs), studies.RECORDS.as_posix()]:
            plan_ = plan(self.registry, [changed], self.root)
            owners = {r["id"]: r for r in plan_["projections"]}
            self.assertEqual(outputs, set(owners["study-excerpts"]["expanded_outputs"]))
            self.assertIn("study-excerpts", owners["public-products"]["affected_upstream_owners"])
            self.assertIn("validate_product_projections.py", {row["script"] for row in plan_["checks"]})
            self.assertNotIn("claim-census", owners)
            self.assertNotIn("human-reader-current", owners)

    def test_reader_and_claim_status_counters_are_review_fields_only(self):
        changed = ["docs/human_reader_26_unit_outline.md", self.packets[0]]
        result = plan(self.registry, changed, self.root)
        owners = {p["id"]: p for p in result["projections"]}
        self.assertIn("editorial-preview", owners)
        self.assertNotIn("--initialize-metadata", owners["editorial-preview"]["rebuild"])
        for name, key in (("human-reader-current", "editorial_product_migration.human_reader_visible_word_count"),
                          ("claim-census", "p1_claim_atom_program.prose_candidate_count")):
            reviews = owners[name]["review_fields"]
            path, = reviews
            self.assertIn(key, reviews[path])
            data = json.loads((self.root / path).read_text())
            for field in reviews[path]:
                group, leaf = field.split(".")
                self.assertIn(leaf, data[group])
            for owner in owners.values():
                self.assertNotIn(path, owner["expanded_outputs"])
            bad = copy.deepcopy(self.registry)
            next(r for r in bad["current_projections"] if r["id"] == name)["outputs"].append(path)
            self.assertTrue(graph_errors(bad))

    def study_workspace(self):
        import research_studies as studies

        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        manifest = json.loads((self.root / studies.RECORDS).read_bytes())
        files = {studies.RECORDS, studies.HOME_EXCERPT, studies.READER_EXCERPT,
                 *studies.VERIFIER_PACKAGE.values()}
        for run in manifest["runs"]:
            files.update(Path(name) for name in (run["result"], run["protocol"], *run["inputs"]))
        files.update(Path(row["artifact"]) for row in manifest["independent_reports"])
        for name in files:
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.root / name, root / name)
        self.enterContext(patch.object(studies, "ROOT", root))
        return studies, root / studies.HOME_EXCERPT, root / studies.READER_EXCERPT

    def test_study_excerpt_repair_changes_only_the_stale_copy(self):
        studies, home, reader = self.study_workspace()
        source = self.root / studies.HOME_EXCERPT
        expected = reader.read_bytes()
        reader.write_text("stale\n")
        before = home.stat().st_mtime_ns
        with patch.object(sys, "argv", [studies.__file__]), redirect_stdout(StringIO()):
            with self.assertRaisesRegex(SystemExit, "excerpt is stale"):
                studies.main()
            with patch.object(sys, "argv", [studies.__file__, "--write"]):
                studies.main()
            studies.main()
        self.assertEqual(reader.read_bytes(), expected)
        self.assertEqual(home.read_bytes(), source.read_bytes())
        self.assertEqual(home.stat().st_mtime_ns, before)

    def test_studies_and_package_recover_together_on_interrupt(self):
        import build_tested_site_bundle as bundle

        studies, home, reader = self.study_workspace()
        package = studies.ROOT / "replay.zip"
        home.write_text("prior home")
        reader.write_text("prior reader")
        exchange = bundle.exchange_directories

        def interrupt(source, target):
            if target == reader:
                self.assertTrue(package.is_file())
                raise KeyboardInterrupt
            exchange(source, target)

        with patch.object(bundle, "exchange_directories", interrupt), self.assertRaises(KeyboardInterrupt):
            studies.synchronize(write=True, package=package, history=False)
        self.assertEqual(home.read_text(), "prior home")
        self.assertEqual(reader.read_text(), "prior reader")
        self.assertFalse(package.exists())
        self.assertFalse((studies.ROOT / "build/.study-excerpts-incomplete").exists())
        studies.synchronize(write=True, package=package, history=False)
        studies.check_archive(package.read_bytes())
        before = [path.stat().st_ino for path in (home, reader, package)]
        studies.synchronize(write=True, package=package, history=False)
        self.assertEqual(before, [path.stat().st_ino for path in (home, reader, package)])

    def test_studies_reject_unrelated_archives_and_input_drift(self):
        import build_tested_site_bundle as bundle

        studies, home, reader = self.study_workspace()
        with self.assertRaisesRegex(ValueError, "separate"):
            studies.synchronize(write=True, package=home, history=False)
        package = studies.ROOT / "replay.zip"
        package.write_bytes(b"keep")
        with self.assertRaises(studies.BadZipFile):
            studies.synchronize(write=True, package=package, history=False)
        self.assertEqual(package.read_bytes(), b"keep")
        package.unlink()
        with patch("projection_files.os.replace", side_effect=OSError("failed")), self.assertRaises(OSError):
            studies.synchronize(write=False, package=package, history=False)
        self.assertFalse(package.exists())
        self.assertFalse(list(package.parent.glob(".replay.zip.*")))
        home.write_text("prior")
        original = bundle.sync_stage

        def edit(stage):
            original(stage)
            (studies.ROOT / studies.RECORDS).write_text("changed")

        with patch.object(bundle, "sync_stage", edit), self.assertRaisesRegex(ValueError, "input changed"):
            studies.synchronize(write=True, package=None, history=False)
        self.assertEqual(home.read_text(), "prior")
        self.assertEqual(reader.read_bytes(), (self.root / studies.READER_EXCERPT).read_bytes())

    def test_stale_editorial_preview_repair_has_no_metadata_initialization(self):
        import build_editorial_migration_preview as editorial
        import validate_editorial_migration  # noqa: F401 - Bind the validator to the real composition sources.

        expected = editorial.PREVIEW.read_bytes()
        with tempfile.TemporaryDirectory() as temp, patch.object(editorial, "ROOT", Path(temp).resolve()), \
             patch.object(editorial, "PREVIEW", Path(temp).resolve() / "preview.json"), \
             patch.object(editorial, "initialize_metadata", side_effect=AssertionError("rewrote source")), \
             patch.object(sys, "argv", [editorial.__file__]), redirect_stdout(StringIO()):
            damaged = json.loads(expected)
            damaged["reference_owner_count"] -= 1
            editorial.PREVIEW.write_text(json.dumps(damaged))
            with self.assertRaisesRegex(SystemExit, "preview is stale"):
                editorial.main()
            with patch.object(sys, "argv", [editorial.__file__, "--write"]):
                editorial.main()
                with patch.object(Path, "write_text", side_effect=AssertionError("rewrote current preview")):
                    editorial.main()
            self.assertEqual(editorial.PREVIEW.read_bytes(), expected)
            editorial.main()

    def test_editorial_initialization_preserves_reviewed_states_and_refuses_conflicts(self):
        import build_editorial_migration_preview as editorial
        import validate_editorial_migration as validator

        expected = editorial.STRUCTURE.read_bytes()
        preview = editorial.PREVIEW.read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            structure, target = root / "structure.json", root / "preview.json"
            structure.write_bytes(expected)
            target.write_bytes(preview)
            with patch.multiple(editorial, ROOT=root, STRUCTURE=structure, PREVIEW=target):
                def identities():
                    return [(p.stat().st_ino, p.stat().st_mtime_ns) for p in (structure, target)]
                before = identities()
                editorial.synchronize(initialize=True)
                self.assertEqual(before, identities())
                self.assertEqual(expected, structure.read_bytes())
                self.assertEqual(preview, target.read_bytes())
                broken = json.loads(expected)
                reviewed = next(row for row in editorial.chapters(broken)
                                if row["id"] in validator.COMPOSED_PARENT_IDS)
                reviewed["publication"]["editorial_state"] = "unreviewed"
                prior = json.dumps(broken).encode()
                structure.write_bytes(prior)
                for initialize in (True, False):
                    with self.assertRaisesRegex(ValueError, "composition state drift"):
                        editorial.synchronize(initialize=initialize)
                    self.assertEqual(prior, structure.read_bytes())
                    self.assertEqual(preview, target.read_bytes())

    def test_editorial_structure_installs_last_and_recovers_both_files(self):
        import build_editorial_migration_preview as editorial
        import validate_editorial_migration as validator
        import build_tested_site_bundle as bundle

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            structure, target = root / "structure.json", root / "preview.json"
            data = json.loads(editorial.STRUCTURE.read_bytes())
            chapter = editorial.chapters(data)[0]
            unit = chapter.pop("human_reader_unit_id")
            prior = json.dumps(data).encode()
            structure.write_bytes(prior)
            target.write_text("old")
            exchange = bundle.exchange_directories

            def interrupt(candidate, destination):
                if destination == structure:
                    self.assertNotEqual(b"old", target.read_bytes())
                    raise KeyboardInterrupt
                exchange(candidate, destination)

            with patch.multiple(editorial, ROOT=root, STRUCTURE=structure, PREVIEW=target):
                with patch.object(bundle, "exchange_directories", side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
                    editorial.synchronize(initialize=True)
                self.assertEqual(prior, structure.read_bytes())
                self.assertEqual(b"old", target.read_bytes())
                result = editorial.synchronize(initialize=True)
                self.assertEqual(result["book_structure_sha256"], editorial.digest(structure))
                repaired = json.loads(structure.read_bytes())
                self.assertEqual(unit, editorial.chapters(repaired)[0]["human_reader_unit_id"])
                self.assertFalse(validator.validate(repaired, editorial.load(editorial.STATUS), result,
                                                    source=structure.read_bytes()))

    def test_editorial_registration_repairs_only_its_own_contract(self):
        import register_editorial_migration_validator as register
        import validate_editorial_migration as validator

        expected = register.REGISTRY.read_bytes()
        data = json.loads(expected)
        unit = next(row for row in data["units"] if row["script"] == register.SCRIPT)
        owner = next(row for row in data["current_projections"] if row["id"] == "editorial-preview")
        self.assertTrue(all(path in owner["inputs"] for path, _ in validator.COMPOSITION_SURFACES.values()))
        unit["output_assertions"] = ["stale owner counts"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            output = root / "registry.json"
            output.write_text(json.dumps(data))
            with patch.multiple(register, ROOT=root, REGISTRY=output), redirect_stdout(StringIO()):
                register.main()
                self.assertEqual(expected, output.read_bytes())
                before = output.stat().st_mtime_ns
                register.main()
                self.assertEqual(before, output.stat().st_mtime_ns)
                data["units"][0]["script"] = "missing-check.py"
                bad = json.dumps(data).encode()
                output.write_bytes(bad)
                with self.assertRaisesRegex(ValueError, "registration refused"):
                    register.main()
                self.assertEqual(bad, output.read_bytes())

    def test_indexed_review_selects_owned_dossiers_and_downstream_checks(self):
        result = plan(self.registry, self.packets, self.root)
        owners = {row["id"]: row for row in result["projections"]}
        census = owners["claim-census"]
        self.assertEqual("review_required", census["mode"])
        self.assertEqual(sorted(self.packets), census["changed_inputs"])
        expected = {f"evidence_quality/claim_dossiers/{json.loads((self.root / p).read_text())['chapter_id']}.md"
                    for p in self.packets}
        self.assertEqual(expected, {p for p in census["expanded_outputs"] if p.startswith("evidence_quality/claim_dossiers/")})
        self.assertIn("claim-census", owners["chapter-substance"]["affected_upstream_owners"])
        self.assertIn("human-reader-current", owners)
        self.assertIn("validate_claim_atom_registry:315", {row["id"] for row in result["checks"]})

    def test_byline_change_selects_the_credit_check(self):
        selection = plan(self.registry, ["sources/bibliographic_metadata.json"], self.root)
        self.assertIn("validate_source_appendices:064", {row["id"] for row in selection["checks"]})

    def test_public_products_follow_actual_inputs_including_absent_optional_routes(self):
        from build_product_projections import ProductInputs

        paths = sorted(path.relative_to(self.root).as_posix() for path in ProductInputs(None).data)
        result = plan(self.registry, paths, self.root)
        product = next(row for row in result["projections"] if row["id"] == "public-products")
        self.assertFalse(set(paths) - set(product["changed_inputs"]))
        self.assertEqual("ignored_output", product["mode"])

    def test_bibliography_and_replay_edits_select_the_product_check_directly(self):
        for path in ("sources/bibliographic_metadata.json", "scripts/research_bibliographies.py",
                     "products/worked_source_locators.json", "experiments/researcher_search_transfer/results.json",
                     "lean/AsiStackProofs/Efficiency.lean", "scripts/compare_fresh_effect_workflows.py"):
            with self.subTest(path=path):
                result = plan(self.registry, [path], self.root)
                product = next(row for row in result["projections"] if row["id"] == "public-products")
                self.assertIn(path, product["changed_inputs"])
                check = next(row for row in result["checks"] if row["script"] == "validate_product_projections.py")
                self.assertTrue(check["named_projection_consumer"])

    def test_projected_study_inputs_follow_addition_and_removal_without_replay(self):
        from unittest.mock import patch
        import research_studies as studies

        path = "experiments/fixture/never-executed.json"
        manifest = self.root / studies.RECORDS
        original = Path.read_bytes
        data = json.loads(original(manifest))
        inputs = data["runs"][0]["inputs"]
        for include in (False, True, False):
            if include:
                inputs.append(path)
            elif path in inputs:
                inputs.remove(path)
            with patch.object(Path, "read_bytes", lambda p: json.dumps(data).encode() if p == manifest else original(p)):
                owners = {row["id"] for row in plan(self.registry, [path], self.root)["projections"]}
            self.assertEqual(include, "public-products" in owners)
            self.assertFalse((self.root / path).exists())

    def test_source_and_prose_edits_include_their_readers_and_preserve_order(self):
        source = "sources/source_notes/ext_pluralistic_moral_gap_2026.md"
        prose = "chapters/compact-generative-systems-and-residual-honesty.qmd"
        before = copy.deepcopy(self.registry)
        for changed in ([source], [prose], [source, prose, self.packets[0]]):
            with self.subTest(changed=changed):
                result = plan(self.registry, changed, self.root)
                owners = [r["id"] for r in result["projections"]]
                checks = {r["id"]: r for r in result["checks"]}
                for owner in ("human-view-ledger", "source-evidence-audit"):
                    self.assertLess(owners.index("scaffold"), owners.index(owner))
                    self.assertLess(owners.index(owner), owners.index("v1-current-status"))
                for name in ("validate_source_evidence_audit:086", "validate_source_appendices:064",
                             "validate_live_human_view_status_ledger:070", "validate_human_reading_paths:023",
                             "validate_reading_mode_toggle:022", "validate_non_core_evidence_ledger:088"):
                    self.assertEqual("reviewed", checks[name]["execution_contract"]["review_state"])
                    self.assertEqual("none", checks[name]["execution_contract"]["network"])
                if prose in changed:
                    self.assertIn("prose-review", owners)
                    self.assertIn("claim-census", owners)
                else:
                    self.assertNotIn("claim-census", owners)
                self.assertEqual(len(checks), len(result["checks"]))
                self.assertEqual(before, self.registry)

    def test_new_external_note_updates_placement_before_grounding(self):
        result = plan(self.registry, ["sources/source_notes/ext_new.md"], self.root)
        owners = [row["id"] for row in result["projections"]]
        self.assertLess(owners.index("external-positioning"), owners.index("chapter-grounding"))

    def test_production_review_follows_even_unmapped_assignments(self):
        identity = "manim-production-identities"
        check = "validate_manim_v2_production_ledger.py:444"
        note = "sources/source_notes/ext_study.md"
        owners = {p["id"]: p for p in self.registry["current_projections"]}
        sources = [{"id": "first", "source_ids": ["ext_study"]},
                   {"id": "second", "source_ids": ["ext_study"]}]
        registry = dict(self.registry, current_projections=[
            owners["visual-identities"], owners[identity]])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for count in (2, 1, 0, 2):
                with self.subTest(count=count):
                    (root / "book_structure.json").write_text(json.dumps({
                        "parts": [{"chapters": sources[:count]}]}))
                    result = plan(registry, [note], root)
                    rows = {p["id"]: p for p in result["projections"]}
                    self.assertEqual({identity} if count else set(), set(rows))
                    self.assertEqual(bool(count), check in {c["id"] for c in result["checks"]})
                    if count:
                        self.assertEqual(1, rows[identity]["inputs"].count(note))
                        self.assertEqual([note], rows[identity]["changed_inputs"])
            self.assertFalse((root / "visual_edition").exists())

    def test_production_inputs_cover_source_catalog_and_render_dependencies(self):
        owner = next(p for p in projection_owners(self.registry, self.root)
                     if p["id"] == "manim-production-identities")
        self.assertEqual(owner["mode"], "review_required")
        self.assertEqual(owner["rebuild"][-1], "--preview")
        self.assertIn("build/visual_edition/generation-2/final/*.mp4", owner["inputs"])
        for path in ("sources/source_inventory.json", "skills/asi-stack-manim-videos/SKILL.md",
                     "visual_edition/visual_grammar.json", "visual_edition/toolchain.json",
                     "visual_edition/narration_toolchain.json", "visual_edition/lib/asi_visuals.py",
                     "visual_edition/tests/primitive_regression_scenes.py",
                     "visual_edition/tests/control_data/asi_visuals_v1.npz"):
            with self.subTest(path=path):
                self.assertTrue(any(matches(path, selector) for selector in owner["inputs"]))

    def test_single_review_and_generated_dossier_each_invalidate_census(self):
        packet = self.packets[0]
        chapter = json.loads((self.root / packet).read_text())["chapter_id"]
        for field, path in (("changed_inputs", packet), ("changed_outputs", f"evidence_quality/claim_dossiers/{chapter}.md")):
            with self.subTest(path=path):
                rows = plan(self.registry, [path], self.root)["projections"]
                self.assertEqual([path], next(row[field] for row in rows if row["id"] == "claim-census"))

    def test_unlisted_packet_and_supplemental_dossier_stay_outside_census(self):
        paths = ["evidence_quality/claim_reviews/unlisted.json",
                 "evidence_quality/claim_dossiers/replaceable-cognitive-substrates-beyond-transformer-monoculture.md"]
        rows = plan(self.registry, paths, self.root)["projections"]
        self.assertNotIn("claim-census", {row["id"] for row in rows})


class TreatmentSourceTests(unittest.TestCase):
    def setUp(self):
        revision = "a" * 40
        self.chapter = {"id": "case", "file": "chapters/case.qmd", "source_ids": ["one", "two"]}
        self.blobs = {
            "book_structure.json": self.manifest([self.chapter]),
            "chapters/case.qmd": b"Original",
            "sources/source_inventory.json": b'[{"id":"one"},{"id":"two"}]',
            "sources/source_notes/one.md": b"First",
            "sources/source_notes/two.md": b"Second",
        }

        def read(commit, path):
            self.assertEqual(revision, commit)
            return self.blobs.get(path)

        mock = patch.object(production, "git_blob", read)
        mock.start()
        self.addCleanup(mock.stop)
        self.entry = {
            "chapter_id": "case",
            "chapter_path": self.chapter["file"],
            "chapter_sha256": hashlib.sha256(b"Original").hexdigest(),
            "source_context_sha256": production.committed_source_context_digest(revision, self.chapter),
        }
        self.treatment = dict(self.entry, source_commit=revision)
        self.assertEqual([], self.errors())

    def manifest(self, chapters):
        return json.dumps({"parts": [{"chapters": chapters}]}).encode()

    def errors(self):
        return production.treatment_source_errors(self.entry, self.treatment)

    def test_withdrawn_treatment_requires_closed_gates_and_intact_original(self):
        self.entry["chapter_sha256"] = "1" * 64
        target = self.entry["target"] = {
            "gates": {"treatment": "revise", "accepted": "not_started"},
            "stage": "beat_planned", "youtube_state": "not_ready", "quarto_embed_state": "absent",
        }
        self.assertEqual([], self.errors())
        for update in ({"youtube_video_id": "x"}, {"stage": "accepted"},
                       {"quarto_embed_state": "published_current"}, {"youtube_state": "public_current"}):
            with patch.dict(target, update):
                self.assertTrue(self.errors())
        with patch.dict(target["gates"], {"accepted": "pass"}):
            self.assertTrue(self.errors())
        self.treatment["chapter_sha256"] = self.entry["chapter_sha256"]
        self.assertTrue(any("original" in error for error in self.errors()))

    def test_new_inputs_reopen_work_without_discrediting_history(self):
        self.entry["chapter_sha256"] = "1" * 64
        self.assertEqual(1, len(self.errors()))
        self.entry["source_context_sha256"] = "2" * 64
        errors = self.errors()
        self.assertEqual(2, len(errors))
        self.assertTrue(all("current" in message for message in errors))
        self.treatment.update(self.entry)
        errors = self.errors()
        self.assertEqual(2, len(errors))
        self.assertTrue(all("original" in message for message in errors))

    def test_committed_assignments_notes_and_inventory_are_independent_inputs(self):
        for path, replacement in [
            ("book_structure.json", self.manifest([dict(self.chapter, source_ids=["two", "one"])])),
            ("sources/source_inventory.json", b'[{"id":"one","version":2},{"id":"two"}]'),
            ("sources/source_notes/two.md", b"Edited"),
        ]:
            with self.subTest(path=path), patch.dict(self.blobs, {path: replacement}):
                errors = self.errors()
                self.assertEqual(1, len(errors))
                self.assertIn("original source context", errors[0])
        self.assertEqual([], self.errors())

    def test_unavailable_records_and_ambiguous_owners_never_pass(self):
        for path in self.blobs.copy():
            with self.subTest(path=path), patch.dict(self.blobs):
                del self.blobs[path]
                self.assertTrue(self.errors())
        for invalid in [b"bad", self.manifest([]), self.manifest([self.chapter, self.chapter])]:
            with self.subTest(manifest=invalid), patch.dict(self.blobs, {"book_structure.json": invalid}):
                self.assertTrue(self.errors())
        self.entry["chapter_path"] = "chapters/renamed.qmd"
        self.assertTrue(self.errors())


class ProjectionPlanTests(unittest.TestCase):
    def test_lab_routes_individually(self):
        root = Path(__file__).resolve().parents[1]
        registry = json.loads((root / "validation/registry.json").read_bytes())
        lab = "experiments/intelligence_development/"
        paths = {lab + name: "exercises" for name in (
            "oversight.md oversight.py oversight.zip oversight.json oversight.sha256 streams.json.gz "
            "check_oversight.py acquisition.py transfer.py discovery.py package.py oversight_v2.py"
        ).split()}
        paths.update({lab + "dispatch.html": "dispatch", lab + "Promise.lean": "promise",
                      "tests/test_intelligence_development.py": "exercises",
                      "tests/test_intelligence_development_future.py": "exercises"})
        for path, lane in paths.items():
            with self.subTest(path=path):
                result = plan(registry, [path], root)
                self.assertEqual(["development:" + lane], [r["id"] for r in result["checks"]])
                record, = result["path_coverage"]
                self.assertEqual(record["status"], "matched")
                self.assertTrue(record["rules"])
        for path in ("experiments/course_lab/learning.py", "training/guide.qmd"):
            self.assertTrue(plan(registry, [path], root)["checks"])

    def test_path_misses_are_separate_from_missing_unit_metadata(self):
        self.registry["targeted_exclusions"] = {"build/*": "Disposable output"}
        result = plan(self.registry, ["current.json", "build/scratch", "unknown.txt"], self.root)
        self.assertEqual(["unknown"], result["input_coverage_unknown_units"])
        self.assertEqual(["excluded", "matched", "unmatched"],
                         [r["status"] for r in result["path_coverage"]])
        self.assertEqual("Disposable output", result["path_coverage"][0]["reason"])

    def test_coupled_course_changes_trigger_source_check(self):
        root = Path(__file__).resolve().parents[1]
        registry = json.loads((root / "validation/registry.json").read_bytes())
        changed = sorted(["training/guide.qmd", "inference/choosing-an-output.qmd",
                          "experiments/training_journeys/journeys.py",
                          "experiments/inference_research/precision/audit.py",
                          "experiments/inference_lab/new-fixture.json"])
        unit, = (row for row in plan(registry, changed, root)["checks"]
                 if row["script"] == "validate_short_courses.py")
        self.assertEqual("pr", unit["tier"])
        self.assertEqual(changed, unit["affected_inputs"])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.registry = {"execution_defaults": {"depends_on": ["base-gate"]}, "units": [
            {"id": "current", "script": "current.py", "args": [], "execution_tier": "pr", "input_artifacts": ["current.json"]},
            {"id": "review", "script": "review.py", "args": [], "execution_tier": "deep", "input_artifacts": ["review.json"], "execution": {"depends_on": ["current"]}},
            {"id": "unknown", "script": "unknown.py", "args": [], "execution_tier": "deep"}],
            "current_projections": [
                {"id": "projection", "mode": "generated", "inputs": ["chapters/*.qmd"], "outputs": ["current.json"], "depends_on": [], "checks": ["current"], "rebuild": ["python3", "builder.py"]},
                {"id": "prose", "mode": "review_required", "inputs": ["review-input.json"], "outputs": ["review.json"], "depends_on": ["projection"], "checks": ["review"], "rebuild": ["review", "prose"], "review_boundary": "Review the actual changed prose; no automatic digest approval."}]}

    def test_changed_chapter_lists_transitive_outputs_and_review_boundary(self):
        result = plan(self.registry, ["chapters/new-owner.qmd"], self.root)
        self.assertEqual(["projection", "prose"], [row["id"] for row in result["projections"]])
        self.assertEqual(["current.json"], result["projections"][0]["expanded_outputs"])
        self.assertEqual("review_required", result["projections"][1]["mode"])
        self.assertEqual(["current", "review"], [row["id"] for row in result["checks"]])
        self.assertEqual(["unknown"], result["input_coverage_unknown_units"])
        self.assertFalse((self.root / "current.json").exists())

    def test_unrelated_edit_does_not_refresh_every_owner(self):
        result = plan(self.registry, ["docs/unrelated.md"], self.root)
        self.assertEqual([], result["projections"])
        self.assertEqual([], result["checks"])

    def test_input_selection_combines_directory_and_glob_without_duplicates(self):
        self.registry["units"][0]["input_artifacts"] = ["data/logs", "data/*/*.json", "data/readme"]
        changed = ["data/logs/removed.gz", "data/logs/a.json", "data/set/new.json",
                   "data/logs2/unrelated.gz", "data/readme", "data/readme2"]
        result = plan(self.registry, changed, self.root)
        self.assertEqual(["current"], [row["id"] for row in result["checks"]])
        self.assertEqual(sorted(changed[:3] + ["data/readme"]), result["checks"][0]["affected_inputs"])

    def test_selected_consumer_includes_its_execution_prerequisite(self):
        result = plan(self.registry, ["review-input.json"], self.root)
        self.assertEqual(["current", "review"], [row["id"] for row in result["checks"]])
        self.assertEqual("execution_prerequisite", result["checks"][0]["selection_reason"])

    def test_cycles_historical_refresh_and_missing_consumers_reject(self):
        for mutate in [lambda r: r["current_projections"][0]["depends_on"].append("prose"),
                       lambda r: r["current_projections"][0].update(mode="historical"),
                       lambda r: r["current_projections"][0].update(checks=["absent"]),
                       lambda r: r["current_projections"][1].pop("review_boundary")]:
            candidate = copy.deepcopy(self.registry)
            mutate(candidate)
            self.assertTrue(graph_errors(candidate))
            with self.assertRaises(ValueError):
                plan(candidate, ["chapters/owner.qmd"], self.root)

    def test_paths_cannot_escape_repository(self):
        for path in ["../outside", "/tmp/outside", "chapters/../outside", "chapters//owner.qmd", "chapters\\owner.qmd"]:
            with self.assertRaises(ValueError):
                plan(self.registry, [path], self.root)

    def test_editing_generated_output_requires_its_producer_check(self):
        result = plan(self.registry, ["current.json"], self.root)
        self.assertEqual(["current.json"], result["projections"][0]["changed_outputs"])
        self.assertEqual(["current", "review"], [row["id"] for row in result["checks"]])

    def test_reader_evidence_dependencies_come_from_the_existing_crosswalk(self):
        path = self.root / "editions/reader_manuscript/current/conclusion_claim_crosswalk.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"units": [{"owners": [{"artifact_refs": [{"path": "experiments/current-result.json"}]}]}]}))
        self.registry["current_projections"][0]["bound_input_owner"] = "human_reader_current"
        result = plan(self.registry, ["experiments/current-result.json"], self.root)
        self.assertEqual(["experiments/current-result.json"], result["projections"][0]["changed_inputs"])

    def test_plan_explains_heavy_or_platform_checks_and_preserves_unknown_review(self):
        self.registry["execution_defaults"].update(capabilities=["python"], review_state="unreviewed",
                                                 side_effects="unreviewed", timeout_seconds=1800)
        self.registry["units"][1]["execution"].update(capabilities=["python", "tool:lake"],
                                                    review_state="reviewed", side_effects="ignored_outputs", timeout_seconds=300)
        result = plan(self.registry, ["chapters/new-owner.qmd"], self.root)
        reviewed = result["checks"][1]
        self.assertEqual(["prose"], reviewed["projection_owners"])
        self.assertEqual("named_projection_consumer", reviewed["selection_reason"])
        self.assertEqual(300, reviewed["execution_contract"]["timeout_seconds"])
        self.assertEqual("ignored_outputs", reviewed["execution_contract"]["side_effects"])
        self.assertEqual(["module:jsonschema", "module:referencing", "python", "tool:lake",
                          "unix_process_groups"], result["execution_preview"]["capabilities"])
        self.assertEqual(["current"], result["execution_preview"]["unreviewed_contracts"])
        self.assertEqual("incomplete_contract_review", result["execution_preview"]["status"])
        self.assertEqual([], result["base_gate"]["execution_contract"]["depends_on"])


if __name__ == "__main__":
    unittest.main()
