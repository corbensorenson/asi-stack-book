"""Frozen paired completion transfer. Uses local Git objects and CPython source."""
import ast
from fractions import Fraction
import json
from pathlib import Path
import re
from statistics import mean
import sys
import sysconfig
from time import perf_counter, process_time

from checker import reference, require, scores
from learner import fit, predict
from run import COMMIT, HERE, TREE, corpus, digest, encode, git, queries, refusal

MODULES = {
    "text": "difflib string textwrap pprint csv",
    "numbers": "calendar fractions statistics _pydecimal random",
    "files": "pathlib shutil tempfile tarfile zipfile/__init__",
    "runtime": "contextlib functools inspect enum dataclasses",
}
INDEX = "925004ab670395e1e2b74051b3ca6515371b020a"
CHAPTERS = "83e91a2211e78bee594f9ae873bc37288bfd148e"
ORIGINAL = "cf061d49513cb7a7777f9a74a688c4f5165b0996739eef7ee6e0119bc2375654"
ROOT = Path(sysconfig.get_path("stdlib"))
SOURCES = "27a459a913a3b930cbd0f1a4f6de66bfef1b443c0361fab342bf0eedcd65779f"


def sources():
    require(sys.version_info[:3] == (3, 12, 5), "requires local CPython 3.12.5 sources")
    require(git("rev-parse", COMMIT + ":book_structure.json", COMMIT + ":chapters")
            .decode().splitlines() == [INDEX, CHAPTERS], "wrong book")
    parts = json.loads(git("cat-file", "blob", INDEX))["parts"]
    book = {p["id"]: [c["file"] for c in p["chapters"]] for p in parts}
    require(list(map(len, book.values())) == [29, 24, 18, 18], "parts changed")
    paths = [p for files in book.values() for p in files]
    require(len(set(paths)) == 89 and all(re.fullmatch("chapters/[a-z0-9-]+[.]qmd", p)
                                          for p in paths), "manifest mismatch")
    modules = {f: names.split() for f, names in MODULES.items()}
    hashes = {n: digest((ROOT / (n + ".py")).read_bytes())
              for group in modules.values() for n in group}
    require(len(hashes) == 20, "module count")
    return {"book": book, "python": modules}, hashes


def body(raw):
    pieces = raw.decode().split("---\n", 2)
    require(len(pieces) == 3 and pieces[0] == "", "missing front matter")
    fence = None
    for line in pieces[2].splitlines():
        s = line.strip()
        if fence:
            if s.startswith(fence):
                fence = None
        elif s.startswith(("```", "~~~")):
            fence = s[:3]
        else:
            yield line
    require(fence is None, "open fence")


def documentation(raw):
    tree = ast.parse(raw)
    kinds = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
    definitions = [n for n in ast.walk(tree) if isinstance(n, kinds)]
    for node in sorted(definitions, key=lambda n: getattr(n, "lineno", 0)):
        value = ast.get_docstring(node, clean=False)
        if value:
            yield from value.splitlines()


def extract(lines, seen, *, collapse=True):
    rows, removed = [], 0
    for line in lines:
        text = line.strip().casefold()
        if not text or not "a" <= text[0] <= "z" or set(text).intersection("/`_<>|{}"):
            continue
        key = " ".join(text.split()) if collapse else text
        if key in seen:
            removed += 1
            continue
        seen.add(key)
        prior = ""
        for word in re.findall("[a-z]+", text):
            if len(word) >= 4:
                rows.append([prior, word])
            prior = word
    require(bool(rows), "empty document")
    return rows, removed


def trained():
    raw = (HERE / "result.json").read_bytes()
    require(digest(raw) == ORIGINAL, "E11 record drift")
    old = json.loads(raw)
    for path, sha in old["files"].items():
        require(digest((HERE / path).read_bytes()) == sha, "E11 inputs changed")
    names = git("ls-tree", "--name-only", TREE).decode().splitlines()
    seen, samples = set(), []
    for i, (name, expected) in enumerate(zip(names, corpus(), strict=True)):
        actual, _ = extract(body(git("show", TREE + ":" + name)), seen, collapse=False)
        require(actual == expected, "training data disagreement")
        if i < 12:
            samples.extend(actual)
        if i == 3:
            base = samples.copy()
    training = [base, samples]
    models = []
    for arm, data in zip(("fixed", "memory"), training, strict=True):
        require(old["tuning"][arm][0] == 1, "threshold changed")
        models.append(fit(data, 1))
    require(digest(encode(models[1])) == old["grant"]["child"] and
            digest(encode(samples[len(base):])) == old["grant"]["parent"], "memory changed")
    return training, models, {" ".join(s.split()) for s in seen}


def cached(query, answers, gold):
    recent, result = {}, []
    for key, guess, target in zip(query, answers, gold, strict=True):
        result.append(recent.get(key, guess))
        recent[key] = target
    return result, len(recent)


def checked_cache(query, answers, gold):
    # Independently reconstruct the previous position in each context group.
    positions = {}
    for i, key in enumerate(query):
        positions.setdefault(key, []).append(i)
    output = answers.copy()
    for group in positions.values():
        for i, j in zip(group, group[1:]):
            output[j] = gold[i]
    return output


