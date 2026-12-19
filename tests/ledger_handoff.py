"""Compare the local Python ledger with Lean. Run explicitly from the book root.

python3 -B -m unittest discover -s tests -p ledger_handoff.py -v
"""
from collections import deque
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
from random import Random
import subprocess
import unittest

from scripts import validate_concurrent_effect_ledger as ledger

LEAN = ledger.ROOT / "lean"
HERE = Path(__file__).resolve().parent
FIELDS = ("attempted", "observed", "acknowledged", "compensated", "residualized")
KINDS = ("attempt", "observe", "acknowledge", "compensate", "residualize", "revoke")
CORPUS = ledger.load(ledger.CORPUS)
INITIAL = CORPUS["initial_state"]


def reverse_lists(state):
    """Python appends. Lean prepends. Preserve duplicates, order and all scalar fields."""
    return state | {field: state[field][::-1] for field in FIELDS}


def encode(event):
    kind, key, epoch, tick, receipt = event
    if kind not in KINDS or type(receipt) is not bool:
        raise ValueError("expected a ledger event with a Boolean receipt")
    if any(type(n) is not int or n < 0 for n in (key, epoch, tick)):
        raise ValueError("expected three natural numbers")
    return dict(kind=kind, id=key, epoch=epoch, tick=tick, receipt=receipt)


def oracle(cases):
    lines = []
    for state, events in cases:
        lines.append(json.dumps(dict(state=reverse_lists(state), events=list(map(encode, events)))))
    proc = subprocess.run(["lake", "env", "lean", "--run", str(HERE / "ledger_oracle.lean")],
                          cwd=LEAN, text=True, input="\n".join(lines) + "\n",
                          capture_output=True, timeout=180)
    if proc.returncode:
        raise RuntimeError(proc.stderr or proc.stdout[:1000])
    return [json.loads(line) for line in proc.stdout.splitlines()]


