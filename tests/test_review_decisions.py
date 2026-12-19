"""Small, local counterexamples for the chapter exercises. No service calls."""

import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from schema_validation import validate_value
from validate_metric_provenance import semantic_errors


def check_shape(name, record):
    schema = json.loads((ROOT / "schemas" / (name + ".schema.json")).read_bytes())
    return validate_value(record, schema, name)


class Recipient(unittest.TestCase):
    """The approved destination is supplied separately in this hypothetical case."""

    def test_one_approval_two_recipients(self):
        fixture = ROOT / "tests/fixtures/protocol_records/authority_use_receipt.valid.json"
        original = json.loads(fixture.read_bytes())
        permitted = {"approval://demo-001": "local-simulated-executor"}
        changed = dict(original, destination="second-simulated-recipient")
        for receipt, expected in ((original, True), (changed, False)):
            self.assertEqual([], check_shape("authority_use_receipt", receipt))
            agrees = permitted[receipt["approval_record"]] == receipt["destination"]
            self.assertEqual(agrees, expected)
            print(f'{receipt["destination"]} · valid shape · matches supplied destination: {agrees}')
        del changed["destination"]
        errors = check_shape("authority_use_receipt", changed)
        self.assertTrue(any("destination" in e and "required" in e for e in errors), errors)
        print("missing destination · invalid shape")


def invented_run():
    """An internally consistent declaration with deliberately fictional references."""
    return {
        "record_id": "teaching-example", "claim_id": "example-accuracy", "benchmark_ref": "toy-cases",
        "metric": {
            "metric_id": "exact-match", "origin_class": "measured", "formula_ref": "",
            "input_refs": ["example-answers"], "evaluator_ref": "toy-scorer",
            "observation_ref": "example-run", "target_construct": "matching the supplied answer",
            "target_capacity": {"status": "expressible", "evidence_refs": ["example-output-format"],
                                "reason": "The toy classifier can output either label."},
            "contamination_state": "clean_checked", "admissibility": "admissible",
        },
        "closure_inheritance": {"parent_ratchet_refs": ["example-parent"],
                                "inherited_regression_refs": ["example-floor"],
                                "inherited_exclusion_refs": ["example-exclusions"], "override_refs": []},
        "retry_lineage": {"lineage_id": "one-attempt", "attempt_index": 1, "retry_ceiling": 1,
                          "prior_attempt_refs": [], "stop_condition": "one attempt", "override_ref": ""},
        "checkpoint_output_binding": {
            "checkpoint_ref": "example-weights", "tokenizer_ref": "example-tokenizer",
            "runtime_path_ref": "example-runtime", "raw_output_ref": "example-answers",
            "evaluator_output_ref": "example-score", "claim_ref": "example-accuracy", "complete": True,
        },
        "support_state_effect": "none", "promotion_blockers": ["invented example"],
        "non_claims": ["No observed model performance."],
    }


class Measurement(unittest.TestCase):
    def test_change_only_the_declared_origin(self):
        record = invented_run()
        self.assertEqual([], check_shape("metric_provenance_record", record))
        self.assertEqual([], semantic_errors(record))
        # There is no score in the schema. The checker sees a reference, not its contents.
        print("measured · declaration passes · no score inspected")
        dashboard = copy.deepcopy(record)
        dashboard["metric"]["origin_class"] = "fixture"
        self.assertEqual([], check_shape("metric_provenance_record", dashboard))
        errors = semantic_errors(dashboard)
        self.assertEqual(1, len(errors), errors)
        self.assertIn("fixture", errors[0])
        print("fixture · valid shape · rejected as an admissible measurement")
        dashboard["metric"]["admissibility"] = "regression_only"
        self.assertEqual([], check_shape("metric_provenance_record", dashboard))
        self.assertEqual([], semantic_errors(dashboard))
        print("fixture · allowed for a regression check")

    def test_remove_the_observation(self):
        record = invented_run()
        record["metric"]["observation_ref"] = ""
        self.assertEqual([], check_shape("metric_provenance_record", record))
        self.assertTrue(any("observation_ref" in reason for reason in semantic_errors(record)))
