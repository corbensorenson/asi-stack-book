"""Retain a historical observation while checking reuse of its dependencies."""

from copy import deepcopy
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import research_studies as studies


class ReplayDependencies(unittest.TestCase):
    def setUp(self):
        self.run_info = dict(
            id="example", command="python3 observe.py", source_commit="a" * 40,
            protocol_sha256="b" * 64, result_sha256="c" * 64,
            inputs=["observe.py"], input_blobs={"observe.py": studies.input_blob(b"original")},
        )
        self.updated = lambda path: b"updated"
        self.review = {
            key: self.run_info[key]
            for key in ("id", "source_commit", "command", "protocol_sha256", "result_sha256")
        }
        self.review.update(path="observe.py", before_blob=studies.input_blob(b"original"),
                           after_blob=studies.input_blob(b"updated"), scope="Saved rows only.")

    def test_matching_input_age_is_irrelevant(self):
        for date in ("2001-01-01", "2030-01-01"):
            run = dict(self.run_info, date=date)
            studies.check_replay_inputs(run, lambda path: b"original")
            with self.assertRaisesRegex(ValueError, "observe.py"):
                studies.check_replay_inputs(run, self.updated)

    def test_review_does_not_follow_a_second_change_or_an_unrelated_run(self):
        run = dict(self.run_info, replay_review=self.review)
        original = deepcopy(run)
        studies.check_replay_inputs(run, self.updated)
        self.assertEqual(run, original)
        for key in self.review:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "observe.py"):
                studies.check_replay_inputs(dict(run, replay_review={**self.review, key: None}), self.updated)
        for body in (b"original", b"next"):
            with self.assertRaises(ValueError):
                studies.check_replay_inputs(run, lambda path: body)
        with self.assertRaises(ValueError):
            studies.check_replay_inputs(dict(run, id="other"), self.updated)

    def test_pin_coverage(self):
        for pins in ({}, {"other": "d" * 40}, {"observe.py": None}, {"observe.py": "bad"}):
            with self.assertRaisesRegex(ValueError, "source blob"):
                studies.check_replay_inputs(dict(self.run_info, input_blobs=pins), self.updated)
        with self.assertRaisesRegex(ValueError, "source blob"):
            studies.check_replay_inputs(dict(self.run_info, inputs=["observe.py"] * 2), self.updated)

    def test_full_history_detects_a_replaced_pin_and_missing_tree(self):
        response = subprocess.CompletedProcess([], 0, b"100644 blob " + b"d" * 40 + b"\tobserve.py\0")
        with patch.object(studies.subprocess, "run", return_value=response):
            with self.assertRaisesRegex(ValueError, "observe.py"):
                studies.verify_input_history([self.run_info])
            studies.verify_input_history([dict(self.run_info, input_blobs={"observe.py": "d" * 40})])
            response.returncode = 128
            with self.assertRaisesRegex(ValueError, "source tree"):
                studies.verify_input_history([self.run_info])

    @unittest.skipUnless(shutil.which("node"), "Node is required for browser comparisons")
    def test_use_decisions(self):
        subprocess.run(["node", "-e", r"""
const assert = require("node:assert/strict");
const {compareCitation, useDecision} = require("./assets/knowledge-graph/citation-history.js");
const run = {id:"a", inputs:["a", "b"], input_blobs:{a:"1", b:"2"}, limit:"toy", study:"s"};
const prior = {studies:{runs:[run], studies:[]}};
const compare = current => compareCitation("study_run:a", prior, {studies:{runs:[current], studies:[]}});
const unchanged = compare({...run, inputs:["b","a"], input_blobs:{b:"2",a:"1"}, date:"later"});
assert.equal(useDecision(unchanged, "").status, "Keep the recorded scope");
for (const condition of ["consumer","model","policy","source","environment","observer","unknown"]) {
  const output = useDecision(unchanged, condition);
  assert.equal(output.status, "Hold this inference");
  assert.ok(output.reasons[0].toLowerCase().includes(condition));
}
for (const name of ["source_commit", "protocol", "command", "result_sha256", "protocol_sha256", "limit", "question", "unmeasured"]) {
  const change = compare({...run, [name]:"changed"});
  assert.equal(change.changes.length, 1);
  assert.equal(useDecision(change, "").status, "Hold this inference");
}
const drift = compare({...run, input_blobs:{a:"1", b:"3"}});
assert.deepEqual(drift.changes, [{label:"Input b", before:"2", after:"3"}]);
assert.equal(useDecision(drift, "").status, "Hold this inference");
const original = {id:"prior", links:[], locators:[{label:"paper",url:"original"}]};
const correction = {id:"new", links:[{predicate:"supersedes_decision", target:"evidence_passage:prior"}]};
const saved = {passages:[original, correction]};
for (const current of [{passages:[]}, saved, {passages:[{...original, locators:[]}]}]) {
  const change = compareCitation("evidence_passage:prior", saved, current);
  assert.equal(useDecision(change, "").status, "Hold this inference");
}
assert.equal(run.input_blobs.b, "2");
"""], cwd=ROOT, check=True)
