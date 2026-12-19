"""Faults are created outside the policies and scored against untouched bytes."""
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter_ns as clock

ROOT = Path(__file__).resolve().parent
LIMIT = 2_000_000_000
KINDS = ("working", "citation", "decision", "reader")


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def catalog():
    raw = (ROOT / "catalog.json").read_bytes()
    if sha256(raw).hexdigest() != "b098f5b94609d9df3eea1d66cc603db648fe27795ccbda859765def968b71af4":
        raise ValueError("Wrong study population")
    rows = json.loads(raw)
    return sorted(rows, key=lambda r: sha256(("review-19/" + r["id"]).encode()).digest())


def exports(records):
    source, copies = {}, {}
    for row in records:
        key = row["id"]
        source[key] = encode([row["summary"], row["limit"]])
        parent = source[key]
        for kind in KINDS[:4 if row["reader"] else 3]:
            copies[key, kind] = parent
            parent = copies[key, kind]
    return source, copies


class Access:
    def __init__(self, sources, copies, budget):
        self.sources, self.copies = sources, copies.copy()
        self.budget = budget
        self.opened = self.read = self.written = 0
        self.edited = set()

    def authority(self, key):
        if self.opened >= self.budget:
            raise RuntimeError("Source budget exceeded")
        self.opened += 1
        self.read += len(self.sources[key])
        return self.sources[key]

    def fetch(self, destination):
        body = self.copies[destination]
        self.read += len(body)
        return body

    def change(self, destination, body):
        self.written += len(body)
        self.edited.add(destination)
        self.copies[destination] = body


def register_index(destinations):
    index = {}
    for key, field in destinations:
        index.setdefault(key, []).append(field)
    return index


def register(index, keys, access):
    found = set()
    for key in keys:
        trusted = access.authority(key)
        for field in index[key]:
            destination = key, field
            if access.fetch(destination) != trusted:
                found.add(key)
                access.change(destination, trusted)
    return found


def graph_index(destinations):
    adjacency = {}
    for key, field in destinations:
        preceding = KINDS.index(field) - 1
        parent = (key, KINDS[preceding]) if preceding >= 0 else (key, "authority")
        adjacency.setdefault(parent, []).append((key, field))
    return adjacency


def graph(adjacency, keys, access):
    found = set()
    for key in keys:
        work = [((key, "authority"), access.authority(key))]
        while work:
            node, parent = work.pop()
            for child in adjacency.get(node, ()):
                value = access.fetch(child)
                if value != parent:
                    found.add(key)
                    access.change(child, parent)
                    value = parent
                work.append((child, value))
    return found


def corruption(source, clean, kind, key):
    supplied, copies = source.copy(), clean.copy()
    if kind != "clean":
        short = encode([json.loads(source[key])[0], ""])
        if kind == "shared":
            supplied[key] = short
        for run, field in clean:
            if run == key and (kind != "decision" or field in ("decision", "reader")):
                copies[run, field] = short
    return supplied, copies


def compare():
    records = catalog()
    sources, clean = exports(records)
    keys = list(sources)
    policies = [(register_index, register), (graph_index, graph)]
    cases = [("clean", None)] + [(kind, key) for kind in ("working", "decision", "shared") for key in keys]
    for n, (kind, key) in enumerate(cases):
        supplied, copies = corruption(sources, clean, kind, key)
        affected = {dest for dest in copies if copies[dest] != clean[dest]}
        for budget in (10, 29):
            for build, act in policies[::1 if n % 2 else -1]:
                access = Access(supplied, copies, budget)
                start = clock()
                index = build(tuple(copies))
                index_bytes = len(encode(list(index.items())))
                built = clock()
                found = act(index, keys[:budget], access)
                finish = clock()
                if access.opened != budget:
                    raise ValueError("Unequal review access")
                missed = sum(access.copies[d] != clean[d] for d in affected)
                extra = len(access.edited - affected)
                late = finish - start > LIMIT
                yield dict(fault=kind, target=key, budget=budget, policy=act.__name__,
                           detected=key in found, false_reports=len(found - {key}), affected=len(affected),
                           missed=missed, unrelated_edits=extra, complete=not late and not extra and not missed
                           and not (found - {key}) and (key is None or key in found),
                           index_bytes=index_bytes, index_updates=0, opened=access.opened,
                           read_bytes=access.read, write_bytes=access.written, writes=len(access.edited),
                           build_ns=built-start, total_ns=finish-start, late=late)
