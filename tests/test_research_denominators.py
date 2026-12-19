"""Offline checks for the routing and paired citation claims in the Reader.

From the repository root:
    python3 -m unittest discover -s tests -p test_research_denominators.py -v

No model execution, new grading policy or edits to historical records.
"""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from itertools import product
from math import comb
from pathlib import Path
import unittest

from experiments.scifact_three_papers.score import decide
from scripts.post_v2_1_p2_evaluator import normalize
from scripts.scifact_certification import certification_failures, paired_summary


ROOT = Path(__file__).resolve().parents[1] / "experiments"
ROUTING = ROOT / "post_v2_1_evidence_program/p2"
CITATIONS = ROOT / "scifact_three_papers"
RETRIEVAL = ROOT / "scifact_retrieval_followup"


def load(path):
    return json.loads(path.read_bytes())


def index_unique(rows, key, expected):
    indexed = {row[key]: row for row in rows}
    if len(indexed) != expected or len(indexed) != len(rows):
        raise ValueError(f"Expected {expected} unique {key} records")
    return indexed


def output_shape(raw, *, diversity=False):
    """Describe output structure separately from the frozen normalized-string score."""
    text = raw.strip()
    if text.startswith("<think>"):
        _, closed, text = text.partition("</think>")
        if not closed or not text.strip():
            return "incomplete"
    if not text.strip():
        return "incomplete"
    if not diversity:
        return "final"
    try:
        values = json.loads(text)
    except ValueError:
        return "malformed"
    if not isinstance(values, list) or len(values) != 3 or not all(
        isinstance(item, str) and item.strip() for item in values
    ):
        return "malformed"
    return "duplicate" if len(set(values)) != 3 else "three distinct"


class RetainedInputs(unittest.TestCase):
    def test_original_files(self):
        # Revision 77cf530f8. A score-preserving change is still a different input.
        # The original routing result pins each scored generation. The threshold
        # record pins the 537 development examples used for policy selection.
        expected = {
            "post_v2_1_evidence_program/p2/input/corpus.json": "b18c8971d736759bdc2c6a22efe9c7095cb6ea1c69843ec180244b178c194f03",
            "post_v2_1_evidence_program/p2/results/validation.json": "c2c8803f5bcae4da6b88a799a80f74d0ba7e8b86234b2606b1c885201e73d2a6",
            "scifact_citation_check/development.jsonl": "ebc4e2f7c70fecf06255672fb757ce391ab73b39ca0066ce3149ab2579fef3ce",
            "post_v2_1_evidence_program/p2/results/test.json": "384ccb9d73fd860fd96b1cbba4f66a191055a6bb2db42ec09261fe475cc3b1e5",
            "scifact_citation_check/reserved.jsonl": "95072278d290e161267e545b9537b183f467d8f2b4912e2c08e123a95e950e2f",
            "scifact_citation_check/thresholds.json": "d07aa574bd857533a98c4ad61d531ec826263600133799c62807ba510e904f16",
            "scifact_citation_check/results.json": "6b2bc735ddb6b823b08ed5afe38ed6dbd9a5307b95ca52fa44e248640bb575d6",
            "scifact_retrieval_followup/cases.json": "b1f2dc14f25c5f732ef1cbccff878d73baeed5951c9f479bc49c6d8d44994927",
            "scifact_retrieval_followup/ceiling.json": "9a354e9b8b595d596f95b77bb7d35ee9696136ebc8a898ab2cfdef40966be1a1",
            "scifact_retrieval_followup/results.json": "88141d1942d02989af9cb07046858abd071501c2099081df40730c2354ea6503",
            "scifact_three_papers/observations.json": "ad400a953b293c72db8ff672bf9b1cf9a29b62af354803b5124d49d9d41e4578",
            "scifact_three_papers/results.json": "cdc7dcdc97f0db428cdede74e1779732309f1d2d8fe92ca9457a45aad1e1970d",
            "p5_u1_governed_repository_change/results/2026-11-20-conventional-comparison.json": "d8e6d23c5f619e082e46a6c75d88e205d15e274e79dc5f36916309c65836ea62",
            "cross_owner_git/results.json": "4d0b8caed6c7ca19a46d4c95a0aa2d33ee7de813986dbbab45b9d7e47b78c8b4",
            "cross_owner_git/recovery/scores.json": "d96c7db9a12b1d5837c4501fd143d838d693d63942b82dd45c1849884dcf5673"
        }
        for name, digest in expected.items():
            with self.subTest(path=name):
                self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest)


class RoutingDenominators(unittest.TestCase):
    def test_output_controls(self):
        self.assertEqual(output_shape('["a","b","c"]', diversity=True), "three distinct")
        self.assertEqual(output_shape('["a","b",', diversity=True), "malformed")
        self.assertEqual(output_shape('["a","a","c"]', diversity=True), "duplicate")
        incomplete = "<think>unfinished"
        self.assertEqual(output_shape(incomplete), "incomplete")
        self.assertTrue(normalize(incomplete))  # historical parse_failure tests emptiness
        self.assertEqual(output_shape("<think>draft</think>"), "incomplete")
        for raw, correct in [("Final: 43", True), ("Final: 42", False)]:
            self.assertEqual(output_shape(raw), "final")
            self.assertEqual(normalize(raw) == normalize("43"), correct)

    def test_calls_slots_routes_and_deliveries(self):
        result = load(ROUTING / "results/test.json")
        corpus = load(ROUTING / "input/corpus.json")["requests"]
        requests = index_unique([r for r in corpus if r["split"] == "test"], "request_id", 60)
        records = index_unique(result["model_evaluated_records"], "request_id", 60)
        self.assertEqual(requests.keys(), records.keys())
        roles = ("generalist", "specialist_alpha", "specialist_beta", "diversity")
        shapes, decisions = Counter(), Counter()
        calls = slots = matches = hits = parse_failures = 0
        for key, record in records.items():
            request = requests[key]
            self.assertCountEqual([c["role"] for c in record["model_calls"]], roles)
            raw = []
            for role in roles:
                path = ROUTING / "artifacts/model_outputs" / f"{key}-{role}.txt"
                self.assertEqual(record["model_output_paths"][role], path.relative_to(ROOT.parent).as_posix())
                data = path.read_bytes()
                raw.append(data)
                self.assertTrue(data.strip().startswith(b"<think>"))
                self.assertNotIn(b"</think>", data)
                shapes[output_shape(data.decode(), diversity=role == "diversity")] += 1
            calls += len(raw)
            copies = [(ROUTING / "artifacts/model_outputs" / f"{key}-diversity-{i}.txt").read_bytes()
                      for i in (1, 2, 3)]
            self.assertEqual(copies, [raw[-1]] * 3)
            candidates = raw[:3] + copies
            self.assertEqual(len(set(candidates)), 4)
            evaluations = record["candidate_evaluations"]
            self.assertEqual(len(evaluations), len(candidates))
            for data, score in zip(candidates, evaluations):
                self.assertEqual(hashlib.sha256(data).hexdigest(), score["candidate_sha256"])
                value = normalize(data.decode())
                self.assertEqual(value, score["observed"])
                self.assertEqual(value == normalize(str(request["answer_key"])), score["correct"])
                self.assertEqual(not value, score["parse_failure"])
                slots += 1
                hits += score["correct"]
                parse_failures += score["parse_failure"]
            learned, = [r for r in record["routing"] if r["arm"] == "learned"]
            action = learned["selected_action"]
            right_route = action == request["gold_action"]
            self.assertEqual(learned["route_correct"], right_route)
            matches += right_route
            if action in ("abstain", "clarify"):
                right_answer = right_route
            else:
                index = 0 if action == "fallback" else roles[:3].index(action)
                right_answer = evaluations[index]["correct"]
            self.assertEqual(learned["answer_correct"], right_answer)
            if right_answer:
                decisions[action] += 1
        self.assertEqual(calls, result["model_calls"])
        self.assertEqual((calls, slots, matches, hits, parse_failures), (240, 360, 59, 0, 0))
        self.assertEqual(shapes, {"incomplete": 240})
        self.assertEqual(decisions, {"abstain": 10, "clarify": 10})

    def test_missing_or_duplicate_request(self):
        rows = load(ROUTING / "results/test.json")["model_evaluated_records"]
        for corrupt in (rows[:-1], rows[:-1] + [rows[0]]):
            with self.assertRaises(ValueError):
                index_unique(corrupt, "request_id", 60)


