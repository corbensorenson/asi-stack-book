"""Tabulate both experiments and verify journaled reads against the frozen slice."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
primary = json.loads((HERE/"scores.json").read_text())
checks = {row["id"]: row["cases"] for row in primary}
checks.update(json.loads((HERE/"observers/scores.json").read_text()))
groups = defaultdict(list)
with zipfile.ZipFile(HERE/"book-slice.zip") as archive:
    catalog = json.loads(archive.read("catalog.json"))
    receipts = json.loads(archive.read("snapshot.json"))["routes"]
    for key, cases in checks.items():
        directory = HERE/"retained"/key
        status = json.loads((directory/"status.json").read_text())
        log = directory/"opens.jsonl"
        visits = [json.loads(line) for line in log.read_text().splitlines()] if log.is_file() else []
        seen = {}
        for visit in visits:
            path = visit["path"].split("#")[0]
            if not path.startswith("--search "):
                assert path in catalog and receipts[path] == sha256(archive.read(path)).hexdigest() == visit["sha256"]
            if path.endswith(".json") and "#" not in visit["path"]:
                assert visit["delivered_bytes"] == len(archive.read(path))
                assert visit["delivered_sha256"] == visit["sha256"]
            seen[visit["delivered_sha256"]] = visit["delivered_bytes"]
        groups[status["arm"]].append((all(c["passed"] for c in cases),
                                      sum(c["passed"] for c in cases), sum(seen.values()), len(visits)))
for arm, rows in sorted(groups.items()):
    print(arm, dict(zip(("programs_passing","correct_checks","unique_bytes_within_sessions","opens"),
                        map(sum,zip(*rows)))))
