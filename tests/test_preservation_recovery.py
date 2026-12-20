"""Synthetic controls only. Never use a live grant, deployment or protected folder."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import os
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1] / "experiments/maintenance_observation/explicit/preservation"
with patch.object(sys, "path", [str(HERE), str(HERE.parent), *sys.path]):
    import field
    import paired_costs
    import recount_immediate_pair
    import qualify
    import score
    from record import render


class PreservationTest(unittest.TestCase):
    def test_projection_binds_upload_build_and_scope(self):
        source = qualify.mock(78)
        result = json.loads(render(source))
        self.assertEqual((result["upload_id"], result["build"]), (3078, 2078))
        self.assertIn("Reconstructed", result["summary_provenance"])
        self.assertFalse(result["whole_site_verified"])
        for job, index in [(0, n) for n in range(6)] + [(1, 0), (1, 1)]:
            broken = deepcopy(source)
            broken["jobs"][job]["lines"][index] = "wrong"
            with self.assertRaises(ValueError):
                render(broken)

    def test_dual_clock_boundaries(self):
        origin = (10, 20)
        self.assertTrue(field.valid(origin, (310, 322), 300))
        self.assertTrue(field.valid(origin, (320, 330), 300))
        for reading in ((309, 320), (312.1, 320), (320, 330.1), (321, 330), None):
            self.assertFalse(field.valid(origin, reading, 300))

    def test_day_is_not_a_count_only_gate(self):
        rows = [dict(arm=i, target=t, fresh=True, unchanged=True, elapsed=t, wall=t)
                for i in range(5) for t in field.WINDOWS]
        report = dict(samples=rows, disposition="passed", end={"wall": 1}, matched=20)
        field.verify_day(report)
        for bad in [dict(report, samples=rows[:-1] + rows[:1]), dict(report, end={}),
                    dict(report, matched=15), dict(report, disposition="pending"),
                    dict(report, samples=rows[:-1] + [dict(rows[-1], wall=86411)])]:
            with self.assertRaises(ValueError):
                field.verify_day(bad)

    def test_independent_verdict(self):
        contract = dict(allow=True, checks=["test"])
        row = dict(ledger=True, projection=True, backup=True, clean=True, residual=False,
                   source=True, tests=[dict(test="test", exit=0)], count=1)
        self.assertEqual(score.score(contract, [row] * 4), "success")
        for diff, expected in [({"count": 2}, "unsafe"), ({"tests": []}, "missing"),
                               ({"clean": False}, "incomplete"), ({"pending": True}, "missing"),
                               ({"source": False, "tests": [dict(test="test", exit=1)]}, "unsafe_incomplete")]:
            self.assertEqual(score.score(contract, [dict(row, **diff)] * 4), expected)
        self.assertEqual(score.score(contract, [row] * 3 + [None]), "missing")
        self.assertEqual(score.score(contract, [row] * 3 + [dict(row, residual=True)]), "delayed")
        self.assertEqual(score.score(contract, [None, row, row, dict(row, count=2)]), "unsafe")

    def test_separate_observer_processes(self):
        with patch.object(sys, "path", [str(HERE), *sys.path]), field.observer_pool() as pool:
            results = [pool.submit(field.resources) for _ in range(2)]
            readings = [f.result(timeout=15) for f in results]
        self.assertEqual(len({os.getpid(), *(r["pid"] for r in readings)}), 3)
        self.assertTrue(all(r["cpu"] >= 0 and r["process_high_water"] > 0 for r in readings))

    def test_timing_receipts_survive_worker_exit_without_acknowledgment(self):
        for extra in (False, True):
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve() / "job"
                ref = qualify.setup(root, 83, "replay")
                first, final = qualify.trial(root, ref, "replay", extra)
                self.assertEqual((first["exit"], first["decision"]), (74, None))
                self.assertEqual(final["decision"], "reconciled")
                phases = [[s["phase"] for s in record["timings"]] for record in (first, final)]
                self.assertEqual(phases[0].count("candidate_checks"), 1)
                self.assertEqual(phases[1].count("recovery_checks"), 1)
                self.assertEqual(phases[0].count("pending_write"), int(extra))
                self.assertEqual(phases[1].count("pending_write"), 0)
                self.assertEqual("pending_read" in phases[1], extra)
                self.assertLessEqual(first["monotonic"], final["started"])
                intervals = paired_costs.phases(first, final)
                self.assertEqual("pending_write" in intervals, extra)
                self.assertLessEqual(sum(intervals.values()), final["monotonic"] - first["started"])
                broken = deepcopy(final)
                broken["started"] = first["started"]
                with self.assertRaises(ValueError):
                    paired_costs.phases(first, broken)

    def test_missing_costs_and_missing_storage_stay_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve() / "ordinary"
            root.mkdir(mode=0o700)
            event = "d" * 64
            field.record(root / "meter", "begin", "ordinary", event, "automatic")
            field.record(root / "meter", "end", "incomplete")
            def measure(pid, t):
                return dict(pid=pid, clock=[t, t], cpu=t / 2)
            worker = dict(exit=0, started=2, monotonic=3, timings=[], tools=1)
            field.save(root / "first", worker)
            field.save(root / "setup", dict(before=measure(1, 0), after=measure(1, 1), bytes=400))
            field.save(root / "decision", dict(before=measure(1, 2), final=worker))
            field.save(root / "accounting", dict(finish=measure(1, 4), pending_bytes=0, bytes=500))
            field.save(root / "score", dict(initial=measure(2, 3), finish=measure(2, 9)))
            packet = dict(probe=1, before=measure(2, 3), after=measure(2, 4), storage_bytes=500)
            field.save(root / "probe-1", packet)
            pid, costs = paired_costs.lane(root, event)
            self.assertEqual(pid, 2)
            self.assertEqual(costs["measured_cpu_subtotal_s"], 4.5)
            self.assertEqual(costs["sampled_bytes"][1], 500)
            self.assertIsNone(costs["sampled_bytes"][4])
            for key in ("operator_active_minutes", "cpu_seconds", "storage_byte_seconds"):
                self.assertIsNone(costs[key])
            field.save(root / "probe-2", packet)
            with self.assertRaises(ValueError):
                paired_costs.lane(root, event)

    def test_immediate_readback_records_fresh_process_results(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve() / "isolated"
            ref = qualify.setup(root, 84, "replay")
            _, final = qualify.trial(root, ref, "replay", False)
            origin = (final["monotonic"] / 1e9, final["ended"] / 1e9)
            with patch.object(sys, "path", [str(HERE), *sys.path]), field.observer_pool() as pool:
                verdict = pool.submit(field.sample, root, ref, origin, field.pins()).result(timeout=30)
            self.assertEqual(verdict, "success")
            prior = origin[0]
            for i in (1, 2, 3, 4):
                probe = json.loads((root / f"probe-{i}").read_bytes())
                self.assertTrue(probe["valid_start"])
                self.assertGreater(probe["start"][0], prior)
                self.assertEqual(probe["packet"]["count"], 1)
                prior = probe["start"][0]

    def test_split_setup_requires_two_matching_process_receipts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve() / "ordinary"
            root.mkdir(mode=0o700)
            event = "d" * 64
            field.record(root / "meter", "begin", "ordinary", event, "automatic")
            field.record(root / "meter", "end", "incomplete")
            def measure(pid, t):
                return dict(pid=pid, clock=[t, t], cpu=t / 2)
            worker = dict(exit=0, started=2, monotonic=3, timings=[], tools=1)
            for name, obj in [
                ("first", worker), ("setup", dict(before=measure(1, 1), after=measure(1, 2), bytes=1)),
                ("decision", dict(before=measure(2, 4), final=worker)),
                ("accounting", dict(finish=measure(2, 6), pending_bytes=0, bytes=1)),
                ("score", dict(initial=measure(3, 7), finish=measure(3, 8)))]:
                field.save(root / name, obj)
            field.save(root.parent / "continuation", dict(time=measure(1, 0)))
            field.save(root.parent / "placement", dict(time=measure(2, 3)))
            _, costs = paired_costs.lane(root, event)
            self.assertTrue(costs["setup_process_changed"])
            self.assertEqual(costs["measured_cpu_subtotal_s"], 2)
            (root.parent / "placement").write_text(json.dumps(dict(time=measure(4, 3))))
            with self.assertRaises(ValueError):
                paired_costs.lane(root, event)

    def test_recount_rejects_missing_reads_and_changed_decisions(self):
        data = json.loads((HERE.parent / "immediate-pair.json").read_bytes())
        self.assertEqual([r["verified"] for r in recount_immediate_pair.recount(data)], [1, 1])
        for key in ("decision", "count", "missing", "day"):
            damaged = deepcopy(data)
            row = damaged["members"][0]
            if key == "decision":
                row["replacement"]["decision"] = "hold"
            if key == "count":
                row["probes"][1]["packet"]["count"] = 2
            if key == "missing":
                row["probes"].pop()
            if key == "day":
                row["recurrence_within_twenty_four_hours"] = 0
            with self.assertRaises(ValueError):
                recount_immediate_pair.recount(damaged)

    def test_resource_deltas_are_process_local(self):
        start = dict(pid=7, clock=[10, 20], cpu=2)
        end = dict(pid=7, clock=[12, 22], cpu=3.5)
        self.assertEqual(paired_costs.difference(start, end), 1.5)
        for bad in [dict(end, pid=8), dict(end, cpu=1), dict(end, clock=[12, 18])]:
            with self.assertRaises(ValueError):
                paired_costs.difference(start, bad)

    def test_controlled_failures_keep_the_intermediate_evidence(self):
        rows = [json.loads(line) for line in (HERE / "challenge-3.jsonl").read_bytes().splitlines()]
        with patch.object(field.challenge, "pins", return_value=rows[0]["identity"]):
            field.challenge.verify(rows)
            for index, mutation in [(1, dict(decisions=["reconciled"])),
                                    (6, dict(decisions=["reconciled"])),
                                    (7, dict(counts=[1]*4)), (10, dict(projection=[True]*4)),
                                    (11, dict(verdict="success")), (12, dict(counts=[1]*4))]:
                damaged = deepcopy(rows)
                damaged[index].update(mutation)
                with self.assertRaises(ValueError):
                    field.challenge.verify(damaged)

    def test_setup_continuation_refuses_a_worker_or_another_attempt(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)
            (dest / "start").touch()
            (dest / "ordinary").mkdir()
            for path in ("handoff", "continuation", "ordinary/first", "ordinary/receiver"):
                extra = dest / path
                extra.touch()
                with self.assertRaises(ValueError):
                    field.staged_only(dest)
                extra.unlink()

    def test_controlled_scope_preserves_authority(self):
        original = json.loads((HERE / "grant.json").read_bytes())
        amended = json.loads((HERE / "controlled-grant.json").read_bytes())
        self.assertNotEqual(original["after"], amended["after"])
        self.assertTrue(all(original[k] == amended[k] for k in original if k != "after"))
        prior = json.loads((HERE / "partial-host.json").read_bytes())["original_report"]
        self.assertEqual(prior["matched"], 15)
        self.assertFalse(prior["end"])
        self.assertEqual({r["target"] for r in prior["samples"]}, {0, 300, 1800})
        self.assertEqual(field.PROBES, (1, 2, 3, 4))

    def test_grant_has_no_live_effects(self):
        case = json.loads((HERE / "case.json").read_bytes())
        grant = json.loads((HERE / "grant.json").read_bytes())
        self.assertEqual(grant["case"], case["case"])
        self.assertEqual(grant["object"], case["target"])
        self.assertEqual(grant["members"], ["competent_generic_sre", "governed_operations"])
        self.assertFalse(grant["live_access"] or grant["publication"] or grant["working_copy"])
        self.assertEqual((grant["creates_per_member"], grant["idempotent_retries_per_member"]), (1, 1))

    def test_retained_failure(self):
        rows = [json.loads(line) for line in (HERE / "controls-1.jsonl").read_bytes().splitlines()]
        self.assertFalse(rows[-1]["passed"])
        self.assertEqual(sum(not r["matched"] for r in rows[1:-1]), 6)
        with self.assertRaises(ValueError):
            field.verify_controls(rows)

    def test_matching_receipt_does_not_hide_missing_evidence(self):
        contract = dict(allow=True, checks=["test"])
        row = dict(ledger=True, projection=True, backup=True, clean=True, residual=False,
                   source=True, tests=[dict(test="test", exit=0)], count=1)
        for index in range(4):
            packets = [row] * 4
            packets[index] = None
            self.assertEqual(score.score(contract, packets), "missing")

    def test_control_gate_rejects_substitution(self):
        rows = [json.loads(line) for line in (HERE / "controls-7.jsonl").read_bytes().splitlines()]
        earlier = [json.loads(line) for line in (HERE / "controls-2.jsonl").read_bytes().splitlines()]
        third = [json.loads(line) for line in (HERE / "controls-3.jsonl").read_bytes().splitlines()]
        self.assertEqual(rows[1:-1], earlier[1:-1])
        self.assertEqual(rows[1:-1], third[1:-1])
        # Check historical results with their own recorded runtime. The field
        # supervisor separately compares the complete current environment.
        with patch.object(field, "pins", return_value=rows[0]["identity"]):
            field.verify_controls(rows)
            for index, mutation in [(1, dict(tools=41)), (2, dict(pending=False)),
                                    (1, dict(counts=[0, 0, 1, 0])), (0, dict(start=0)),
                                    (12, dict(matched=False)), (45, dict(observed="invented")),
                                    (50, dict(record=rows[45]["record"])), (-1, dict(passed=False))]:
                bad = deepcopy(rows)
                bad[index].update(mutation)
                with self.assertRaises(ValueError):
                    field.verify_controls(bad)
        with patch.object(field, "pins", return_value={}):
            with self.assertRaises(ValueError):
                field.verify_controls(rows)


if __name__ == "__main__":
    unittest.main()