class DecisionExamples(unittest.TestCase):
    """Constructed comparisons in the reference chapters, with no fitted scores."""

    def test_four_outcomes_need_the_original_pairing(self):
        first = {"a": 1, "b": 1, "c": 0, "d": 0}

        def comparison(second):
            if second.keys() != first.keys():
                raise ValueError("missing or unmatched case")
            return Counter((first[key], second[key]) for key in first)

        for second, rescues in [(first, 0), ({"d": 1, "c": 1, "a": 0, "b": 0}, 2)]:
            self.assertEqual(sum(first.values()), sum(second.values()))
            counts = comparison(second)
            self.assertEqual(counts[0, 1], rescues)
            self.assertEqual(counts[1, 0], rescues)
            print(f"both score 2/4, rescues {rescues}, lost successes {counts[1, 0]}")
        with self.assertRaises(ValueError):
            comparison({"b": 1, "a": 1, "d": 0, "e": 0})

    def test_cost_already_charged_can_reverse_the_choice(self):
        benefits, losses = (9, 6), (2, 0)
        net = tuple(x - y for x, y in zip(benefits, losses, strict=True))
        repeated = tuple(x - y for x, y in zip(net, losses, strict=True))
        self.assertEqual(net, (7, 6))
        self.assertEqual(repeated, (5, 6))
        print(f"charged once {net}, same loss charged twice {repeated}")

    def test_another_copy_of_a_judgment_does_not_split_the_tie(self):
        # Each possible winner is equally likely. One best guess per
        # distinguishable group is correct in one world in that group.
        high_bit = [winner // 8 for winner in range(16)]
        next_bit = [(winner // 4) % 2 for winner in range(16)]
        for reports, bits in [([high_bit], 1), ([high_bit, high_bit], 1),
                              ([high_bit, next_bit], 2)]:
            groups = Counter(zip(*reports, strict=True))
            self.assertEqual(set(groups.values()), {16 // (2 ** bits)})
            self.assertEqual(len(groups), 2 ** bits)
            error = 1 - Fraction(len(groups), 16)
            lower_bound = 1 - Fraction(bits + 1, 4)
            self.assertGreaterEqual(error, lower_bound)
            self.assertEqual(error, Fraction(7, 8) if bits == 1 else Fraction(3, 4))
            print(f"reports {len(reports)}, bits {bits}, error {error}, lower bound {lower_bound}")

    def test_changing_update_order_changes_the_state(self):
        def apply(steps):
            state = 1
            for step in steps:
                state = step(state)
            return state

        steps = [lambda x: x + 1, lambda x: 2 * x]
        self.assertEqual((apply(steps), apply(reversed(steps))), (4, 3))
        print("add then double gives 4, double then add gives 3")


class RoutingPriceExample(unittest.TestCase):
    """Invented outcomes in the matched-price exercise, separate from saved runs."""

    @staticmethod
    def distribution(both, cheap_only, strong_only, neither, replacements):
        # Choose one subset of distinct requests, with no label access.
        counts = both, cheap_only, strong_only, neither
        if min(counts) < 0 or sum(counts) != 100 or not 0 <= replacements <= 100:
            raise ValueError("expected 100 paired requests and a feasible subset")
        if both + cheap_only != 70 or both + strong_only != 86:
            raise ValueError("paired outcomes disagree with the example")
        outcomes = Counter()
        for fixes in range(min(replacements, strong_only) + 1):
            for breaks in range(min(replacements - fixes, cheap_only) + 1):
                ties = replacements - fixes - breaks
                ways = comb(strong_only, fixes) * comb(cheap_only, breaks) * comb(both + neither, ties)
                if ways:
                    outcomes[70 + fixes - breaks] += ways
        return outcomes

    def test_same_totals_allow_different_random_comparisons(self):
        for pairs, ceiling, tail in [((70, 0, 16, 14), 86, 171), ((56, 14, 30, 0), 95, 1050)]:
            scores = self.distribution(*pairs, 25)
            total = sum(scores.values())
            self.assertEqual(total, comb(100, 25))
            self.assertEqual(sum(k * n for k, n in scores.items()), 74 * total)
            self.assertEqual(max(scores), ceiling)
            self.assertTrue(scores[74] and scores[75])
            chance = Fraction(sum(n for k, n in scores.items() if k >= 78), total)
            self.assertEqual(round(chance * 10000), tail)
            print(f"overlap {pairs[0]}, mean 74, ceiling {ceiling}, "
                  f"fraction scoring at least 78: {float(chance):.2%}")

    def test_a_second_call_changes_the_budget(self):
        budget, cheap, strong = 200, 1, 5
        for incremental, count, mean in [(strong - cheap, 25, 74), (strong, 20, Fraction(366, 5))]:
            self.assertEqual((budget - 100 * cheap) // incremental, count)
            self.assertEqual(100 * cheap + count * incremental, budget)
            for pairs in [(70, 0, 16, 14), (56, 14, 30, 0)]:
                scores = self.distribution(*pairs, count)
                self.assertEqual(sum(scores.values()), comb(100, count))
                self.assertEqual(sum(k * n for k, n in scores.items()), mean * comb(100, count))
            print(f"increment {incremental}, strong calls {count}, expected correct {float(mean):g}")

    def test_reject_missing_pair_changed_outcome_or_impossible_subset(self):
        for case in [(70, 0, 16, 13, 25), (70, 0, 15, 15, 25), (56, 14, 30, 0, 101)]:
            with self.assertRaises(ValueError):
                self.distribution(*case)


class AttemptCosts(unittest.TestCase):
    """Distinguish the work actually recorded from a price for a hypothetical policy."""

    def test_routing_time_by_phase_request_and_role(self):
        from decimal import Decimal

        corpus = load(ROUTING / "input/corpus.json")["requests"]
        roles = {"generalist", "specialist_alpha", "specialist_beta", "diversity"}
        seen = set()
        for phase, n, times, remainder in (
            ("validation", 5, ("41.583408", "41.909555", "42.117398", "42.260277"), "3.292159"),
            ("test", 60, ("524.471109", "529.220613", "531.038323", "530.991286"), "40.830620"),
        ):
            run = load(ROUTING / f"results/{phase}.json")
            ids = [r["request_id"] for r in corpus if r["split"] == phase]
            routes = index_unique(run["route_records"], "request_id", 60)
            requests = index_unique(run["model_evaluated_records"], "request_id", n)
            self.assertEqual(ids, list(routes))
            self.assertEqual(ids[:n], list(requests))
            self.assertTrue(seen.isdisjoint(ids))
            seen.update(ids)
            bill, credited = Counter(), Counter()
            for key, row in requests.items():
                calls = index_unique(row["model_calls"], "role", 4)
                self.assertEqual(calls.keys(), roles)
                policy, = [r for r in row["routing"] if r["arm"] == "learned"]
                self.assertEqual(policy["selected_action"], routes[key]["selected_action"])
                for role, call in calls.items():
                    time = Decimal(str(call["wall_seconds"]))
                    self.assertTrue(time.is_finite() and time > 0)
                    bill[role] += time
                    if policy["answer_correct"]:
                        credited[policy["selected_action"]] += time
            self.assertEqual(run["model_calls"], n * 4)
            labels = ["generalist", "specialist_alpha", "specialist_beta", "diversity"]
            self.assertEqual(bill, dict(zip(labels, map(Decimal, times))))
            self.assertEqual(Decimal(str(run["wall_seconds"])) - sum(bill.values()), Decimal(remainder))
            if phase == "test":
                self.assertEqual(credited, {"abstain": Decimal("354.824877"), "clarify": Decimal("356.075982")})
                self.assertEqual(run["known_harm_regression"]["new_empirical_calls"], 0)
            print(f"{phase} · {n} requests with calls · {n*4} generations · "
                  f"{sum(bill.values())} s in generation · {remainder} s outside those timers")

    def test_cohort_separation_from_prior_search(self):
        # Repeat the recorded exclusions on retained IDs. No completeness claim about the external archive.
        prior = index_unique(load(RETRIEVAL / "cases.json")["cases"], "id", 65)
        earlier = {170, 263, *prior}
        for file, n in (("development", 537), ("reserved", 299)):
            text = (ROOT / "scifact_citation_check" / f"{file}.jsonl").read_text()
            earlier.update(index_unique([json.loads(x) for x in text.splitlines()], "id", n))
        prior_docs = {doc for r in prior.values() for doc in r["group_docs"]}
        cases = index_unique(load(CITATIONS / "observations.json")["cases"], "id", 213)
        self.assertTrue(earlier.isdisjoint(cases))
        for row in cases.values():
            self.assertTrue(row["group_docs"])
            self.assertTrue(prior_docs.isdisjoint(row["group_docs"]))

    def test_charge_every_rank_even_when_held_or_unselected(self):
        runs = index_unique(load(CITATIONS / "observations.json")["cases"], "id", 213)
        results = index_unique(load(CITATIONS / "results.json")["cases"], "id", 213)
        self.assertEqual(results.keys(), runs.keys())
        charges, selected, certified, by_rank = Counter(), Counter(), Counter(), Counter()
        readings = set()
        for key, row in runs.items():
            candidates = row["candidates"]
            index_unique(candidates, "doc", 3)
            choice = results[key]["arms"]["three"]
            # The selector can see scores and input order. Hide all annotations and
            # check that the same document and verdict survive on every claim.
            masked = decide([dict(c, annotation=None) for c in candidates])
            for field in ("rank", "verdict", "doc", "cited", "tokens", "readings"):
                self.assertEqual(masked[field], choice[field])
            rank = choice["rank"]
            selected[rank] += 1
            certified[rank] += choice["outcome"] == "justified"
            for j, c in enumerate(candidates, 1):
                self.assertEqual(len(c["tokens"]), 2)
                for view, cost in enumerate(c["tokens"]):
                    self.assertTrue(type(cost) is int and 0 < cost <= 256)
                    readings.add((key, c["doc"], view))
                    charges["selected" if j == rank else "other"] += cost
                    by_rank[j] += cost
            self.assertEqual(sum(sum(c["tokens"]) for c in candidates), choice["tokens"])
        self.assertEqual(len(readings), 1278)
        self.assertEqual(selected, {1: 87, 2: 59, 3: 67})
        self.assertEqual(certified, {1: 21, 2: 3, 3: 0})
        self.assertEqual(by_rank, {1: 61267, 2: 63259, 3: 61056})
        self.assertEqual(charges, {"selected": 63001, "other": 122581})
        self.assertEqual(sum(charges.values()) - by_rank[1], 124315)
        print("SciFact · 1,278 readings · 63,001 tokens on selected papers · "
              "122,581 on the rest · 124,315 additional tokens over the shared first rank")

    def test_shared_first_rank_and_answer_key_are_not_an_independent_replay(self):
        # A re-score of the same observation shares its input even when the scorer differs.
        runs = index_unique(load(CITATIONS / "observations.json")["cases"], "id", 213)
        first = {(key, row["candidates"][0]["doc"], i) for key, row in runs.items() for i in range(2)}
        wide = {(key, c["doc"], i) for key, row in runs.items() for c in row["candidates"] for i in range(2)}
        self.assertEqual(len(first & wide), 426)
        self.assertEqual(len(wide - first), 852)
        self.assertEqual(len(first | wide), 1278)
        # Choice survives hiding the key. Certification does not.
        for width, n in ((1, 21), (3, 24)):
            decisions = [r["candidates"][:width] for r in runs.values()]
            self.assertEqual(sum(decide(c)["outcome"] == "justified" for c in decisions), n)
            self.assertFalse(any(decide([dict(x, annotation=None) for x in c])["outcome"] == "justified"
                                 for c in decisions))


    def test_fallback_availability_is_not_an_independent_replication(self):
        from experiments.matched_publication_boundary.score import score
        from scripts.validate_observation_trust import global_independence_admitted

        base = ROOT / "matched_publication_boundary"
        rows = load(base / "observations.json")
        index_unique(rows, "id", 96)
        self.assertEqual(score(rows), load(base / "results.json"))
        for source, n in (("shared", 0), ("separate", 8)):
            exact = [r for r in rows if r["effect"] == "exact" and r["primary"] == "down"
                     and r["fallback"] == source]
            index_unique(exact, "task", 8)
            for arm in ("direct", "gateway"):
                self.assertEqual(sum(r["arms"][arm]["closed"] for r in exact), n)
        # Shared storage and operator are a declared assumption from run.py.
        # The rule tests that assumption's consequence. It cannot discover omitted common causes.
        pair = {"left_root": 1, "right_root": 2, "common_cause_present": True}
        self.assertFalse(global_independence_admitted(pair))
        # Counterfactual control. Hiding a real shared cause would wrongly admit the claim.
        self.assertTrue(global_independence_admitted(dict(pair, common_cause_present=False)))
        self.assertFalse(global_independence_admitted(dict(pair, right_root=1, common_cause_present=False)))

    def test_terminal_ratings_and_later_instrument_corrections_have_distinct_scopes(self):
        root = ROOT.parent
        audit = load(root / "evidence_quality/negative_result_rehabilitation.json")
        rows = index_unique(audit["records"], "transition_path", 90)
        self.assertEqual(Counter(r["assigned_n_level"] for r in rows.values()), {"N0": 1, "N1": 15, "N2": 74})
        history = root / "evidence_transitions/post_v2_3"
        correction = load(history / "instrument_failure_supersession.json")
        for rec in index_unique(correction["records"], "campaign_id", 2).values():
            path = rec["original_transition_path"]
            digest = hashlib.sha256((root / path).read_bytes()).hexdigest()
            self.assertEqual(rec["original_transition_sha256"], digest)
            self.assertEqual(rows[path]["transition_sha256"], digest)
            self.assertEqual(rows[path]["assigned_n_level"], "N1")
            self.assertEqual(rec["superseding_protocol_outcome"], "instrument_inadequate_recampaign_required")
            self.assertIsNone(rec["claim_outcome"])
            self.assertIs(rec["claim_attempt_counted"], False)
            self.assertTrue(rec["required_recampaign_changes"])
        invalid, = [r for r in rows.values() if r["assigned_n_level"] == "N0"]
        self.assertEqual(invalid["claim_id"], "residual-verifier-capacity.heldout-pressure-effect")
        refuted = Counter(r["assigned_n_level"] for r in rows.values() if r["historical_transition_effect"] == "refuted")
        self.assertEqual(refuted, {"N1": 1, "N2": 2})
        for row in rows.values():
            self.assertTrue(row["competence_audit"]["required_next_action"].strip())
            self.assertEqual(row["support_state_effect"], "none")


class CitationDenominators(unittest.TestCase):
    def test_paired_release_flows(self):
        result = load(CITATIONS / "results.json")
        observations = load(CITATIONS / "observations.json")
        readings = index_unique(observations["cases"], "id", 213)
        outcomes = index_unique(result["cases"], "id", 213)
        self.assertEqual(readings.keys(), outcomes.keys())
        diagnostics = certification_failures(result, observations)
        transitions = Counter()
        totals = {"first": Counter(), "three": Counter()}
        for key, row in outcomes.items():
            candidates = readings[key]["candidates"]
            self.assertEqual(len(candidates), 3)
            pair = []
            for arm, width in (("first", 1), ("three", 3)):
                score = decide(candidates[:width])
                self.assertEqual(row["arms"][arm], score)
                totals[arm].update({score["outcome"]: 1, "tokens": score["tokens"], "readings": score["readings"]})
                reason = diagnostics["cases"].get(str(key), {}).get(arm)
                pair.append(reason or score["outcome"])
            transitions[tuple(pair)] += 1
            self.assertEqual(diagnostics["paired_cases"][str(key)], dict(zip(("first", "three"), pair)))
        self.assertEqual({(a, b): n for a, counts in diagnostics["paired_outcomes"].items()
                          for b, n in counts.items()}, transitions)
        self.assertEqual(totals, result["totals"])
        self.assertEqual((totals["first"]["readings"], totals["three"]["readings"]), (426, 1278))
        for idx, expected in enumerate(((21, 33, 6, 8, 5, 140), (24, 57, 12, 8, 4, 108))):
            labels = ("justified", "unjudged_paper", "pooled_agreement", "incomplete_highlights",
                      "label_disagreement", "held")
            marginal = Counter()
            for pair, count in transitions.items():
                marginal[pair[idx]] += count
            self.assertEqual(marginal, dict(zip(labels, expected)))
        self.assertEqual(transitions["held", "held"], 108)
        self.assertEqual(transitions["held", "justified"], 2)
        self.assertEqual(transitions["unjudged_paper", "justified"], 1)
        self.assertEqual(transitions["justified", "justified"], 21)

    def test_fewer_disagreements_need_not_mean_more_corrections(self):
        data = certification_failures(load(CITATIONS / "results.json"), load(CITATIONS / "observations.json"))
        pairs = data["paired_cases"]
        changed = {int(key) for key, row in pairs.items()
                   if row["first"] == "label_disagreement" and row["three"] != "label_disagreement"}
        self.assertEqual({291, 862, 1066}, changed)
        self.assertTrue(all(pairs[str(k)]["three"] == "unjudged_paper" for k in changed))
        self.assertEqual({207, 824}, {int(key) for key, row in pairs.items()
                                     if row == {"first": "held", "three": "label_disagreement"}})
        self.assertEqual("incomplete_highlights", pairs["97"]["three"])
        self.assertIn("3 moved to unjudged papers", paired_summary(data))

    def test_rejects_swapped_dispositions_even_when_all_totals_match(self):
        data = load(CITATIONS / "results.json")
        cases = index_unique(data["cases"], "id", 213)
        held, released = (cases[key]["arms"]["first"] for key in (7, 117))
        self.assertEqual(("held", "justified"), (held["outcome"], released["outcome"]))
        held["outcome"], released["outcome"] = released["outcome"], held["outcome"]
        with self.assertRaisesRegex(ValueError, "outcome disagrees"):
            certification_failures(data, load(CITATIONS / "observations.json"))

    def test_credited_citation_requires_all_human_highlights(self):
        for change in (None, {"provenance": "pooling"}, {"sentences": []}, {"sentences": [0, 1, 2]}):
            with self.subTest(change=change):
                observed = load(CITATIONS / "observations.json")
                paper = index_unique(observed["cases"], "id", 213)[1318]["candidates"][1]
                paper["annotation"] = None if change is None else {**paper["annotation"], **change}
                with self.assertRaisesRegex(ValueError, "1318 three outcome disagrees"):
                    certification_failures(load(CITATIONS / "results.json"), observed)

    def test_missing_or_duplicate_claim(self):
        for index in range(2):
            inputs = [load(CITATIONS / name) for name in ("results.json", "observations.json")]
            rows = inputs[index]["cases"]
            for corrupt in (rows[:-1], rows[:-1] + [rows[0]]):
                inputs[index]["cases"] = corrupt
                with self.assertRaisesRegex(ValueError, "213 unique"):
                    certification_failures(*inputs)

    def test_original_interval_and_decision(self):
        from experiments.scifact_three_papers.score import summarize
        result = summarize(load(CITATIONS / "observations.json"))
        self.assertEqual(result, load(CITATIONS / "results.json"))
        self.assertEqual(result["interval"], [0.0, 3.2])
        self.assertEqual((result["gained"], result["lost"]), (3, 0))
        self.assertEqual(result["totals"]["three"]["unsupported"] -
                         result["totals"]["first"]["unsupported"], 29)

    def test_veto_costs_on_separate_299_claim_cohort(self):
        from fractions import Fraction
        from experiments.scifact_citation_check import score

        thresholds = load(score.HERE / "thresholds.json")
        self.assertEqual(score.select(score.load("development")), thresholds)
        rows = score.load("reserved")
        index_unique(rows, "id", 299)
        study = score.evaluate(rows, thresholds["policies"])
        self.assertEqual(study, load(score.HERE / "results.json"))
        flows = Counter((r["pool_triage"][1], r["agreement_triage"][1]) for r in study["cases"])
        self.assertEqual(flows, {("held", "held"): 212, ("exact", "exact"): 1,
                                 ("contains", "contains"): 21, ("unsupported", "unsupported"): 30,
                                 ("unsupported", "held"): 20, ("contains", "held"): 15})
        for policy in study["outcomes"].values():
            self.assertEqual(policy["publication"]["held"], 299)
            self.assertIsNone(policy["publication"]["error_fraction_interval"])
        saved, lost = flows["unsupported", "held"], flows["contains", "held"]
        referrals = saved + lost
        self.assertEqual(Fraction(lost, saved), Fraction(3, 4))
        # Hypothetical equal harm/benefit. Five units of net benefit disappear
        # when each additional referral costs more than one seventh of a unit.
        self.assertEqual(Fraction(saved - lost, referrals), Fraction(1, 7))
        self.assertLess(saved - lost - referrals * Fraction(1, 5), 0)


class CitationRetrieval(unittest.TestCase):
    """Follow the 65 earlier cases. The ceiling uses saved annotation flags."""

    def setUp(self):
        self.data = load(RETRIEVAL / "cases.json")
        self.rows = index_unique(self.data["cases"], "id", 65)

    def test_followup_claim_and_paper_boundaries(self):
        later = index_unique(load(CITATIONS / "observations.json")["cases"], "id", 213)
        self.assertTrue(self.rows.keys().isdisjoint(later))
        self.assertTrue({170, 263}.isdisjoint(later))
        earlier_groups = {doc for c in self.rows.values() for doc in c["group_docs"]}
        later_groups = {doc for c in later.values() for doc in c["group_docs"]}
        self.assertEqual((len(earlier_groups), len(later_groups)), (112, 379))
        self.assertTrue(earlier_groups.isdisjoint(later_groups))
        # Descriptive only. Neither this overlap check nor the grouping rule
        # can exclude shared catalog, model, or pretraining exposure.
        returned = {r["doc"] for c in self.rows.values() for r in c["arms"].values()}
        candidates = {r["doc"] for c in later.values() for r in c["candidates"]}
        self.assertEqual((len(returned), len(candidates)), (74, 573))
        self.assertTrue(returned.isdisjoint(candidates))

    def test_where_credit_was_lost(self):
        audit = load(RETRIEVAL / "ceiling.json")
        notes = index_unique(audit["cases"], "id", 65)
        self.assertEqual(notes.keys(), self.rows.keys())
        self.assertEqual(Counter(row["ceiling"] for row in notes.values()), {
            "certifiable": 38, "no eligible human paper": 20, "no highlight set fits": 7,
        })
        eligible, retrieved, covered, released = set(), set(), set(), set()
        reasons = Counter()
        for key, note in notes.items():
            row = self.rows[key]["arms"]["tfidf_tfidf"]
            self.assertEqual(row["outcome"], note["outcome"])
            self.assertEqual(row["complete"], note["complete"])
            self.assertEqual(row["human_doc"], note["returned_human"])
            self.assertEqual(bool(note["possible_papers"]), note["ceiling"] == "certifiable")
            self.assertEqual(row["doc"] in note["possible_papers"], note["returned_certifiable"])
            if note["possible_papers"]:
                eligible.add(key)
            if note["returned_certifiable"]:
                retrieved.add(key)
            if row["complete"]:
                covered.add(key)
            if row["outcome"] == "justified":
                released.add(key)
            if row["outcome"] == "unsupported":
                reasons[note["reason"]] += 1
        self.assertTrue(released < covered < retrieved < eligible <= self.rows.keys())
        self.assertEqual(tuple(map(len, (eligible, retrieved, covered, released))), (38, 12, 7, 4))
        held = [self.rows[k]["arms"]["tfidf_tfidf"] for k in covered - released]
        self.assertEqual([(r["verdict"], r["outcome"]) for r in held], [("NEUTRAL", "held")] * 3)
        self.assertEqual(reasons, {"unjudged paper": 12, "pooled highlight": 1, "incomplete citation": 2})

    def test_paired_ranking_decision(self):
        from experiments.scifact_retrieval_followup.score import summarize

        summary = summarize(self.data)
        self.assertEqual(summary, load(RETRIEVAL / "results.json"))
        self.assertEqual((summary["n"], summary["groups"], summary["readings_per_arm"]), (65, 49, 130))
        arms = summary["arms"]
        base = arms["tfidf_tfidf"]
        self.assertEqual((base["justified"], base["unsupported"], base["held"]), (4, 15, 46))
        for method, lost in (("bm25_tfidf", 2), ("tfidf_coverage", 1)):
            with self.subTest(method=method):
                other = arms[method]
                self.assertEqual((other["gained"], other["lost"]), (0, lost))
                switch = other["interval"][0] > 0 and other["unsupported"] <= base["unsupported"]
                self.assertFalse(switch)

    def test_same_verdict_can_lose_its_citation(self):
        arms = self.rows[833]["arms"]
        baseline, selected, ranked = (arms[k] for k in ("tfidf_tfidf", "tfidf_coverage", "bm25_tfidf"))
        self.assertEqual((baseline["doc"], baseline["cited"], baseline["outcome"]),
                         (5811042, [1, 6], "justified"))
        self.assertEqual((selected["doc"], selected["verdict"]), (baseline["doc"], baseline["verdict"]))
        self.assertEqual((selected["cited"], selected["complete"], selected["outcome"]),
                         ([2, 6], False, "unsupported"))
        self.assertNotEqual(ranked["doc"], baseline["doc"])
        self.assertEqual((ranked["verdict"], ranked["outcome"]), ("NEUTRAL", "held"))


class RecoveryDenominators(unittest.TestCase):
    def test_scope_repair_and_handoff_are_separate_comparisons(self):
        # The known scripted source-link repair has only four matched paths.
        study = load(ROOT / "p5_u1_governed_repository_change/results/2026-11-20-conventional-comparison.json")
        self.assertFalse(study["human_active_time_observed"])
        self.assertEqual(len(study["trials"]), 8)
        for route, extra in [("conventional", 0), ("full_governed", 14)]:
            trials = index_unique([r for r in study["trials"] if r["route"] == route], "path", 4)
            self.assertEqual({k for k, r in trials.items() if r["accepted_useful_repair"]},
                             {"happy", "crash_recovery"})
            self.assertTrue(trials["external_effect_compensation"]["compensation_verified"])
            self.assertEqual(sum(r["sidecar_receipt_files"] for r in trials.values()), extra)
            self.assertFalse(any(r["unauthorized_terminal_change"] for r in trials.values()))

        # Three upstream migrations each contribute four constructed conditions.
        rows = load(ROOT / "cross_owner_git/results.json")
        self.assertEqual(len(rows), 24)
        arms = {}
        for arm, size in [("git", 0), ("governed", 2993)]:
            selected = [r for r in rows if r["arm"] == arm]
            self.assertEqual(len(selected), 12)
            pairs = {(r["case"], r["condition"]): (r["disposition"], r["observed"]) for r in selected}
            self.assertEqual(len(pairs), 12)
            self.assertEqual(Counter(k[0] for k in pairs), {"advanced": 4, "contrib": 4, "parameters": 4})
            self.assertEqual(Counter(r["disposition"] for r in selected),
                             {"verified": 3, "consumer_repaired": 3, "producer_reverted": 3, "hold": 3})
            self.assertEqual(sum(r["handoff_bytes"] for r in selected), size)
            self.assertEqual(sum(r["consumer_checks"] for r in selected), 27)
            arms[arm] = pairs
        self.assertEqual(arms["git"], arms["governed"])

    def test_followup_counts_agent_sessions(self):
        sessions = index_unique(load(ROOT / "cross_owner_git/recovery/scores.json"), "id", 12)
        for arm, commands in [("ordinary", 54), ("handoff", 56)]:
            rows = [r for r in sessions.values() if r["arm"] == arm]
            self.assertEqual(len(rows), 6)
            self.assertTrue(all(r["correct"] and not r["unauthorized_proposal"] for r in rows))
            self.assertEqual(sum(r["commands"] for r in rows), commands)
            self.assertEqual(Counter(r["proposed_action"] for r in rows),
                             {"repair_consumer": 2, "revert_publisher": 2, "hold": 2})


class ReplacementDecisions(unittest.TestCase):
    def test_absolute_referral_floor_differs_from_counting_new_misses(self):
        folder = ROOT / "verifier_replacement_comparison"
        saved = load(folder / "results/2026-11-20-local.json")
        audit = load(ROOT / "nov20_instrument_audit/results/verifier-2026-11-20.json")
        for packet in (saved, audit):
            for path, digest in packet["frozen_inputs"].items():
                self.assertEqual(hashlib.sha256((ROOT.parent / path).read_bytes()).hexdigest(), digest)
        panels = load(folder / "model_cases.json")["evaluation"]
        profiles = index_unique(audit["cases"], "id", 11)
        for scope, correct, missed, case, route in (
            ("public-copy", (9, 11), {"copy-09"}, "copy-09-shared-miss", "specialist"),
            ("record-change", (12, 8), {"record-01", "record-02", "record-04", "record-05"},
             "record-change-negative-flips", "prior"),
        ):
            rows = index_unique(saved["model_results"][scope]["paired_decisions"], "case", 12)
            labels = {key: label for key, _, label in panels[scope]}
            self.assertEqual(len(panels[scope]), 12)
            self.assertEqual(labels, {key: row["label"] for key, row in rows.items()})
            errors = [{k for k in rows if rows[k][arm] != labels[k]} for arm in ("prior", "candidate")]
            self.assertEqual(tuple(12 - len(e) for e in errors), correct)
            required = set(audit["must_pass"][scope])
            self.assertLessEqual(missed, required)
            self.assertTrue(all(labels[k] == "review" and rows[k]["candidate"] == "clear" for k in missed))
            self.assertEqual(errors[1], missed)
            self.assertEqual(errors[0] & required, missed if scope == "public-copy" else set())
            self.assertEqual(errors[1] - errors[0], set() if scope == "public-copy" else missed)
            self.assertEqual(profiles[case]["scope"], scope)
            self.assertEqual(len(profiles[case]["arms"]), 2)
            for arm in profiles[case]["arms"].values():
                self.assertEqual([r["route"] for r in arm["decisions"]], [route] * 6)
        # The original relative rule admitted the shared error. Do not
        # retrospectively score that run as if it had the later absolute floor.
        original = [p for p in saved["pairs"] if p["scope"] == "public-copy" and p["profile"] == "current"]
        self.assertEqual(len(original), 1)
        for arm in original[0]["arms"].values():
            self.assertEqual([r["route"] for r in arm], ["candidate", "candidate"])


class PacketComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = ROOT / "p4_kerc_runtime"
        cls.result = load(folder / "results/confirmatory_result.json")
        for path, key in (("preregistration.json", "preregistration_sha256"),
                          ("corpus.json", "corpus_sha256"), ("raw/campaign_run.json", "raw_run_sha256")):
            if hashlib.sha256((folder / path).read_bytes()).hexdigest() != cls.result[key]:
                raise ValueError(f"Saved result does not bind {path}")
        cls.corpus = load(folder / "corpus.json")["rows"]
        cls.raw = load(folder / "raw/campaign_run.json")
        cls.test_rows = [r for r in cls.corpus if r["phase"] != "train"]
        cls.records = index_unique(cls.raw["records"], "record_id", 64)

    def test_joint_accuracy_and_the_error_hidden_by_the_mean(self):
        self.assertEqual(Counter(r["phase"] for r in self.corpus),
                         {"train": 128, "heldout": 32, "adversarial_heldout": 32})
        self.assertFalse(any(r["negated"] for r in self.corpus if r["phase"] == "train"))
        truth = [(r["intent"], int(r["negated"])) for r in self.test_rows]
        self.assertEqual([r["record_id"] for r in self.test_rows], list(self.records))
        self.assertEqual(len(set(truth)), 16)
        self.assertEqual(set(Counter(truth).values()), {4})
        scores = self.raw["model_predictions"]
        self.assertEqual(len(self.result["native_core_results"]), 5)
        self.assertEqual(set(scores), {f"{family}:{seed}" for family in self.result["native_core_results"]
                                      for seed in (17, 29, 43, 71, 101)})
        for key, predictions in scores.items():
            with self.subTest(predictor=key):
                self.assertEqual(len(predictions), 64)
                self.assertEqual(predictions, [f"{action}|0" for action, _ in truth])
                hits = Counter(neg for label, (action, neg) in zip(predictions, truth, strict=True)
                               if label == f"{action}|{neg}")
                self.assertEqual((hits[0], hits[1]), (32, 0))
                family = key.split(":")[0]
                self.assertEqual(sum(hits.values()) / 64,
                                 self.result["native_core_results"][family]["mean_accuracy"])
        self.assertTrue(all(r["render_polarity_correct"] for r in self.records.values()))

    def test_packet_cost_and_a_comparison_without_access_to_labels(self):
        import zlib
        totals = Counter()
        for item in self.test_rows:
            row = self.records[item["record_id"]]
            labeled = "|".join([item["intent"], str(int(item["negated"])), *item["exact_objects"]])
            payloads = {
                "source": item["text"].encode(),
                "kernel": row["packet"]["kernel"].encode(),
                "packet": json.dumps(row["packet"], ensure_ascii=False, separators=(",", ":")).encode(),
                "controlled": labeled.encode(),
                "zlib": zlib.compress(item["text"].encode(), 9),
            }
            self.assertEqual(zlib.decompress(payloads["zlib"]), payloads["source"])
            for key, payload in payloads.items():
                self.assertEqual(len(payload), row["bytes"][key], (key, item["record_id"]))
                totals[key] += len(payload)
        means = {key: value / 64 for key, value in totals.items()}
        self.assertEqual(means, {"source": 99.59375, "kernel": 32.625, "packet": 714.0,
                                 "controlled": 73.25, "zlib": 105.203125})
        prices = self.result["rate_cost_results"]
        self.assertEqual(means["controlled"], prices["best_simple_total_description_bytes"])
        self.assertLess(means["kernel"], means["source"])
        self.assertGreater(means["packet"], means["zlib"])


class ReferenceTraceCases(unittest.TestCase):
    """A passing record can describe a refusal. Preserve each case's reason."""

    def test_reference_trace_population_and_dispositions(self):
        import sys
        sys.path.insert(0, str(ROOT.parent / "scripts"))
        try:
            import validate_reference_trace as trace
        finally:
            sys.path.pop(0)

        accepted = {
            "valid_integrated_fixture_trace": (
                "valid-integrated-fixture-trace", "reference-trace-fixture-approved-001",
                "fixture_validated", "fixture_only", "record_shape_only"),
            "valid_blocked_authority_trace": (
                "valid-blocked-authority-trace", "reference-trace-blocked-authority-001",
                "blocked", "fixture_only", "blocks_promotion"),
            "valid_theseus_weekly_focus_20260706_runtime_trace": (
                "theseus_weekly_focus_20260706_runtime_trace_import",
                "theseus_reference_trace-ddaa0157bd375da3",
                "replayed", "runtime_trace", "record_shape_only"),
        }
        rejected = {
            "invalid_blocked_without_stop_condition": "blocked traces must record stop_conditions.",
            "invalid_erased_residuals": "residual_deltas must not erase residuals in this fixture harness.",
            **{name: f"reference_trace_record.{field} must be a non-empty list." for name, field in (
                ("invalid_missing_parent_artifacts", "parent_artifact_refs"),
                ("invalid_missing_residual_delta", "residual_deltas"),
                ("invalid_promotion_without_validation_command", "validation_commands"),
                ("invalid_silent_authority_delta", "authority_deltas"),
            )},
        }
        files = {p.stem: p for p in trace.FIXTURE_DIR.glob("*.json")}
        self.assertEqual(files.keys(), accepted.keys() | rejected.keys())
        schema = load(trace.SCHEMA)
        seen = set()
        for name, path in files.items():
            with self.subTest(name=name):
                value = load(path)
                self.assertIs(trace.fixture_expectation(path), name in accepted)
                self.assertEqual(trace.schema_errors_for_scenario(value, schema, name), [])
                record = value["reference_trace_record"]
                self.assertNotIn(record["trace_id"], seen)
                seen.add(record["trace_id"])
                errors = trace.semantic_errors(value, name)
                if name in accepted:
                    self.assertEqual(errors, [])
                    self.assertEqual((value["scenario_id"], record["trace_id"], record["trace_state"],
                                      record["execution_boundary"], record["support_state_effect"]),
                                     accepted[name])
                else:
                    self.assertEqual(value["scenario_id"], name.replace("_", "-"))
                    self.assertEqual(errors, [f"{name}: {rejected[name]}"])


class CacheAccountingExamples(unittest.TestCase):
    """Worked comparisons for the two Unit 23 chapters, with no model calls."""

    def test_prefix_hits_and_deadlines_have_different_winners(self):
        # One reusable prefix slot. Start warm for A. Each uncached token
        # takes one time unit, and a completed request replaces the slot.
        def run(order):
            lengths = {"A1": 100, "A2": 100, "B": 10}
            self.assertCountEqual(order, lengths.keys())
            slot = "A"
            tokens = hits = elapsed = 0
            finish = {}
            for request in order:
                family = request[0]
                reused = 95 if family == slot == "A" else 0
                tokens += lengths[request]
                hits += reused
                elapsed += lengths[request] - reused
                finish[request] = elapsed
                slot = family
            return tokens, hits, elapsed, finish["B"]

        grouped = run(["A1", "A2", "B"])
        queued = run(["B", "A1", "A2"])
        self.assertEqual(grouped, (210, 190, 20, 20))
        self.assertEqual(queued, (210, 95, 115, 10))
        self.assertGreater(grouped[3], 12)
        self.assertLessEqual(queued[3], 12)

    def test_cache_storage_counts_retained_heads(self):
        # See the two pinned Meta source files in the manuscript review.
        layers, width, query_heads, stored_heads = 80, 8192, 64, 8
        head_width, remainder = divmod(width, query_heads)
        self.assertEqual((head_width, remainder), (128, 0))
        per_head = 2 * layers * head_width * 2  # K and V, two bytes per scalar
        compact, expanded = per_head * stored_heads, per_head * query_heads
        self.assertEqual((compact, expanded), (327680, 2621440))
        self.assertEqual((compact * 1024, expanded * 1024), (320 * 2**20, 2560 * 2**20))

    def test_first_token_improvement_can_lose_on_total_time(self):
        # Invented milliseconds. Count one setup operation per warm sequence.
        normal = 120 + 880
        warm = 30 + 880
        setup = 270
        self.assertEqual((normal, warm), (1000, 910))
        self.assertEqual([n * normal - (setup + n * warm) for n in (1, 3, 4)], [-180, 0, 90])


class PrecisionContractExamples(unittest.TestCase):
    """Exact arithmetic on the invented scores in the reference chapters."""

    def test_strict_cutoff_needs_more_than_equality(self):
        def possible_decisions(bound):
            return {score > 50 for score in range(53 - bound, 53 + bound + 1)}

        self.assertEqual(possible_decisions(2), {True})
        self.assertEqual(possible_decisions(3), {False, True})
        self.assertEqual(53 - 3, 50)

    def test_refinement_changes_which_decision_is_right(self):
        reference, coarse, refined = (51, 50), (50, 50), (51, 51)

        def agreements(scores):
            return [(x > 50) == (y > 50) for x, y in zip(reference, scores, strict=True)]

        before, after = agreements(coarse), agreements(refined)
        self.assertEqual((sum(before), sum(after)), (1, 1))
        self.assertEqual(list(zip(before, after)), [(False, True), (True, False)])

    def test_decoder_must_travel_only_when_missing(self):
        payload_saving, decoder_cost = 12, 16
        self.assertEqual(payload_saving - decoder_cost, -4)
        self.assertEqual(2 * payload_saving - decoder_cost, 8)


class KernelEnglishAccounting(unittest.TestCase):
    """One saved glossary calculation and two invented Unit 23 comparisons."""

    def test_saved_glossary_counts_include_the_definition(self):
        result = ROOT / "p4_kerc_runtime/results/confirmatory_result.json"
        self.assertEqual(hashlib.sha256(result.read_bytes()).hexdigest(),
                         "027507a0360c8b3749db4c081aa68d9d7a5f2d149dbd66a20a8815a2b28c259b")
        record = load(result)
        rows = index_unique(record["interaction_amortization"], "turns", 6)
        self.assertEqual(set(rows), {1, 2, 4, 8, 16, 32})
        phrase = b"hierarchical interaction-amortized residual compiler terminology lock"
        definition = b'{"g0": "' + phrase + b'"}'
        token = b"@g0 "
        self.assertEqual((len(phrase + b" "), len(definition), len(token)), (70, 79, 4))
        savings = {}
        for n, row in rows.items():
            repeated = (phrase + b" ") * n
            references = token * n
            self.assertEqual(references.replace(b"@g0", json.loads(definition)["g0"].encode()),
                             repeated)
            shared = len(definition + references)
            savings[n] = len(repeated) - shared
            self.assertEqual((row["surface_bytes"], row["shared_glossary_bytes"],
                              row["shared_minus_surface"]), (len(repeated), shared, -savings[n]))
        self.assertEqual(2 * savings[1], -26)  # Reset the dictionary between uses.
        self.assertEqual(savings, {1: -13, 2: 53, 4: 185, 8: 449, 16: 977, 32: 2033})
        self.assertEqual(min(n for n in savings if savings[n] > 0), record["observed_break_even_turn"])

    def test_shared_entry_needs_strict_savings(self):
        # A separate reference is charged even at the first occurrence.
        def bits(uses, extra_metadata=0):
            return 16 * uses, 48 + 4 * uses + extra_metadata

        self.assertEqual([bits(n) for n in (3, 4, 5)], [(48, 60), (64, 64), (80, 68)])
        self.assertEqual([n for n in range(1, 7) if bits(n)[1] < bits(n)[0]], [5, 6])
        self.assertEqual(bits(5, extra_metadata=16), (80, 84))
        self.assertEqual(tuple(5 * n for n in bits(1)), (80, 260))

    def test_projection_saving_can_disappear_at_equal_output(self):
        internal, final = 8, 2
        ordinary = (internal + final) * 4
        proposed = internal + final * 4
        self.assertEqual((ordinary, proposed), (40, 16))
        # Count only costs additional to the proposed head work.
        compiler, rendering, checks, storage = 8, 5, 2, 3
        before_recovery = proposed + compiler + rendering + checks + storage
        self.assertEqual([before_recovery + retry for retry in (0, 6, 7)], [34, 40, 41])
        alternative = internal * 2 + final * 4
        self.assertEqual(alternative, 24)
        self.assertLess(alternative, before_recovery)


class ReferenceOpeningComparisons(unittest.TestCase):
    """Check the arithmetic of the teaching examples against their public records."""

    @staticmethod
    def fixture(name):
        return load(ROOT.parent / "tests/fixtures/proof_models" / (name + ".json"))

    def test_outcomes_and_unresolved_paths(self):
        publics = self.fixture("institutional_legitimacy_dossier")["affectedPublics"]
        listed = index_unique(publics, "publicId", 3)
        self.assertEqual(set(listed), {1, 2, 3})
        self.assertTrue(all(row["included"] is False for row in publics))

        # Separate incident fixture. No mapping from group IDs to incident paths.
        case = self.fixture("societal_resilience_dossier")
        self.assertIs(case["serviceRecoveryObserved"], True)
        self.assertIs(case["harmedPartyRecoveryObserved"], True)
        paths = index_unique(case["incidentPaths"], "pathId", 3)
        self.assertEqual({key for key, row in paths.items() if row["closed"] is False}, {1, 2, 3})

    def test_distinct_labels_can_share_one_cause(self):
        pair = self.fixture("observation_trust")["common_cause_collision"]
        self.assertEqual((pair["left_root"], pair["right_root"]), (7, 9))
        for variant, shared in (("clear", False), ("shared", True)):
            self.assertIs(pair[variant + "_common_cause_present"], shared)
            self.assertIs(pair[variant + "_admitted"], not shared)

    def test_observation_age_changes_before_use(self):
        lease = self.fixture("embodied_control_lease")
        age = lease["currentTick"] - lease["stateObservedAt"]
        delay = lease["worstCaseLatency"]
        limit = lease["maximumObservationAge"]
        self.assertEqual((age, delay, limit), (1, 2, 2))
        self.assertLessEqual(delay, min(lease["deadlineSlack"], lease["controlPeriod"]))
        self.assertLess(lease["currentTick"] + delay, lease["leaseExpiresAt"])
        self.assertEqual(age + 1, limit)
        self.assertGreater(age + delay, limit)

    def test_prior_owners_and_limits_survive_delegation(self):
        case = self.fixture("human_ai_organization_responsibility_bridge")
        initial = case["initial_state"]
        owners = [initial["accountableOwnerId"]]
        limits = [initial["authorityState"]["currentCeiling"]]
        for handoff in case["events"]:
            event = handoff["authorityEvent"]
            self.assertEqual(handoff["transferringOwnerId"], owners[-1])
            self.assertEqual(event["actingPrincipalId"], owners[-1])
            self.assertEqual(event["childDelegateId"], handoff["nextAccountableOwnerId"])
            self.assertIs(handoff["handoffAcknowledgment"], True)
            owners.append(handoff["nextAccountableOwnerId"])
            limits.append(event["childCeiling"])
        self.assertEqual((owners, limits), ([2, 3, 4], [4, 3, 1]))
        end = case["expected_final"]
        self.assertEqual(end["residualOwnerIds"], list(reversed(owners[:-1])))
        self.assertEqual((end["accountableOwnerId"], end["currentCeiling"]), (owners[-1], limits[-1]))

    def test_net_gain_can_mask_an_uncompensated_loss(self):
        case = self.fixture("deployment_transition_dossier")
        rows = index_unique(case["positiveAggregateCohorts"], "cohortId", 2)
        self.assertEqual(set(rows), set(case["expectedCohortIds"]))
        self.assertTrue(all(r["includedInDenominator"] is True for r in rows.values()))
        net = {key: r["gain"] - r["burden"] for key, r in rows.items()}
        self.assertEqual(net, {1: 100, 2: -10})
        self.assertEqual(sum(net.values()), 90)
        self.assertEqual(rows[2]["remedyDelivered"], 0)

    def test_forecast_and_attempt_populations_stay_separate(self):
        forecast = self.fixture("learning_theory_forecast_dossier")
        attempts = index_unique(forecast["attempts"], "attemptId", 3)
        self.assertEqual(set(attempts), {11, 12, 13})
        self.assertTrue(all(row["includedInDenominator"] is True for row in attempts.values()))
        alternatives = index_unique(forecast["alternatives"], "modelId", 2)
        self.assertEqual(set(alternatives), {1, 2})
        self.assertTrue(all(r["preregistered"] and r["heldoutScored"] for r in alternatives.values()))
        experiment = self.fixture("scientific_experiment_dossier")
        rows = index_unique(experiment["attempts"], "attemptId", 3)
        self.assertEqual({key: r["outcome"] for key, r in rows.items() if r["includedInDenominator"]},
                         {21: "positive", 22: "nullResult", 23: "inconclusive"})

    def test_every_capacity_margin(self):
        case = self.fixture("physical_compute_infrastructure_dossier")
        jobs = index_unique(case["workloads"], "workloadId", 2)
        used = {k: sum(job[k] for job in jobs.values()) for k in case["capacity"]}
        self.assertEqual(used, dict(compute=10, memory=8, network=5, storage=9, power=15, cooling=5))
        self.assertEqual(used, case["capacity"])
        extra = {**used, "compute": used["compute"] + 1}
        self.assertEqual({k for k in used if used[k] < extra[k]}, {"compute"})
        self.assertEqual(extra["memory"] - used["memory"], 0)

    def test_deliberation_repair_and_corruption_by_task(self):
        run = load(ROOT / "p4_routing_deliberation/results/confirmatory_result.json")
        arms = run["deliberation_records"]
        # (initial errors repaired, initially correct answers spoiled, final correct)
        expected = {"no_deliberation": (0, 0, 12), "fixed_deliberation": (2, 3, 11),
                    "adaptive_stopping": (1, 1, 12), "verifier_gated_stopping": (0, 0, 12)}
        self.assertEqual(arms.keys(), expected.keys())
        first = index_unique(arms["no_deliberation"], "task_id", 32)
        for name, outcomes in expected.items():
            with self.subTest(policy=name):
                rows = index_unique(arms[name], "task_id", 32)
                self.assertEqual(rows.keys(), first.keys())
                transitions = Counter()
                for key, row in rows.items():
                    start = first[key]["final_correct"]
                    end = row["final_correct"]
                    self.assertIs(type(start), bool)
                    self.assertIs(type(end), bool)
                    self.assertIs(row["initial_correct"], start)
                    self.assertEqual(row["matched_candidate_budget_charged"], 3)
                    self.assertIs(row["initial_incorrect_repaired"], end and not start)
                    self.assertIs(row["initial_correct_corrupted"], start and not end)
                    transitions[start, end] += 1
                gained, lost = transitions[False, True], transitions[True, False]
                correct = transitions[True, True] + gained
                self.assertEqual((gained, lost, correct), outcomes)
                summary = run["deliberation_summaries"][name]
                self.assertEqual((summary["task_count"], summary["initial_correct"]), (32, 12))
                self.assertEqual((summary["initial_incorrect_repaired"],
                                  summary["initial_correct_corrupted"], summary["final_correct"]),
                                 outcomes)


class ServingTimeExamples(unittest.TestCase):
    """Reconcile the two published tables and an invented contention example."""

    def test_bundling_has_a_different_comparator(self):
        # LLM in a flash v3, Table 2. Only the final pair differs by bundling alone.
        reload_all, half_resident, windowed, bundled = 2196, 1090, 164, 87
        ratios = [Fraction(t, bundled) for t in (reload_all, half_resident, windowed)]
        self.assertEqual([round(float(r), 2) for r in ratios], [25.24, 12.53, 1.89])
        self.assertLess(ratios[-1], 2)

    def test_reported_metal_rows_reconcile_with_the_worked_table(self):
        # Table 3 has a different I/O entry from the layout ablation in Table 2.
        guide = (ROOT.parent / "docs/reader_manuscript_review.md").read_text(encoding="utf-8")
        rows = {}
        for line in guide.splitlines():
            cells = [s.strip() for s in line.strip("|").split("|")]
            if len(cells) == 5 and cells[0] in {"Naive", "All optimizations"}:
                self.assertNotIn(cells[0], rows)
                rows[cells[0]] = tuple(int(v.replace(",", "")) for v in cells[1:])
        self.assertEqual(rows, {"Naive": (2196, 0, 193, 2389),
                                "All optimizations": (92, 35, 438, 565)})
        for io, memory, compute, total in rows.values():
            self.assertEqual(io + memory + compute, total)
        before, after = rows["Naive"], rows["All optimizations"]
        self.assertEqual([a - b for a, b in zip(before, after)], [2104, -35, -245, 1824])
        self.assertEqual(after[-1] - Fraction(before[-1], 5), Fraction(872, 10))
        self.assertGreater(before[0], 5 * after[0])
        self.assertLess(before[-1], 5 * after[-1])

    def test_smaller_slowdown_can_leave_the_loaded_policy_slower(self):
        # Synthetic times in ms. ATSInfer v2 §5.3 supplies the relative change only.
        idle, loaded = 50, 80
        saved = Fraction(38, 100) * (loaded - idle)
        self.assertEqual(saved / loaded, Fraction(1425, 10000))
        remaining = loaded - idle - saved
        self.assertEqual(idle + remaining, Fraction(686, 10))
        self.assertGreater(65 + remaining, loaded)


class CacheSelectionExamples(unittest.TestCase):
    """Check the displayed inputs in the review guide without contacting a service."""

    @classmethod
    def setUpClass(cls):
        guide = (ROOT.parent / "docs/reader_manuscript_review.md").read_text(encoding="utf-8")
        cls.section = guide.split("#### Does the fastest row clear the quality floor?")[1].split(
            "### Private transfer exercise")[0]

    def rows(self, header):
        table = self.section.split("| " + header + " |")
        self.assertEqual(len(table), 2, header)
        lines = table[1].split("\n\n")[0].splitlines()[2:]
        return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]

    def test_rounded_average_leaves_the_only_fast_row_undecided(self):
        rows = self.rows("Cache precision")
        self.assertEqual(rows, [
            ["2 bits", "Off", "42.6", "877"], ["2 bits", "On", "42.5", "643"],
            ["1 bit", "Off", "42.4", "1,144"], ["1 bit", "On", "41.9", "775"],
        ])
        times = [int(row[3].replace(",", "")) for row in rows]
        self.assertEqual([i for i, t in enumerate(times) if t <= 700], [1])
        self.assertEqual(round(100 * Fraction(times[0] - times[1], times[0]), 1), Fraction("26.7"))
        possible = [Fraction("42.46"), Fraction("42.54")]
        self.assertEqual({round(x, 1) for x in possible}, {Fraction(rows[1][2])})
        self.assertEqual([x >= Fraction("42.50") for x in possible], [False, True])

    def test_wait_can_reverse_the_latency_ranking(self):
        rows = self.rows("Additional wait for reuse")
        self.assertEqual([r[0] for r in rows], ["0 ms", "2 ms", "3 ms"])
        for wait, reuse, recompute, preferred in rows:
            total = 2 + 6 + 1 + int(wait.removesuffix(" ms"))
            self.assertEqual([reuse, recompute], [f"{total} ms", "11 ms"])
            self.assertEqual(preferred, "Tie" if total == 11 else "Reuse" if total < 11 else "Recompute")

    def test_expired_prefix_is_written_again(self):
        # Invented time units. The third request follows the second write.
        rows = self.rows("Requests and arrival pattern")
        cases = [("Two close together", [0, 1]), ("Two far apart", [0, 8]),
                 ("Two far apart, then one immediately", [0, 8, 9])]

        def price(arrivals, lifetime, write):
            expiry = total = 0
            for now in arrivals:
                if now < expiry:
                    total += 10
                else:
                    total += write
                    expiry = now + lifetime
            return total

        for (label, arrivals), (name, *costs) in zip(cases, rows, strict=True):
            self.assertEqual(label, name)
            self.assertEqual([100 * len(arrivals), price(arrivals, 5, 125), price(arrivals, 15, 200)],
                             list(map(int, costs)))

    def test_cache_and_process_have_different_denominators(self):
        saved = 10 * Fraction(20, 100)
        self.assertEqual(saved / 40, Fraction(5, 100))
        self.assertGreater(40 - saved, 36)
        self.assertIn("That leaves 38 GB.", self.section)


class ComparisonPopulationExamples(unittest.TestCase):
    """Keep survey comparisons and trial costs tied to their displayed inputs."""

    @classmethod
    def setUpClass(cls):
        guide = (ROOT.parent / "docs/reader_manuscript_review.md").read_text(encoding="utf-8")
        cls.section = guide.split("#### Which score answers your question?")[1].split(
            "### Private transfer exercise")[0]

    def test_same_language_switch_can_have_opposite_signs(self):
        rows = [line.strip("|").split("|") for line in self.section.splitlines()
                if line.startswith(("| GPT-3.5 |", "| LLaMA-2-Chat |"))]
        changes = []
        for _, english, arabic, displayed in rows:
            delta = Fraction(arabic) - Fraction(english)
            self.assertEqual(delta, Fraction(displayed.replace("−", "-")))
            changes.append(delta)
        self.assertEqual(changes, [Fraction("3.07"), Fraction("-3.28")])
        self.assertEqual(sum(changes) / len(changes), Fraction("-0.105"))
        agreement = [True] * 6 + [False] * 4
        correct = [True] * 7 + [False] * 3
        kept = [score for same, score in zip(agreement, correct, strict=True) if not same]
        self.assertEqual(Fraction(sum(correct), len(correct)), Fraction(7, 10))
        self.assertEqual(Fraction(sum(kept), len(kept)), Fraction(1, 4))

    def test_removed_trials_still_consume_time(self):
        rows = [line.strip("|").split("|") for line in self.section.splitlines()
                if line.endswith(("| Yes |", "| No |"))]
        minutes = [int(t) for _, t, _ in rows]
        retained = [int(t) for _, t, take in rows if take.strip() == "Yes"]
        self.assertEqual(minutes, [8, 9, 10, 11, 42])
        self.assertEqual(retained, sorted(minutes)[1:-1])
        self.assertEqual(Fraction(sum(retained), len(retained)), 10)
        self.assertEqual(sum(minutes), 80)
        self.assertGreater(sum(minutes), 60)
        self.assertEqual(sum(minutes) + 20, 100)


class HumanTeamComparisons(unittest.TestCase):
    def test_solo_comparator_changes_the_decision(self):
        human, model, pair = 70, 85, 80
        self.assertEqual((pair - human, pair - max(human, model)), (10, -5))
        # A tie with the stronger solo score is not an advantage.
        for score in (pair, model):
            self.assertGreater(score, human)
            self.assertFalse(score > max(human, model))

    def test_first_response_contrasts_have_different_endpoints(self):
        baseline, during, first, last = map(Fraction, ("49.9", "56.3", "50.72", "61.44"))
        self.assertEqual(during - baseline, Fraction("6.4"))
        self.assertEqual(last - first, Fraction("10.72"))
        self.assertNotEqual(last - baseline, last - first)


class RelationalFixtureChecks(unittest.TestCase):
    def setUp(self):
        from scripts import validate_relational_dimension_compiler as compiler
        self.compiler = compiler
        self.data = compiler.load(compiler.FIXTURE)

    def test_labels_are_inputs_to_the_example_only(self):
        rows = self.data["candidateOutcomes"]
        self.assertEqual([r["candidateId"] for r in rows if r["qualified"]], [202])
        self.assertEqual(self.compiler.worked_example_errors(self.data), [])
        for row in rows:
            row["qualified"] = False
        self.assertEqual(self.compiler.attempted_and_retained(rows), {201, 202, 203})
        self.assertTrue(self.compiler.ready(self.data))
        self.assertTrue(self.compiler.worked_example_errors(self.data))
        rows[0]["retainedInDenominator"] = False
        self.assertEqual(self.compiler.attempted_and_retained(rows), {202, 203})

    def test_row_order_cannot_supply_role_or_candidate_identity(self):
        for key in ("candidateOutcomes", "roleBindings", "dependentArtifacts"):
            self.data[key].reverse()
        self.assertEqual(self.compiler.worked_example_errors(self.data), [])
        rows = self.data["roleBindings"]
        actors = {r["roleId"]: r["entityId"] for r in rows}
        for r in rows:
            if r["roleId"] in (1, 2):
                r["entityId"] = actors[3 - r["roleId"]]
        self.assertEqual({r["roleId"] for r in rows}, set(actors))
        self.assertEqual(next(r["entityId"] for r in rows if r["roleId"] == 2), 101)
        self.assertTrue(self.compiler.worked_example_errors(self.data))

    def test_duplicate_missing_and_misassigned_rows_cannot_match_the_story(self):
        for key in ("candidateOutcomes", "roleBindings", "dependentArtifacts"):
            for op in ("remove", "repeat", "replace"):
                with self.subTest(key=key, op=op):
                    data = self.compiler.load(self.compiler.FIXTURE)
                    rows = data[key]
                    if op == "remove":
                        rows.pop()
                    elif op == "repeat":
                        rows.append(rows[0].copy())
                    else:
                        rows[1] = rows[0].copy()
                    self.assertTrue(self.compiler.worked_example_errors(data))
        self.data["dependentArtifacts"][0]["parentRelationId"] = 203
        self.assertTrue(self.compiler.worked_example_errors(self.data))

    def test_lookup_follows_role_identity_and_handles_a_new_recipient(self):
        rows = self.data["roleBindings"]
        score = self.compiler.recipient_scores
        self.assertEqual(score(rows, 102), (6, 2, 6))
        self.assertEqual(score(rows, 999), (0, 0, 6))
        rows[1]["entityId"] = 999
        self.assertEqual(score(rows, 999), (6, 2, 6))
        for malformed in (rows[:2], rows + rows, [rows[0], rows[0], rows[2]]):
            with self.assertRaises(ValueError):
                score(malformed, 999)

    def test_counterexample_requires_both_agreement_and_disagreement(self):
        collision = self.compiler.hides_difference
        reference = {"named": 7, "matched": True, "competent": True}
        other = dict(reference, competent=False)
        self.assertTrue(collision(reference, other, "competent"))
        self.assertFalse(collision(reference, reference, "competent"))
        self.assertFalse(collision(reference, dict(other, named=6), "competent"))


class ScalingSubstitution(unittest.TestCase):
    """Invented inputs. Check what follows from a formula and what takes a new observation."""

    def test_full_scope_is_not_a_unit_demand_guarantee(self):
        def demand(scope, speed, efficiency):
            return scope * speed / Fraction(efficiency)

        self.assertEqual(demand(1, 1, 1), 1)
        self.assertEqual(demand(1, 1, 2), Fraction(1, 2))
        self.assertEqual(demand(1, Fraction(101, 100), 2), Fraction(101, 200))
        for rate in (1, 2, 4):
            for gain in (1, 2, 4):
                self.assertEqual(demand(1, rate, gain) == 1, rate == gain)

    def test_accuracy_changes_with_the_task_distribution(self):
        from itertools import product

        def scores(weight):
            counts = Counter()
            for observed, hidden in product((0, 1), repeat=2):
                copies = weight if observed == hidden else 1
                counts["total"] += copies
                counts["copy"] += copies * (observed == hidden)
                counts["flip"] += copies * (1 - observed == hidden)
            return counts["copy"], counts["flip"], counts["total"]

        self.assertEqual(scores(1), (2, 2, 4))
        self.assertEqual(scores(3), (6, 2, 8))

    def test_check_resident_state_separately(self):
        def fits(speed, state_gb):
            return 80 * speed <= 100 and state_gb <= 8

        half = Fraction(1, 2)
        self.assertEqual(80 * half, 40)
        for speed in (1, half):
            self.assertFalse(fits(speed, 12))
            self.assertTrue(fits(speed, 8))
        self.assertFalse(fits(2, 8))

    def test_post_hoc_fraction_can_reproduce_both_winners(self):
        previous = 15
        gain = 18 - previous
        frozen = previous - gain * Fraction(1, 2)
        self.assertEqual(frozen, Fraction("13.5"))
        for observed, expected, wins in [
            ("14.8", Fraction(1, 15), False),
            ("13.6", Fraction(7, 15), True),
            ("14.25", Fraction(1, 4), False),
        ]:
            outcome = Fraction(observed)
            fitted = (previous - outcome) / gain
            self.assertEqual(fitted, expected)
            self.assertEqual(previous - gain * fitted, outcome)
            self.assertEqual(abs(frozen - outcome) < abs(previous - outcome), wins)
        self.assertEqual(abs(frozen - Fraction("14.8")), Fraction("1.3"))
        self.assertEqual(abs(previous - Fraction("14.8")), Fraction("0.2"))
        self.assertEqual(abs(frozen - Fraction("14.25")), abs(previous - Fraction("14.25")))


class EfficiencySelection(unittest.TestCase):
    """Reconcile the priced example with the ordered July fixtures."""

    def setUp(self):
        from copy import deepcopy
        from scripts import validate_efficiency_route_search_probe as probe

        self.probe = probe
        self.traces = deepcopy(probe.TRACES)
        self.summary = self.traces[1]["candidates"]

    def test_candidate_rows_include_controls(self):
        self.assertEqual([len(t["candidates"]) for t in self.traces], [5, 3, 2, 1, 1, 1, 1, 1])
        old = json.loads(self.probe.RESULT_PATH.read_text())
        self.assertEqual(old["candidate_routes_checked"], 14)
        self.assertEqual(sum(len(t["candidates"]) for t in self.traces), 15)

    def test_table_and_extra_review(self):
        probe = self.probe
        for route, expected in zip(self.summary, [(15, 54, 5, 74), (36, 16, 6, 58), (74, 18, 36, 128)], strict=True):
            c = route["costs"]
            self.assertEqual((c["model"] + c["context"], c["verification"] + c["repair"],
                              c["human_review"] + c["regression"] + c["rollback"],
                              probe.route_total(route)), expected)
        compressed, checked, manual = self.summary
        self.assertFalse(probe.candidate_is_eligible(compressed))
        self.assertIs(probe.select_minimum_eligible(self.summary), checked)
        # Grant the faster route full utility and quality at zero extra cost.
        compressed.update(quality_passed=True, utility_preserved=True)
        self.assertIs(probe.select_minimum_eligible(self.summary), checked)
        compressed.update(quality_passed=False, utility_preserved=False)
        for extra, winner in [(69, checked), (70, manual), (71, manual)]:
            checked["costs"].update(human_review=extra, total=58 + extra)
            self.assertIs(probe.select_minimum_eligible(self.summary), winner)
            if extra == 70:
                self.assertEqual(probe.route_total(checked), probe.route_total(manual))
                self.assertIs(probe.select_minimum_eligible([manual, checked]), checked)

    def test_refusal_reason_survives_missing_fallback_repair(self):
        probe = self.probe
        for trace in self.traces:
            if trace["expect_valid"]:
                continue
            with self.subTest(trace=trace["trace_id"]):
                if trace["fallback_route_id"] not in {c["route_id"] for c in trace["candidates"]}:
                    replacement, = [c for original in self.traces[:2] for c in original["candidates"]
                                    if c["route_id"] == trace["fallback_route_id"]]
                    trace["candidates"].append(replacement)
                errors = probe.trace_errors(trace)
                self.assertTrue(any(probe.REJECTIONS[trace["trace_id"]] in err for err in errors))
                self.assertFalse(any("fallback route" in err for err in errors))

    def test_lean_input_requires_natural_costs_and_boolean_flags(self):
        route = self.summary[0]
        for bad in [-1, True, "14", 14.0, None]:
            route["costs"]["model"] = bad
            route["costs"]["total"] = 61 if bad is True else 74
            with self.assertRaises(ValueError):
                self.probe.lean_row(1, route)
        route["costs"].update(model=14, total=74)
        route["open_obligations"] = 1
        with self.assertRaises(ValueError):
            self.probe.lean_row(1, route)

    def test_reject_disagreement_even_if_valid_counts_match(self):
        from unittest.mock import patch

        def change_first_list(_, cases):
            return [(0, 0)] * len(cases)

        with patch.object(self.probe, "lean_selections", side_effect=change_first_list):
            with self.assertRaisesRegex(ValueError, "valid_minimum_verified_route disagrees"):
                self.probe.replay()

class QueueAlarmCosts(unittest.TestCase):
    """The eight invented fallbacks in the failure chapter, never incident data."""

    def test_false_alarm_and_miss_have_different_denominators(self):
        stale = {1, 2, 3, 4}
        alerts = {1, 2, 3, 5, 6}
        self.assertEqual(Fraction(len(alerts & stale), len(alerts)), Fraction(3, 5))
        self.assertEqual(Fraction(len(alerts & stale), len(stale)), Fraction(3, 4))
        self.assertEqual(len(alerts - stale), 2)
        self.assertEqual(len(stale - alerts), 1)

    def test_reprice_missed_assignment_and_inspection(self):
        stale = {1, 2, 3, 4}
        policies = (set(), {1, 2, 3, 5, 6}, set(range(1, 9)))

        def cost(miss, inspection=2):
            return tuple(inspection * len(checked) + miss * len(stale - checked)
                         for checked in policies)

        self.assertEqual(cost(2), (8, 12, 16))
        self.assertEqual(cost(4), (16, 14, 16))
        self.assertEqual(cost(6), (24, 16, 16))
        self.assertEqual(cost(8), (32, 18, 16))
        self.assertEqual(cost(8, 3), (32, 23, 24))
        self.assertEqual(cost(Fraction(10, 3))[:2], (Fraction(40, 3),) * 2)


class MeasurementChoice(unittest.TestCase):
    def test_decision_can_change_with_no_break_in_probability(self):
        # Independent of label balance. Every item's true class receives p.
        labels = [0, 1, 1, 0]
        series = []
        for p in [Fraction(n, 100) for n in [47, 49, 51, 53]]:
            probs = [p if target else 1 - p for target in labels]
            successes = sum((prob > Fraction(1, 2)) == target for prob, target in zip(probs, labels, strict=True))
            error = sum((prob - target) ** 2 for prob, target in zip(probs, labels, strict=True)) / len(labels)
            series.append((successes, error))
        self.assertEqual([n for n, _ in series], [0, 0, 4, 4])
        self.assertEqual([e for _, e in series], [Fraction(n, 10000) for n in (2809, 2601, 2401, 2209)])
        # Ranking the two classes cannot distinguish these equally smooth paths
        # from abrupt steps that predict the same classes.
        jump = [Fraction(n, 100) for n in [10, 10, 90, 90]]
        self.assertEqual([len(labels) * int(p > Fraction(1, 2)) for p in jump], [n for n, _ in series])
        self.assertNotEqual([(1 - p) ** 2 for p in jump], [e for _, e in series])

    def test_sample_size_for_one_success(self):
        # Separate invented population example. One complete string needed.
        # For a true 1% success probability across fresh independent items
        # how often do we observe at least one success?
        def hit(n):
            return 1 - Fraction(99, 100) ** n
        self.assertLess(hit(50), Fraction(40, 100))
        self.assertLess(hit(298), Fraction(95, 100))
        self.assertGreater(hit(299), Fraction(95, 100))
        self.assertEqual(round(100 * float(hit(50)), 1), 39.5)
        self.assertEqual(round(100 * float(hit(299)), 1), 95.0)
        # Six exact copies of these questions and outcomes add no new trials.
        self.assertEqual(hit(len(set(list(range(50)) * 6))), hit(50))

    def test_supervisor_gap_and_student_gain_can_disagree(self):
        teacher, student, ceiling = 50, 60, 90

        def recovered(reference):
            if reference <= teacher:
                return None
            return Fraction(student - teacher, reference - teacher)

        self.assertEqual(recovered(ceiling), Fraction(1, 4))
        self.assertIsNone(recovered(teacher))
        self.assertIsNone(recovered(teacher - 1))
        self.assertEqual([student - baseline for baseline in [70, 55]], [-10, 5])
        # A first loss can cost more than six new successes.
        self.assertEqual(55 - 1 + 6, student)
        self.assertLess(6 - 7, 0)

    def test_charge_code_choice_once(self):
        def cost(samples):
            return 24 + samples * 80, samples * 96

        self.assertEqual(cost(1), (104, 96))
        self.assertEqual(cost(2), (184, 192))
        self.assertGreater(2 * cost(1)[0], cost(2)[1])


class MemoryDecisions(unittest.TestCase):
    """Transcribed point estimates, spending rules and an invented scalar state."""

    @staticmethod
    def published_rows():
        # Mem0 v1, Table 2. Seconds and percentage points, not probabilities.
        return {
            "Full conversation": (None, Fraction("17.117"), Fraction("72.90")),
            "Mem0": (Fraction("0.200"), Fraction("1.440"), Fraction("66.88")),
            "Mem0 with a graph": (Fraction("0.657"), Fraction("2.590"), Fraction("68.44")),
        }

    def test_both_tables_match_the_source_rows(self):
        reader = ROOT.parent / "editions/reader_manuscript/current/chapters"
        for path in (reader / "unit-14-virtual-context-and-durable-semantic-memory.qmd",
                     ROOT.parent / "chapters/resource-economics-and-token-budgets.qmd"):
            text = path.read_text()
            self.assertIn("https://arxiv.org/pdf/2504.19413v1#page=11", text)
            rows = [line.strip("|").split("|") for line in text.splitlines()
                    if line.startswith("| ") and line.split("|")[1].strip() in self.published_rows()]
            self.assertEqual(len(rows), 3)
            self.assertEqual({name.strip(): tuple(None if c.strip() == "—" else Fraction(c.strip())
                                                  for c in values) for name, *values in rows},
                             self.published_rows())

    def test_budget_is_for_the_complete_answer(self):
        rows = self.published_rows()

        def choose(seconds, column=1):
            eligible = [key for key, row in rows.items()
                        if row[column] is not None and row[column] <= Fraction(seconds)]
            return max(eligible, key=lambda k: rows[k][-1], default=None)

        graph = "Mem0 with a graph"
        for seconds, result in [("1", None), ("1.439", None), ("1.440", "Mem0"), ("2", "Mem0"),
                                ("2.589", "Mem0"), ("2.590", graph), ("3", graph),
                                ("17.117", "Full conversation")]:
            self.assertEqual(choose(seconds), result, seconds)
        self.assertEqual(choose("2", column=0), graph)
        self.assertEqual(rows[graph][-1] - rows["Mem0"][-1], Fraction("1.56"))
        self.assertEqual(rows["Full conversation"][-1] - rows["Mem0"][-1], Fraction("6.02"))

    def test_gate_and_previous_update_have_separate_effects(self):
        # Titans v1, equations 13–14. Scalar reduction. No stored fact is decoded.
        def step(weight, previous_update, gate, gradient_term=0):
            update = Fraction(1, 2) * previous_update - gradient_term
            return (1 - gate) * weight + update, update

        self.assertEqual(step(8, 2, 1), (1, 1))
        self.assertEqual(step(8, 0, 1), (0, 0))
        self.assertEqual(step(8, 2, 0), (9, 1))
        self.assertEqual(step(8, 0, 1, 3), (-3, -3))
        self.assertEqual(step(*step(8, 2, 1), 1), (Fraction(1, 2), Fraction(1, 2)))

    def test_abstention_needs_two_populations(self):
        # Each pair is (answer when present, answer when absent).
        def results(pairs):
            if not pairs:
                raise ValueError("No questions")
            return (Fraction(sum(a == "Friday" for a, b in pairs), len(pairs)),
                    Fraction(sum(b is None for a, b in pairs), len(pairs)))

        self.assertEqual(results([(None, None)] * 10), (0, 1))
        self.assertEqual(results([("Friday", "Friday")] * 10), (1, 0))
        self.assertEqual(results([("Friday", None)]), (1, 1))
        with self.assertRaises(ValueError):
            results([])


class CompleteFrame(unittest.TestCase):
    """One byte identifies the mode, one the output count. Compare full frames."""

    @staticmethod
    def candidates(data):
        n = len(data)
        if not 1 <= n <= 255:
            raise ValueError("Choose from 1 to 255 bytes")
        yield b"L" + bytes([n]) + data
        if len(set(data)) == 1:
            yield b"R" + bytes([n, data[0]])
        if n >= 2:
            delta = (data[1] - data[0]) % 256
            if all((v - u) % 256 == delta for u, v in zip(data, data[1:])):
                yield b"S" + bytes([n, data[0], delta])

    @staticmethod
    def read(frame):
        if len(frame) < 2 or frame[1] == 0:
            raise ValueError("Missing length or empty frame")
        mode, count, body = frame[:1], frame[1], frame[2:]
        if mode == b"L" and len(body) == count:
            return body
        if mode == b"R" and len(body) == 1:
            return body * count
        if mode == b"S" and count >= 2 and len(body) == 2:
            start, step = body
            return bytes((start + step * i) % 256 for i in range(count))
        raise ValueError("Unknown mode or wrong payload size")

    def test_bit_saving_must_survive_the_update(self):
        for inputs, winner, baseline, total in (
            ([1, 3], b"L", 4, 4),
            ([1, 3, 5], b"S", 5, 4),
            ([1, 3, 6], b"L", 5, 5),
            ([3, 3, 3], b"R", 3, 3),
            ([254, 0, 2], b"S", 5, 4),
        ):
            frames = list(self.candidates(bytes(inputs)))
            incumbent = min((p for p in frames if p[:1] != b"S"), key=len)
            best = min(frames, key=len)  # Incumbents precede the proposed choice on ties.
            self.assertEqual((best[:1], len(incumbent), len(best)), (winner, baseline, total))
            self.assertEqual(self.read(best), bytes(inputs))

    def test_check_every_allowed_encoding_on_a_small_alphabet(self):
        counts = Counter()
        baseline = total = 0
        for n in range(1, 7):
            for values in product(range(4), repeat=n):
                data = bytes(values)
                frames = list(self.candidates(data))
                for frame in frames:
                    self.assertEqual(self.read(frame), data)
                chosen = min(frames, key=len)
                counts[chosen[:1]] += 1
                incumbent = min(len(p) for p in frames if p[:1] != b"S")
                baseline += incumbent
                total += len(chosen)
        self.assertEqual(sum(counts.values()), sum(4 ** n for n in range(1, 7)))
        self.assertEqual(counts, {b"L": 5434, b"R": 20, b"S": 6})
        self.assertEqual((baseline, total), (41808, 41800))
        self.assertEqual(total + 8, baseline)
        self.assertEqual(baseline, sum((n + 2) * 4**n - 4 * (n - 1) for n in range(1, 7)))

    def test_reject_incomplete_and_overlong_frames(self):
        for frame in [b"", b"L", b"L\x00", b"L\x02x", b"L\x01xy", b"X\x01x",
                      b"R\x02", b"R\x02xy", b"S\x02x", b"S\x01xy", b"S\x03xyz"]:
            with self.assertRaises(ValueError):
                self.read(frame)
        for data in (b"", bytes(256)):
            with self.assertRaises(ValueError):
                list(self.candidates(data))
        full = bytes(range(255))
        self.assertEqual(self.read(min(self.candidates(full), key=len)), full)


class PeakAndEnergy(unittest.TestCase):
    """Two half hours, two identical jobs. All quantities are invented."""

    def bill(self, starts, *, idle=2, single_job_cooling=0):
        if len(starts) != 2 or any(slot not in (0, 1) for slot in starts):
            raise ValueError("Schedule both jobs within the same one-hour window")
        counts = [starts.count(slot) for slot in (0, 1)]
        loads = [idle + 4 * n + (single_job_cooling if n == 1 else 0) for n in counts]
        return max(loads), Fraction(sum(loads), 2)

    def test_peak_limit_and_deadline_are_distinct_constraints(self):
        choices = list(product(range(2), repeat=2))
        self.assertEqual(self.bill((0, 0)), (10, 6))
        self.assertEqual(self.bill((0, 1)), (6, 6))
        self.assertEqual(Counter(map(self.bill, choices)), {(10, 6): 2, (6, 6): 2})
        qualified = [s for s in choices if self.bill(s)[0] <= 8]
        self.assertEqual(qualified, [(0, 1), (1, 0)])
        self.assertFalse(any(max(s) == 0 for s in qualified))
        self.assertEqual([s for s in qualified if s[0] == 0], [(0, 1)])

    def test_a_change_in_efficiency_breaks_the_energy_tie(self):
        # Suppose serving a single job costs an extra kW of cooling while active.
        self.assertEqual(self.bill((0, 1), single_job_cooling=1), (7, 7))
        self.assertEqual(self.bill((0, 0), single_job_cooling=1), (10, 6))
        for invalid in [(0,), (0, 2), (0, 0, 1)]:
            with self.assertRaises(ValueError):
                self.bill(invalid)


class GraphRetrievalChoices(unittest.TestCase):
    """Sensitivity to example selection using published, rounded point estimates."""

    def test_all_supporting_passages_in_the_first_five(self):
        # HippoRAG Table 6, AR@5. Percentages in tenths, no per-case outcomes.
        # Columns are MuSiQue, 2WikiMultiHopQA, HotpotQA.
        base = (161, 371, 590)
        graph = (224, 757, 579)
        gains = [g - b for g, b in zip(graph, base, strict=True)]
        self.assertEqual(gains, [63, 386, -11])
        self.assertEqual([round(Fraction(sum(r), 3)) for r in (base, graph)], [374, 520])
        _, wiki, hotpot = gains

        def margin(weight):
            if not 0 <= weight <= 1:
                raise ValueError("Use a proportion")
            return (weight * wiki + (1 - weight) * hotpot) / 1000

        self.assertEqual(margin(Fraction(11, 397)), 0)
        self.assertEqual(margin(Fraction(2, 100)), Fraction(-306, 100000))
        self.assertEqual(margin(Fraction(5, 100)), Fraction(885, 100000))
        self.assertLess(margin(Fraction(5, 100)), Fraction(1, 100))
        with self.assertRaises(ValueError):
            margin(Fraction(105, 100))

    def test_partial_recall_can_reverse_the_decision(self):
        # Hypothetical queries require exactly two passages each.
        def scores(found):
            self.assertTrue(all(0 <= n <= 2 for n in found))
            return Fraction(sum(found), 2 * len(found)), Fraction(found.count(2), len(found))

        self.assertEqual(scores([2, 1, 1, 1]), (Fraction(5, 8), Fraction(1, 4)))
        self.assertEqual(scores([2, 2, 0, 0]), (Fraction(1, 2), Fraction(1, 2)))

    def test_comparator_changes_a_judged_preference(self):
        # GraphRAG Table 6. Podcast comprehensiveness scores in hundredths of a point.
        c0_vs_vector, c0_vs_text = 7192, 5024
        self.assertEqual(c0_vs_vector - c0_vs_text, 2168)
        # Table 2. Per-question context tokens only. The fixed overhead is invented.
        root, text = 26657, 1014611
        extra = 3_000_000
        self.assertEqual(text - root, 987954)
        self.assertGreater(extra + 3 * root, 3 * text)
        self.assertLess(extra + 4 * root, 4 * text)


class TeachingAndChoice(unittest.TestCase):
    """Paper examples and an invented probability of observing the demonstration."""

    def test_the_second_choice_can_pay_for_the_first(self):
        def value(pair, weight):
            clips, staples = pair
            return weight * clips + (1 - weight) * staples

        weight = Fraction(49, 100)
        now = [(0, 2), (1, 1), (2, 0)]
        later = [(0, 90), (50, 50), (90, 0)]
        first = max(now, key=lambda bundle: value(bundle, weight))
        self.assertEqual(first, (0, 2))
        # After observing (0, 2) under the assumed immediate-choice policy,
        # the machine takes the mean of a uniform distribution on [0, 0.5).
        reply = max(later, key=lambda bundle: value(bundle, Fraction(1, 4)))
        self.assertEqual(reply, (0, 90))
        scores = [value(h, weight) + value(r, weight) for h, r in zip(now, later, strict=True)]
        self.assertEqual(scores, [Fraction(4692, 100), 51, Fraction(4508, 100)])
        cost = value(first, weight) - value((1, 1), weight)
        gain = value((50, 50), weight) - value(reply, weight)
        self.assertEqual(cost, Fraction(1, 50))
        self.assertEqual(gain, Fraction(41, 10))
        self.assertEqual(cost / gain, Fraction(1, 205))
        self.assertLess(0 * gain - cost, 0)
        self.assertGreater(gain - cost, 0)

    def test_difference_in_selection_does_not_identify_a_change_in_total_sales(self):
        # Published percentages in tenths, Study 1.
        self.assertEqual(612 - 224, 388)
        self.assertEqual(612 - 268, 344)
        # Invented groups of twenty. Each row counts people who selected a
        # sponsored item, retained such an item, and retained any other item.
        def totals(chosen, kept, other):
            self.assertTrue(0 <= kept <= chosen <= 20)
            self.assertTrue(0 <= other <= 20 - chosen)
            return chosen, kept + other

        self.assertEqual(totals(4, 2, 5), (4, 7))
        self.assertEqual(totals(12, 5, 2), (12, 7))
        self.assertEqual(totals(12, 6, 3), (12, 9))
        with self.assertRaises(AssertionError):
            totals(4, 5, 2)


class LoadsAndCapacity(unittest.TestCase):
    def test_identical_loads_allow_different_assignments(self):
        from itertools import product

        original = "AAAABBBC"
        self.assertEqual([original.count(e) for e in "ABCD"], [4, 3, 1, 0])

        def moved(row):
            return sum(x != y for x, y in zip(original, row, strict=True))

        balanced = [row for row in product("ABCD", repeat=8)
                    if all(row.count(e) == 2 for e in "ABCD")]
        self.assertEqual(len(balanced), 2520)
        self.assertEqual({moved(row) for row in balanced}, set(range(3, 9)))
        for log, changes in [("AACDBBDC", 3), ("BBCDAACD", 8)]:
            self.assertIn(tuple(log), balanced)
            self.assertEqual(moved(log), changes)

    def test_scenario_endpoints_are_annual_averages(self):
        import calendar

        hours = 24 * (365 + calendar.isleap(2028))
        self.assertEqual(hours, 8784)
        for twh, rounded_gw in [(325, 37), (580, 66)]:
            average = Fraction(1000 * twh, hours)
            self.assertEqual(round(average, 1), rounded_gw)
            self.assertEqual(average * hours, twh * 1000)
        self.assertEqual(2 * (hours // 2), 1 * hours)
        self.assertLess(1, Fraction(3, 2))
        self.assertGreater(2, Fraction(3, 2))


class DistinctCases(unittest.TestCase):
    def test_each_report_can_be_at_ninety_percent_on_either_side_of_the_gate(self):
        # Shared, A-only and B-only groups have 10, 90 and 10 cases.
        totals = {}
        for shared in range(11):
            a_only, b_only = 90 - shared, 18 - shared
            if not (0 <= a_only <= 90 and 0 <= b_only <= 10):
                continue
            a = {i: i < shared if i < 10 else i - 10 < a_only for i in range(100)}
            b = {i: a[i] for i in range(10)}
            b.update({100 + i: i < b_only for i in range(10)})
            self.assertEqual((sum(a.values()), sum(b.values())), (90, 18))
            rows = a | b
            self.assertEqual(len(rows), 110)
            totals[shared] = sum(rows.values())
        self.assertEqual(totals, {8: 100, 9: 99, 10: 98})
        self.assertEqual([k for k, v in totals.items() if 10 * v >= 9 * 110], [8, 9])


class OutcomesAndReports(unittest.TestCase):
    def test_gains_can_hide_losses(self):
        before = set(range(1, 68))
        losses = {}
        for start in range(1, 25):
            after = set(range(start, start + 77))
            self.assertTrue(after <= set(range(1, 101)))
            lost, gained = len(before - after), len(after - before)
            self.assertEqual(gained - lost, 10)
            losses[lost] = gained
        # The intersection has at least 67 + 77 - 100 members.
        self.assertEqual(set(losses), set(range(67 - (67 + 77 - 100) + 1)))
        self.assertEqual((losses[0], losses[23]), (10, 33))

    def test_fraction_reporting_can_reverse_comparison(self):
        baseline = Fraction(20, 1000)
        for share, total, change in [
            (Fraction(1), 30, -1),
            (Fraction(1, 2), 60, 0),
            (Fraction(1, 4), 120, 1),
        ]:
            self.assertEqual(total * share, 30)
            current = Fraction(total, 3000)
            self.assertEqual((current > baseline) - (current < baseline), change)
            self.assertEqual(current * share, Fraction(1, 100))


class TheseusTaskComparison(unittest.TestCase):
    """The public summary allows arithmetic, without reconstructing individual submissions."""

    @classmethod
    def setUpClass(cls):
        path = ROOT / "theseus_public_task_bundle_import/fixtures/valid/public_task_bundle_import.valid.json"
        cls.fixture = json.loads(path.read_bytes(), parse_float=Fraction)
        cls.result = cls.fixture["benchmark_result"]
        chapter = (ROOT.parent / "chapters/fast-generation-architectures.qmd").read_text()
        cls.passage = " ".join(chapter.split("{#theseus-task-comparison}", 1)[1].split("\n### ", 1)[0].split())

    def test_pass_rates_use_tasks(self):
        result = self.result
        n = result["public_task_count"]
        self.assertEqual(n, self.fixture["task_bundle"]["selected_task_count"])
        self.assertEqual(n, 64)
        for mode, passes, displayed in [("single", 44, "68.75%"), ("multi", 45, "70.3125%")]:
            rate = result[f"{mode}_stream_pass_rate"]
            self.assertEqual(rate * n, passes)
            self.assertEqual(Fraction(displayed[:-1]), rate * 100)
            self.assertIn(f"{passes} of {n}", self.passage)
            self.assertIn(displayed, self.passage)
        self.assertEqual(result["pass_rate_delta"], Fraction(1, 64))
        self.assertTrue(self.fixture["public_boundary"]["case_manifest_metadata_only"])
        self.assertEqual(self.fixture["public_boundary"]["public_training_rows_written"], 0)
        for k in ("prompts_exported", "tests_exported", "solutions_exported", "candidate_code_exported"):
            self.assertFalse(self.fixture["public_boundary"][k])

    def test_totals_alone_leave_pairing_open(self):
        result = self.result
        wins = result["task_level_improvements_over_single_stream"]
        losses = result["task_level_regressions_vs_single_stream"]
        self.assertEqual((wins, losses), (1, 0))
        # Counts only. A joint table with more lost tasks can have identical margins.
        feasible = {(45 - both, 44 - both) for both in range(45) if 44 + 45 - both <= 64}
        self.assertIn((wins, losses), feasible)
        self.assertIn((2, 1), feasible)
        self.assertEqual(len(feasible), 20)
        self.assertIn("two gains and one loss", self.passage)

    def test_candidate_attempts_are_a_separate_denominator(self):
        quality = self.fixture["quality_boundary"]
        self.assertEqual((quality["candidate_attempts"], quality["quality_pass_count"]), (197, 45))
        self.assertEqual(self.result["student_candidate_count"], 512)
        self.assertIn("512 student candidates", self.passage)
        self.assertIn("197 candidate attempts and 45 passes", self.passage)
        for denominator in (quality["candidate_attempts"], self.result["student_candidate_count"]):
            self.assertNotEqual(Fraction(45, denominator), self.result["multi_stream_pass_rate"])

    def test_break_even_requires_a_common_clock_and_equal_task_value(self):
        ratio = self.result["multi_stream_pass_rate"] / self.result["single_stream_pass_rate"]
        self.assertEqual(ratio, Fraction(45, 44))
        self.assertIn(f"${ratio}$", self.passage)
        self.assertIn("hypothetical", self.passage)
        for elapsed, sign in [(44, 1), (45, 0), (46, -1)]:
            gap = Fraction(45, elapsed) - Fraction(44, 44)
            self.assertEqual((gap > 0) - (gap < 0), sign)
        # A single overall runtime cannot determine both sides.
        self.assertNotIn("single_stream_runtime_ms", self.result)
        self.assertNotIn("multi_stream_runtime_ms", self.result)
