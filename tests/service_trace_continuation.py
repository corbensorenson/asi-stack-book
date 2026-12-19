"""Exercise the P5 learner before the first delivery. No live service or sink."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from scripts import run_p5_stateful_service_reference as service


def files(workspace):
    directory = workspace / "service-state"
    return {p.name: p.read_bytes() for p in directory.iterdir()}


def prediction(state):
    # Read the persisted coefficients independently of metrics, predictions and cache.
    model = json.loads(state["model.json"])
    return round(1.5 * model["w"] + model["b"], 12)


def differences(first, second):
    return {k for k in first.keys() | second.keys() if first.get(k) != second.get(k)}


def worker(workspace, operation, steps=24):
    command = service.worker_command(workspace, operation, steps=steps,
                                     output=workspace / "worker-result.json")
    done = subprocess.run(command, capture_output=True, timeout=20)
    if done.returncode != (17 if operation == "train-crash" else 0):
        raise RuntimeError(f"{operation} returned {done.returncode}: {done.stderr.decode()}")


class LearningContinuation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root)
            reference = base / "uninterrupted"
            service.initialize_state(reference)
            cls.prior = files(reference)
            service.train_steps(reference, 24)
            cls.expected = files(reference)

            interrupted = base / "interrupted"
            service.initialize_state(interrupted)
            checkpoint, _ = service.freeze_checkpoint(interrupted)
            worker(interrupted, "train-crash")
            cls.crashed = files(interrupted)
            worker(interrupted, "restore")
            cls.restored = files(interrupted)
            worker(interrupted, "train")
            cls.resumed = files(interrupted)

            # Compare runs with the same two call boundaries. The service writes
            # the adapter delta relative to the beginning of each call.
            cls.traces = {}
            for name, stale in [
                ("complete", set()),
                ("weights only", set(cls.prior) - {"model.json"}),
                *((filename, {filename}) for filename in sorted(cls.prior)),
            ]:
                path = base / ("case-" + name)
                service.initialize_state(path)
                for filename in cls.prior:
                    destination = path / "service-state" / filename
                    if filename in stale:
                        destination.write_bytes(cls.crashed[filename])
                    else:
                        shutil.copyfile(checkpoint / filename, destination)
                before = files(path)
                service.train_steps(path, 1)
                first = files(path)
                service.train_steps(path, 23)
                last = files(path)
                cls.traces[name] = before, first, last

    def test_restart_matches_uninterrupted_worker_at_the_same_boundary(self):
        self.assertEqual(set(self.prior), set(service.STATE_FILES.values()))
        self.assertEqual(len(self.prior), 9)
        self.assertEqual(differences(self.prior, self.crashed), set(self.prior))
        self.assertEqual(self.restored, self.prior)
        self.assertEqual(self.crashed, self.expected)
        self.assertEqual(self.resumed, self.expected)
        self.assertEqual(prediction(self.resumed), 2.555302574198)

    def test_agreement_before_the_update_does_not_establish_continuation(self):
        before, first, last = self.traces["weights only"]
        self.assertEqual(before, {**self.crashed, "model.json": self.prior["model.json"]})
        self.assertEqual(prediction(before), prediction(self.prior))
        self.assertEqual(prediction(before), 0.475)
        # Only the RNG state selects the next item in this service.
        for state, expected in ((before, (-2.0, -3.0)), (self.prior, (1.0, 3.0))):
            seed = json.loads(state["rng.json"])["state"]
            draw = (1664525 * seed + 1013904223) % (2 ** 32)
            self.assertEqual(service.TRAINING_DATA[draw % len(service.TRAINING_DATA)], expected)
        self.assertEqual(prediction(first), 0.519385521912)
        self.assertEqual(prediction(last), 1.262720856089)
        self.assertNotEqual(prediction(first), prediction(self.traces["complete"][1]))
        self.assertNotEqual(prediction(last), prediction(self.expected))

    def test_one_stale_file_at_a_time(self):
        prior, next_state, end = self.traces["complete"]
        self.assertEqual(prior, self.prior)
        self.assertEqual(prediction(next_state), 0.674999999623)
        causal = {
            "model.json": (2.755302573272, 4.231497865926),
            "optimizer.json": (0.583475840821, 2.487420305407),
            "scheduler.json": (0.571283444201, 1.509373879151),
            "rng.json": (0.515000000038, 1.982354357915),
        }
        for filename in sorted(prior):
            with self.subTest(stale=filename):
                before, first, last = self.traces[filename]
                self.assertEqual(differences(prior, before), {filename})
                if filename in causal:
                    self.assertEqual((prediction(first), prediction(last)), causal[filename])
                    self.assertNotEqual(prediction(first), prediction(next_state))
                    self.assertNotEqual(prediction(last), prediction(end))
                else:
                    # A write can hide an earlier omission. This remains an
                    # incomplete restore at time zero, even if later bytes agree.
                    self.assertEqual(first, next_state)
                    self.assertEqual(last, end)

    def test_splitting_a_call_changes_the_adapter_even_if_predictions_match(self):
        before, first, split = self.traces["complete"]
        self.assertEqual(differences(split, self.expected), {"descendants.json"})
        for start, final in ((before, self.expected), (first, split)):
            previous_w = json.loads(start["model.json"])["w"]
            final_w = json.loads(final["model.json"])["w"]
            delta = json.loads(final["descendants.json"])["delta_w"]
            self.assertEqual(delta, round(final_w - previous_w, 12))
        self.assertNotEqual(json.loads(split["descendants.json"])["delta_w"],
                            json.loads(self.expected["descendants.json"])["delta_w"])
