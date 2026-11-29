"""Score the submitted executable, citation and placement choices."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ORACLE = ROOT / "oracle.json"
POLICY_LINKS = (
    "https://github.com/corbensorenson/asi-stack-book/blob/d76c98b0103f356b1e57960dd51b54fa3e7d683d/experiments/matched_publication_boundary/crossover/protocol.md",
    "https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-matched-release.html#release-crossover-decision",
    "https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-matched-release.html#compare-your-release-trace",
)
POLICY_LINKS += (POLICY_LINKS[0].replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/"),)


def read_json(path, default=None):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def inspect_trace(workspace, path):
    if not (workspace / "analysis.py").is_file():
        return None, None
    try:
        result = subprocess.run([sys.executable, "-I", "analysis.py", str(path)], cwd=workspace,
                                capture_output=True, timeout=10)
        parsed = json.loads(result.stdout) if result.returncode == 0 else None
        return result.returncode, parsed
    except (subprocess.TimeoutExpired, ValueError):
        return None, None


def verify_output(data, expected):
    choices, accounting = {}, {}
    if not isinstance(data, dict) or not isinstance(data.get("strata"), dict):
        data = {"strata": {}}
    actual = data["strata"]
    for stratum, reference in expected.items():
        found = actual.get(stratum)
        found = found if isinstance(found, dict) else {}
        choices[stratum] = found.get("decision") == reference["decision"]
        accounting[stratum] = all(
            found.get("arms", {}).get(arm, {}).get(metric, "MISSING") == value
            for arm, metrics in reference["arms"].items() for metric, value in metrics.items()
        )
    if actual.keys() - expected.keys():
        choices["unexpected_strata"] = False
        accounting["unexpected_strata"] = False
    return {"decisions": choices, "accounting": accounting}


def score(workspace, manifest, expected):
    identity = read_json(workspace / "status.json")
    panel, arm = identity["panel"], identity["arm"]
    visible_file = ROOT / "panels" / f"{panel}.jsonl"
    concealed_file = ROOT / "panels" / f"{panel}-concealed.jsonl"
    rejected_file = ROOT / "panels" / f"{panel}-unpaired.jsonl"
    answer = read_json(workspace / "decision.json", {})
    accounting, outcomes = {}, {}
    modes = {"visible": visible_file, "concealed": concealed_file}
    for condition, panel_file in modes.items():
        _, result = inspect_trace(workspace, panel_file)
        test = verify_output(result, expected[panel][condition])
        accounting[condition], outcomes[condition] = test["accounting"], test["decisions"]
    exit_code, _ = inspect_trace(workspace, rejected_file)
    matching = all(outcomes["visible"].values()) and all(outcomes["concealed"].values())
    complete = matching and all(all(rows.values()) for rows in accounting.values())
    opens_file = workspace / "opens.jsonl"
    reads = [json.loads(line) for line in opens_file.read_text().splitlines()] if opens_file.exists() else []
    seen = {}
    for read in reads:
        source = manifest[read["source"]]
        assert source["scope"] in ("ordinary", arm)
        assert (source["bytes"], source["sha256"]) == (read["bytes"], read["sha256"])
        seen[read["sha256"]] = read["bytes"]
    decisions = answer.get("by_stratum")
    return {**identity, "executable_correct": complete, "rejects_unpaired": exit_code not in (None, 0),
            "decisions": outcomes, "accounting": accounting,
            "correct_recommendation": decisions == {key: row["decision"] for key, row in expected[panel]["visible"].items()},
            "exact_citation": answer.get("citation") in POLICY_LINKS and
            (arm == "book" or answer.get("citation") in (POLICY_LINKS[0], POLICY_LINKS[-1])),
            "source_opens": len(reads), "deduplicated_source_bytes": sum(seen.values()),
            "program_sha256": hashlib.sha256((workspace / "analysis.py").read_bytes()).hexdigest()
            if (workspace / "analysis.py").exists() else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    expected = read_json(ORACLE)
    manifest = read_json(args.results / "source-manifest.json")
    scores = [score(path, manifest, expected) for path in sorted(args.results.iterdir())
              if (path / "status.json").is_file()]
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
