"""Check and group archived work. With repeat, also exercise the miniature services."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import compare


def group(rows):
    output = {"corrections": {}, "delivery": {}}
    for row in rows:
        if "budget" in row:
            section = "corrections"
            key = f"{row['budget']}-{row['fault']}"
        else:
            section = "delivery"
            key = row["observer"]
        counts = output[section].setdefault(key, {}).setdefault(row["policy"], Counter())
        counts.update(n=1)
        counts.update({k: v for k, v in row.items() if type(v) in (int, bool) and k not in ("budget", "grant")})
        counts.update(row.get("cost", {}))
    return output


def verify():
    data = compare.load()
    result = group(data)
    if json.loads((ROOT / "summary.json").read_bytes()) != result:
        raise ValueError("Recount differs from report")
    if sys.argv[1:] == ["repeat"]:
        trial = compare.observe()
        compare.check(trial)
        if compare.stable(data) != compare.stable(trial):
            raise ValueError("Replay differed from saved decisions or work")
    for name, paired in sorted(result["corrections"].items()):
        print(name, "complete", *(f"{key} {x['complete']}/{x['n']}" for key, x in paired.items()))
    for name, paired in sorted(result["delivery"].items()):
        print(name, "verified / wrong close",
              *(f"{key} {x['verified']}/{x['incorrect_close']}" for key, x in paired.items()))
    print("Checked", len(data), "observations.")


if __name__ == "__main__":
    verify()
