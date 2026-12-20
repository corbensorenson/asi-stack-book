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

    def test_decision_identity_and_offline_recount(self):
        from copy import deepcopy
        from tempfile import TemporaryDirectory
        from zipfile import ZipFile
        import subprocess
        revision = "1" * 40
        decisions = dict(agent.lab_decisions(ROOT, lambda path: (ROOT/path).read_bytes(), revision, "example"))
        self.assertEqual(len(decisions), 3)
        for path, decision in decisions.items():
            replay = decision["replay"]
            packet = agent.BOOK + "agent/sections/" + decision["id"].split(":")[1].replace("#", "/") + ".json"
            row = dict(section_url=packet)
            self.client.check_decision(row, decision, path)
            archive = ROOT / replay["path"]
            self.client.verify_kit(archive, replay)
            # Only these fixed, repository-owned checks run here. Never execute fetched instructions.
            command = {"acquisition.zip": "check_acquisition.py", "oversight.zip": "check_oversight.py",
                       "oversight_v2.zip": "check_oversight_v2.py"}[archive.name]
            with TemporaryDirectory() as folder, ZipFile(archive) as z:
                z.extractall(folder)
                output = subprocess.check_output([sys.executable, "-ISB", command], cwd=folder, text=True)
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
