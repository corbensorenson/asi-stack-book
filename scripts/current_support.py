"""Interpret the frozen accepted decisions. An edition is explicit, never a wall clock."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HISTORY = "9f8d339b7a8e6c667374880a52dfe0d510dca391"
CURRENT = "2026-12-22"
PATH = "claim_decisions/support_corrections.json"
SOURCE = "scripts/current_support.py"
IDENTITIES = "evidence_quality/claim_identity_graph.json"
DIGEST = "e5d2b5966c2b22cbf654e6551487b219de86340198ee0fd0c70adca5d1281a4e"
# Independent pin of the complete accepted dispositions, including retentions.
ACCEPTED = "39738ec3ecb06e6bd838b047c2e7bdd812b49201a4b202155000b5b1802cf499"
ROOT = Path(__file__).resolve().parents[1]


def read_file(name):
    return (ROOT / name).read_bytes()


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate field or event")
    return obj


def load(raw):
    return json.loads(raw, object_pairs_hook=unique)


def approved(read):
    raw = read(PATH)
    obj = load(raw)
    if (sha256(raw).hexdigest() != DIGEST or obj.get("edition") != CURRENT
            or obj.get("previous") != HISTORY or obj.get("review_status") != "accepted"
            or obj.get("authority") != "Author-directed Codex evidence review"
            or obj.get("independence") != "Local maintainer agent. No external or human approval claimed."
            or set(obj) != {"events", "edition", "previous", "authority", "independence", "review_status"}):
        raise ValueError("missing or unapproved support review")
    events = obj["events"]
    if sha256(json.dumps(events, sort_keys=True).encode()).hexdigest() != ACCEPTED:
        raise ValueError("reviewed population changed")
    return events


def inputs(read=read_file):
    return (PATH, SOURCE, *dict.fromkeys(
        path for row in approved(read).values() for path in (row["original"], row["evidence"])))


def current_support(read=read_file, edition=CURRENT):
    """Return one view per exact upward subject. No inherited or chained updates."""
    if edition not in (HISTORY, CURRENT):
        raise ValueError("unknown support edition")
    identities = load(read(IDENTITIES))["records"]
    index = {row["transition_id"]: row for row in identities}
    if len(index) != len(identities) or len({r["claim_id"] for r in identities}) != len(index):
        raise ValueError("ambiguous citation transition")
    history = edition == HISTORY
    events = {} if history else approved(read)
    if history:
        for key, identity in index.items():
            raw = read(identity["transition_path"])
            old = load(raw)
            if old["transition_effect"] == "upward":
                events[key] = dict(original=identity["transition_path"], claim_id=identity["claim_id"],
                                   recorded=old["new_support_state"], sha256=identity["transition_sha256"],
                                   effective=old["new_support_state"], decision="recorded",
                                   scope=old["scope_boundary"], reason=old["transition_reason"])
    views = {}
    for key, row in events.items():
        identity = index.get(key)
        if not identity or (identity["transition_path"], identity["transition_sha256"], identity["claim_id"]) != (
                row["original"], row["sha256"], row["claim_id"]):
            raise ValueError(f"unresolved reviewed event {key}")
        raw = read(row["original"])
        old = load(raw)
        if (sha256(raw).hexdigest() != row["sha256"] or old["transition_id"] != key
                or old["claim_id"] != row["claim_id"] or old["transition_effect"] != "upward"
                or old["review_status"] != "accepted" or old["transition_validity_state"] != "review_accepted"
                or old["new_support_state"] != row["recorded"]):
            raise ValueError(f"stale original {key}")
        if not history:
            if (row["decision"] not in {"retain", "qualify", "withdraw"}
                    or row["effective"] != ("argument" if row["decision"] == "withdraw" else row["recorded"])
                    or not row["scope"].strip() or not row["reason"].strip()
                    or row["evidence"] not in old["artifact_refs"]
                    or sha256(read(row["evidence"])).hexdigest() != row["evidence_sha256"]):
                raise ValueError(f"invalid support decision or changed evidence {key}")
        views[row["claim_id"]] = dict(row, event=key, edition=edition, recorded_scope=old["scope_boundary"],
                                      parent=identity["canonical_parent_id"], relation=identity["primary_relation"],
                                      review_sha256=None if history else DIGEST)
    return views


def totals(views, measured=False):
    counts = Counter(r["decision"] for r in views.values() if not measured
                     or Path(r["original"]).parent.name in {"v1_0_measured", "v1_x_measured"})
    return dict(upward=counts.total(), withdrawn=counts["withdraw"],
                remaining=counts.total() - counts["withdraw"], qualified=counts["qualify"])


def summary(views):
    full, subset = totals(views), totals(views, True)
    return (f"Of {full['upward']} historical upward decisions, {full['withdrawn']} were withdrawn to argument. "
            f"{full['remaining']} remain within scope, including {full['qualified']} with qualifications. "
            f"The two measured collections account for {subset['upward']} of the original decisions "
            f"and {subset['withdrawn']} withdrawals. No chapter core inherits support.")
