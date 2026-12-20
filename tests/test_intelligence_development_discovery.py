"""Scope, identity and lookup tests which do not require Quarto or a server."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agent_reading as agent
import research_dictionary as dictionary


class Catalog(unittest.TestCase):
    def test_course_owners(self):
        entries = dictionary.practical_volumes(json.loads((ROOT/"book_structure.json").read_text()), ROOT)
        self.assertEqual(len(entries), 26)
        self.assertEqual(len({k for k, _, _ in entries}), len(entries))
        self.assertEqual([dictionary.volume_type(entries[n][2]) for n in (0, 1, 8, 9, 10, 21, 25)],
                         [("training", "guide"), ("training", "lesson"), ("training", "lesson"),
                          ("inference", "guide"), ("inference", "lesson"), ("inference", "lesson"),
                          ("appendix", "reference")])
        self.assertEqual(entries[8][2], "training/experimental-training-science.html")

    def test_qualified_collision(self):
        a = dict(id="alpha", scope="technical", kind="chapter", title="Test", path="chapters/a.html",
                 headings=[("shared", "5.2 A choice?"), ("next", "Outcome")])
        b = dict(a, id="beta", scope="reader", path="reader/b.html", kind="lesson")
        agent.validate_volumes([a, b])
        first, other = [agent.describe_section(row, 0, "one short synopsis") for row in [a, b]]
        self.assertNotEqual(first["id"], other["id"])
        self.assertEqual(first["normalized_heading"], "a choice")
        self.assertEqual(first["neighbors"], {"next": "technical:alpha#next"})
        self.assertEqual(other["neighbors"], {"next": "reader:beta#next"})
        for bad in [dict(b, path=a["path"]), dict(b, id=a["id"]), dict(b, scope="technical"),
                    dict(b, headings=[]), dict(b, headings=[("", "Not addressable")]),
                    dict(b, headings=a["headings"] * 2)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                agent.validate_volumes([a, bad])

    def test_exercise_carries_no_formal_support(self):
        v = dict(id="proof", scope="technical", kind="chapter", title="Test",
                 path="chapters/executable-specifications-and-lean-proof-envelope.html",
                 headings=[("common-response", "One choice")])
        row = agent.describe_section(v, 0, "Check the guarantee")
        self.assertEqual(row["kind"], "proof_exercise")
        self.assertIn("Dispatch.commonResponse", row["aliases"])
        self.assertNotIn("support_state", row)

    def test_scoped_routes_keep_both_citations(self):
        from hashlib import sha256
        volumes = [dict(id=key, path=path, scope=scope, kind=kind, title="Overview",
                        headings=[("a-choice", "5.1 A choice?")])
                   for key, path, scope, kind in [
                       ("alpha", "chapters/a.html", "technical", "chapter"),
                       ("beta", "reader/b.html", "reader", "lesson")]]
        index = dict(agent.route_shards(volumes, [], "rev", "snapshot"))
        shard = sha256(b"a choice").hexdigest()[:2]
        data = index[agent.SECTION_LOOKUP.format(shard=shard)]
        self.assertEqual((data["source_commit"], data["snapshot_id"]), ("rev", "snapshot"))
        self.assertEqual([row["id"] for row in data["routes"]["a choice"]],
                         ["technical:alpha#a-choice", "reader:beta#a-choice"])
        self.assertEqual(len(index), 256)
        self.assertEqual(agent.normalized_heading("Ａ—Choice?"), "a choice")

class Client(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("client", ROOT/"skills/asi-stack-reader/scripts/read_book.py")
        cls.client = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.client)

    def fixture(self, *, legacy=False, switched=False):
        volume = dict(id="course", path="training/start.html", scope="training", kind="lesson",
                      title="Overview", headings=[("a-choice", "7.1 A choice?")])
        reference = dict(id="study:prior", title="Prior test", section_url=agent.BOOK + "agent/test.json")
        index = dict(book_url=agent.BOOK, source_commit="test", snapshot_id="version",
                     evidence_lookup=dict(catalog="agent/lookup.json"))
        data = {"agent-index.json": index, "agent/lookup.json": dict(source_commit="test", snapshot_id="version",
                                                                    records=[reference])}
        if not legacy:
            index["route_lookup"] = dict(version=1, prefix_length=2, template=agent.SECTION_LOOKUP)
            data.update(agent.route_shards([volume], [reference], "wrong" if switched else "test", "version"))
        return {agent.BOOK + k: json.dumps(v).encode() for k, v in data.items()}

    def test_cold_warm_scope_and_denial(self):
        from unittest.mock import patch
        with patch.object(self.client, "fetch", side_effect=self.fixture().__getitem__):
            a, b = self.client.find_passages(agent.BOOK, ["#A-Choice", "Ａ choice?"], trace=True)["queries"]
            self.assertEqual(a["matches"][0]["matched_by"], "exact_anchor")
            self.assertEqual(a["trace"]["requests"], 2)
            self.assertFalse(any(r["path"].endswith("sections.json") for r in a["trace"]["reads"]))
            self.assertEqual(b["trace"]["bytes"], 0)
            result, = self.client.find_passages(agent.BOOK, ["a choice"], scope="evidence")["queries"]
            self.assertFalse(result["matches"])
            for q in ("unrelated train", "service", "prior unrelated anecdote"):
                result, = self.client.find_passages(agent.BOOK, [q])["queries"]
                self.assertEqual(result["status"], "no_relevant_indexed_evidence")

    def test_legacy_and_interrupted(self):
        from unittest.mock import patch
        with patch.object(self.client, "fetch", side_effect=self.fixture(legacy=True).__getitem__):
            hit, miss = self.client.find_passages(agent.BOOK, ["study:prior", "a choice"])["queries"]
            self.assertEqual(hit["matches"][0]["id"], "study:prior")
            self.assertEqual(miss["status"], "shortlist_miss")
        with patch.object(self.client, "fetch", side_effect=self.fixture(switched=True).__getitem__):
            with self.assertRaisesRegex(ValueError, "Publication changed"):
                self.client.find_passages(agent.BOOK, ["a choice"])
        with patch.object(self.client, "fetch", side_effect=OSError()):
            with self.assertRaisesRegex(ValueError, "unavailable_index"):
                self.client.find_passages(agent.BOOK, ["a choice"])

    def test_deleted_artifact(self):
        def missing(path):
            if path.endswith("acquisition.zip"):
                raise FileNotFoundError(path)
            return (ROOT/path).read_bytes()
        with self.assertRaises(FileNotFoundError):
            list(agent.lab_decisions(ROOT, missing, "test", "test"))

    def test_decision_identity_and_offline_recount(self):
        from copy import deepcopy
        from tempfile import TemporaryDirectory
        from zipfile import ZipFile
        import subprocess
        revision = "1" * 40
        decisions = dict(agent.lab_decisions(ROOT, lambda path: (ROOT/path).read_bytes(), revision, "example"))
        self.assertEqual(len(decisions), 4)
        for path, decision in decisions.items():
            replay = decision["replay"]
            packet = agent.BOOK + "agent/sections/" + decision["id"].split(":")[1].replace("#", "/") + ".json"
            row = dict(section_url=packet)
            self.client.check_decision(row, decision, path)
            archive = ROOT / replay["path"]
            self.client.verify_kit(archive, replay)
            # Only these fixed, repository-owned checks run here. Never execute fetched instructions.
            command = {"acquisition.zip": ["check_acquisition.py"], "oversight.zip": ["check_oversight.py"],
                       "oversight_v2.zip": ["check_oversight_v2.py"],
                       "last_shift.zip": ["run.py", "--case", "LS-07"]}[archive.name]
            with TemporaryDirectory() as folder, ZipFile(archive) as z:
                z.extractall(folder)
                output = subprocess.check_output([sys.executable, "-ISB", *command], cwd=folder, text=True)
                for token in replay["expected"]:
                    self.assertIn(token, output)
                damaged = Path(folder)/"bad.zip"
                damaged.write_bytes(archive.read_bytes()[:-1]+b"x")
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    self.client.verify_kit(damaged, replay)
            for field, value in (("path", "../other.zip"), ("argv", ["other"]), ("members", {"../x": "1"*64})):
                bad = deepcopy(decision)
                bad["replay"][field] = value
                with self.assertRaises(ValueError):
                    self.client.check_decision(row, bad, path)
            with self.assertRaises(ValueError):
                self.client.check_decision(dict(section_url="https://example.invalid/"), decision, path)
        old, current = (decisions[f"agent/decisions/{k}.json"] for k in ("oversight", "oversight_v2"))
        self.assertEqual(agent.LAB_ROUTES[old["superseded_by"]], "oversight_v2")
        self.assertEqual(agent.LAB_ROUTES[current["predecessor"]], "oversight")
        self.assertEqual([d["observation"]["mixed"] for d in (old, current)], [181, 168])

# Public development clues. A route match is not a finding about reader performance.
CASES = {
    "path-curious": ["appendix:appendix-research-experiment-templates#path-curious"],
    "path-programmer": ["appendix:appendix-research-experiment-templates#path-programmer"],
    "path-agent-builder": ["appendix:appendix-research-experiment-templates#path-agent-builder"],
    "path-researcher": ["appendix:appendix-research-experiment-templates#path-researcher"],
    "path-operator": ["appendix:appendix-research-experiment-templates#path-operator"],
    "fund-one-test": ["appendix:appendix-research-experiment-templates#fund-one-test"],
    "editor-test": ["appendix:appendix-research-experiment-templates#editor-test"],
    "review-test": ["appendix:appendix-research-experiment-templates#review-test"],
    "scale-test": ["appendix:appendix-research-experiment-templates#scale-test"],
    "frontier-gate": ["appendix:appendix-research-experiment-templates#frontier-gate"],
    "audit-booking": ["appendix:appendix-research-experiment-templates#audit-booking"],
    "audit-router": ["appendix:appendix-research-experiment-templates#audit-router"],
    "audit-composition": ["appendix:appendix-research-experiment-templates#audit-composition"],
    "audit-reuse": ["appendix:appendix-research-experiment-templates#audit-reuse"],
    "audit-intake": ["appendix:appendix-research-experiment-templates#audit-intake"],
    "audit-review": ["appendix:appendix-research-experiment-templates#audit-review"],
    "audit-promise": ["appendix:appendix-research-experiment-templates#audit-promise"],
    "audit-receipt": ["appendix:appendix-research-experiment-templates#audit-receipt"],
    "audit-atlas": ["appendix:appendix-research-experiment-templates#audit-atlas"],
    "audit-programming": ["appendix:appendix-research-experiment-templates#audit-programming"],
    "spend-one-unit": ["technical:routing-heads-and-specialist-cores#spend-one-unit"],
    "missing-reply": ["technical:integrated-reference-architecture#missing-reply"],
    "two-shortest-paths": ["technical:replaceable-cognitive-substrates-beyond-transformer-monoculture#two-shortest-paths"],
    "one-ticket-clock": ["technical:fast-generation-architectures#one-ticket-clock"],
    "reopen-the-screen": ["technical:benchmark-ratchets-and-anti-goodhart-evidence#reopen-the-screen"],

    "Which train was canceled?": [agent.BOOKING],
    "booking-key": [agent.BOOKING],
    "booking join": [agent.BOOKING],
    "LS-07": [agent.SHIFT],
    "op-7": [agent.SHIFT],
    "last shift kit": [agent.SHIFT],
    "booking-practice": ["technical:procedural-memory-and-cognitive-loop-closure#booking-practice"],
    "booking-evidence": ["technical:procedural-memory-and-cognitive-loop-closure#booking-evidence"],
    "two-perfect-rules": ["reader:unit-19#two-perfect-rules"],
    "unseen-journeys": ["technical:learning-theory-generalization-and-scaling-science#unseen-journeys"],
    "two-desks": ["technical:executable-specifications-and-lean-proof-envelope#two-desks"],
    "selector-menu": ["technical:routing-heads-and-specialist-cores#selector-menu"],
    "transfer-credit": ["technical:learning-compute-topology-and-adaptive-process-architecture#transfer-credit"],
    "six-questions": ["technical:asi-is-a-stack-not-a-model#six-questions"],
    "withdrawal drill": ["evidence_passage:withdrawal-uniform"],
    "Could the team restore service without the assistant?": ["evidence_passage:withdrawal-uniform"],
    "mixed review and lottery": ["evidence_passage:withdrawal-uniform"],
    "Who never made a request?": ["technical:human-intent-as-a-formal-input#before-a-request"],
    "transfer-curriculum": ["technical:governed-model-training-distributed-optimization-and-scaling#transfer-curriculum"],
    "recipe-cross": ["training:training-experimental-training-science#recipe-cross"],
    "train a model": ["training:training-guide#course-map"],
    "speculative decoding": ["inference:inference-speculative-generation#draft-trace"],
    "gradient checkpoint": [],
    "last shift without the best model": ["reader:unit-26#last-shift",
                                         "technical:open-research-agenda-and-bibliography-plan#last-shift"],
    "Before you promise the ride": ["technical:asi-is-a-stack-not-a-model#promise-before-intake"],
    "commonResponse": ["technical:executable-specifications-and-lean-proof-envelope#common-response"],
    "Atlas correction": ["evidence_passage:atlas-corrected-decision", "evidence_passage:atlas-original-proceed-decision"],
    "reference disagreement": ["evidence_passage:reference-disagreement"],
    "scoped Git": ["study:scoped-git"],
    "cost accounting": ["evidence_passage:selected_route_has_minimum_modeled_cost", "study_run:sygus-external-transfer"],
    "Dory serving depth": ["evidence_passage:dory-eligible-depth-policy"],
}
NEGATIVE = {
    "LS-07 observed pickup rate in real offices": "no_relevant_indexed_evidence",
    "unseen journeys on live rail traffic": "no_relevant_indexed_evidence",
    "proof of two real seats": "no_relevant_indexed_evidence",
    "bookng-key": "no_relevant_indexed_evidence",
    "booking join for interstellar flights": "no_relevant_indexed_evidence",
    "unfindable-sixteen-zrq": "no_relevant_indexed_evidence",
    "service": "no_relevant_indexed_evidence",
    "How many people restored service in the withdrawal drill?": "missing_observation",
    "Does mixed review improve human recovery in real offices?": "unresolved_scientific_question",
}


def check_site(site):
    """Run explicitly on an assembled candidate. Print a compact reviewable trace."""
    from collections import Counter
    Client.setUpClass()
    reader = Client.client
    base = site.as_uri() + "/"
    read = lambda path: json.loads((site/path).read_bytes())
    revision = read("agent-index.json")["source_commit"]
    cold = Counter()
    for clue, wanted in {**CASES, **{q: [] for q in NEGATIVE}}.items():
        answers = reader.find_passages(base, [clue, clue], trace=True)
        assert answers["book_revision"] == revision
        one, warm = answers["queries"]
        ids = [row["id"] for row in one["matches"]]
        assert one["matches"] == warm["matches"] and warm["trace"]["bytes"] == 0
        assert ids[:len(wanted)] == wanted and bool(ids) == bool(wanted), (clue, ids, wanted)
        if not wanted:
            assert one["status"] == NEGATIVE.get(clue, "no_relevant_indexed_evidence")
        if len(wanted) > 1:
            assert one["ambiguous"] and one["alternatives"] and one["follow_up"]
        if clue == "cost accounting":
            assert one["status"] == "topic_only"
        if clue == "booking-key":
            assert one["trace"]["bytes"] < 64716 and one["trace"]["requests"] == 3
        for row in one["matches"]:
            assert row["section_url"].startswith(agent.BOOK)
            target = read(row["section_url"].removeprefix(agent.BOOK))
            assert target["source_commit"] == revision
            if row["scope"] != "evidence":
                assert row["id"].endswith("#" + target["url"].partition("#")[2])
            if row["id"] in agent.LAB_ROUTES:
                decision = row["decision"]
                assert decision["url"] == target["url"] and decision["source_commit"] == revision
                for prefix in ("", "latest/"):
                    reader.verify_kit(site/prefix/decision["replay"]["path"], decision["replay"])
        cold[one["status"]] += 1
        print(clue, one["status"], ids, one["trace"]["requests"], one["trace"]["bytes"])
    for url in [agent.BOOK + "latest/chapters/a.html#booking-key", "https://example.invalid/booking-key"]:
        try:
            reader.find_passages(base, [url])
        except ValueError as exc:
            assert "different edition" in str(exc)
        else:
            raise AssertionError("Accepted an unqualified edition switch")
    all_sections = read("agent/sections.json")
    assert all_sections["source_commit"] == revision
    count = 0
    for volume in all_sections["volumes"]:
        for row in volume["sections"]:
            packet = read(row["file"])
            assert packet["source_commit"] == revision
            assert packet["url"] == agent.BOOK + volume["path"] + "#" + row["anchor"]
            if row["anchor"] == "chapter-status" and volume["scope"] == "technical":
                import re
                raw = (ROOT/Path(volume["path"]).with_suffix(".qmd")).read_text()
                declared = re.search(r'(?m)^last_updated: *["\x27]?(\d{4}-\d{2}-\d{2})', raw)[1]
                assert "Chapter revision | " + declared in " ".join(packet["text"].split()), volume["id"]
                assert "| Last updated |" not in raw
            if row["anchor"] == "last-shift":
                other = read(packet["alternate_edition"]["section_url"].removeprefix(agent.BOOK))
                assert other["alternate_edition"]["url"] == packet["url"]
            count += 1
    print(revision, count, "revision checks", dict(cold))
    print("All expected leading routes and required top-two alternatives found. No false support on controls.")


if __name__ == "__main__":
    check_site(Path(sys.argv[1]).resolve())


class PrintedLookup(unittest.TestCase):
    def test_printed_and_short_names(self):
        from hashlib import sha256
        import importlib.util
        spec = importlib.util.spec_from_file_location("standalone", ROOT/"skills/asi-stack-reader/scripts/read_book.py")
        reader = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(reader)
        titles = [("booking-key","53.7.1 Which train was canceled?"),
                  ("quantity","53.8 At 115.2 units"), ("name","LS-07 and op-7"),
                  ("proof","K.1 A → B"), ("decimal","115.2")]
        volume = dict(id="example", title="Before buying a ticket", scope="technical",
                      path="chapters/example.html", kind="chapter", headings=titles)
        shards = dict(agent.route_shards([volume], [], "rev", "snapshot"))
        for anchor, title in titles + [("booking-key","Chapter 53"), ("booking-key","Which train was canceled?"),
                                       ("booking-key","Chapter 53 Before buying a ticket")]:
            key = reader.search_key(title)
            self.assertEqual(key, agent.route_key(title))
            path = agent.SECTION_LOOKUP.format(shard=sha256(key.encode()).hexdigest()[:2])
            self.assertEqual(shards[path]["routes"][key][0]["id"], "technical:example#"+anchor)

    def test_exercise_in_part_keeps_both_passages(self):
        parser = agent.PassageParser()
        html = ('<main><section id="part"><h2>Part I</h2><div id="check-example"><p>Read</p>'
                '<details><summary>Reveal</summary>Answer</details></div><p>Later</p></section></main>')
        parser.feed(html)
        self.assertIn("Later", parser.records["part"][0])
        self.assertNotIn("Later", parser.records["check-example"][0])
        self.assertIn("Answer", parser.records["check-example"][0])
        self.assertEqual(parser.ancestors["check-example"], ["part"])
