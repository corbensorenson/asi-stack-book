#!/usr/bin/env python3
"""Read ASI Stack records and verify the SciFact example with Python's standard library."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
import re
import unicodedata
from urllib.parse import urljoin
from urllib.request import urlopen

BOOK = "https://corbensorenson.github.io/asi-stack-book/"
EXAMPLE = "evidence_case:three-paper-selection--7"
STOP_WORDS = set("a an and are at be by can did do does for from how i in is it of on or should that the to was what when which who why with would you".split())


def fetch(url, expected=None):
    with urlopen(url, timeout=30) as response:
        data = response.read()
    if expected and sha256(data).hexdigest() != expected:
        raise ValueError("SHA-256 mismatch at " + url)
    return data


def pointer(document, location):
    if location == "":
        return document
    if not location.startswith("/"):
        raise ValueError("Invalid JSON pointer: " + location)
    for part in location[1:].split("/"):
        key = part.replace("~1", "/").replace("~0", "~")
        document = document[int(key)] if isinstance(document, list) else document[key]
    return document


def record(base, identity):
    index = json.loads(fetch(urljoin(base, "agent-index.json")))
    shard = sha256(identity.encode("utf-8")).hexdigest()[:index["lookup"]["prefix_length"]]
    url = urljoin(base, index["lookup"]["template"].format(shard=shard))
    packet = json.loads(fetch(url))
    if packet["snapshot_id"] != index["snapshot_id"]:
        raise ValueError("Publication changed during lookup. Retry from the agent index.")
    return index, packet["records"][identity]


def search_key(text):
    value = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+", value))


def search_tokens(key):
    return set(key.split()) - STOP_WORDS


PRIORITY = {"exact_id": 0, "exact_anchor": 1, "exact_heading": 2, "alias": 3, "topic": 4, "lesson": 5}
SCOPES = ("technical", "reader", "training", "inference", "appendix", "evidence")


def ranked(rows, query, limit, scope=None, *, absent="no_relevant_indexed_evidence"):
    """Keep distinct volumes. Collapse two pointers to the same deciding passage."""
    if limit < 1:
        raise ValueError("Use a positive result limit")
    ordered = sorted(rows, key=lambda r: (r["id"] != query, PRIORITY[r["matched_by"]],
                     -r.get("overlap", 0), r.get("record_version") == "historical", r["id"]))
    distinct = {}
    sections = {row["section_url"]: row for row in ordered if row["scope"] != "evidence"}
    decisions = {row["section_url"] for row in ordered if row["scope"] == "evidence"}
    for row in ordered:
        if scope and row["scope"] != scope:
            continue
        url = row["section_url"]
        if not scope and url in decisions and url in sections and query != sections[url]["id"]:
            if row["scope"] != "evidence":
                continue
            first = sections[url]
            row = dict(row, passage_id=first["id"], matched_by=first["matched_by"])
        distinct.setdefault(row["id"], row)
    matches = list(distinct.values())
    state = absent
    if matches:
        state = "topic_only" if matches[0]["matched_by"] == "topic" else "routes"
    return dict(query=query, status=state, matches=matches[:limit], ambiguous=len(matches) > 1,
                truncated=len(matches) > limit, alternatives=[r["id"] for r in matches[1:3]],
                follow_up="Repeat --find with a qualified ID or narrow --scope." if len(matches) > 1 else None)


def find_records(records, queries, *, limit=2, scope=None):
    """Also serves snapshots published before the section routes were introduced."""
    documents = []
    for row in records:
        names = [(search_key(row["id"]), "exact_id")]
        names.extend((search_key(row[field]), "exact_heading") for field in ("title", "question") if row.get(field))
        names.extend((search_key(alias), "alias") for alias in row.get("aliases", []))
        terms = set().union(*(search_tokens(name) for name, _ in names))
        documents.append((row, names, terms))
    results = []
    for query in queries:
        key = search_key(query)
        words = search_tokens(key)
        rows = []
        for row, names, terms in documents:
            reason = next((kind for name, kind in names if name == key and key), None)
            common = len(words & terms)
            if not reason:
                if common < 2 or common * 2 < len(words):
                    continue
                reason = "topic"
            phrase = max((len(search_tokens(name)) for name, _ in names
                          if f" {name} " in f" {key} " and len(search_tokens(name)) > 1), default=0)
            rows.append(dict(row, scope="evidence", kind=row["id"].split(":", 1)[0],
                             matched_by=reason, overlap=phrase * 100 + common - len(terms) / 1000))
        results.append(ranked(rows, query, limit, scope, absent="shortlist_miss"))
    return results


# Failures have several vocabularies. Require independent cues. Resolve
# through this edition's own index, never synthesize a finding or run code.
SYMPTOMS = (
    ("two-desks", "two both concurrent competing double simultaneous", "seat seats allocation inventory reservation"),
    ("scale-test", "specialist specialists scale scaling", "worth justify price expense budget cost costs repay"),
    ("selector-menu", "router routing selector selection rerank", "option options candidate candidates generated missing answers"),
    ("common-response", "commonresponse", "conditions assumption assumptions premises prerequisites required needs"),
    ("booking-practice", "shortcut shortcuts feature features cue cues", "test wrong model learned learning perfect accuracy"),
    ("editor-test", "edit editor editing patch patches", "solver solvers search improvement debugging"),
    ("desk.zip", "learners learner", "implement create design start started building build train"),
    ("last-shift-kit", "reply response acknowledgement confirmation", "missing lost retry resend timeout"),
    ("unseen-journeys", "journeys trips railway", "unfamiliar composition combinations generalization"),
    ("recipe-cross", "training train trained", "credit attribution caused cause"),
    ("before-a-request", "intake queue request", "invisible unseen missing never"),
)


# Suggested actions only. The cited passage governs any numerical claim.
TRY = {
    "two-desks": ("Reserve the last seat twice", "one shared receiver", "Count distinct confirmations"),
    "scale-test": ("Add a specialist", "more ordinary attempts", "Charge each launch and compare verified coverage"),
    "selector-menu": ("Choose from saved candidates", "best fixed choice", "Count requests with no passing candidate"),
    "common-response": ("Check each premise", "drop one premise", "Construct two conflicting obligations"),
    "booking-practice": ("Renumber the trains", "ignore the booking key", "Find the first changed decision"),
    "editor-test": ("Edit two solvers", "failure-guided search", "Recount new passes and old losses"),
    "desk.zip": ("Fit a field rule", "test each field once", "Reload the state and change a field"),
    "last-shift-kit": ("Resolve a lost reply", "lookup before retry", "Check how many effects were committed"),
    "unseen-journeys": ("Change the split", "memorized table", "Separate new combinations from renaming"),
    "recipe-cross": ("Change a training signal", "unchanged recipe", "Keep the split and evaluator fixed"),
    "before-a-request": ("Count missing needs", "visible requests", "Compare against an independent roster"),
}


# Two independent vocabularies per decision. These descriptions are leads,
# resolved through the selected snapshot. They carry no evidence of outcomes.
ACTIVITIES = (
    ("last-shift-kit","booking ticket receipt send rider passenger","quiet retry pickup picked confirm acknowledgement"),
    ("withdrawal-drill","model service assistant deployment","failure offline disappears lose lost recovery withdrawal"),
    ("before-a-request","customer user desk request intake","miss never contact invisible absent"),
    ("two-desks","agents clerks concurrent both twice","last place seat simultaneous"),
    ("unseen-journeys","classifier model demo example","combination generalize breaks unfamiliar"),
    ("desk.zip","example learner learning algorithm","label afford budget next change local replay saved policy"),
    ("desk.zip","editable download files","practice files desk"),
    ("booking-practice","field puzzle booking","three assumption shortcut"),
    ("transfer-curriculum","field mapping role rule","rename swap transfer"),
    ("notice-lab","memo translation revision draft document policy","send stale contradict older customer live current"),
    ("notice-budget","document notice draft candidate returned","check inspect pay read browser install verify first"),
    ("notice-skill","notice order learner","fit observation retention"),
    ("editor-test","patch model solver edit","old improving improve broke regression"),
    ("selector-menu","rerank reranker selector options","answer option candidate worse"),
    ("recipe-cross","training recipe","compute comparing compare budget"),
    ("review-test","review queue","safer drop missing difficult"),
    ("five-paths","engineer beginner project","start hour first build choose model"),
    ("five-paths","experiment example exercise practice","paper pencil locally local"),
    ("notice-lab","working system components pieces","build building assemble"),
    ("parameter-history","qwen gemma deepseek weight parameter architecture","layer attention cache release change compare depth sharing"),
)
TRY.update({
    "withdrawal-drill":("Withdraw inference","ordinary fallback","Check the remaining duty"),
    "transfer-curriculum":("Rename a field","frozen key","Find the first changed mask"),
    "review-test":("Audit review coverage","arrival order","Count unmet needs including absences"),
    "five-paths":("Pick a first exercise","paper ledger","Predict a missed customer"),
    "parameter-history":("Compare layer schedules","retain all KV","Change eviction and recompute"),
})


def activity_routes(key):
    def stems(words):
        return {re.sub(r"(?:ing|ed|es|s)$","",t) if len(t)>5 else t for t in words.split()}
    terms = stems(key.replace("rerankers","reranker").replace("verfiy","verify"))
    scores = {}
    for name,left,right in ACTIVITIES:
        a,b = terms & stems(left),terms & stems(right)
        if a and b and len(a|b)>=2:
            scores[name] = max(scores.get(name,0),len(a|b))
    return sorted(scores,key=lambda k:-scores[k])


def scope_limit(terms):
    benefit = terms & {"benefit","benefited","improved","improve","help","helped","learned","learn","outperform","autonomous"}
    return bool((terms & {"real","live"} and terms & {"proof","traffic","observed","offices","outcomes"}) or
                terms & {"replicate","replicated","demonstrated","companies","production"} or
                (terms & {"people","anyone","students","agents","participants","humans"} and benefit) or
                (terms & {"humans","human","people","passengers","operators","real","live","deployment"}
                 and terms & {"recovered","restored","restore","recovery","operators","helped","transfer","got"}))


def symptom_routes(key):
    terms = set(key.split())
    return [target for target, first, second in SYMPTOMS
            if terms.intersection(first.split()) and terms.intersection(second.split())]


def compact_name(text):
    return re.sub("[^a-z0-9]","",text.casefold())


def checkpoints(query,names):
    """Prefer a publisher-qualified identity. A generation may identify several variants."""
    slug=compact_name(query)
    if not slug:
        return []
    exact=[n for n in names if slug in (compact_name(n),compact_name(n.split("/")[-1]))]
    if exact:
        return exact
    matches=[]
    for n in names:
        label=compact_name(n.split("/")[-1])
        generation = re.match(r"(?:gemma-|qwen|deepseek-v)\d+(?:\.\d+)?", n.split("/")[-1].lower())
        if label.startswith(slug) and len(slug)>=4 and (
                not slug[-1].isdigit() or generation and slug==compact_name(generation[0])):
            matches.append(n)
        elif slug in ("gemmae2b","gemmae4b") and label.startswith("gemma") and label.endswith(slug[-3:]):
            matches.append(n)
        elif label.endswith(slug) and re.fullmatch(r"e\db|\d+b[a-z]\d+b",slug):
            matches.append(n)
        elif label.endswith(("it","pt","instruct","base")) and re.sub("(it|pt|instruct|base)$","",label)==slug:
            matches.append(n)
    return matches


def terms_for(key):
    words=set(re.findall(r"[a-z]+|[0-9]+",key.lower()))
    for group in (
        "head heads", "weight weights parameter parameters", "layer layers depth block blocks",
        "check checks inspect inspection verify validate validation verification", "notice bulletin announcement memo",
        "revision revisions amendment version drafts draft", "approval approved signoff corrected correction",
        "customer customers", "label labels feedback", "buy buying pay paid purchase priced",
        "lift elevator", "train station railway rail", "booking reservation seat", "receipt acknowledgement acknowledgment",
        "application execution computation passes", "tied tying shared repeated repeating recurring recurrent recurrence",
        "memory footprint cache kv", "restore recovery recover outage", "practice rehearse simulate",
        "cost price cheapest afford", "download editable offline kit", "hold withheld refusal abstain",
        "missed missed opportunity miss", "time timed timeout", "expert experts"):
        if words.intersection(group.split()):
            words.update(group.split())
    return words


def investigate(key, library, method="hybrid"):
    """Rank descriptions using two independent concepts, then consult older activity cues."""
    original=symptom_routes(key) or activity_routes(key)
    if not library or method=="phrase":
        return original
    terms=terms_for(key)
    literal=set(key.split())
    scores={}
    for target,(words,*_) in library["lessons"].items():
        common=terms.intersection(words.split())
        if len(common)>=2 and len(literal & set(words.split()))>=2:
            scores[target]=len(common)
    if method=="lexical":
        return sorted(scores,key=lambda k:-scores[k])
    rules=(
        ("parameter-history","qwen gemma deepseek ouro huginn mamba nemotron mixtral","token layer memory release experts models attention pattern architecture config card count write reply used mean activated activation equivalent"),
        ("parameter-history","layer cache weight heads prefill experts","memory context width expert parameter recurrence model models block depth"),
        ("notice-skill","labels feedback","buy paid wrong repay cost examples"),
        ("notice-skill","signoff corrected","old notice revision"),
        ("notice-skill","learned shortcut","loses loss ordinary simple rival"),
        ("notice-budget","draft translation notice revision publisher kiosk desk","customer first verify cost inspect check file bill result saved browser phone"),
        ("notice-budget","missed opportunity","refusal hold release"),
        ("notice-budget","agent","open browser return exchange"),
        ("last-shift-kit","reservation transaction","receipt retry acknowledgement timeout click"),
        ("withdrawal-drill","status source","reservation disappeared missing old"),
        ("withdrawal-drill","service system","recovery outage practice"),
        ("editor-test","station lift","rule transfer connection walking passenger"),
        ("five-paths","exercise lesson","editable offline python reset"),
    )
    hits=[]
    for target,left,right in rules:
        a,b=terms.intersection(left.split()),terms.intersection(right.split())
        if a and b and len(a|b)>=2 and target not in hits:
            hits.append(target)
    # Existing symptom pairs are more specific than a general venue or subject.
    # A concrete intervention can override the subject, e.g. changing check order.
    if original and hits:
        intervention = ("notice-budget" in hits and "first" in terms and "check" in terms or
                        "notice-skill" in hits and bool(terms & {"loses","loss","rival"}))
        if not intervention:
            return original
    if hits:
        return list(dict.fromkeys(hits+original))
    return original or [k for k in sorted(scores,key=lambda k:-scores[k]) if scores[k]>=3]


def evidence_gap(terms):
    if terms & {"superintelligence","superintelligent","outperforming","unbeatable"}:
        return "No justified universal performance or intelligence threshold."
    if terms & {"speed","latency","throughput","timed","fastest"} and terms & {"gpu","device","laptop","hardware","measured"}:
        return "No matched runtime measurement for that device."
    if (terms & {"classroom","students","people","learners","staff","operators","human","crews"} and
        terms & {"trial","study","improved","improves","finished","quicker","faster","sooner","unaided","scores"}):
        return "No participant or operational outcome is established by these examples."
    return None


class Snapshot:
    """One request batch, pinned to the first response. No persistent cache."""
    def __init__(self, base):
        self.base = base.rstrip("/") + "/"
        self.cache = {}
        self.reads = []
        self.index = self.read("agent-index.json", entry=True)

    def read(self, path, *, entry=False):
        if not re.fullmatch(r"[a-zA-Z0-9._/~-]+", path) or ".." in path or path.startswith("/"):
            raise ValueError("Invalid local catalog path")
        key = (None if entry else self.index["source_commit"], path)
        size = 0
        if key not in self.cache:
            try:
                data = fetch(urljoin(self.base, path))
            except OSError as exc:
                raise ValueError(f"unavailable_index: {path}: {exc}") from exc
            value = json.loads(data)
            if not entry:
                for field in ("source_commit", "snapshot_id"):
                    if value.get(field) != self.index[field]:
                        raise ValueError("Publication changed during lookup. Retry from the agent index.")
            self.cache[key] = value
            size = len(data)
        self.reads.append(dict(path=path, bytes=size, cached=size == 0))
        return self.cache[key]

    def leads(self, key, scope):
        """Suggest lessons on an exact miss. No claim is graded from shared words."""
        template = self.index.get("word_lookup")
        if not template or scope == "evidence":
            return []
        if template != "agent/words/{shard}.json":
            raise ValueError("unavailable_index: unsupported word lookup")
        words = list(dict.fromkeys(t for t in key.split() if len(t) >= 3 and t not in STOP_WORDS
                         and t not in {"the", "can", "has", "did", "does", "could", "use",
                                       "actually", "happens", "would", "should", "handle"}))[:10]
        if len(words) < 2:
            return []
        matches = {}
        for word in words:
            for token in (word, word[:-1]) if len(word) > 4 and word.endswith("s") else (word,):
                shard = sha256(token.encode()).hexdigest()[:2]
                found = self.read(template.format(shard=shard))["words"].get(token, {})
                for identity, position in found.items():
                    if scope and not identity.startswith(scope+":"):
                        continue
                    item = matches.setdefault(identity, {})
                    item.setdefault(word, (position, len(found)))
        rows = []
        for identity, common in matches.items():
            if len(common) < 2 or len(common)*2 <= len(words):
                continue
            volume, anchor = identity.split("#", 1)
            collection, owner = volume.split(":", 1)
            if not re.fullmatch(r"[A-Za-z0-9._-]{1,180}", anchor):
                anchor = "~"+sha256(anchor.encode()).hexdigest()
            positions = [p for p, _ in common.values()]
            neighbors = sum(b == a+1 for a, b in zip(positions, positions[1:]))
            weight = len(common) + .12*neighbors + sum(.2/count for _, count in common.values())
            rows.append(dict(id=identity, scope=collection,
                             matched_by="lesson", terms=list(common), overlap=weight,
                             section_url=self.index["book_url"]+f"agent/sections/{owner}/{anchor}.json"))
        return rows

    def query(self, query, scope, limit):
        key = search_key(query)
        spec = self.index.get("route_lookup")
        if "://" in query:
            raise ValueError("A URL can name a different edition. Supply a scoped ID or anchor.")
        rows = []
        for label, path in self.index["evidence_lookup"].get("topics", {}).items():
            if search_key(label) == key and scope in {None, "evidence"}:
                for row in self.read(path)["records"]:
                    rows.append(dict(row, scope="evidence", kind=row["id"].split(":")[0],
                                     matched_by="topic", overlap=2 if row.get("record_version") == "current" else int("superseded_by" in row)))
        if spec:
            if spec["version"] != 1:
                raise ValueError("unavailable_index: unsupported route version")
            shard = sha256(key.encode("utf-8")).hexdigest()[:spec["prefix_length"]]
            data = self.read(spec["template"].format(shard=shard))
            for candidate in data["routes"].get(key, []):
                row = dict(candidate)
                if "file" in row:
                    row["section_url"] = urljoin(self.index["book_url"], row.pop("file"))
                rows.append(row)
        if rows:
            return ranked(rows, query, limit, scope)
        if self.index.get("word_lookup"):
            terms = set(key.split())
            library = self.index.get("investigations")
            names = checkpoints(query,library["checkpoints"]) if library and scope in (None,"technical") else []
            gap = evidence_gap(terms)
            practice = terms & {"practice","simulate","exercise","rehearse","try","drill"}
            outside = gap or scope_limit(terms)
            if practice and not gap and not terms & {"did","has","howmany","observed","helped","improved","faster","help","recovered"}:
                outside = False
            mixed = outside and practice and "and" in terms
            # Reject bare checkpoint-like names only. Longer questions need intent matching.
            if library and not names and ("/" in query or len(terms)<=6) and re.fullmatch(r"(?:(?:google|qwen|deepseekai|bytedance)?(?:qwen|gemma|deepseek|ouro|huginn))v?\d+[a-z0-9]*",compact_name(query)) and not set(key.split())&{"why","how","can","what","does","uses","versus","vs","compare","with"}:
                result = ranked([],query,limit,scope)
                result.update(reason="Checkpoint unavailable in this snapshot.",boundary="unknown checkpoint")
                return result
            if outside and not mixed:
                result = ranked([], query, limit, scope)
                result.update(reason=gap or "Independent field or learning outcomes are unavailable from practice.",
                              boundary="scope rejection")
                return result
            # Preserve the curated catalog for short subject searches, where
            # two shared words would otherwise let a chapter displace a study.
            if scope is None and len(key.split()) == 2 and not names:
                records = self.read(self.index["evidence_lookup"]["catalog"])["records"]
                topic, = find_records(records, [query], limit=limit)
                if topic["matches"]:
                    return topic
            if spec and scope != "evidence":
                suggestions = []
                targets = ["parameter-history"] if names else investigate(key,library)
                if mixed and "notice" in terms:
                    targets = ["notice-budget"]
                if mixed and not targets:
                    targets = ["five-paths"]
                for target in targets[:2]:
                    route = search_key(target)
                    shard = sha256(route.encode()).hexdigest()[:spec["prefix_length"]]
                    data = self.read(spec["template"].format(shard=shard))
                    for row in data["routes"].get(route, []):
                        if row["scope"] == "evidence" or scope and row["scope"] != scope:
                            continue
                        if "file" not in row:
                            continue
                        suggestions.append(dict(row, matched_by="lesson", cue=target, overlap=2-targets.index(target),
                                                section_url=urljoin(self.index["book_url"], row["file"])))
                if suggestions:
                    result = ranked(suggestions, query, limit, scope)
                    result.update(status="lesson_lead",reason="Related symptom and task. Check the lesson before drawing a conclusion.")
                    if names:
                        result.update(checkpoints=names,ambiguous=len(names)>1,
                                      follow_up="Choose a checkpoint by full ID." if len(names)>1 else None)
                    if mixed:
                        result.update(boundary="scope rejection",reason=gap or "Practice only. Independent outcome unavailable.")
                    return result
            leads = self.leads(key, scope)
            if leads:
                result = ranked(leads, query, limit, scope)
                result.update(status="lesson_lead", reason="Shared terms locate a lesson only.")
                return result
        catalog = self.read(self.index["evidence_lookup"]["catalog"])
        result, = find_records(catalog["records"], [query], limit=limit, scope=scope)
        if spec and not result["matches"]:
            result["status"] = "no_relevant_indexed_evidence"
        return result


def check_decision(row, decision, path):
    """Metadata is inert. Never run a command supplied by a search response."""
    replay = decision["replay"]
    name = path.removeprefix("agent/decisions/").removesuffix(".json")
    shift = name == "last_shift"
    directory = "last_shift" if shift else "intelligence_development"
    arguments = ["run.py", "--case", "LS-07"] if shift else [f"check_{name}.py"]
    if (name not in {"acquisition", "oversight", "oversight_v2", "last_shift"}
            or path != f"agent/decisions/{name}.json"
            or replay["path"] != f"experiments/{directory}/{name}.zip"
            or replay["argv"] != ["python3", "-ISB", *arguments]
            or not replay["requires_explicit_execution"]
            or not re.fullmatch("[a-f0-9]{40}", decision["evidence_revision"])
            or not re.fullmatch("[a-f0-9]{64}", replay["sha256"])
            or not decision["url"].startswith(BOOK + "chapters/")
            or not row["section_url"].startswith(BOOK + "agent/sections/")
            or row["section_url"] != BOOK + "agent/sections/" +
                decision["id"].removeprefix("technical:").replace("#", "/") + ".json"):
        raise ValueError("Invalid replay origin, identity or command")
    for member, digest in replay["members"].items():
        if (not re.fullmatch("[A-Za-z0-9][A-Za-z0-9_.-]*", member)
                or not re.fullmatch("[a-f0-9]{64}", digest)):
            raise ValueError("Invalid archive member or digest")


def check_practice(row, packet, path):
    lab = "experiments/intelligence_development/"
    options = {
        "booking": ("booking-practice", lab+"practice.zip", "booking_probe.py"),
        "intake": ("before-a-request", lab+"practice.zip", "intake_probe.py"),
        "rail": ("unseen-journeys", lab+"practice.zip", "rail_probe.py"),
        "transfer": ("transfer-curriculum", lab+"transfer.zip", "check_transfer.py"),
        **{name:(name, "experiments/last_shift/desk.zip", "notice_game.py")
           for name in ("notice-budget","notice-lab","notice-tests","notice-skill")},
        "desk": ("last-shift", "experiments/last_shift/desk.zip", "practice_desk.py"),
        "course": ("recipe-cross", "experiments/course_lab/course-lab-v1.zip", "check.py"),
    }
    name = path.removeprefix("agent/practice/").removesuffix(".json")
    if name not in options or path != f"agent/practice/{name}.json":
        raise ValueError("Unknown practice owner")
    anchor, archive, command = options[name]
    folder = "course-lab-v1" if name == "course" else "."
    replay = packet["replay"]
    args = ["starter.json"] if name == "desk" else []
    if (packet["id"] != row["id"] or not packet["id"].endswith("#"+anchor)
            or not packet["url"].startswith(BOOK) or not packet["url"].endswith("#"+anchor)
            or row["section_url"] != BOOK+"agent/sections/"+row["id"].split(":",1)[1].replace("#","/")+".json"
            or replay["path"] != archive or replay["argv"] != ["python3","-ISB",command,*args]
            or replay["mode"] != "development_exercise" or replay["working_directory"] != folder
            or replay["requires_explicit_execution"] is not True
            or not re.fullmatch("[a-f0-9]{64}", replay["sha256"])):
        raise ValueError("Invalid practice descriptor")
    for member, digest in replay["members"].items():
        if (any(p in ("", ".", "..") or not re.fullmatch(r"[\w.-]+", p) for p in member.split("/"))
                or not re.fullmatch("[a-f0-9]{64}", digest)):
            raise ValueError("Invalid practice member")


def brief(result):
    result=deepcopy(result)
    for query in result["queries"]:
        for row in query["matches"]:
            item = row.get("decision", row.get("practice", {}))
            summary = dict(id=row["id"], title=row["title"], confidence=row["confidence"],
                           reason=row.get("cue",row["matched_by"]), passage=row.get("local_section",row["section_url"]),
                           decision=item.get("decision", item.get("task")), comparator=item.get("alternative"),
                           assumption=item.get("assumptions"), limit=item.get("limit", row.get("limit")),
                           evidence=item.get("url", row.get("url")), next_observation=item.get("unknown"),
                           artifact=item.get("replay", {}).get("path"))
            if row.get("cue") in TRY:
                task, comparator, probe = TRY[row["cue"]]
                summary.update(decision=summary["decision"] or task, comparator=summary["comparator"] or comparator,
                               next_observation=summary["next_observation"] or probe,
                               limit=summary["limit"] or "Lesson lead only. Check the cited scope before use.")
            if "investigation" in row:
                _,decision,rival,test,limit=row["investigation"]
                summary.update(decision=summary["decision"] or decision,comparator=summary["comparator"] or rival,
                    next_observation=summary["next_observation"] or test,limit=summary["limit"] or limit)
            if "local_section" in row:
                summary["evidence"]=row["local_section"]
            if "companion" in row:
                c=row["companion"]
                summary.update(companion=c,artifact=c["offline"],passage=c["url"],evidence=c["sources"],
                               assumption="One BF16 sequence, explicit eviction, no shared prefix")
            row.clear()
            row.update(summary)
        if "trace" in query:
            query["trace"] = {k:query["trace"][k] for k in ("requests", "bytes")}
    return result


def verify_kit(path, replay):
    """Check a user-selected file without extracting it or invoking any member."""
    from pathlib import Path
    from io import BytesIO
    from zipfile import BadZipFile, ZipFile
    file = Path(path)
    if file.stat().st_size != replay["bytes"]:
        raise ValueError("Archive size mismatch")
    raw = file.read_bytes()
    if sha256(raw).hexdigest() != replay["sha256"]:
        raise ValueError("Archive SHA-256 mismatch")
    try:
        with ZipFile(BytesIO(raw)) as archive:
            if (sorted(archive.namelist()) != sorted(replay["members"])
                    or sum(m.file_size for m in archive.infolist()) > 16_000_000
                    or any(sha256(archive.read(member)).hexdigest() != digest
                           for member, digest in replay["members"].items())):
                raise ValueError("Archive member mismatch")
    except BadZipFile as exc:
        raise ValueError("Invalid ZIP") from exc
    return "archive and members verified, no execution"


def find_passages(base, queries, *, scope=None, limit=2, trace=False, verify=None):
    snapshot = Snapshot(base)
    results = []
    offset = 0
    for query in queries:
        result = snapshot.query(query, scope, limit)
        for row in result["matches"]:
            if row["matched_by"] == "lesson":
                exact = snapshot.query(row["id"], row["scope"], 1)["matches"]
                if not exact or exact[0]["id"] != row["id"]:
                    raise ValueError("Inconsistent lesson lookup")
                for field in ("title", "kind", "practice_path", "decision_path", "companion"):
                    if field in exact[0]:
                        row[field] = exact[0][field]
            library = snapshot.index.get("investigations",{})
            anchor=row["id"].partition("#")[2]
            if anchor in library.get("lessons",{}):
                row["investigation"]=library["lessons"][anchor]
                row["local_section"]=urljoin(snapshot.base,row["section_url"].removeprefix(BOOK))
            if "companion" in row:
                c=row["companion"]
                if (c.get("version")!="architecture/1" or c.get("requires_explicit_execution") is not True
                    or c.get("url")!=BOOK+"architecture/index.html" or any(
                    c.get(k)!="architecture/"+f for k,f in (("profiles","layers.json"),("sources","sources.json"),("offline","compare.py")))):
                    raise ValueError("Unrecognized comparison companion")
                row["companion"]=dict(c,url=urljoin(snapshot.base,"architecture/index.html"),
                     comparison="architecture/2" if library else "architecture/1",
                     reader=urljoin(snapshot.base,"reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#parameter-history-reader") if library else None,
                     comparison_url=urljoin(snapshot.base,"architecture/index.html#branches") if library else None,
                     example=library.get("branches"),disagreement=library.get("disagreement"),checkpoints=result.get("checkpoints",[]))
            row["confidence"] = {"lesson":"possible lesson", "topic":"topic only"}.get(
                row["matched_by"], "matched index entry")
            path = row.get("decision_path")
            row["replay_availability"] = "unknown"
            if path:
                decision = snapshot.read(path)
                check_decision(row, decision, path)
                outside = decision.get("outside_scope", {}).get(search_key(query))
                if outside:
                    result.update(status=outside, reason=decision["unknown"], related=decision["url"], matches=[])
                    break
                variant = re.fullmatch(r"ls (0[1-9]|[12][0-9]|3[0-4])", search_key(query))
                if variant and variant[1] != "07" and path == "agent/decisions/last_shift.json":
                    case = "LS-"+variant[1]
                    # Never attach LS-07's observations to a different rider.
                    replay = dict(decision["replay"], argv=["python3", "-ISB", "run.py", "--case", case])
                    for field in ("expected", "recounts"):
                        replay.pop(field, None)
                    row.update(practice=dict(case=case, task="Compare "+case+" in guide.md", replay=replay,
                                             limit=decision["limit"], url=decision["url"]))
                else:
                    row.update(decision=decision)
                row.update(replay_availability="offline_recount", replay_semantics=decision["replay"]["mode"])
            if row.get("practice_path"):
                exercise = snapshot.read(row["practice_path"])
                check_practice(row, exercise, row["practice_path"])
                row.update(practice=exercise, replay_availability="available",
                           replay_semantics=exercise["replay"]["mode"])
        if verify:
            if len(queries) != 1 or len(result["matches"]) != 1 or not {"decision", "practice"}.intersection(result["matches"][0]):
                raise ValueError("Select a single decision with an indexed replay")
            match = result["matches"][0]
            result["verification"] = verify_kit(verify, match.get("decision", match.get("practice"))["replay"])
        if trace:
            reads = snapshot.reads[offset:]
            result["trace"] = dict(reads=reads, requests=sum(not r["cached"] for r in reads),
                                   bytes=sum(r["bytes"] for r in reads),
                                   selected_titles=[r["title"] for r in result["matches"]])
            offset = len(snapshot.reads)
        results.append(result)
    return dict(book_revision=snapshot.index["source_commit"], snapshot_id=snapshot.index["snapshot_id"],
                queries=results)


def read_inputs(references):
    documents = {}
    for ref in references:
        if ref["url"] not in documents:
            documents[ref["url"]] = json.loads(fetch(ref["url"], ref["sha256"]))
        yield pointer(documents[ref["url"]], ref["pointer"])


def replay_example(index, node):
    by_role = dict(zip((ref["role"] for ref in node["case_sources"]), read_inputs(node["case_sources"]), strict=True))
    case, observed = by_role["reported_result"], by_role["model_readings"]
    if case["id"] != 7 or observed["id"] != 7 or len(observed["candidates"]) != 3:
        raise ValueError("Citation does not identify the frozen claim 7 comparison")
    labels = ("CONTRADICT", "SUPPORT", "NEUTRAL")
    outcomes = {}
    for arm, size in (("first", 1), ("three", 3)):
        candidates = observed["candidates"][:size]
        scores = [list(map(sum, zip(*row["scores"], strict=True))) for row in candidates]
        rank = max(range(size), key=lambda i: max(scores[i][:2]) - scores[i][2])
        candidate = candidates[rank]
        verdict = labels[max(range(3), key=scores[rank].__getitem__)]
        annotation = candidate["annotation"] or {}
        justified = (annotation.get("provenance") == "citation" and bool(annotation["sentences"])
                     and set(annotation["sentences"]) <= set(candidate["cited"]) and verdict == annotation["label"])
        outcome = "held" if verdict == "NEUTRAL" else "justified" if justified else "unsupported"
        outcomes[arm] = dict(outcome=outcome, verdict=verdict, rank=rank+1, doc=candidate["doc"],
                             cited=candidate["cited"], readings=2*size,
                             tokens=sum(sum(row["tokens"]) for row in candidates))
    if outcomes != case["arms"]:
        raise ValueError("Replayed outcomes differ from the pinned report")
    return dict(case_id=7, arms=outcomes, limit=node["limit"], record_id=node["id"],
                passage_url=urljoin(index["book_url"], node["url"]), book_revision=index["source_commit"],
                evidence_revision=node["source_commit"], result_sha256=node["result_sha256"], inputs=node["case_sources"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=BOOK, help="Book root, with trailing slash")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--record", metavar="ID", help="Read a graph record and typed links")
    action.add_argument("--case-inputs", metavar="ID", help="Verify hashes and resolve the exact case pointers")
    action.add_argument("--scifact-example", action="store_true", help="Recompute both outcomes for SciFact claim 7")
    action.add_argument("--find", action="append", metavar="CLUE", help="Find passage links per clue (default two). Repeat for several clues in one request.")
    parser.add_argument("--scope", choices=SCOPES, help="Narrow --find by collection")
    parser.add_argument("--limit", type=int, default=2, help="Maximum matches per clue")
    parser.add_argument("--trace", action="store_true", help="Report reads, bytes and selected titles for --find")
    parser.add_argument("--verify-kit", metavar="LOCAL_ZIP", help="Check a downloaded archive for one --find result")
    parser.add_argument("--brief", action="store_true", help="Summarize a lookup with cost and evidence limits")
    args = parser.parse_args()
    if args.verify_kit and not args.find:
        parser.error("Use --verify-kit with a single --find")
    try:
        if args.find:
            answer = find_passages(args.base, args.find, scope=args.scope, limit=args.limit, trace=args.trace or args.brief, verify=args.verify_kit)
            if args.brief:
                answer = brief(answer)
        else:
            index, packet = record(args.base, args.record or args.case_inputs or EXAMPLE)
            answer = {"book_revision": index["source_commit"], **packet}
            if args.case_inputs:
                answer["inputs"] = list(read_inputs(packet["node"]["case_sources"]))
            if args.scifact_example:
                answer = replay_example(index, packet["node"])
    except (OSError, KeyError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(answer, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
