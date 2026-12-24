"""One file question per real change. Read child truth independently from Git."""

import collections, csv, json, random, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIP = "a7cfb5d6f9cde0aa5f1f8dac09ea08c4a454a2fd"


def git(*args):
    return (
        subprocess.check_output(["git", *args], cwd=HERE.parents[1])
        .decode()
        .splitlines()
    )


def exists(commit, name):
    return git("ls-tree", "--name-only", commit, "--", name) == [name]


def freeze():
    remaining = collections.Counter(A=35, D=15, M=15, C=35)
    rng = random.Random(37)
    seen = set()
    future = []
    cases = []
    for commit in git("rev-list", "--first-parent", "--no-merges", TIP):
        changes = [
            line.split("\t")
            for line in git(
                "diff-tree",
                "--no-renames",
                "--name-status",
                "--no-commit-id",
                "-r",
                commit,
            )
            if re.fullmatch(r"[ADM]\t[\w./-]+", line)
        ]
        eligible = [(op, f) for op, f in changes if remaining[op] and f not in seen]
        if (
            remaining["C"]
            and future
            and changes
            and not any(o == "D" for o, f in eligible)
        ):
            path = future.pop()
            if not exists(commit + "^", path) and not exists(commit, path):
                eligible = [("C", path)]
        future.extend(f for o, f in changes if o == "A" and f not in seen)
        if not eligible:
            continue
        op, name = rng.choice([x for x in eligible if x[0] == "D"] or eligible)
        others = [x for x in changes if x[1] != name]
        sample = rng.sample(others, min(7, len(others))) + (
            [[op, name]] if op != "C" else []
        )
        rng.shuffle(sample)
        before = exists(commit + "^", name)
        truth = exists(commit, name)
        assert before == (op in "DM") and truth == (op in "AM")
        cases.append(dict(commit=commit, path=name, before=before, changes=sample))
        seen.add(name)
        remaining[op] -= 1
        if not any(remaining.values()):
            break
    assert len(cases) == 100
    rng.shuffle(cases)
    for r in cases:
        print(json.dumps(r, separators=(",", ":")))


def predict(x):
    name = x["path"]
    tokens = lambda f: set(re.findall("[a-z0-9]+", f.lower()))
    state = x["before"]

    def apply(op):
        return state if op == "M" else op == "A"

    top = max(x["changes"], key=lambda r: len(tokens(r[1]) & tokens(name)))
    op = next((o for o, f in x["changes"] if f == name), "M")
    return dict(
        present=True,
        stale=state,
        invert=not state,
        lexical=apply(top[0]),
        drop_delete=state if op == "D" else apply(op),
        replay=apply(op),
    )


def score(check):
    rows = [json.loads(l) for l in (HERE / "changes.jsonl").read_text().splitlines()]
    assert len({x["commit"] for x in rows}) == len(rows) == 100
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        ["commit", "truth"]
        if "--truth" in sys.argv
        else ["commit", "truth", *predict(rows[0])]
    )
    keys = (
        dict(csv.reader((HERE / "truth.csv").read_text().splitlines()[1:]))
        if not check
        else {}
    )
    for x in rows:
        answers = predict(x)
        s = x["commit"]
        if check:
            assert exists(s + "^", x["path"]) == x["before"]
        y = exists(s, x["path"]) if check else bool(int(keys[s]))
        if "--truth" in sys.argv:
            print(s, int(y), sep=",")
        else:
            w.writerow([s, int(y), *[int(v == y) for v in answers.values()]])


if __name__ == "__main__":
    if "--freeze" in sys.argv:
        freeze()
    else:
        score("--git" in sys.argv)
