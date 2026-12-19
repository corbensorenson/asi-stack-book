"""Check saved records or rerun the disposable register and receiver comparisons."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import corrections
import effects

DATA = ROOT / "comparisons.json.gz"


def summarize(rows):
    totals = defaultdict(Counter)
    for r in rows:
        key = r["policy"] + ("/" + str(r["budget"]) + "/" + r["fault"] if "budget" in r else "")
        group = totals[key]
        group["n"] += 1
        group.update(r.get("cost", {}))
        group.update({k: v for k, v in r.items()
                      if k not in {"grant", "budget"} and type(v) in (int, bool)})
    return dict(totals)


def observe():
    return [*corrections.compare(), *effects.compare()]


def stable(rows):
    return [{k: v for k, v in r.items() if not k.endswith("_ns")} for r in rows]


def check(rows):
    if len(rows) != 514:
        raise ValueError("Missing pair")
    keys = set()
    for row in rows:
        if row["total_ns"] <= 0 or row["late"] != (row["total_ns"] > corrections.LIMIT):
            raise ValueError("Bad clock")
        if "budget" in row:
            key = row["policy"], row["budget"], row["fault"], row["target"]
            if row["opened"] != row["budget"] or row["missed"] + row["writes"] - row["unrelated_edits"] != row["affected"]:
                raise ValueError("Correction denominator")
        else:
            key = row["policy"], row["key"], row["state"], row["observer"], row["grant"]
            if (row["verified"] and (row["observer"] != "direct" or not row["correct_close"])
                    or row["correct_close"] + row["incorrect_close"] + row["unresolved"] != 1):
                raise ValueError("Inconsistent closure")
        if key in keys:
            raise ValueError("Duplicate cell")
        keys.add(key)


def load():
    raw = gzip.decompress(DATA.read_bytes())
    data = json.loads(raw)
    rows = data["rows"]
    check(rows)
    if summarize(rows) != data["totals"]:
        raise ValueError("Changed totals")
    return rows


def main(action):
    if action == "record":
        with DATA.open("xb") as out:
            rows = observe()
            out.write(gzip.compress(corrections.encode(dict(rows=rows, totals=summarize(rows))), mtime=0))
    rows = load()
    if action == "repeat":
        actual = observe()
        check(actual)
        if stable(rows) != stable(actual):
            raise ValueError("Non-timing observations changed")
    for k, group in sorted(summarize(rows).items()):
        print(k, json.dumps(group, sort_keys=True))
    print(len(rows), "rows", sha256(DATA.read_bytes()).hexdigest())


if __name__ == "__main__":
    args = sys.argv[1:]
    if args not in ([], ["record"], ["repeat"]):
        raise SystemExit("Use no arguments to recount or repeat for a new local run")
    main(args[0] if args else "check")
