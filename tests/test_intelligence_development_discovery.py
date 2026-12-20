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
