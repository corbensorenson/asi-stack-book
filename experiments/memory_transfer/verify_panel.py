"""Regenerate the two test panels with NumPy and check every recorded target.

Uses byte-sized registers and an independent streaming implementation.
"""

import gzip
import json
from audit import PACK, digest, require, read, pairs, SEEDS
from task import TEST, history, encode, parse


def solve(events, query):
    state = bytearray(16)
    for address, value, left, right in events:
        if left == right:
            state[address] = value
    return state[query], state[state[query]]


def verify(length, ref):
    rows, queries, _, positions = history(TEST[length], length, 512)
    require(digest(rows.tobytes() + queries.tobytes()) == ref["hash"], "case drift")
    require(ref["lag"] == (length - 1 - positions).tolist(), "age drift")
    require(((rows[::2] != rows[1::2]).sum(axis=(1, 2)) == 1).all(), "unmatched pairs")
    keys = queries.tolist()
    hits = 0
    for i, items in enumerate(rows.tolist()):
        q = keys[i]
        key, _, a, b = items[positions[i // 2]]
        require(q == key == keys[i ^ 1] and (a == b) == (i % 2 == 0), "plant")
        require(
            all(
                k != q or left != r for k, v, left, r in items[positions[i // 2] + 1 :]
            ),
            "overwritten",
        )
        gold = tuple(int(ref["gold"][i + j], 16) for j in [0, 1024])
        require(solve(items, q) == gold, "answer drift")
        for layout in (1, 2):
            decoded = parse(encode(items, layout))
            require([list(x) for x in decoded] == items, "parser changed event")
        require(format(items[-1][1], "x") == ref["latest"][i], "last item")
        recent = next(v for k, v, _, _ in reversed(items) if k == q)
        require(format(recent, "x") == ref["matching"][i], "last match")
        positional = next(
            (
                format(k, "x")
                for k, v, left, r in reversed(items)
                if v == q and left == r
            ),
            "?",
        )
        require(positional == ref["positional"][i], "swapped fields")
        hits += 1
    print(f"{length} events, {hits} histories, both targets and all controls matched")


def interference(data):
    """Descriptive follow-up. Later rejected proposals and lag are correlated."""
    rows, q, _, positions = history(TEST[96], 96, 512)
    strata = {}
    for i, pos in enumerate(positions):
        later = bool((rows[i * 2, pos + 1 :, 0] == q[i * 2]).any())
        strata.setdefault(("recent" if pos >= 88 else "older", later), []).append(i)
    print("age, later rejected proposal, width, pair opportunities, learned, hard gate")
    for (age, later), idx in sorted(strata.items()):
        for width in (96, 384):
            hits = []
            for arm in ("fusion", "oracle"):
                total = 0
                for run in data["runs"]:
                    meta = run["meta"]
                    if (meta["width"], meta["arm"]) != (width, arm):
                        continue
                    solved = pairs(
                        run["scores"]["96"]["pred"]["3"], data["cases"]["96"]["gold"]
                    )
                    total += sum(solved[i] for i in idx)
                hits.append(total)
            print(age, later, width, len(idx) * len(SEEDS), *hits)


if __name__ == "__main__":
    read()
    data = json.loads(gzip.decompress(PACK.read_bytes()))
    for length, panel in data["cases"].items():
        verify(int(length), panel)
    interference(data)
