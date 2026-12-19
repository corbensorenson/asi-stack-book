"""Keep checkable propositions distinct from their neighboring proof plans."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path

from visual_chapter_source import canonical_chapter_sha256


PATH = "evidence_quality/chapter_challenges.json"
ROOT = Path(__file__).resolve().parents[1]
FIELDS = (
    ("alternative", "Simpler comparison"),
    ("counterexample", "Try this case"),
    ("falsifier", "What would change the judgment"),
    ("next_observation", "What to measure next"),
)


def validate(packet, chapters, proofs):
    owners = {c["id"]: c for c in chapters}
    rows = packet["atoms"]
    if (packet["support_state_effect"] != "none" or len(rows) != 5
            or len({r["chapter_id"] for r in rows}) != 5
            or sum(len(r["proof_limits"]) for r in rows) != 14):
        raise ValueError("Reconcile chapter challenges and target scope")
    for row in rows:
        owner = row["chapter_id"]
        chapter = owners[owner]
        source = row["source"]
        targets = [p for p in proofs if p["chapter_id"] == owner]
        if (row["support_state"] != "argument" or row["role"] != "proposed_test"
                or row["id"].partition(".")[0] != owner
                or not all(row[k].strip() for k in ["proposition", *(k for k, _ in FIELDS)])
                or source["id"] not in chapter["source_ids"]
                or source["id"] not in {m["source_id"] for m in chapter["claim_source_mappings"]}
                or row["dependencies"] != [source["id"]] or not source["locator"].strip()
                or not source["url"].startswith("https://") or not source["scope"].strip()):
            raise ValueError(f"{owner}: check claim, comparator and source scope")
        path = ROOT / chapter["file"]
        if (canonical_chapter_sha256(path) != row["chapter_sha256"]
                or row["heading"] not in {s.lstrip("# ") for s in path.read_text().splitlines() if s.startswith("#")}):
            raise ValueError(f"{owner}: review the changed worked example")
        if ([p["tag"] for p in targets] != [p["tag"] for p in chapter["proof_targets"]]
                or any(p["status"] != "planned" for p in chapter["proof_targets"])):
            raise ValueError(f"{owner}: review the proof plan")
        for target, specification, review in zip(targets, chapter["proof_targets"], row["proof_limits"], strict=True):
            if target["formal_target"] != specification["target"]:
                raise ValueError(f"{owner}: chapter and manifest disagree")
            if (target["tag"] != review["tag"] or review["status"] != "planned"
                    or target["status"] != review["status"] or not review["limit"].strip()
                    or sha256(target["formal_target"].encode()).hexdigest() != review["target_sha256"]):
                raise ValueError(f"{owner}: changed proof scope")


def cards(data: bytes, graph_link) -> str:
    rows = json.loads(data)["atoms"]
    parts = ['<h2 id="challenge-a-claim">Challenge a claim</h2>',
             '<p>These are proposed tests. The examples illustrate where a decision could fail. '
             'Each proof listed below is still planned.</p>']
    for row in rows:
        source = row["source"]
        parts.append(f'<details id="{escape(row["id"])}"><summary>{escape(row["title"])}</summary>'
                     f'<p>{escape(row["proposition"])}</p><dl>')
        for key, label in FIELDS:
            parts.append(f'<dt>{label}</dt><dd>{escape(row[key])}</dd>')
        parts.append(f'</dl><p><a href="{escape(source["url"])}">{escape(source["locator"])}</a>. '
                     f'{escape(source["scope"])}</p><h3>Limits of the planned proofs</h3><ul>')
        for item in row["proof_limits"]:
            parts.append(f'<li><code>{escape(item["tag"])}</code> {escape(item["limit"])}</li>')
        parts.append(f'</ul><p><a href="../../chapters/{escape(row["chapter_id"])}.html#{escape(row["anchor"])}">'
                     f'Read the worked example</a> · {graph_link("claim:" + row["id"])}</p></details>')
    return "".join(parts)