def measure(unit, models, audit):
    gold = [word for _, word in unit]
    q = queries(unit)
    pair = [predict(model, q) for model in models]
    require(pair == audit, "prediction disagreement")
    local = []
    for guesses in pair:
        answers, keys = cached(q, guesses, gold)
        require(answers == checked_cache(q, guesses, gold), "local cache disagreement")
        local.append(answers)
    row = {"n": len(unit), "keys": keys}
    for label, (a, b) in zip(("cold", "local"), (pair, local), strict=True):
        s = scores(gold, a, b)
        correct = sum(x == t for x, t in zip(a, gold, strict=True))
        require(correct + s["gained"] - s["lost"] == s["correct"] and
                s["correct"] == sum(x == t for x, t in zip(b, gold, strict=True)), "tally error")
        row[label] = [correct, s["correct"], s["gained"], s["lost"], a.count(None), b.count(None)]
    return row


def verdict(values):
    require(len(values) == 4, "missing family")
    omit = [(sum(values) - x) / 3 for x in values]
    if min(omit) >= 1 and min(values) >= -1:
        outcome = "gain"
    elif max(omit) <= -1 and max(values) <= 1:
        outcome = "loss"
    elif all(abs(x) < 1 for x in values):
        outcome = "inside margin"
    else:
        outcome = "mix sensitive"
    return dict(family_pp=list(map(float, values)), mean_pp=float(mean(values)),
                omit_pp=[float(min(omit)), float(max(omit))], outcome=outcome)


def controls():
    for values, answer in [([1]*4, "gain"), ([-1]*4, "loss"), ([0]*4, "inside margin"),
                           ([10, 0, 0, 0], "mix sensitive"), ([Fraction(99, 100)]*4, "inside margin"),
                           ([4, 4, 4, -2], "mix sensitive")]:
        require(verdict(list(map(Fraction, values)))["outcome"] == answer, "threshold error")
    with refusal():
        verdict([1, 2, 3])
    with refusal():
        extract([], set())
    with refusal():
        scores(["wind"], [], [])
    example = b'---\ntitle: test\n---\nThe wind\nThe   wind\n~~~\nThe winter\n~~~'
    require(extract(body(example), set()) == ([["the", "wind"]], 1), "line exclusion")
    require(list(documentation(b'def f():\n    "go home"\n    pass')) == ["go home"], "AST")
    q = [("the", "wi")] * 3
    gold = ["wind", "wind", "wing"]
    initial = ["wing"] * 3
    require(cached(q, initial, gold)[0] == checked_cache(q, initial, gold)
            == ["wing", "wind", "wind"], "cache leakage")
    train = [[["the", "wing"]], [["the", "wind"]]]
    x = measure([["the", word] for word in gold], [fit(t, 1) for t in train],
                [reference(t, q, 1) for t in train])
    require(x["cold"] == [1, 2, 2, 1, 0, 0] and x["local"] == [1, 2, 1, 0, 0, 0], "hits or losses")
    with refusal():
        measure([["the", "wind"]], [fit(t, 1) for t in train], [[], []])


def aggregate(families, records):
    result = {}
    require(set(records) == {n for group in families.values() for n in group}, "missing document")
    for label in ("cold", "local"):
        delta = {k: Fraction(100*(v[label][1] - v[label][0]), v["n"]) for k, v in records.items()}
        means = [mean(delta[k] for k in group) for group in families.values()]
        worst = min(delta, key=delta.get)
        result[label] = dict(**verdict(means), worst=[worst, float(delta[worst])],
                             pooled=[sum(col) for col in zip(*(r[label] for r in records.values()))])
    return result


def main(score):
    start = perf_counter()
    controls()
    collections, hashes = sources()
    require(digest(encode(hashes)) == SOURCES, "Python library drift")
    training, models, prior = trained()
    output = dict(files={name: digest((HERE/name).read_bytes()) for name in ("transfer.py","transfer.md")},
                  modules=hashes, original=ORIGINAL, tables=[len(encode(m)) for m in models])
    print(f"Checks and fit {perf_counter()-start:.3f}s", file=sys.stderr)
    if not score:
        print(json.dumps(output, indent=2))
        return
    for collection, families in collections.items():
        start, cpu = perf_counter(), process_time()
        seen, records = prior.copy(), {}
        for family, files in families.items():
            units = {}
            for name in files:
                if collection == "book":
                    lines = body(git("show", COMMIT + ":" + name))
                else:
                    data = (ROOT / (name + ".py")).read_bytes()
                    require(digest(data) == hashes[name], "module changed")
                    lines = documentation(data)
                units[name] = extract(lines, seen)
            all_q = [q for unit, _ in units.values() for q in queries(unit)]
            check = [reference(t, all_q, 1) for t in training]
            i = 0
            for name, (unit, removed) in units.items():
                j = i + len(unit)
                row = measure(unit, models, [pred[i:j] for pred in check])
                records[name] = dict(row, removed=removed, family=family)
                i = j
            require(i == len(all_q), "denominator")
        summary = aggregate(families, records)
        output[collection] = dict(order=list(families), documents=records, summary=summary)
        print(f"{collection} wall {perf_counter()-start:.3f}s process CPU {process_time()-cpu:.3f}s",
              file=sys.stderr)
    print(json.dumps(output, separators=(",", ":")))


if __name__ == "__main__":
    require(sys.argv[1:] in (["--check"], ["--score"]), "use --check or --score")
    main(sys.argv[1] == "--score")
