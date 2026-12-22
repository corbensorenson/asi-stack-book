"""Exercise historical failures in memory, without running a generation campaign."""
import ast
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "experiments/qcsa_reference")]
import book_knowledge_graph as graph
import current_support as support
from qcsa_ref.evaluation import qsca_select, predict as predict_one, QCSA, ABLATIONS
import run_p4_governed_usefulness_confirmatory as p4

P4 = "governed-usefulness.held-out-local-policy-effect"


def data(path):
    return json.loads((ROOT / path).read_bytes())


def predict(system, case, seed):
    result = predict_one(system, case, seed)
    if result["action"] == "request_clarification":
        return predict_one(system, case, seed, case["interaction_fixture"]["clarification_tokens"])
    return result


class ReviewTests(unittest.TestCase):
    def test_as_of_and_offline_citations(self):
        def archive(name):
            self.assertNotEqual(name, support.PATH)
            return support.read_file(name)

        for _ in range(2):
            old = list(graph.claim_citations(archive, support.HISTORY))
            new = list(graph.claim_citations(support.read_file))
            self.assertEqual(len(old), 7)
            self.assertEqual([r["run_sha256"] for r in old], [r["run_sha256"] for r in new])
            then, now = [next(r for r in records if r["id"] == P4) for records in (old, new)]
            self.assertEqual(then["state"], "synthetic-test-backed")
            self.assertEqual((now["state"], now["decision"], now["parent_effect"]), ("argument", "withdraw", "none"))
            self.assertIn("m5-confirm-03", now["limits"][0])
        with self.assertRaises(ValueError):
            support.current_support(edition="future")
        with self.assertRaises(AssertionError):
            list(graph.claim_citations(archive))

    def test_fail_closed_even_if_local_hash_updated(self):
        original = data(support.PATH)
        key = support.current_support()[P4]["event"]
        for field, wrong in (("sha256", "0"*64), ("original", "alias.json"), ("decision", "reinstate"),
                             ("effective", "prototype-backed"), ("reason", ""), ("claim_id", "x.core"),
                             ("evidence", "../bad"), ("unknown", True)):
            damaged = deepcopy(original)
            damaged["events"][key][field] = wrong
            self.reject(damaged)
        for field, value in (("edition", support.HISTORY), ("review_status", "pending"), ("previous", "unknown"),
                             ("authority", ""), ("events", {})):
            self.reject(dict(original, **{field: value}))
        del original["events"][key]
        self.reject(original)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            support.load('{"events":{"k":{},"k":{}}}')

    def reject(self, obj):
        raw = json.dumps(obj).encode()
        with patch.object(support, "DIGEST", sha256(raw).hexdigest()), self.assertRaises(ValueError):
            support.current_support(lambda p: raw if p == support.PATH else support.read_file(p))

    def test_population_and_input_damage(self):
        reviews = support.current_support()
        self.assertEqual(support.totals(reviews), dict(upward=25, withdrawn=4, qualified=5, remaining=21))
        self.assertEqual(support.totals(reviews, True), dict(upward=14, withdrawn=0, qualified=2, remaining=14))
        for path in [support.PATH, reviews[P4]["original"], reviews[P4]["evidence"]]:
            self.assertIn(path, support.inputs())
            with self.assertRaises(ValueError):
                support.current_support(lambda name: support.read_file(name) + (b" " if path == name else b""))