def small_cases():
    """Close the reachable graph under the full 144-event alphabet."""
    events = list(product(KINDS, (0, 1, 2), (7, 8), (0, 1), (False, True)))
    pending, seen = deque([INITIAL]), set()
    while pending:
        state = pending.popleft()
        key = json.dumps(state, sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        for event in events:
            yield state, [list(event)]
            result = ledger.run(state, [event], require_closed=False)
            if result["accepted"]:
                pending.append(result["final_state"])


def longer_cases():
    """Interleave attempts, repeats, observations and all three ways to finish."""
    rng = Random(712)
    for _ in range(32):
        events = []
        keys = list(range(1, 13))
        tick = 0
        for stage in ("attempt", "attempt", "observe", "close"):
            rng.shuffle(keys)
            for key in keys:
                tick += rng.randrange(2)
                kind = KINDS[2 + key % 3] if stage == "close" else stage
                events.append([kind, key, 7, tick, stage == "close"])
        yield INITIAL, events
        yield INITIAL, events + [["acknowledge", 1, 7, tick, True]]


class LedgerHandoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(["lake", "build", "AsiStackProofs.IntegratedReferenceTrace"],
                       cwd=LEAN, check=True, timeout=180)
        subprocess.run(["lake", "env", "lean", str(HERE / "ledger_join.lean")],
                       cwd=LEAN, check=True, timeout=180)

    def compare_case(self, state, events, expected):
        prior = deepcopy(state)
        result = ledger.run(state, events, require_closed=False)
        self.assertEqual(state, prior)
        self.assertEqual(result["rejection_index"], expected["rejected"])
        self.assertEqual(result["accepted"], expected["rejected"] is None)
        size = len(events) if expected["rejected"] is None else expected["rejected"] + 1
        self.assertEqual(len(expected["states"]), size)
        for i, s in enumerate(expected["states"]):
            before = deepcopy(prior)
            step = ledger.run(prior, events[i:i + 1], require_closed=False)
            self.assertEqual(prior, before)
            self.assertEqual(step["accepted"], i != expected["rejected"])
            if not step["accepted"]:
                self.assertEqual(step["final_state"], before)
            prior = reverse_lists(s)
            self.assertEqual(step["final_state"], prior)
        self.assertEqual(result["final_state"], prior)

    def test_reachable_states_and_longer_runs(self):
        cases = list(small_cases())
        small = len(cases)
        self.assertEqual(small, 829 * 144)
        for row in CORPUS["cases"]:
            cases.append((INITIAL, row["events"]))
        long = list(longer_cases())
        cases.extend(long)
        answers = oracle(cases)
        for i, ((state, events), expected) in enumerate(zip(cases, answers, strict=True)):
            with self.subTest(case=i):
                self.compare_case(state, events, expected)
        self.assertEqual([r["rejected"] for r in answers[-len(long):]], [None, 48] * 32)
        accepted = sum(r["rejected"] is None for r in answers[:small])
        self.assertEqual(accepted, 9058)
        print(f"{small // 144} states, {small} steps ({accepted} accepted), "
              f"{len(cases) - small - len(long)} saved and {len(long)} generated sequences")

    def test_every_cut_of_long_runs_preserves_the_decision(self):
        # A handoff is not a demand to close every observation. An invalid
        # suffix must stop at the same event in the unsplit and split runs.
        checked = 0
        for state, events in longer_cases():
            full = ledger.run(state, events, require_closed=False)
            for cut in range(len(events) + 1):
                left = ledger.run(state, events[:cut], require_closed=False)
                if left["accepted"]:
                    split = ledger.run(left["final_state"], events[cut:], require_closed=False)
                    if not split["accepted"]:
                        split["rejection_index"] += cut
                else:
                    split = left
                self.assertEqual(split, full, cut)
                checked += 1
        self.assertEqual(checked, 3168)

    def test_two_plausible_endings_cannot_both_be_kept(self):
        prefix = [["attempt", 1, 7, 1, False], ["observe", 1, 7, 2, False]]
        ack = ["acknowledge", 1, 7, 3, True]
        hold = ["residualize", 1, 7, 4, True]
        cases = [(INITIAL, prefix + tail) for tail in ([ack], [hold], [ack, hold])]
        first, second, combined = oracle(cases)
        for (state, events), answer in zip(cases, (first, second, combined), strict=True):
            self.compare_case(state, events, answer)
        self.assertIsNone(first["rejected"])
        self.assertIsNone(second["rejected"])
        self.assertEqual(combined["rejected"], 3)
        self.assertEqual(combined["states"][-1], first["states"][-1])
        self.assertEqual(ledger.run(INITIAL, prefix)["reasons"], ["observed_effect_left_open"])
        self.assertTrue(ledger.run(INITIAL, prefix, require_closed=False)["accepted"])

    def test_comparison_catches_changed_input_and_stale_output(self):
        events = [["attempt", 1, 7, 1, False], ["attempt", 2, 7, 1, False],
                  ["observe", 1, 7, 2, False], ["acknowledge", 1, 7, 3, True]]
        answer, = oracle([(INITIAL, events)])
        self.compare_case(INITIAL, events, answer)
        self.assertEqual(answer["states"][1]["attempted"], [2, 1])
        # Sink lost the receipt, but the proposed comparison still claims a close.
        missing = deepcopy(events)
        missing[-1][-1] = False
        self.assertEqual(ledger.run(INITIAL, missing)["reasons"], ["terminal_without_receipt"])
        with self.assertRaises(AssertionError):
            self.compare_case(INITIAL, missing, answer)
        for i in (1, 3):
            stale = deepcopy(answer)
            stale["states"][i] = stale["states"][i - 1]
            with self.assertRaises(AssertionError):
                self.compare_case(INITIAL, events, stale)
        # A list treated as a set would silently pass this comparison.
        reversed_output = deepcopy(answer)
        reversed_output["states"][1]["attempted"].reverse()
        with self.assertRaises(AssertionError):
            self.compare_case(INITIAL, events, reversed_output)

    def test_wire_types_and_list_order(self):
        for event in (["observe", True, 7, 2, False], ["attempt", 1, 7, -1, False],
                      ["acknowledge", 1, 7, 3, 1], ["unknown", 1, 7, 1, True]):
            with self.assertRaises(ValueError):
                encode(event)
        sample = INITIAL | dict(attempted=[1, 2], observed=[2, 1])
        self.assertEqual(reverse_lists(sample)["attempted"], [2, 1])
        self.assertEqual(reverse_lists(reverse_lists(sample)), sample)
