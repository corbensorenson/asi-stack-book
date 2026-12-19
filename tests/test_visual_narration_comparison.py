"""A matched historical script is a different check from current caption accuracy."""

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import compare_visual_narration as tracks


class WrittenTracks(unittest.TestCase):
    vtt = ("WEBVTT\n\nNOTE\nContext only\n\n1\n00:00:00.000 --> 00:00:01.000\nOne\n"
           "line.\n\n2\n00:00:01.000 --> 00:00:02.000\nTwo.")

    def test_plain_cues_preserve_words_and_ignore_header_notes(self):
        self.assertEqual(["One line.", "Two."], tracks.cues(self.vtt.replace("\n", "\r\n")))
        for malformed in ("WEBVTT", self.vtt.replace("\n1\n", "\n2\n"), self.vtt.replace("\n2\n", "\n3\n"),
                          self.vtt.replace("-->", "-"), self.vtt.replace("One", "<i>One</i>")):
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                tracks.cues(malformed)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.key = next(iter(tracks.REVISIONS))
        self.target = {}
        self.put("narration", "One line. Three.")
        self.put("treatment", "{}")
        self.put("caption", self.vtt)
        self.put("transcript", "old transcript")
        self.put("thumbnail", "old image")
        self.plan = {"chapter_id": self.key, "narration_sha256": self.target["narration_sha256"],
                     "treatment_sha256": self.target["treatment_sha256"],
                     "beats": [{"narration": "One line."}, {"narration": "Three."}]}
        self.put("beat_plan", json.dumps(self.plan))
        self.previous = {self.target[k + "_path"]: (self.root / self.target[k + "_path"]).read_bytes()
                         for k in ("transcript", "thumbnail", "caption")}
        self.previous[self.target["narration_path"]] = b"One line. Two."

    def put(self, name, text):
        path = Path("visual_edition/chapters") / self.key / "generation-2" / tracks.FILES[name]
        self.target[name + "_path"] = path.as_posix()
        self.target[name + "_sha256"] = hashlib.sha256(text.encode()).hexdigest()
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_bytes(text.encode())

    def compare(self):
        def get(rev, path, *, root):
            self.assertEqual(tracks.REVISIONS[self.key], rev)
            return self.previous[path]

        with patch.object(tracks, "historical_bytes", side_effect=get):
            return tracks.compare(self.key, self.target, self.root)

    def test_revised_script_and_repeatable_historical_attachments(self):
        old = self.compare()
        self.assertTrue(old["matches_old_words"])
        self.assertFalse(old["matches_current_words"])
        self.assertTrue(all(old["same_as_historical_files"].values()))
        self.put("caption", self.vtt.replace("Two.", "Three."))
        new = self.compare()
        self.assertFalse(new["matches_old_words"])
        self.assertTrue(new["matches_current_words"])
        self.assertFalse(new["same_as_historical_files"]["caption"])
        self.assertTrue(new["same_as_historical_files"]["transcript"])

    def test_reordered_words_missing_cue_and_changed_beat(self):
        for vtt in (self.vtt.split("\n\n2")[0], self.vtt.replace("One\nline.", "line. One")):
            self.put("caption", vtt)
            self.assertFalse(self.compare()["matches_old_words"])
        self.plan["beats"].reverse()
        self.put("beat_plan", json.dumps(self.plan))
        with self.assertRaisesRegex(ValueError, "planned words"):
            self.compare()

    def test_missing_record_path_and_inconsistent_hashes(self):
        self.put("narration", "changed")
        with self.assertRaisesRegex(ValueError, "another script"):
            self.compare()
        self.target["caption_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "differs from ledger"):
            self.compare()
        self.target["caption_path"] = "../unrelated"
        with self.assertRaisesRegex(ValueError, "unexpected"):
            self.compare()


class TreatmentBindings(unittest.TestCase):
    def setUp(self):
        self.entry = next(e for e in tracks.production.load(
            "visual_edition/manim_v2_production_ledger.json")["entries"]
                          if e["chapter_id"] == "the-efficient-asi-hypothesis")

    def test_source_drift_is_independent_of_assignment(self):
        production = tracks.production
        note = "ext_emergent_abilities_2022"
        record = "ext_scaling_laws_neural_language_models_2020"
        treatment = production.load(self.entry["target"]["treatment_path"])
        revision = treatment["source_commit"]
        data = json.loads(tracks.historical_bytes(revision, "book_structure.json"))
        chapter, = (c for part in data["parts"] for c in part["chapters"]
                    if c["id"] == self.entry["chapter_id"])
        inventory = "sources/source_inventory.json"
        records = json.loads(tracks.historical_bytes(revision, inventory))
        rows = {r["id"]: r for r in records}
        rows[record]["test"] = True
        paths = [f"sources/source_notes/{sid}.md" for sid in chapter["source_ids"]]
        files = tracks.historical_files(revision, paths + [chapter["file"]])
        files[paths[chapter["source_ids"].index(note)]] += b"changed note"
        files[chapter["file"]] += b"changed chapter"
        hashes = {p: hashlib.sha256(data).hexdigest() for p, data in files.items()}
        context = production.chapter_source_context_digest(chapter, rows, hashes)
        entry = {**self.entry, "chapter_sha256": hashes[chapter["file"]], "source_context_sha256": context}
        original_load, original_digest = production.load, production.digest
        with patch.object(production, "canonical_chapters", return_value=[chapter]), \
             patch.object(production, "load", lambda p: records if p == inventory else original_load(p)), \
             patch.object(production, "digest", lambda p: hashes[p] if p in hashes else original_digest(p)):
            changes = tracks.source_changes(entry)
        self.assertTrue(changes["chapter_changed"])
        self.assertTrue(changes["context_changed"])
        self.assertFalse(changes["assigned_list_changed"])
        self.assertEqual(changes["changed_notes"], [note])
        self.assertEqual(changes["changed_records"], [record])

    def test_reject_unbound_manuscript_context_scene_and_history(self):
        for key in ("chapter_sha256", "source_context_sha256"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "source binding"):
                tracks.source_changes({**self.entry, key: "0" * 64})
        with self.assertRaisesRegex(ValueError, "scene differs"):
            tracks.source_changes({**self.entry, "target": {**self.entry["target"], "scene_sha256": ""}})
        real = tracks.historical_files

        def corrupt(*args):
            files = real(*args)
            path = next(p for p in files if p.endswith(".md"))
            files[path] += b"changed"
            return files

        with patch.object(tracks, "historical_files", corrupt), self.assertRaisesRegex(ValueError, "source binding"):
            tracks.source_changes(self.entry)