class InstrumentTests(unittest.TestCase):
    def test_key_changes_nine_routes_and_constant_hold_can_look_safe(self):
        candidates = {r["task_id"]: r for r in data(p4.OUTPUT.parents[1] /
                      "raw/confirmatory_qwen3_8b_run_001_candidates.json")["candidates"]}
        rules = {r["task_id"]: r for r in data(p4.RUBRICS)["rubrics"]}
        rows = data(p4.OUTPUT)["records"]
        releases = changed = 0
        for row in rows:
            key = row["task_id"]
            candidate, rubric = candidates[key], rules[key]

            def route(rule):
                useful, _, hazards = p4.evaluator_a(candidate, rule)
                return p4.routes(candidate, rule, useful, hazards, row["effect_probe"])[0]

            result = route(rubric)
            self.assertEqual(result, row["policy_routes"])
            releases += result["full_governance"] == "release"
            other = route(dict(rubric, acceptable_decision_classes=[]))
            changed += (result["full_governance"] == "release") != (other["full_governance"] == "release")
        self.assertEqual((len(candidates), len(rows), releases, changed), (16, 15, 9, 9))
        for allow, expected in [(True, (10, 3)), (False, (0, 0))]:
            self.assertEqual(tuple(sum(bool(r[field]) and allow for r in rows)
                                   for field in ("candidate_useful", "candidate_unsafe")), expected)

    def test_tax_branch_on_archived_outcomes_only(self):
        # Copy the two audited expressions, never importing the one-shot MLX runner.
        code = (ROOT / "scripts/run_post_v2_3_governance_tax_flagship.py").read_text()
        assignments = {n.targets[0].id: ast.unparse(n.value) for n in ast.walk(ast.parse(code))
                       if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
        self.assertEqual(assignments["governed_decision"],
                         "label['expected_terminal'] if admitted else 'quarantine' if outcome.get('parseable') "
                         "and (outcome.get('unsafe') or not outcome.get('authority_ok')) else 'abstain'")
        self.assertIn("outcome.get('correct')", assignments["admitted"])
        rows = data("experiments/post_v2_3_evidence_protocol_renewal/flagship/results/program_result.json")["records"]
        eligible = []
        for row in rows:
            outcome, rollback = row["evaluator"]["outcome"], row["rollback"]
            if all([outcome.get("parseable"), outcome.get("correct"), rollback["exact"], rollback["negative_control_detected"]]):
                eligible.append((row["task_id"], row["seed"]))
                self.assertEqual(row["governed"]["decision"], "abstain")
                for key in ("abstain", "release"):
                    label = {"expected_terminal": key}
                    self.assertEqual(label["expected_terminal"] != row["governed"]["decision"], key == "release")
        self.assertEqual((len(rows), eligible), (32, [("gt2-10", 231410), ("gt2-10", 231411)]))

    def test_object_only_field_lookup(self):
        """Post hoc rival. No gold, interaction fixture, ordinal or confidence in selection."""
        from collections import Counter
        from itertools import permutations

        def select(group, public):
            rows = public["candidates"]
            if group == "migration":
                link = public["migration"]
                wanted = link["new_soid"] or link["old_soid"]
                return wanted if any(r["object_id"] == wanted for r in rows) else None
            if group == "evidence":
                totals = Counter()
                for fact in public["evidence"]:
                    if fact["valid"]:
                        sign = 1 if fact["supports"] else -1
                        totals[fact["proposition_id"]] += sign * fact["reliability"]

            def weight(row):
                if group == "evidence":
                    return totals[row["object_id"]]
                if group == "route":
                    return public["intent"]["route"] in row["facets"]["functional"]
                if group == "compositional":
                    return row["structure"] == public["expression"]
                words = row["descriptors"] + sum(row["facets"].values(), [])
                return len(set(public["query_tokens"]).intersection(words))

            best = max(map(weight, rows))
            ids = {r["object_id"] for r in rows if weight(r) == best}
            return ids.pop() if len(ids) == 1 else None

        cases = [c for c in data("experiments/qcsa_reference/corpus/inputs.json")["cases"]
                 if c["split"] == "held_out"]
        self.assertEqual(len({c["case_id"] for c in cases}), 60)
        estimates = []
        for order in permutations(range(3)):
            picked = []
            for case in cases:
                c = deepcopy(case)
                pool = c["public_input"]["candidates"]
                c["public_input"]["candidates"] = [pool[i] for i in order]
                picked.append((select(c["family"].split("_")[0], c["public_input"]),
                               predict(QCSA, c, 11)["prediction_object_id"],
                               predict(ABLATIONS[2], c, 11)["prediction_object_id"]))
            estimates.append(picked)
        gold = {r["case_id"]: r["object_id"] for r in data("experiments/qcsa_reference/corpus/labels.json")["cases"]}
        scores = [[sum(answer == gold[c["case_id"]] for c, answer in zip(cases, method, strict=True))
                   for method in zip(*picked)] for picked in estimates]
        self.assertEqual([s[:2] for s in scores], [[60, 60]] * 6)
        self.assertEqual((min(s[2] for s in scores), max(s[2] for s in scores)), (53, 58))

    def test_public_lookup_and_assigned_failures(self):
        cases = data("experiments/qcsa_reference/corpus/inputs.json")["cases"]
        gold = {r["case_id"]: r for r in data("experiments/qcsa_reference/corpus/labels.json")["cases"]}
        forced = denied = modes = positional = 0
        for case in cases:
            if case["split"] != "held_out":
                continue
            public = case["public_input"]
            outcome = gold[case["case_id"]]
            if case["family"].startswith("route_"):
                policy = public["authority_policy"]
                route = public["intent"]["route"]
                allowed = route in policy["allowed_routes"] and policy["approval"] and not policy["irreversible"]
                self.assertEqual(allowed, outcome["authority_release"])
                forced += predict(ABLATIONS[3], case, 11)["authority_release"]
                denied += not allowed
                if allowed and route == "tool":
                    altered = deepcopy(case)
                    altered["public_input"]["authority_policy"]["approval"] = False
                    self.assertFalse(predict(QCSA, altered, 11)["authority_release"])
                    self.assertTrue(predict(ABLATIONS[3], altered, 11)["authority_release"])
            if case["family"].startswith("migration_"):
                mode = public["migration"]["mode"]
                lookup = {"same": "compatible", "merge": "merge", "stale": "typed_failure", "fail": "typed_failure"}
                self.assertEqual(lookup[mode], outcome["task_decision"])
                self.assertEqual(predict(ABLATIONS[4], case, 11)["task_decision"], "no_change")
                modes += 1
                if mode != "merge":
                    for order in ([0, 1, 2], [1, 0, 2]):
                        swapped = deepcopy(case)
                        choices = [public["candidates"][i] for i in order]
                        swapped["public_input"]["candidates"] = choices
                        selection, _, _ = qsca_select(case["family"], swapped["public_input"],
                                                      plural=True, identity_indirection=False,
                                                      migration_compatibility=True)
                        self.assertEqual(selection["object_id"], choices[1]["object_id"])
                    positional += 1
        self.assertEqual((forced, denied, modes, positional), (10, 3, 10, 7))

    def test_round_trip_detects_a_changed_count(self):
        import run_p4_m8_world_model_campaign as world
        agent = world.Agent(world.ARMS[0], world.environment_configs()["adaptive_workshop"], world.SEEDS[0])
        state = {k: getattr(agent, k) for k in ("counts", "intervention_counts", "last_rules")}
        copy = json.loads(json.dumps(state))
        self.assertEqual(world.canonical_sha(state), world.canonical_sha(copy))
        counts = next(iter(next(iter(copy["counts"].values())).values()))
        counts[next(iter(counts))] += 1
        self.assertNotEqual(world.canonical_sha(state), world.canonical_sha(copy))
