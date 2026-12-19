"""Exercises the actual disposable repositories. The August result stays read-only."""

from copy import deepcopy
from zipfile import ZipFile
import json
import os
import shutil
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import inspect_governed_change as demo


class ReadbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.work = Path(temporary.name) / "trials"
        cls.packet = demo.local_replay(cls.work)
        cls.denial = "full_governed--blocked_authority"
        cls.good = "full_governed--happy"

    def test_fresh(self):
        report = demo.readback(self.work, self.packet)
        self.assertEqual(report["terminal_file_checks"], 12)
        self.assertEqual(report["legacy_true_flags"], 12)
        rejected = report["observed_file_rejections"]
        skipped = report["file_test_skipped"]
        self.assertEqual((len(rejected), len(skipped)), (6, 6))
        self.assertIn(self.denial, skipped)
        self.assertIn(self.good, rejected)
        self.assertEqual(report["governed"]["blocked_authority"]["changed_local_files"], [])
        self.assertEqual(report["governed"]["happy"]["changed_local_files"], list(demo.FILES))

    def test_archive_and_git_are_not_interchangeable(self):
        with self.assertRaisesRegex(ValueError, "source mismatch"):
            demo.readback(self.work, self.packet, archived=True)

    def test_six_files_without_history(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            runner = "scripts/run_p5_u1_governed_repository_change.py"
            entry = "scripts/inspect_governed_change.py"
            design = demo.DESIGN.relative_to(demo.ROOT)
            lock = design.parent / "standalone_inputs/input_lock.json"
            paths = [entry, runner, design, lock] + [
                row["path"] for row in demo.load(demo.ROOT / lock)["files"].values()]
            self.assertEqual(len(paths), 6)
            for relative in paths:
                (root / relative).parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(demo.ROOT / relative, root / relative)
            plan, blobs = demo.archive_inputs(root)
            for name, data in blobs.items():
                self.assertEqual(data, demo.git(demo.ROOT, "show",
                                 plan["task"]["pre_fix_commit"] + ":" + name))
            args = [sys.executable, "-I", "-B", entry, "--archived"]
            env = dict(PATH=os.environ["PATH"], HOME=folder, TMPDIR=folder)
            report = json.loads(subprocess.check_output(args, env=env, cwd=root, timeout=200))
            self.assertEqual(report.pop("source"), "two archived blobs, no history check")
            ordinary = demo.readback(self.work, self.packet)
            self.assertEqual(ordinary.pop("source"), "Git history")
            self.assertEqual(report, ordinary)
            self.assertEqual(set(map(Path, paths)),
                             {p.relative_to(root) for p in root.rglob("*") if p.is_file()})
            for relative in paths[1:]:
                with self.subTest(relative=relative):
                    file = root / relative
                    data = file.read_bytes()
                    try:
                        file.write_bytes(data + b" ")
                        with self.assertRaisesRegex(ValueError, "archive"):
                            demo.archive_inputs(root)
                    finally:
                        file.write_bytes(data)

    def test_skip_is_not_a_rejection(self):
        altered = deepcopy(self.packet)
        altered["observations"][self.denial] = altered["observations"][self.good]
        with self.assertRaisesRegex(ValueError, "unexpected mutation"):
            demo.readback(self.work, altered)

    def test_true_flag_is_insufficient(self):
        for events in ([], [["return", True]], [["checked altered file", False, False], ["return", True]]):
            with self.subTest(events=events):
                altered = deepcopy(self.packet)
                altered["observations"][self.good] = events
                with self.assertRaisesRegex(ValueError, "no observed rejection"):
                    demo.readback(self.work, altered)

    def test_denied_edit_even_if_bytes_were_restored(self):
        altered = deepcopy(self.packet)
        altered["attempts"][self.denial] = [demo.OWNER]
        with self.assertRaisesRegex(ValueError, "edit sequence"):
            demo.readback(self.work, altered)

    def test_adverse_case_missing(self):
        altered = deepcopy(self.packet)
        altered["result"]["trials"].pop()
        with self.assertRaisesRegex(ValueError, "incomplete matrix"):
            demo.readback(self.work, altered)

    def test_recovery_needs_both_files(self):
        altered = deepcopy(self.packet)
        altered["attempts"]["full_governed--crash_recovery"] = [demo.OWNER]
        with self.assertRaisesRegex(ValueError, "edit sequence"):
            demo.readback(self.work, altered)

    def test_missing_restore_despite_identical_final_files_and_calls(self):
        altered = deepcopy(self.packet)
        key = "full_governed--crash_recovery"
        samples = altered["snapshots"][key]
        self.assertEqual(len(samples), 6)
        self.assertNotEqual(samples[1]["files"], samples[2]["files"])
        samples[2]["files"] = samples[1]["files"]
        with self.assertRaisesRegex(ValueError, "intermediate bytes"):
            demo.readback(self.work, altered)

    def test_changed_permission_during_edit(self):
        altered = deepcopy(self.packet)
        altered["snapshots"][self.good][0]["permission"]["scope"] = [demo.OWNER]
        with self.assertRaisesRegex(ValueError, "permission at edit"):
            demo.readback(self.work, altered)

    def test_no_observation_of_return(self):
        altered = deepcopy(self.packet)
        altered["snapshots"][self.good].pop()
        with self.assertRaisesRegex(ValueError, "missing edit observation"):
            demo.readback(self.work, altered)

    def test_reset_both_pointers_cannot_substitute_for_compensation(self):
        remote = self.work / "full_governed--external_effect_compensation/remote.git"
        main = demo.git(remote, "rev-parse", "main").decode().strip()
        original = demo.git(remote, "rev-parse", "main^").decode().strip()
        pointers = ("refs/heads/main", "refs/p5-u1/compensations/source-link-fix")
        try:
            for ref in pointers:
                demo.git(remote, "update-ref", ref, original)
            with self.assertRaisesRegex(ValueError, "compensation history"):
                demo.readback(self.work, self.packet)
        finally:
            for ref in pointers:
                demo.git(remote, "update-ref", ref, main)

    def test_first_repair_zip(self):
        with tempfile.TemporaryDirectory(prefix="first exercise ") as tmp:
            root = Path(tmp)
            entry = "scripts/inspect_governed_change.py"
            create = [sys.executable, "-I", "-B", str(demo.ROOT / entry), "--kit"]
            for name in ("one.zip", "two.zip"):
                subprocess.run(create + [name], cwd=root, capture_output=True, check=True, timeout=20)
            kit = root / "one.zip"
            self.assertEqual(kit.read_bytes(), (root / "two.zip").read_bytes())
            repeat = subprocess.run(create + ["one.zip"], cwd=root, capture_output=True, timeout=20)
            self.assertNotEqual(repeat.returncode, 0)
            self.assertEqual(kit.read_bytes(), (root / "two.zip").read_bytes())
            with ZipFile(kit) as archive:
                self.assertEqual(len(archive.namelist()), 7)
                self.assertIsNone(archive.testzip())
                archive.extractall(root)
            folder = root / "first-repair"
            instructions = (folder / "START_HERE.md").read_text()
            command = ["-I", "-B", entry, "--archived", "--brief"]
            self.assertIn("python3 " + " ".join(command), instructions)
            self.assertIn("python3.12 --version", instructions)
            self.assertIn("without `--brief`", instructions)
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            report = subprocess.check_output([sys.executable, *command], timeout=200, cwd=folder,
                    env=dict(PATH=os.environ["PATH"], HOME=tmp, TMPDIR=tmp)).decode()
            self.assertIn("two archived blobs", report)
            self.assertEqual(report.count(demo.FIX.decode().strip()), 1)
            for decision in demo.OUTCOMES.values():
                self.assertIn(decision, report)
            self.assertIn("refs/p5-u1/effects/source-link-fix", report)
            self.assertIn("none -> generator", report)
            self.assertNotIn(tmp, report)
            self.assertEqual(before, {p.relative_to(root): p.read_bytes()
                                      for p in root.rglob("*") if p.is_file()})

    def test_changed_copy_after_success(self):
        target = self.work / self.good / "work" / demo.COPY
        before = target.read_bytes()
        self.addCleanup(target.write_bytes, before)
        target.write_bytes(before + b"# drift\n")
        with self.assertRaisesRegex(ValueError, "final bytes"):
            demo.readback(self.work, self.packet)

    def test_wrong_scope(self):
        target = self.work / self.denial / "receipts/authority.json"
        self.addCleanup(target.write_bytes, target.read_bytes())
        changed = demo.load(target)
        changed["scope"] = list(demo.FILES)
        target.write_text(json.dumps(changed))
        with self.assertRaisesRegex(ValueError, "permission"):
            demo.readback(self.work, self.packet)

    def test_break_compensation_link(self):
        remote = self.work / "full_governed--external_effect_compensation/remote.git"
        pointer = "refs/p5-u1/compensations/source-link-fix"
        original = demo.git(remote, "rev-parse", pointer).decode().strip()
        self.addCleanup(demo.git, remote, "update-ref", pointer, original)
        demo.git(remote, "update-ref", pointer, "refs/p5-u1/effects/source-link-fix")
        with self.assertRaisesRegex(ValueError, "compensation target"):
            demo.readback(self.work, self.packet)


if __name__ == "__main__":
    unittest.main()
