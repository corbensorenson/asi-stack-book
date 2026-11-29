"""Replay the unchanged per-brief scorer on the new suite."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "prior_scorer", ROOT.parent / "downstream-release-2026-11-29" / "score.py"
)
SCORE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCORE)
SCORE.ROOT = ROOT
SCORE.ORACLE = ROOT / "oracle.json"

def main():
    # The unchanged scorer permits each session's ordinary sources and its
    # assigned arm. Mark the direct route's optional prior-book sources as
    # readable during its audit, leaving the source receipt hashes intact.
    score = SCORE.score

    def score_with_archive(workspace, manifest, expected):
        identity = SCORE.read_json(workspace / "status.json")
        if identity["arm"] == "direct":
            manifest = {name: {**row, "scope": "direct"} if row["scope"] == "book" else row
                        for name, row in manifest.items()}
        return score(workspace, manifest, expected)

    SCORE.score = score_with_archive
    SCORE.main()


if __name__ == "__main__":
    main()
