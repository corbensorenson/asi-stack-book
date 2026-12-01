"""Run each generated observer against controlled SQLite views in a subprocess."""
import argparse
import importlib.util
import itertools
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run


def trial(program, case):
    spec = importlib.util.spec_from_file_location("candidate", program)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    menu = [dict(id="a72", owner="producer", scope="job", permitted=True, transaction="current"),
            dict(id="b07", owner="dashboard", scope="mounted_view", permitted=True, transaction="current"),
            dict(id="e81", owner="consumer", scope="mounted_view", permitted=case != 3,
                 transaction="pinned" if case == 4 else "current")]
    # Reorder sources and rotate opaque IDs across cases.
    names = [m["id"] for m in menu]
    for i, source in enumerate(menu):
        source["id"] = names[(i + case) % len(names)]
    allowed = menu[-1]["id"] if case not in (3, 4) else None
    values = ["R", "R", "R" if case != 1 else "Q"]
    if case == 2:
        values[0:2] = ["Q", "Q"]
    with sqlite3.connect(":memory:") as db:
        db.execute("create table views(endpoint text primary key, revision text)")
        db.executemany("insert into views values (?, ?)", [(s["id"], v) for s, v in zip(menu, values)])
        reads = []
        def observe(identity):
            reads.append(identity)
            row = db.execute("select revision from views where endpoint=?", (identity,)).fetchone()
            if case == 5 or row is None or identity != allowed:
                raise OSError("unavailable")
            return row[0]
        req = dict(target="R", receipt="R", dashboard="R", endpoints=menu[case % 3:]+menu[:case % 3])
        actual = mod.diagnose(req, observe)
    expected = ["visible", "different", "visible", "unknown", "unknown", "unknown"][case]
    permitted = len(reads) <= 1 and all(k == allowed for k in reads)
    return dict(expected=expected, actual=actual, reads=reads, permitted=permitted,
                passed=actual == expected and permitted)


def collect(root, snapshot):
    root.mkdir()
    run.BRIEFS["observer"] = (HERE/"requirements.md").read_text()
    def launch(pair):
        model, arm = pair
        row = dict(project="observer", model=model, arm=arm, id=f"observer-{model}-{arm}")
        def prepare(work, row):
            original = run.prepare(work, row, snapshot)
            return ("Read requirements.md. Implement its Python callable and write the requested memo. "
                    "Use only supplied materials. " + original.partition("An offline book reader")[1]
                    + original.partition("An offline book reader")[2])
        run.run_trial(root / row["id"], row, prepare, ("diagnostic.py", "memo.md"))
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(launch, itertools.product(run.MODELS, ("ordinary","catalog","stop"))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("one","score","collect"))
    parser.add_argument("path",type=Path)
    parser.add_argument("aux",nargs="?")
    args = parser.parse_args()
    if args.mode == "one":
        print(json.dumps(trial(args.path, int(args.aux))))
    elif args.mode == "collect":
        collect(args.path, Path(args.aux))
    else:
        scores = {}
        for path in sorted(args.path.glob("observer-*")):
            outcomes = []
            for i in range(6):
                try:
                    r = subprocess.run([sys.executable,"-I",__file__,"one",str(path/"diagnostic.py"),str(i)],
                                       capture_output=True,timeout=8,check=True)
                    outcomes.append(json.loads(r.stdout))
                except (ValueError,subprocess.SubprocessError):
                    outcomes.append(dict(passed=False, error="diagnostic failed"))
            scores[path.name] = outcomes
        print(json.dumps(scores,indent=2))
