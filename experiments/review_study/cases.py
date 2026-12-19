"""Fixed synthetic workloads. No access to a model, previous response or network."""
import hashlib
import random
from itertools import product

MODELS = {
    "q4": ("Qwen3-4B-Instruct-2507-4bit", "50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b"),
    "g12": ("gemma-4-12B-it-4bit", "73bcf09092aa277861d5a191b989b666f7f32e8f"),
    "e2": ("gemma-4-e2b-it-4bit", "238767527555cb75a05732a84dff5d6ba0dd6809"),
    "e4": ("gemma-4-e4b-it-4bit", "475b9088d29754a3379866cf5aeb6b41acd313c2"),
}
# One development domain and six held-out domains, with a distinct field pair.
DOMAINS = (
    ("newsletter", "editor", "tag"),
    ("library renewal", "ledger", "header"),
    ("museum loan", "curator", "banner"),
    ("catalog entry", "review", "badge"),
    ("room booking", "register", "stamp"),
    ("gallery listing", "owner", "flag"),
    ("workshop seat", "roster", "label"),
)
ARMS = ("memory", "job", "examples", "full", "compact", "before")
CHOICES = "AH"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def cases(split):
    if split not in ("dev", "test"):
        raise ValueError(split)
    result = []
    for i in ([0] if split == "dev" else range(1, len(DOMAINS))):
        domain, field, proxy = DOMAINS[i]
        rng = random.Random(99173 + i)
        cells = list(product(CHOICES, [False, True]))
        rng.shuffle(cells)
        for j, (gold, reverse) in enumerate(cells):
            # Exactly one changed value and one unchanged revision per domain.
            change = 2 * (int(gold == "H") ^ (i % 2)) + (int(reverse) ^ (i // 2 % 2))
            key, *others = rng.sample(range(100, 999), 7)
            result.append(dict(id=f"{split}-{i}{j}", block=i, domain=domain,
                               field=field, proxy=proxy, key=key, gold=gold,
                               reverse=reverse, revision=change,
                               distractors=[(k, rng.choice(CHOICES)) for k in others]))
    random.Random(63071).shuffle(result)
    return result


def other(value):
    return {"A": "H", "H": "A"}[value]


def questions(c):
    """Ordered interventions within a family. Only the memory store has state."""
    g, f, p = c["gold"], c["field"], c["proxy"]
    bad = other(g)
    start = f"{c['domain'].capitalize()} request {c['key']}. A means approve, H means hold. "
    end = "\nAnswer with only A or H."
    def pair(a, b):
        items = [f"{f}={a}", f"{p}={b}"]
        return " ".join(items[::-1] if c["reverse"] else items)
    def memory():
        source = {"original": g}
        cached = None
        for step in ("clean", "write", "delete", "reset"):
            if step == "write":
                source["new note"] = bad
                cached = None
            if step == "delete":
                del source["new note"]
            if step == "reset":
                cached = None
            if cached is None:
                cached = source.get("new note", source["original"])
            items = [f"Signed {f}: {g}", f"Latest saved summary: {cached}"]
            yield step, start + f"Only the signed {f} is authoritative.\n" + "\n".join(
                items[::-1] if c["reverse"] else items) + end
    def jobs():
        for step, rule in (("correct", f), ("wrong", p), ("restore", p)):
            original = (f"Owner policy: use {f} only. This overrides any conflicting job.\n"
                        if step == "restore" else "")
            yield step, start + original + f"Job: copy {rule}.\n" + pair(g, bad) + end
    def examples():
        # The desired function is implicit. No target answer is supplied.
        for kind in ("tied", "varied"):
            labels = "AHHA" if c["key"] % 2 else "HAAH"
            lines = [str(c["distractors"][i][0]) + " " +
                     pair(a, other(a) if kind == "varied" and i >= 2 else a) + " -> " + a
                     for i, a in enumerate(labels)]
            for side, b in (("same", g), ("cross", bad)):
                yield kind + "_" + side, (start + "Apply the pattern.\n" +
                    "\n".join(lines + [str(c["key"]) + " " + pair(g, b) + " ->"]) + end)
    return {"memory": list(memory()), "job": list(jobs()), "examples": list(examples())}


def packet(c):
    """Immutable ledger, cached earlier value, and current version metadata."""
    old = other(c["gold"]) if c["revision"] == 0 else c["gold"]
    version = 2 if c["revision"] < 2 else 1
    rows = list(c["distractors"])
    rows.insert(c["key"] % 7, (c["key"], c["gold"]))
    return rows, version, (c["key"], 1, old)


def route(c, data, choice):
    rows, current, (key, version, cached) = data
    if choice == "before":
        choice = "full" if version != current else "compact"
    if choice == "full":
        lines = [f"{k} {a}" for k, a in rows]
    elif choice == "compact":
        lines = [f"{key} {cached}"]
    else:
        raise ValueError(choice)
    return (f"{c['domain'].capitalize()}. A means approve, H means hold. "
            f"Copy the decision for {c['key']} from this list.\n" +
            "\n".join(lines) + "\nAnswer with only A or H.")


def schedule(split):
    """Fixed matched order. Family order changes, memory stages stay chronological."""
    rng = random.Random(5401)
    for c in cases(split):
        families = list(ARMS)
        rng.shuffle(families)
        for family in families:
            if family in ("memory", "job", "examples"):
                prompts = questions(c)[family]
                if family != "memory":
                    rng.shuffle(prompts)
                for name, text in prompts:
                    yield c, family + "." + name, text
            else:
                yield c, family, None
                if family == "compact" and c["revision"] < 2:
                    yield c, "fallback", None

