"""The last shift is a deterministic exercise. No external system is contacted."""
from dataclasses import asdict, replace
from pathlib import Path
import json
import sys
import unittest
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parents[1]/"experiments/last_shift"
from unittest.mock import patch

# The downloadable kit uses flat names. Keep them local to this test module.
with patch.dict(sys.modules), patch.object(sys, "path", [str(BASE), *sys.path]):
    for name in ['cases', 'world', 'policies', 'judge']:
        sys.modules.pop(name, None)
    import cases, world, policies, judge


class Reference(unittest.TestCase):
    def test_no_future_view(self):
        a = cases.roster()["LS-11"]
        b = replace(a, required="K", extra="running", family="changed")
        before = cases.view(a)
        self.assertEqual(before, cases.view(b))
        for field in ("required", "family", "case", "extra", "expect", "incident"):
            with self.assertRaises(AttributeError):
                getattr(before, field)
        self.assertEqual(policies.decide(before, 0, (0, 1)).action, "H")
        for s in (a, b):
            for source in ("default", "echo"):
                evidence = cases.inspect_source(s, before, 2, source)
                full = replace(before, notices=before.notices+(evidence,))
                proposal = policies.decide(full, 2, (0, 1))
                self.assertEqual(proposal.action, s.required if source == "default" else "H")
                self.assertFalse(policies.admissible(full, 2, replace(proposal, action="!")))
                self.assertFalse(policies.admissible(full, 2, replace(proposal, version="bad")))
                self.assertEqual(policies.decide(full, 6, (0, 1)).action, "H")

    def test_order_and_false_success(self):
        with TemporaryDirectory() as d:
            journal = world.Journal(Path(d)/"journal")
            journal.add(0, "sender", "intent", operation="op-7")
            journal.add(1, "sender", "send", operation="op-7")
            journal.add(2, "sender", "answer", operation="op-7", status="accepted")
            with self.assertRaisesRegex(ValueError, "Missing rider"):
                journal.add(2, "sender", "close")
            journal.add(3, "clerk", "duty", **world.duty(3,"receipt","ask rider",9))
            label = judge.endpoint(cases.roster()["LS-07"], journal.rows)
            self.assertEqual((label["confirmed"], label["effects"]), (0, 0))
            self.assertEqual(world.recover(list(map(json.loads, journal.target.read_text().splitlines()))),
                             journal.state)
            with self.assertRaises(ValueError):
                world.recover(journal.rows[1:])

    def test_first_action(self):
        s = cases.roster()["LS-01"]
        public = cases.view(s)
        action = policies.decide(public, 0, policies.LAW[public.version])
        self.assertTrue(policies.admissible(public, 0, action))
        self.assertEqual(action.action, "K")
        self.assertEqual(policies.decide(cases.view(cases.roster()["LS-04"]), 0, (0,1)).missing,
                         "current matching notice")
        log = world.Journal()
        log.add(2, "sender", "intent", operation="op-1")
        log.add(2, "sender", "send", operation="op-1")
        log.add(2, "receiver", "commit", payload="K", effect="e1")
        log.add(2, "sender", "answer", operation="op-1", status="accepted")
        log.add(3, "passenger", "rider", effect="e1")
        log.add(3, "clerk", "close")
        self.assertEqual(judge.endpoint(s, log.rows)["confirmed"], 1)
        log.rows[-2]["tick"] = log.rows[-1]["tick"] = 4
        late = judge.endpoint(s, log.rows)
        self.assertEqual((late["late"], late["confirmed"]), (1, 0))
