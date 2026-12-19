"""Keep the course in sync with its evidence, navigation and public resources.

Set TRAINING_SITE to a rendered book with the Reader installed for the HTML test.
"""
import json
import os
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import unquote, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from build_tested_site_bundle import PUBLIC_COPIES

COURSE = json.loads((ROOT / "book_structure.json").read_bytes())["training_course"]
GUIDE = COURSE["guide"]
PAGES = [GUIDE, *COURSE["chapters"]]
LAB = "experiments/training_journeys/"
FILES = {LAB + name for name in (
    "README.md", "protocol.json", "journeys.py", "train.py", "verify.py",
    "results.json", "steps.py", "positions.py", "positions.json", "test_lab.py",
)}


class TrainingCourse(unittest.TestCase):
    def test_navigation_and_downloads(self):
        config = yaml.safe_load((ROOT / "_quarto.yml").read_bytes())
        project = config["project"]
        self.assertEqual([p for p in project["render"] if p.startswith("training/")], PAGES)
        self.assertIn({"part": COURSE["title"], "chapters": PAGES}, config["book"]["chapters"])
        for paths in (project["resources"], PUBLIC_COPIES):
            self.assertEqual({p for p in paths if p.startswith(LAB)}, FILES)
        guide = (ROOT / GUIDE).read_text()
        for name in FILES:
            self.assertIn(f"(../{name})", guide)
            self.assertTrue((ROOT / name).is_file())
        for name in COURSE["chapters"]:
            self.assertIn(f"({Path(name).name})", guide)
            text = (ROOT / name).read_text()
            self.assertIn("(guide.qmd#journey-lab)", text)
            self.assertIn("```{mermaid}", text)
            self.assertEqual(text.count("  accTitle: "), 1)
            self.assertEqual(text.count("  accDescr: "), 1)
            self.assertIn("## Researcher's bench", text)
            exercises = text.split("## Check yourself", 1)[1]
            for task in ("Predict", "Calculate", "Transfer"):
                self.assertIn(f"**{task}.**", exercises)
            self.assertEqual(exercises.count("</details>"), 3)

    def test_six_passengers_and_training_traces(self):
        text = (ROOT / COURSE["chapters"][-1]).read_text()
        runs = json.loads((ROOT / LAB / "results.json").read_bytes())["runs"]
        run = runs["13"]
        from experiments.training_journeys.journeys import accepts, partition
        full, adapter = (run[key]["metrics"]["answers"] for key in ("sft", "adapter"))
        changed = [(" ".join(j), a, b) for j, a, b in zip(partition()["test"], full, adapter)
                   if accepts(j, a) != accepts(j, b)]
        self.assertEqual(re.findall(r"`ask ([^`]+)` \| `(@\d)` \| `(@\d)`", text), changed)
        for key, name in (("pretrain", "Pretraining"), ("sft", "Supervised"), ("preference", "Preference")):
            losses = " | ".join(f"{loss:.3f}" for _, loss in run[key]["loss"])
            self.assertIn(f"| {name} | {losses} |", text)

    def test_reported_stage_comparisons(self):
        """Check every displayed seed, including the regressions on older tasks."""
        lessons = [None] + [(ROOT / name).read_text() for name in COURSE["chapters"]]
        runs = json.loads((ROOT / LAB / "results.json").read_bytes())["runs"]
        positions = json.loads((ROOT / LAB / "positions.json").read_bytes())

        def row(chapter, *fields):
            expected = "| " + " | ".join(map(str, fields)) + " |"
            self.assertTrue(expected in lessons[chapter].splitlines(), (chapter, expected))

        test = positions["runs"]["13"]["test"]
        labels = ["Start", "First move", "Second move", "Third move", "Destination", "End"]
        for i, label in enumerate(labels):
            baseline = positions["grammar"][i]
            row(2, label, test["hits"][i], f'{test["nats"][i]:.3f}',
                f"{baseline:.3f}" if baseline else "0")
        for stage, label in (("pretrain", "Pretrained"), ("sft", "Full SFT"), ("adapter", "Adapter")):
            metrics = [runs[seed][stage]["metrics"] for seed in ("13", "37", "73")]
            counts = [" / ".join(str(m[key]) for m in metrics) for key in ("formatted", "exact", "raw")]
            row(4, label, *counts, " / ".join(f'{m["route_nats"]:.2f}' for m in metrics))
        for seed, run in runs.items():
            m = {stage: values["metrics"] for stage, values in run.items()}
            sft, pref, rl = m["sft"], m["preference"], m["rl"]
            row(5, seed, sft["exact"], pref["exact"], m["imitation"]["exact"],
                f'{sft["pair_wins"]} → {pref["pair_wins"]}')
            row(6, seed, f'{run["rl"]["sampled_hits"]:,}', pref["exact"], rl["exact"],
                f'{pref["raw"]} → {rl["raw"]}')
            new, replay = m["new_only"], m["replay"]
            row(7, seed, rl["exact"], new["exact"], replay["exact"], new["detour"], replay["detour"])

    @unittest.skipUnless(os.environ.get("TRAINING_SITE"), "requires a rendered site and Reader")
    def test_rendered_routes(self):
        from finalize_public_reading_routes import project_training_course
        from projection_files import ProjectionFiles
        site = Path(os.environ["TRAINING_SITE"]).resolve(strict=True)
        pages = {Path(p).with_suffix(".html").as_posix() for p in PAGES}
        search = json.loads((site / "search.json").read_bytes())
        self.assertFalse(pages - {item["href"] for item in search})
        # Check the accessible version even when given a raw Quarto preview.
        preview = ProjectionFiles(write=False)
        project_training_course(site, preview, COURSE)
        first = preview.outputs.copy()
        project_training_course(site, preview, COURSE)
        self.assertTrue(preview.outputs == first, "Course projection changed on the second pass")
        for source in COURSE["chapters"]:
            projected = preview.text(site / Path(source).with_suffix(".html"))
            self.assertEqual(projected.count('<details class="asi-diagram-text">'), 1)
            self.assertIn("<div data-diagram-source>", projected)
            self.assertNotIn('<span class="math ', projected, source)
        for name in FILES:
            self.assertEqual((site / name).read_bytes(), (ROOT / name).read_bytes())
        for pattern in [*sorted(pages), "index.html", "chapters/governed-model-training-*.html",
                        "chapters/policy-optimization-and-*.html", "reader/chapters/unit-20-*.html",
                        "reader/chapters/unit-21-*.html", "appendices/F_changelog.html"]:
            page, = site.glob(pattern)
            html = page.read_text()
            main = html.split("<main ", 1)[1].split("</main>", 1)[0]
            if pattern.startswith("chapters/"):
                self.assertIn("../training/", main.split('id="chapter-status"', 1)[0])
            targets = set()
            for href in re.findall(r'<a\b[^>]*?href="([^"]+)"', main):
                uri = urlsplit(href)
                if uri.scheme or uri.netloc or not uri.path:
                    continue
                target = (page.parent / unquote(uri.path)).resolve()
                name = target.relative_to(site).as_posix()
                if pattern not in pages and not name.startswith("training/"):
                    continue
                self.assertTrue(target.is_file(), (page, href))
                if uri.fragment:
                    anchor = f'id="{unquote(uri.fragment)}"'
                    self.assertTrue(anchor in target.read_text(), (page, href))
                targets.add(name)
            self.assertTrue(targets & pages, page)
            if pattern == "training/guide.html":
                self.assertFalse((pages | FILES) - targets - {pattern})


if __name__ == "__main__":
    unittest.main()
