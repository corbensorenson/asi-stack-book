"""Evaluate the same finite grid with two consumers and check the intended case."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import subprocess
import unittest

from scripts.recovery_receipts import Write, Observation, admit


class RecoveryReceipts(unittest.TestCase):
    def test_lean_python_agreement(self):
        root = Path(__file__).resolve().parents[1]
        checked = subprocess.run(["lean", "--run", "../tests/recovery_receipts.lean"],
                                 cwd=root / "lean", text=True, capture_output=True,
                                 timeout=60, check=True)
        expected = []
        accepted = []
        write = Write(71, 201, 301, 11)
        for values in product((71, 72), (201, 202), (301, 302), (10, 11),
                              (11, 12), (False, True), (50, 51)):
            attempt, operation, target, version, now, independent, serial = values
            observed = Observation(Write(attempt, operation, target, version), serial, independent)
            next_used = admit(write, now, observed, (50,))
            expected.append(",".join(str(n).lower() for n in (*values, next_used is not None)))
            if next_used is not None:
                accepted.append(values)
                self.assertEqual((51, 50), next_used)
                self.assertIsNone(admit(write, now, observed, next_used))
                moved = replace(write, target=302)
                self.assertIsNone(admit(moved, now, replace(observed, seen=moved), next_used))
        self.assertEqual(accepted, [(71, 201, 301, 11, 11, True, 51)])
        self.assertEqual(checked.stdout.splitlines(), expected)

    def test_observed_identity_cannot_coerce_flags_and_numbers(self):
        write = Write(71, 201, 301, 1)
        receipt = Observation(write, 51, True)
        self.assertIsNone(admit(write, True, receipt, ()))
        self.assertIsNone(admit(write, 1, replace(receipt, independent=1), ()))
        self.assertIsNone(admit(write, 1, replace(receipt, serial=-1), ()))


class ScopedFileTests(unittest.TestCase):
    def test_written_bytes_and_trace_against_independent_grid(self):
        from experiments.course_lab import workshop as w
        from tempfile import TemporaryDirectory
        count = 0
        for values in product((71, 72), (201, 202), (301, 302), (10, 11),
                              (11, 12), (False, True), (50, 51)):
            with self.subTest(values=values), TemporaryDirectory() as tmp:
                a, op, dst, old, current, independent, serial = values
                root = Path(tmp).resolve()
                r = w.Request()
                receiver = w.Gateway(root, r)
                receiver.version = current
                obs = w.Observation(w.Write(a, op, dst, old), serial, independent)
                actual = receiver.commit(w.propose(r), obs, 0)
                expected = values == (71, 201, 301, 11, 11, True, 51)
                self.assertEqual(actual, "ok" if expected else "refuse")
                self.assertEqual(receiver.events, [(0, "attempted")] +
                                 ([(0, "authorized"), (0, "committed")] if expected else []))
                self.assertEqual((root / "301").read_bytes(), b"fare=5\n" if expected else b"fare=4\n")
                self.assertEqual((root / "302").read_bytes(), b"seat=9\n")
                self.assertEqual((root / "effects").read_bytes(), b"71,201,301,51\n" if expected else b"")
                self.assertEqual(receiver.observe(1), expected)
                count += 1
        self.assertEqual(count, 128)

    def test_two_consumers_share_a_prior_and_only_one_commits(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from tempfile import TemporaryDirectory
        from experiments.course_lab import workshop as w
        with TemporaryDirectory() as tmp:
            gateway = w.Gateway(Path(tmp).resolve(), w.Request())
            barrier = Barrier(2)

            def consume(_):
                r = gateway.request
                proof = w.Observation(r.write, r.serial, True)
                self.assertEqual(w.admit(r.write, gateway.version, proof, gateway.used), (51, 50))
                barrier.wait(timeout=5)
                return gateway.commit(w.propose(r), proof, 0)

            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(sorted(pool.map(consume, range(2))), ["ok", "refuse"])
            self.assertTrue(gateway.observe(1))
            self.assertEqual(gateway.used, (51, 50))

    def test_controls_and_flat_rival(self):
        from experiments.course_lab import workshop as w
        for case in w.FAULTS:
            observed = w.exercise(case)
            self.assertEqual(observed, w.exercise(case, check=w.flat))
            other = w.exercise(case, name="different title")
            self.assertEqual(observed, dict(other, name=observed["name"]))
            self.assertEqual(observed["bytes"]["302"], "seat=9\n")
            verdict = ("close" if case in ("clean", "late", "lost") else
                       "hold" if case in ("decline", "gap", "stale") else
                       "restored" if case == "restore" else "refuse")
            self.assertEqual(observed["state"], verdict, case)
        self.assertEqual(w.exercise("gap")["bytes"]["301"], "fare=5\n")
        self.assertEqual(w.exercise("gap")["bytes"]["effects"], "")
        self.assertEqual(w.exercise("restore")["bytes"]["301"], "fare=4\n")
        self.assertEqual(w.exercise("other", bind=False)["state"], "refuse")
        self.assertEqual(w.exercise("wrong-receipt", bind=False)["state"], "close")
        self.assertEqual(w.exercise("reused", bind=False)["state"], "close")
        self.assertEqual(w.exercise("lost", readback=False)["state"], "hold")
        self.assertEqual(w.exercise("stale", readback=False)["state"], "close")
        self.assertEqual(w.exercise("clean", lambda r: (r.write, b"fare=6\n"))["state"], "refuse")

    def test_exact_retry_assumptions(self):
        import io
        from experiments.course_lab import workshop as w
        out = io.StringIO()
        w.table(out)
        self.assertEqual(len(out.getvalue().splitlines()), 91)
        self.assertEqual(out.getvalue().encode(), (w.HERE / "retry.csv").read_bytes())
        for keyed in [True, False]:
            self.assertEqual(w.replay(keyed, "lookalike", "read-content-fresh")[-1], "false-close")
            self.assertEqual(w.replay(keyed, "late", "read-id-fresh")[-1], "duplicate")
            self.assertEqual(w.replay(keyed, "lagged", "wait-to-3-id-fresh")[-1], "duplicate")
            self.assertEqual(w.replay(keyed, "lagged", "wait-to-5-id-fresh", lag=8)[-1], "duplicate")
            self.assertEqual(w.replay(keyed, "absent", "retry-key", grant=False)[-1], "unresolved")
            self.assertEqual(w.replay(keyed, "absent", "read-id-fresh", available=False)[-1], "unresolved")
            for world in w.WORLDS:
                self.assertEqual(w.replay(keyed, world, "wait-to-5-id-fresh")[-1], "one")
                self.assertEqual(w.replay(True, world, "retry-key")[-1], "one")

    def test_contract_residuals(self):
        from experiments.course_lab.workshop import retry_request
        key = ("T7", 301, "fare=5")
        contract = dict(now=5, authorized=True, retention=8, status="within-key-contract")
        first, entries = retry_request([], key, **contract)
        self.assertEqual(first, "commit")
        for lost_reply in (1, 2):
            self.assertEqual(retry_request(entries, key, **contract), ("replay", entries))
        for change, result in [(("T7", 301, "fare=7"), "refuse"), (("T7", 302, "fare=5"), "hold")]:
            self.assertEqual(retry_request(entries, change, **contract), (result, entries))
        # When the caller still assumes a key is live after expiry, the
        # receiver may accept a second effect. Inspect the actual entries.
        _, expired = retry_request(entries, key, **dict(contract, now=13))
        self.assertEqual(len(expired), 2)
        for status in ("partial", "unavailable", "stale", "intent-only"):
            self.assertEqual(retry_request([], key, **dict(contract, status=status)), ("hold", []))
        self.assertEqual(retry_request([], key, **dict(contract, authorized=False)), ("hold", []))
        self.assertEqual(retry_request([], key, **dict(contract, status="final-absence"))[0], "commit")
