"""Publish small, revision-bound entry points and exports of rendered book sections."""
from html.parser import HTMLParser
from hashlib import sha256
import json
import re
import textwrap
import unicodedata
from pathlib import PurePosixPath
from urllib.parse import quote, unquote, urljoin, urlsplit

from research_case_rows import transport_observations
from research_dictionary import DIRECTORY, CHAPTER_INDEX_DIRECTORY, volume_type
from research_studies import (
    DORY_CITATION_USE, DORY_OBSERVATIONS, DORY_POLICY, DORY_POLICY_EXPORT,
    DORY_STUDY, FRESH_OBSERVATION_FORMATS, dory_policy_observations,
)
import release_trace_tool
import scifact_certification

BOOK = "https://corbensorenson.github.io/asi-stack-book/"
RAW_REPO = "https://raw.githubusercontent.com/corbensorenson/asi-stack-book/"
VOID = set("area base br col embed hr img input link meta param source track wbr".split())
SKIP = {"script", "style", "nav", "button", "svg", "iframe", "noscript", "template"}
HEADINGS = {"h2", "h3", "h4", "h5", "h6"}
BLOCKS = {"p", "li", "dt", "dd", "tr", "pre", "figcaption", "caption"} | HEADINGS
SCIFACT_LOOKUP = "agent/topics/scifact.json"
STUDY_PROOF_LOOKUP = "agent/topics/studies-and-proofs.json"
PROOF_LOOKUP = "agent/topics/proofs.json"
ATLAS_LOOKUP = "agent/topics/atlas.json"
RECEIVER_LOOKUP = "agent/topics/receiver.json"
COST_LOOKUP = "agent/topics/cost-accounting.json"
COST_RECORDS = {"study_run:sygus-external-transfer", "evidence_passage:selected_route_has_minimum_modeled_cost"}
PROJECT_FINDINGS = "products/project_findings.json"
PROJECT_MINING = "agent/project-mining.json"
PROJECT_MINING_SCOPE = "agent/project-mining/no-fit.json"
RELEASE_SHARING_RECORD = "evidence_passage:release-sharing-comparison"
ATLAS_RECORDS = {"evidence_passage:atlas-corrected-decision", "evidence_passage:atlas-original-proceed-decision",
                 "evidence_passage:atlas-headroom-methods"}
RECEIVER_PAGE = "products/evidence-registry/study-crossed-receiver.html"
MEASUREMENT_DIRECTORY = "agent/measurements/"
COMPACT_READ_BYTES = 5500
TOPIC_READING = {
    "lookup": "Read the complete list once and keep the exact section URLs for your questions.",
    "evidence": "Cite the matching export or the cited source passages it contains. Follow a full section only for a missing detail.",
}
PROOF_READING = {
    "lookup": "Read this complete list once and keep the section URLs. A batched search can also match names or application terms in the aliases.",
    "evidence": "Read each matched export for the exact Lean statement, pinned source, and cited application context.",
}
SCIFACT_STUDY_PAGES = {
    "products/evidence-registry/study-scientific-citation.html",
    "products/evidence-registry/study-citation-retrieval.html",
}
SCIFACT_CHAPTER_RECORDS = {"evidence_passage:scifact-scoring-ceiling"}
CHAPTER_DIRECTORY = "agent/chapters.json"
PASSAGE_EDITIONS = "passage-editions.json"
EDITION_PAIRS = "products/reading_passages.json"
READING = {
    "answer": "Use the compact text and evidence. Cite url directly and stop when the requested facts and scope are covered.",
    "full_page": "Open the canonical page for a missing case or section that has no compact export.",
    "replay": "Use the replay kit on the canonical study page when reproducing the run. Ordinary citations use the compact evidence.",
}


def passage_reading(url):
    reading = dict(READING)
    if url == BOOK + scifact_certification.STUDY_PATH + "#" + scifact_certification.ANCHOR:
        reading["answer"] = "Use these counts, limits and prespecified follow-up gates. Cite url. Open the full study for a missing detail."
    if url == BOOK + DORY_POLICY:
        reading["answer"] = (
            "Cite compact_citation directly for the depth rule, worked screen and measured numbers. "
            "For HTML citations, use citation_roles.selection for the rule and citation_roles.observations for the numbers. "
            "You can cite either location from this export without opening the chapter or study page."
        )
    if url == BOOK + DORY_OBSERVATIONS:
        reading["answer"] = DORY_CITATION_USE
        reading["selection_section_url"] = BOOK + DORY_POLICY_EXPORT
    return reading


def artifact_anchor(anchor):
    """Keep human-readable filenames where the anchor is safe in an artifact."""
    if re.fullmatch(r"[A-Za-z0-9._-]{1,180}", anchor) and anchor not in {".", ".."}:
        return anchor
    return "~" + sha256(anchor.encode("utf-8")).hexdigest()


class PassageParser(HTMLParser):
    def __init__(self, targets=(), *, include_subsections=True):
        super().__init__()
        self.targets = set(targets)
        self.stack = []
        self.records = {}
        self.exact = {}
        self.footnotes = {}
        self.ancestors = {}
        self.tables = []
        self.main = False
        self.include_subsections = include_subsections

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "main":
            self.main = True
        if not self.main:
            return
        blocked = (
            (self.stack and self.stack[-1]["blocked"]) or tag in SKIP
            or "data-agent-verification" in attrs or "data-diagram-source" in attrs
        )
        identity = attrs.get("id")
        frame = {"tag": tag, "id": identity, "blocked": blocked, "parts": [], "links": [],
                 "cells": [], "rows": [], "targets": [],
                 "case_listing": tag == "details" and "data-study-cases" in attrs}
        if identity and (tag == "section" or tag in HEADINGS or
                         tag == "div" and identity.startswith("check-")):
            self.ancestors[identity] = [f["id"] for f in self.stack if f["tag"] == "section" and f["id"]]
        if tag not in VOID:
            self.stack.append(frame)
        if blocked:
            return
        if identity in self.targets:
            if tag in BLOCKS or tag in {"article", "section", "div", "table", "details", "dl", "ol", "ul"}:
                frame["targets"].append(identity)
            else:
                owner = next((part for part in reversed(self.stack) if part["tag"] in BLOCKS), frame)
                owner["targets"].append(identity)
        if tag == "a" and attrs.get("href") and "anchorjs-link" not in attrs.get("class", ""):
            for parent in reversed(self.stack):
                if parent["case_listing"]:
                    break
                parent["links"].append(attrs["href"])
                if not self.include_subsections and parent["tag"] == "section":
                    break
        if tag in BLOCKS or tag == "br":
            self.handle_data("\n")
        if tag == "img" and attrs.get("alt"):
            self.handle_data(attrs["alt"])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_data(self, data):
        if self.stack and not self.stack[-1]["blocked"]:
            self.stack[-1]["parts"].append(data)

    def handle_endtag(self, tag):
        if tag in VOID or not self.main:
            return
        for index in range(len(self.stack)-1, -1, -1):
            if self.stack[index]["tag"] == tag:
                break
        else:
            return
        frame = self.stack[index]
        del self.stack[index:]
        if frame["blocked"]:
            return
        text = "".join(frame["parts"])
        if tag in {"td", "th"}:
            cell = " ".join(text.split())
            row = next((part for part in reversed(self.stack) if part["tag"] == "tr"), None)
            if row is not None:
                row["cells"].append({"text": cell, "header": tag == "th"})
            text = (" | " if row and len(row["cells"]) > 1 else "") + cell
        if tag == "tr":
            if table := next((part for part in reversed(self.stack) if part["tag"] == "table"), None):
                if frame["cells"]:
                    table["rows"].append(frame["cells"])
                if frame["targets"]:
                    headers = [row for row in table["rows"][:-1] if all(cell["header"] for cell in row)]
                    frame["rows"] = headers + [frame["cells"]]
        if tag == "table" and frame["rows"]:
            listing = next((i for i in range(len(self.stack)-1, -1, -1) if self.stack[i]["case_listing"]), -1)
            owners = self.stack[listing+1:]
            sections = [part["id"] for part in owners if part["tag"] == "section" and part["id"]]
            section_ids = set(sections if self.include_subsections else sections[-1:])
            section_ids.update(target for part in owners for target in part["targets"])
            if listing == -1 and "" in self.targets:
                section_ids.add("")
            self.tables.append((section_ids, frame["rows"]))
        if frame["id"]:
            item = (text, frame["links"])
            if tag == "section" or tag in HEADINGS or tag == "div" and frame["id"].startswith("check-"):
                self.records[frame["id"]] = item
            if tag == "li" and frame["id"].startswith("fn"):
                self.footnotes[frame["id"]] = item
        if self.stack and not frame["case_listing"] and (self.include_subsections or tag != "section"):
            self.stack[-1]["parts"].append(text)
            if tag in BLOCKS:
                self.stack[-1]["parts"].append("\n")
        if tag == "main":
            self.main = False
            if "" in self.targets:
                frame["targets"].append("")
        for identity in frame["targets"]:
            tables = [rows for owners, rows in self.tables if identity in owners]
            if frame["rows"]:
                tables.append(frame["rows"])
            self.exact[identity] = text, frame["links"], tables


def passage_links(url, links):
    resolved = {urljoin(url, link) for link in links}
    return sorted(link for link in resolved if urlsplit(link).scheme in {"http", "https"}
                  and not urlsplit(link).path.endswith(".zip"))


def chapter_record_identity(volume, headings):
    if volume["scope"] not in {"technical", "reader"}:
        return []
    kind = "Reader Unit" if volume["scope"] == "reader" else "Chapter"
    number = re.match(r"(\d+)\.", next(iter(headings.values())))
    return [f"{kind} {number[1]}"] if number else []


def section_file(volume_id, anchor, *, compact=False):
    directory = "compact" if compact else "sections"
    return f"agent/{directory}/{volume_id}/{artifact_anchor(anchor)}.json"


# Aliases identify a particular passage, never an independently supported finding.
SECTION_ALIASES = {
    ("chapters/open-research-agenda-and-bibliography-plan.html", "last-shift-kit"):
        ["op-7", "last shift kit", *(f"LS-{i:02}" for i in range(1, 35))],
    ("chapters/open-research-agenda-and-bibliography-plan.html", "last-shift"):
        ["last shift without the best model", "desk.zip", "editable desk", "learner.json"],
    ("reader/chapters/unit-26-integrated-reference-architecture-project-theseus-and-the-living-research-method.html",
     "last-shift"): ["last shift without the best model"],
    ("chapters/procedural-memory-and-cognitive-loop-closure.html", "booking-key"): ["booking join", "acquisition.zip"],
    ("chapters/procedural-memory-and-cognitive-loop-closure.html", "booking-practice"):
        ["practice.zip", "booking renaming challenge"],
    ("chapters/integrated-reference-architecture.html", "withdrawal-drill"):
        ["How many people restored service in the withdrawal drill?",
         "Does mixed review improve human recovery in real offices?"],
    ("chapters/executable-specifications-and-lean-proof-envelope.html", "common-response"):
        ["commonResponse", "Dispatch.commonResponse", "Promise.lean"],
    ("training/guide.html", "course-map"): ["train a model"],
    ("inference/speculative-generation.html", "draft-trace"): ["speculative decoding"],
}


def route_key(text):
    return " ".join(re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+", unicodedata.normalize("NFKC", text).casefold()))


def normalized_heading(text):
    return route_key(re.sub(r"^(?:[A-Z]|\d+)(?:\.\d+)+\.?\s+", "", text))


def section_identity(volume, anchor):
    return f"{volume['scope']}:{volume['id']}#{anchor}"


def validate_volumes(volumes):
    ids, paths = set(), set()
    for volume in volumes:
        key, path = volume["id"], volume["path"]
        if (not re.fullmatch(r"[a-z0-9_-]+", key) or key in ids or path in paths or
                (volume["scope"], volume["kind"]) != volume_type(path)):
            raise ValueError("Duplicate or mismatched volume " + key)
        ids.add(key)
        paths.add(path)
        anchors = [item[0] for item in volume["headings"]]
        if not anchors or len(set(anchors)) != len(anchors) or any(not a.strip() for a in anchors):
            raise ValueError("Missing or ambiguous anchor in " + key)


def describe_section(volume, position, text):
    headings = volume["headings"]
    anchor, heading = headings[position]
    aliases = list(SECTION_ALIASES.get((volume["path"], anchor), []))
    if position == 0 and volume["kind"] in {"chapter", "lesson", "guide", "reference"}:
        aliases.append(volume["title"])
        for label in chapter_record_identity(volume, dict(headings)):
            aliases.extend((label, label+" "+volume["title"]))
    kind = "proof_exercise" if "Promise.lean" in aliases else volume["kind"]
    if volume["id"] == "appendix-implementation-horizons" and anchor.startswith("check-"):
        kind = "exercise"
    return dict(id=section_identity(volume, anchor), scope=volume["scope"], volume=volume["id"],
                kind=kind, anchor=anchor, normalized_heading=normalized_heading(heading),
                aliases=aliases, words=len(text.split()), synopsis=textwrap.shorten(" ".join(text.split()), width=180, placeholder="…"),
                neighbors={side: section_identity(volume, headings[index][0])
                           for side, index in (("previous", position-1), ("next", position+1))
                           if 0 <= index < len(headings)})

# An archive proves what can be recounted at this revision. The publication
# can be newer, and the change to a policy question can be narrower.
LAB = "experiments/intelligence_development/"
BOOKING = "technical:procedural-memory-and-cognitive-loop-closure#booking-key"
WITHDRAWAL = "technical:integrated-reference-architecture#withdrawal-drill"
EARLIER = "technical:integrated-reference-architecture#withdrawal-shared-ranking"
SHIFT = "technical:open-research-agenda-and-bibliography-plan#last-shift-kit"
LAB_ROUTES = {SHIFT: "last_shift", BOOKING: "acquisition", WITHDRAWAL: "oversight_v2", EARLIER: "oversight",
              "evidence_passage:withdrawal-uniform": "oversight_v2",
              "evidence_passage:withdrawal-shared-ranking": "oversight"}
LAB_REVISIONS = {
    "last_shift": ("e0a1659e96b1adbafd2071b4b1ec288774f4a070",
                   "4213f4954071a652df8add346c61a1ebf8c66fe391a44fc002bed0b084cd7bdd"),
    "acquisition": ("3750bc5fe8c261e8846d0ce2307261aa287a437f",
                    "3b9cff4e5d6006f0b4ca3ec9884d0af206d83f5e16721b5b5f01a73c3567fd42"),
    "oversight": ("fdf2271dc4577cc3ffe24bca5a6f5b57c28cbeb4",
                  "ac229097e888a26ce864d6e4ce9107b828a2021b0fe61dfb88c242c4739589e8"),
    "oversight_v2": ("73fb50fd7a51585e189a5ee56dc3da5b5a812496",
                     "9b39266ed5c855b283355630ec77b9045c2a90e439909598f51591231faa7d8d"),
}


def lab_decisions(site, read, commit, snapshot_id):
    from io import BytesIO
    from zipfile import ZipFile

    for key, name in [(BOOKING, "acquisition"), (WITHDRAWAL, "oversight_v2"), (EARLIER, "oversight"),
                      (SHIFT, "last_shift")]:
        revision, digest = LAB_REVISIONS[name]
        directory = "experiments/last_shift/" if name == "last_shift" else LAB
        path = directory + name + ".zip"
        raw = read(path)
        if sha256(raw).hexdigest() != digest or (site / path).read_bytes() != raw:
            raise ValueError("Missing or altered replay " + path)
        manifest = read(directory + name + ".sha256")
        members = {line.split()[1]: line.split()[0] for line in manifest.decode().splitlines()}
        with ZipFile(BytesIO(raw)) as archive:
            if (sorted(archive.namelist()) != sorted([*members, "SHA256SUMS"])
                    or archive.read("SHA256SUMS") != manifest
                    or any(sha256(archive.read(file)).hexdigest() != value for file, value in members.items())):
                raise ValueError("Replay manifest mismatch " + path)
        owner, anchor = key.removeprefix("technical:").split("#")
        command = "check_" + name + ".py"
        replay = dict(mode="offline_recount", path=path, sha256=digest, bytes=len(raw),
                      members={**members, "SHA256SUMS": sha256(manifest).hexdigest()},
                      runtime="Python 3.12, standard library", working_directory="extracted archive root",
                      argv=["python3", "-ISB", command], requires_explicit_execution=True,
                      excludes=["retraining", "fresh model calls", "observed human performance"])
        result = dict(source_commit=commit, snapshot_id=snapshot_id, evidence_revision=revision,
                      id=key, url=BOOK + f"chapters/{owner}.html#{anchor}", replay=replay)
        if name == "last_shift":
            replay.update(mode="illustrative_exercise",
                          argv=["python3", "-ISB", "run.py", "--case", "LS-07"],
                          expected=["op-7 accepted", "Confirmed 1 of 1", "Pickup unobserved"],
                          recounts="Replay the invented lost reply and verify receipt separately from pickup.")
            result.update(
                evidence_type="inspectable practice with a simulated successor",
                decision="Read op-7 under current status permission before considering a retry.",
                alternative="Use the indexed receiver and the same observations without another record.",
                assumptions="One seat, one operation identity and a current independent dispatch source.",
                observation=dict(eligible=1, confirmed=1, effects=1, pickup=None),
                reversal="Withhold the independent observation. The conflict stays open.",
                limit="This case supplies no human retention or deployment estimate.",
                unknown="Whether another team can recover after sustained reliance on a model.")
        elif name == "acquisition":
            result.update(
                evidence_type="archived replies and authored booking cases",
                decision="Use the supplied train and day key when it is known.",
                alternative="When the key is unknown, try the three two-field joins on the same eight examples.",
                assumptions="The schema and permitted joins are fixed. A platform may change.",
                observation=dict(bookings=48, patterns=8, supplied=48, pairs=48, expanded=48,
                                 four_routine_oracle=44, fixed=36, after_removal=36),
                reversal="Requalify on a changed schema or matching rule.",
                limit="Tied scores do not identify the operation used or demonstrate a new comparison operator.",
                unknown="Reliability with new service patterns and longer generation budgets.")
            replay.update(recounts="Regrade saved replies and fixed joins against the authored cases.",
                          expected=["pairs correct 48", "learned correct 48", "removed correct 36"])
        else:
            old = name == "oversight"
            if not old:
                result["outside_scope"] = {
                    "how many people restored service in the withdrawal drill": "missing_observation",
                    "does mixed review improve human recovery in real offices": "unresolved_scientific_question"}
            result.update(
                evidence_type="original simulation" if old else "retrospective simulation on the same streams",
                decision="Keep lottery when recovery must match lottery at both loss prices.",
                alternative="Use mixed review for immediate loss alone.",
                assumptions="Feedback, practice loss and erosion. " +
                            ("Reuse the first ranking." if old else "Draw uniformly among the last seven."),
                observation=dict(histories=96, drills=384, mixed=181 if old else 168, lottery=219, targeted=134),
                reversal="Reconsider targeting with fixed skill, stable sources and no redistribution.",
                limit="Repeated drills share histories. These are simulated recoveries.",
                unknown="Whether people would retain the ability to restore a real service.",
                correction_scope="Equal chance in the last slot only. The guarded choice did not change.")
            result["superseded_by" if old else "predecessor"] = (
                "evidence_passage:withdrawal-uniform" if old else "evidence_passage:withdrawal-shared-ranking")
            replay.update(recounts="Recompute 36 settings from paired histories and four drills per history.",
                          expected=["13824 drills", "mixed 181"] if old else ["13824 drills", "'mixed': 168"])
        yield f"agent/decisions/{name}.json", result


NOTICES = {
    "notice-lab": "Recover current body and locale from conflicting drafts.",
    "notice-budget": "Change the first check within a paid batch.",
    "notice-skill": "Learn an inspection order and remove its cue.",
    "notice-tests": "Replay deliveries under an altered approval.",
}
PRACTICE = {
    **{"appendix:appendix-research-experiment-templates#"+name:
       (name, "experiments/last_shift/desk.zip", "notice_game.py", task)
       for name,task in NOTICES.items()},
    "technical:open-research-agenda-and-bibliography-plan#last-shift":
        ("desk", "experiments/last_shift/desk.zip", "practice_desk.py",
         "Read desk.md and choose a next action. Then change learner.json using learning.md."),
    "technical:procedural-memory-and-cognitive-loop-closure#booking-practice":
        ("booking", LAB+"practice.zip", "booking_probe.py", "Rename a train without changing the rule."),
    "technical:human-intent-as-a-formal-input#before-a-request":
        ("intake", LAB+"practice.zip", "intake_probe.py", "Relabel identifiers and count corrections."),
    "technical:learning-theory-generalization-and-scaling-science#unseen-journeys":
        ("rail", LAB+"practice.zip", "rail_probe.py", "Compare the supplied railway partitions."),
    "technical:governed-model-training-distributed-optimization-and-scaling#transfer-curriculum":
        ("transfer", LAB+"transfer.zip", "check_transfer.py", "Recount the supplied field mappings."),
    "training:training-experimental-training-science#recipe-cross":
        ("course", "experiments/course_lab/course-lab-v1.zip", "check.py", "Verify the course records."),
}


def practice_descriptors(site, read, commit, snapshot_id, volumes):
    from io import BytesIO
    from zipfile import ZipFile
    by_id = {v["id"]: v for v in volumes}
    for key, (name, path, entry, task) in PRACTICE.items():
        volume, anchor = key.split(":", 1)[1].split("#")
        owner = by_id[volume]
        if anchor not in dict(owner["headings"]) or section_identity(owner, anchor) != key:
            raise ValueError("Missing exercise passage "+key)
        raw = read(path)
        if (site/path).read_bytes() != raw:
            raise ValueError("Exercise download differs from source "+path)
        digest = sha256(raw).hexdigest()
        with ZipFile(BytesIO(raw)) as archive:
            receipt = (archive.read("SHA256SUMS") if name == "desk" or name in NOTICES
                       else read(path.removesuffix(".zip")+".sha256"))
            members = {p: sha256(archive.read(p)).hexdigest() for p in archive.namelist()}
            if len(members) != len(archive.namelist()):
                raise ValueError("Duplicate archive member")
            if name == "course":
                if receipt.decode().split() != [digest, "course-lab-v1.zip"]:
                    raise ValueError("Course receipt changed")
            else:
                expected = {line.split()[1]: line.split()[0] for line in receipt.decode().splitlines()}
                if members != {**expected, "SHA256SUMS": sha256(receipt).hexdigest()}:
                    raise ValueError("Practice member mismatch")
        folder = "course-lab-v1" if name == "course" else "."
        if str(PurePosixPath(folder)/entry) not in members:
            raise ValueError("Missing practice command")
        args = ["starter.json"] if name == "desk" else []
        if name == "desk" or name in NOTICES:
            for member in set(members)-{"SHA256SUMS"}:
                if members[member] != sha256(read("experiments/last_shift/"+member)).hexdigest():
                    raise ValueError("Desk archive is stale")
        replay = dict(mode="development_exercise", path=path, bytes=len(raw), sha256=digest,
                      members=members, runtime="Python 3.12", working_directory=folder,
                      argv=["python3", "-ISB", entry, *args], requires_explicit_execution=True)
        yield f"agent/practice/{name}.json", dict(id=key, url=BOOK+owner["path"]+"#"+anchor,
              source_commit=commit, snapshot_id=snapshot_id, task=task, replay=replay,
              limit="Public practice. No independent measurement or field claim.",
              **(dict(alternative="Newest first, same paid pair", role="service operator",
                      assumptions="Five ordered requests, twenty units, two publisher checks per pair.",
                      unknown="Compare the first inspection and kiosk balance in 122 and 132.",
                      equivalent="Appendix N, notice-budget, browser or paper. Predict before checking.",
                      allowed=["choose paid revision", "hold"], version="notice/1") if name in NOTICES else {}))


SECTION_LOOKUP = "agent/routes/{shard}.json"


# Search descriptions give a reader a destination, never support for an outcome.
SUBJECTS = {
    "parameter-history": "qwen deepseek gemma model architecture layer attention memory cache parameter weight",
    "booking-key": "booking join key learn learned model train number shortcut",
    "booking-practice": "rename renaming renumber train shortcuts booking counterexample",
    "withdrawal-drill": "restore service assistant withdrawal recovery drill practice",
    "common-response": "common response theorem assumptions assume premises proof indistinguishable",
    "last-shift-kit": "lost reply booking acknowledgement receipt reservation retry resend lookup",
    "recipe-cross": "training improvement attribution credit deserves recipe",
    "unseen-journeys": "railway rail trips journeys unfamiliar composition generalization split task testing",
    "transfer-curriculum": "teach learn new field mapping transfer curriculum",
    "selector-menu": "selector router missing candidate rescue covered output selection ceiling",
    "before-a-request": "people count intake missing never file request invisible queue",
    "one-ticket-clock": "repeated calls deadline metric latency clock ticket",
    "editor-test": "editor solver improve better change search transfer",
    "review-test": "review work missing labels disappear queue adjudication",
    "scale-test": "adding another specialist worth cost expense scale solver",
    "five-paths": "beginner start choose task learning path",
    "two-desks": "two desks promise same seat booking shared capacity",
}
WORD_LOOKUP = "agent/words/{shard}.json"


def word_shards(volumes, commit, snapshot_id):
    """Index the section vocabulary separately, keeping exact reads small."""
    from collections import defaultdict
    from implementation_readings import EXERCISES
    terms = defaultdict(dict)
    for v in volumes:
        for pos, (anchor, title) in enumerate(v["headings"]):
            section = describe_section(v, pos, "")
            additions = SUBJECTS.get(anchor, "")
            if section["kind"] == "exercise":
                additions = EXERCISES[anchor.removeprefix("check-")].question
            terms_here = route_key(" ".join([title, *section["aliases"], additions, anchor])).split()
            for token in set(terms_here):
                if len(token) >= 3:
                    terms[token][section["id"]] = terms_here.index(token)
    shards = {f"{n:02x}": {} for n in range(256)}
    for token, matches in sorted(terms.items()):
        if len(matches) <= 80:
            shard = sha256(token.encode()).hexdigest()[:2]
            shards[shard][token] = matches
    for shard, words in shards.items():
        yield WORD_LOOKUP.format(shard=shard), dict(source_commit=commit, snapshot_id=snapshot_id, words=words)


def route_shards(volumes, lookup, source_commit, snapshot_id):
    """One short route per normalized name. Keep the rendered anchor intact."""
    shards = {f"{n:02x}": {} for n in range(256)}

    def add(name, route, reason):
        key = route_key(name)
        if not key:
            return
        shard = sha256(key.encode("utf-8")).hexdigest()[:2]
        rows = shards[shard].setdefault(key, {})
        if route["id"] == "technical:replaceable-cognitive-substrates-beyond-transformer-monoculture#parameter-history":
            route = dict(route, companion=dict(version="architecture/1", url=BOOK+"architecture/index.html",
                         profiles="architecture/layers.json", sources="architecture/sources.json",
                         offline="architecture/compare.py", requires_explicit_execution=True,
                         limit="Estimates only. No throughput or capability measurement."))
        if route["id"] in LAB_ROUTES:
            route = dict(route, decision_path="agent/decisions/" + LAB_ROUTES[route["id"]] + ".json")
        if route["id"] in PRACTICE:
            route = dict(route, practice_path="agent/practice/"+PRACTICE[route["id"]][0]+".json")
        rows.setdefault(route["id"], dict(route, matched_by=reason))

    validate_volumes(volumes)
    for volume in volumes:
        for position, (anchor, heading) in enumerate(volume["headings"]):
            section = describe_section(volume, position, "")
            route = dict(id=section["id"], title=heading, kind=section["kind"], scope=volume["scope"],
                         file=section_file(volume["id"], anchor))
            add(section["id"], route, "exact_id")
            add(anchor, route, "exact_anchor")
            add(heading, route, "exact_heading")
            if section["normalized_heading"] != route_key(heading):
                add(section["normalized_heading"], route, "exact_heading")
            for alias in section["aliases"]:
                add(alias, route, "alias")
    for row in lookup:
        if "id" not in row:
            raise ValueError("Missing curated identity")
        route = dict(row, scope="evidence", kind=row["id"].split(":", 1)[0])
        add(row["id"], route, "exact_id")
        add(row["title"], route, "exact_heading")
        if row.get("question"):
            add(row["question"], route, "exact_heading")
        for alias in row.get("aliases", []):
            add(alias, route, "alias")
    for shard, keys in shards.items():
        yield SECTION_LOOKUP.format(shard=shard), dict(
            source_commit=source_commit, snapshot_id=snapshot_id,
            routes={key: list(entries.values()) for key, entries in keys.items()})


def exercise_packet(passage, anchor, volumes, pairing):
    """Resolve a single rendered Appendix K exercise without executing its instructions."""
    from implementation_readings import EXERCISES
    owner = anchor.removeprefix("check-")
    task = EXERCISES[owner]
    text = passage["text"]
    commands = re.findall(r"python3 scripts/validate_[a-z0-9_]+\.py", text)
    expected = ["python3 scripts/" + unit.split(":")[0].removesuffix(".py") + ".py"
                for unit in (task.unit_id, task.companion_id) if unit]
    if commands != expected or any(route_key(value) not in route_key(text)
                                    for value in (task.question, task.scope, task.follow_up)):
        raise ValueError(f"Changed rendered exercise for {owner}")
    technical = volumes[owner]
    reader = volumes[pairing[owner]]
    return dict(exercise_id="appendix:appendix-implementation-horizons#"+anchor,
                technical_id=section_identity(technical, "minimum-viable-implementation"),
                reader_entry_id=section_identity(reader, reader["headings"][0][0]),
                case_id=task.unit_id, companion_id=task.companion_id,
                evidence_kind="registered check" if commands else "pencil exercise",
                question=task.question, commands=commands, reveal=task.scope,
                next_test=task.follow_up, source_commit=passage["source_commit"],
                url=passage["url"], return_url=BOOK+technical["path"]+"#minimum-viable-implementation",
                limit="Practice instructions. A related passage supplies no independent replication.")


def section_exports(site, files, commit):
    directory = site / "agent"
    subject = json.loads(files.text(site / "terminology/subject-index.json"))
    entries = []
    chapter_directory = []
    routes = {}
    validate_volumes(subject["volumes"])
    volumes = {v["id"]: v for v in subject["volumes"]}
    pairing = {r["chapter_id"]: r["unit_id"] for r in
               json.loads(files.text(site / "reader/route-map.json"))["routes"]}
    if subject["source_commit"] != commit:
        raise ValueError("Subject index differs from the export revision")
    for volume in subject["volumes"]:
        path = volume["path"]
        parser = PassageParser()
        html = files.text(site / path)
        parser.feed(html)
        sections = []
        headings = dict(volume["headings"])
        children = {}
        for anchor in headings:
            if anchor not in parser.ancestors or anchor not in parser.records:
                raise ValueError(f"Missing rendered section {path}#{anchor}")
            ancestors = [part for part in parser.ancestors[anchor] if part in headings and part != anchor]
            if ancestors:
                children.setdefault(ancestors[-1], []).append(anchor)
        if children:
            local = PassageParser(include_subsections=False)
            local.feed(html)
        chapter_index = []
        chapter_url = BOOK + path
        for position, (anchor, heading) in enumerate(volume["headings"]):
            page_url = chapter_url + "#" + anchor
            route = section_file(volume["id"], anchor)
            if "/" in anchor or "\\" in anchor or anchor in {".", ".."}:
                raise ValueError("Invalid agent passage anchor: " + anchor)
            heading_path = [headings[part] for part in parser.ancestors[anchor] if part in headings and part != anchor] + [heading]
            record = dict(id=anchor, title=heading, url=page_url)
            passage = chapter_passage(parser, anchor, volume, heading_path, page_url, commit)
            if volume["id"] == "appendix-implementation-horizons" and anchor.startswith("check-"):
                passage["exercise"] = exercise_packet(passage, anchor, volumes, pairing)
            elif volume["scope"] == "technical" and anchor == "minimum-viable-implementation":
                passage["exercise_id"] = "appendix:appendix-implementation-horizons#check-" + volume["id"]
            record["section"] = describe_section(volume, position, passage["text"])
            files.write(site / route, serialize(passage))
            sections.append(dict(anchor=anchor, heading=heading, file=route))
            routes[path, anchor] = route
            if anchor in children:
                compact_route = section_file(volume["id"], anchor, compact=True)
                compact = chapter_passage(local, anchor, volume, heading_path, page_url, commit)
                compact["subsections"] = [dict(title=headings[child], section_url=BOOK +
                    section_file(volume["id"], child, compact=child in children)) for child in children[anchor]]
                files.write(site / compact_route, serialize(compact))
                record["section_url"] = BOOK + compact_route
            else:
                record["section_url"] = BOOK + route
            chapter_index.append(record)
        chapter_route = f'{CHAPTER_INDEX_DIRECTORY}/{volume["id"]}.json'
        files.write(site / chapter_route, serialize(dict(source_commit=commit, title=volume["title"],
                                                       url=chapter_url, records=chapter_index)))
        chapter_directory.append(dict(id=volume["id"], title=volume["title"], url=chapter_url,
                                      aliases=chapter_record_identity(volume, headings), section_url=BOOK + chapter_route))
        entries.append(dict(id=volume["id"], title=volume["title"], path=path, sections=sections,
                            scope=volume["scope"], kind=volume["kind"]))
    missing = set(SECTION_ALIASES) - routes.keys()
    if missing:
        raise ValueError(f"Missing named routes: {sorted(missing)}")
    files.write(directory / "sections.json", serialize(dict(source_commit=commit, volumes=entries)))
    files.write(site / CHAPTER_DIRECTORY, serialize(dict(source_commit=commit, records=chapter_directory)))
    return routes


def chapter_passage(parser, anchor, volume, heading_path, url, commit):
    body, links = parser.records[anchor]
    notes = {link[1:]: parser.footnotes[link[1:]][0].strip() for link in links
             if link.startswith("#") and link[1:] in parser.footnotes}
    return dict(reading=READING, source_commit=commit, chapter=volume["title"], heading=heading_path[-1],
                url=url, heading_path=heading_path, text=re.sub(r"\n[ \t]*\n(?:[ \t]*\n)*", "\n\n", body).strip(),
                tables=[rows for owners, rows in parser.tables if anchor in owners], links=passage_links(url, links),
                footnotes=notes)


def section_target(url, *, study=False):
    """Resolve a publication URL while retaining the exact rendered fragment."""
    parts = urlsplit(url)
    path = PurePosixPath(parts.path)
    if parts.scheme or parts.netloc or path.is_absolute() or ".." in path.parts or path.suffix != ".html":
        raise ValueError("Invalid discovery destination: " + url)
    anchor = unquote(parts.fragment)
    if any(c in anchor for c in ("/", "\\")) or anchor in {".", ".."}:
        raise ValueError("Invalid discovery anchor: " + url)
    return path.as_posix(), anchor or ("current-decision" if study else "")


def attach_sections(site, files, commit, records, routes):
    """Bind primary and alternate discovery locators to rendered passages."""
    pending = {}
    evidence_paths = {}
    for row in records:
        for destination in [row, *row.get("locators", []), *row.get("compact_context", [])]:
            path, anchor = section_target(destination["url"], study=destination.get("kind") == "study")
            key = path, anchor
            if key not in routes:
                stem = PurePosixPath(path).with_suffix("")
                # Keep the root file distinct from every possible fragment name.
                route = (f"agent/passages/{stem}/anchors/{artifact_anchor(anchor)}.json"
                         if anchor else f"agent/passages/{stem}/page.json")
                routes[key] = route
                pending.setdefault(path, set()).add(anchor)
            destination["section_url"] = BOOK + quote(routes[key], safe="/")
            evidence_paths.setdefault(row["id"], site / routes[key])
    for path, anchors in pending.items():
        parser = PassageParser(anchors)
        parser.feed(files.text(site / path))
        for anchor in sorted(anchors):
            if anchor not in parser.exact:
                raise ValueError(f"Discovery passage is missing from main content: {path}#{anchor}")
            text, links, tables = parser.exact[anchor]
            url = BOOK + path + ("#" + quote(anchor, safe=".:_-") if anchor else "")
            notes = {link[1:]: parser.footnotes[link[1:]][0].strip() for link in links
                     if link.startswith("#") and link[1:] in parser.footnotes}
            value = dict(reading=READING, source_commit=commit, url=url, text=re.sub(r"\n\s*\n", "\n\n", text).strip(), tables=tables,
                         links=passage_links(url, links),
                         footnotes=notes)
            if not value["text"]:
                raise ValueError("Empty discovery passage: " + url)
            files.write(site / routes[path, anchor], serialize(value))
    return evidence_paths


# The full advice appears in lookup, discovery and the graph. Avoid
# duplicating that record in the bounded passage with the run directory.
EVIDENCE_FIELDS = ("id", "kind", "title", "measurement", "summary", "disposition", "method", "limit",
                   "source_section", "outside_question", "unmeasured", "case_id", "case_sources",
                   "result_sha256", "protocol_sha256", "featured_run", "record_version", "superseded_by", "certification_failures", "comparison")


def attach_corrections(records, passages):
    """Project the authored correction in the direction a saved citation needs."""
    by_id = {row["id"]: row for row in records}
    for passage in passages:
        for link in passage["links"]:
            if link["predicate"] != "supersedes_decision":
                continue
            historical = by_id[link["target"]]
            current = by_id["evidence_passage:" + passage["id"]]
            if historical.get("superseded_by"):
                raise ValueError("Multiple governing corrections for " + historical["id"])
            if historical.get("record_version") != "superseded" or current.get("record_version") == "superseded":
                raise ValueError("Invalid correction for " + historical["id"])
            historical["superseded_by"] = dict(id=current["id"], url=BOOK + current["url"],
                                               section_url=current["section_url"])
    for row in records:
        if row.get("record_version") == "superseded" and not row.get("superseded_by"):
            raise ValueError("Superseded record has no governing correction: " + row["id"])


def selected_context(passage, section_url, locator):
    """Copy selected paragraphs and a named table from their rendered source."""
    if passage["url"] != BOOK + locator["url"]:
        raise ValueError("Context points to the wrong rendered section: " + locator["url"])
    paragraphs = passage["text"].split("\n\n")
    selected = []
    for prefix in locator["paragraphs"]:
        matches = [text for text in paragraphs if text.startswith(prefix)]
        if len(matches) != 1:
            raise ValueError(f"Cannot isolate context at {locator['url']} for {prefix!r}")
        selected.append(matches[0])
    context = dict(url=passage["url"], section_url=section_url, text="\n\n".join(selected))
    if "table" in locator:
        context["table"] = [[cell["text"] for cell in row] for row in passage["tables"][locator["table"]]]
    return context


def linked_packets(records, passages):
    """Resolve explanation edges between records that have compact packets."""
    focused = {row["id"]: row for row in records if row.get("compact_context")}
    return {"evidence_passage:" + passage["id"]: [
        dict(title=focused[link["target"]]["title"], section_url=focused[link["target"]]["section_url"])
        for link in passage["links"] if link["predicate"] == "explained_by" and link["target"] in focused
    ] for passage in passages if "evidence_passage:" + passage["id"] in focused}


def focused_evidence(passage, contexts, full_section_url, related=()):
    """Lead with the reviewed excerpt and keep all of its exact source routes."""
    primary, *more = contexts
    if primary["url"] != passage["url"] or primary["section_url"] != full_section_url:
        raise ValueError("The first excerpt must use the record's primary passage")
    evidence = [{key: value for key, value in row.items() if key not in {"locators", "disposition", "method"}}
                for row in passage["evidence"]]
    reading = dict(passage["reading"], full_section_url=full_section_url)
    if related:
        reading["related_packets"] = related
    return dict(reading=reading, source_commit=passage["source_commit"], url=passage["url"],
                text=primary["text"], context=more, evidence=evidence, links=[],
                tables=[], footnotes={})


def run_sections(records):
    by_page = {}
    for row in records:
        if row["kind"] == "study_run":
            by_page.setdefault(urlsplit(row["url"]).path, []).append(
                {key: row[key] for key in ("id", "title", "question", "section_url")})
    return by_page


def transport_exports(run, commit, read):
    """Project retained counters and endpoints for compact reading."""
    run_id = run["id"].removeprefix("study_run:")
    directory = MEASUREMENT_DIRECTORY + artifact_anchor(run_id)
    raw = read(run["result"])
    if sha256(raw).hexdigest() != run["result_sha256"]:
        raise ValueError("Transport projection does not match the retained result: " + run_id)
    result = json.loads(raw)
    source = dict(source_commit=commit, evidence_revision=run["source_commit"], url=BOOK + run["url"],
                  result_sha256=run["result_sha256"],
                  recorded_result_url=RAW_REPO + f'{run["source_commit"]}/{run["result"]}',
                  protocol_url=RAW_REPO + f'{run["source_commit"]}/{run["protocol"]}')
    measurement_url = BOOK + directory + ".json"
    links = []
    exports = {}
    for observation in transport_observations(result):
        package = observation["package"]
        version = observation["version"]
        path = f"{directory}/{artifact_anchor(package + '-' + version)}.json"
        if path in exports:
            raise ValueError("Duplicate transport observation route: " + path)
        section_url = BOOK + path
        links.append(dict(package=package, version=version, section_url=section_url))
        exports[path] = dict(section_url=section_url,
                             reading="Cite section_url with the condition and arm. Values follow columns. Other-lineage URLs identify a reused response.",
                             **source, summary_url=measurement_url,
                             **observation)
    exports[directory + ".json"] = dict(
        section_url=measurement_url,
        reading="Cite this export for condition totals. Cite the package export and its condition and arm for trace URLs and counts. Read the original for missing fields or a source audit.",
        **source,
        source_pointer="/summary",
        condition_labels=dict(observed="Available live reads", primary_unavailable="Primary withheld before dispatch",
                              both_unavailable="Both reads withheld", wrong_body="Primary withheld, next package's successful body substituted"),
        request_counts="Caller and upstream requests are the same direct exchanges in caller-side fallback. In gateway fallback they count separate hops.",
        response_bytes="HTTP response headers and bodies count at each hop, including bytes transmitted twice. Reference/onboarding and adverse-control fetches are recorded separately.",
        limit=run["limit"], unmeasured=run["unmeasured"],
        rerun_scope="A rerun collects a new network observation. These numbers come from the pinned original.",
        summary=result["summary"], screen=result["screen"], observations=links)
    return measurement_url, exports


def attach_evidence(site, files, records, evidence_routes, section_routes, commit, read, analyzer):
    """Include the evidence and its provenance in the same fetch as the passage."""
    from book_knowledge_graph import declaration_cards

    declarations = {}
    for card in declaration_cards(read).values():
        lines = read(card["module_path"]).decode().splitlines()
        locator = card["reading_context"]
        target = section_routes[section_target(locator["url"])]
        context = selected_context(json.loads(files.text(site / target)), BOOK + quote(target, safe="/"), locator)
        for row in card["declarations"]:
            path = row["origin"]["path"]
            line = int(row["origin"]["locator"].removeprefix("line:"))
            # These reviewed declarations all start at column one. Bound the
            # excerpt at the first proof delimiter, before any next declaration.
            excerpt = "\n".join(lines[line-1:line+20])
            statement, separator, _ = excerpt.partition(":= by")
            if not separator or re.search(r"\n(?:theorem|lemma|def|end)\s", statement):
                raise ValueError("Cannot isolate theorem signature: " + row["name"])
            declarations[row["name"]] = dict(statement=statement.rstrip(), premises=row["premises"],
                                              conclusion=row["conclusion"],
                                              url=f"https://github.com/corbensorenson/asi-stack-book/blob/{commit}/{path}#L{line}",
                                              context=context)
            if "empirical_test" in row:
                declarations[row["name"]]["empirical_test"] = row["empirical_test"]
    by_file = {}
    by_id = {row["id"]: row for row in records}
    study_directories = run_sections(records)
    cases_by_run = {}
    for row in records:
        path = evidence_routes.get(row["id"])
        if path is None:
            continue
        packet = {field: row[field] for field in EVIDENCE_FIELDS if field in row}
        if row["kind"] == "study" and row.get("featured_run"):
            run = by_id[row["featured_run"]]
            scope = {field: run[field] for field in ("unmeasured", "outside_question") if run.get(field)}
            if scope:
                packet["featured_scope"] = dict(run=run["id"], url=BOOK + run["url"], section_url=run["section_url"], **scope)
        if row.get("source_commit"):
            packet["evidence_revision"] = row["source_commit"]
        if row.get("locators"):
            packet["locators"] = row["locators"]
        if row.get("study_run"):
            run = by_id[row["study_run"]]
            packet["study_run"] = {key: run[key] for key in ("id", "title", "method", "limit", "section_url")}
            packet["study_run"]["url"] = BOOK + run["url"]
            cases_by_run.setdefault(run["id"], []).append({key: row[key] for key in ("case_id", "title", "section_url")})
        if row.get("measurement") == "Formal declaration":
            packet["declaration"] = declarations[row["title"]]
        by_file.setdefault(path, []).append(packet)
    for path, packets in by_file.items():
        passage = json.loads(files.text(path))
        if passage["url"] == release_trace_tool.CITATION:
            passage["analyzer"] = analyzer
        run_ids = {packet["id"] for packet in packets if packet["kind"] == "study_run"}
        for packet in packets:
            related = packet.get("study_run", {}).get("id") or packet.get("featured_run")
            if related:
                run_ids.add(related)
        reading = passage_reading(passage["url"])
        if "analyzer" in passage:
            reading["historical_result_url"] = BOOK + release_trace_tool.RESULT_EXPORT
            reading["replay_url"] = urljoin(passage["url"], "release-crossover-replay.zip")
        if len(run_ids) == 1:
            run = by_id[next(iter(run_ids))]
            reading.update(
                protocol_url=RAW_REPO + f'{run["source_commit"]}/{run["protocol"]}',
                protocol_for="Open the pinned protocol for a method detail or decision rule absent from this export.",
            )
            if any(packet["id"] == run["id"] for packet in packets):
                run_id = run["id"].split(":", 1)[1]
                if run["format"] == "package_transport":
                    url, exports = transport_exports(run, commit, read)
                    reading["measurements_url"] = url
                    reading["measurements_for"] = "Cite the compact summary for totals or the package export for exact URLs, request and response counts, and control outcomes."
                    for route, data in exports.items():
                        files.write(site / route, serialize(data))
                    reading["recorded_result_for"] = "Open the original for missing fields or an explicit source audit."
                elif run["format"] == "multicaller_publication":
                    reading["decision_section_url"] = by_id[RELEASE_SHARING_RECORD]["section_url"]
                    reading["decision_section_for"] = "Use this compact section for coalescing, work totals and ideal-overlap assumptions."
                if run["format"] == "three_papers":
                    reading["decision_section_url"] = by_id[scifact_certification.RECORD]["section_url"]
                    reading["decision_section_for"] = "Use the compact diagnostics for the original outcomes and failure categories."
                reading["recorded_result_url"] = RAW_REPO + f'{run["source_commit"]}/{run["result"]}'
                reading["case_table_url"] = urljoin(BOOK + run["url"], f"cases-{run_id}.csv")
                if run["format"] in FRESH_OBSERVATION_FORMATS:
                    reading["rerun_scope"] = "Running the command collects a new network observation. The pinned result is the original observation."
                if run["id"] in cases_by_run:
                    reading["case_sections"] = cases_by_run[run["id"]]
            if any(packet.get("featured_run") == run["id"] for packet in packets):
                reading["run_url"] = run["section_url"]
        study_page = urlsplit(passage["url"]).path.removeprefix(urlsplit(BOOK).path)
        if any(packet["kind"] == "study" for packet in packets):
            directory = study_directories.get(study_page, [])
            if directory:
                reading["run_sections"] = directory
        if study_page == RECEIVER_PAGE:
            reading["run_catalog_url"] = BOOK + RECEIVER_LOOKUP
        # Put a governing correction and measured scope before long source excerpts.
        body = {"text", "links", "tables", "footnotes"}
        summary = {field: value for field, value in passage.items() if field not in body and field != "reading"}
        if summary["url"] in {BOOK + DORY_POLICY, BOOK + DORY_OBSERVATIONS}:
            summary["citation_roles"] = dict(selection=BOOK + DORY_POLICY, observations=BOOK + DORY_OBSERVATIONS)
            if summary["url"] == BOOK + DORY_POLICY:
                summary["compact_citation"] = BOOK + DORY_POLICY_EXPORT
                summary["fixed_checkpoint"] = dory_policy_observations(
                    json.loads(read((DORY_STUDY / "results.json").as_posix())))
        passage = dict(reading=reading, **summary, evidence=packets,
                       **{field: value for field, value in passage.items() if field in body})
        files.write(path, serialize(passage))


def serialize(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"


def lookup_rows(records):
    """Keep one small record per determining route for batched reading."""
    rows = []
    for row in records:
        identity = row["id"]
        if identity.startswith("evidence_passage:bibliography-") or (
                identity.endswith("-download") and row["title"].endswith("-replay.zip")):
            continue
        rows.append({key: row[key] for key in ("id", "title", "aliases", "question", "section_url",
                                               "record_version", "superseded_by", "decision") if key in row})
    return rows


def scifact_lookup_rows(records):
    """Keep the two linked research studies and their deciding chapter passages together."""
    return lookup_rows(row for row in records if row["id"] in SCIFACT_CHAPTER_RECORDS or any(
        urlsplit(destination["url"]).path in SCIFACT_STUDY_PAGES
        for destination in (row, *row.get("locators", []))))


def study_proof_lookup_rows(records):
    return lookup_rows(row for row in records if row["kind"] in {"study", "study_run", "evidence_case"}
                       or row.get("measurement") == "Formal declaration")


def proof_lookup_rows(records):
    return lookup_rows(row for row in records if row.get("measurement") == "Formal declaration")


def focused_topics(records):
    return {
        "Atlas correction": (ATLAS_LOOKUP, lookup_rows(row for row in records if row["id"] in ATLAS_RECORDS)),
        "Cost accounting": (COST_LOOKUP, lookup_rows(row for row in records if row["id"] in COST_RECORDS)),
        "Receiver": (RECEIVER_LOOKUP, lookup_rows(row for row in records if
                         row["kind"] in {"study", "study_run"} and urlsplit(row["url"]).path == RECEIVER_PAGE)),
    }


def project_mining(findings, records, commit, snapshot_id, analyzer):
    """Bind curated application guidance to the current deciding evidence."""
    common = dict(source_commit=commit, snapshot_id=snapshot_id)
    menu, packets = [], {}
    fields = ("job", "title", "fits", "skip_if", "baseline", "first_test")
    for finding in findings:
        identity = finding["id"]
        if not isinstance(identity, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identity):
            raise ValueError(f"Invalid project finding ID: {identity}")
        route = f"agent/findings/{identity}.json"
        refs = finding["evidence"]
        if (route in packets or set(finding) != {*fields, "id", "evidence"}
                or any(not isinstance(finding[key], str) or not finding[key].strip() for key in fields)
                or not isinstance(refs, list) or not refs or any(not isinstance(ref, str) for ref in refs)
                or len(refs) != len(set(refs))):
            raise ValueError(f"Invalid or duplicate project finding: {identity}")
        evidence = []
        for ref in refs:
            row = records.get(ref, {})
            if (row.get("record_version") == "superseded" or row.get("superseded_by")
                    or not all(row.get(key) for key in ("summary", "limit", "measurement", "section_url", "url"))):
                raise ValueError(f"Project finding {identity} needs current, scoped evidence: {ref}")
            citation = dict(id=ref, title=row["title"], measurement=row["measurement"], result=row["summary"],
                            scope=row["limit"], url=BOOK + row["url"], section_url=row["section_url"])
            if row.get("source_commit"):
                citation["evidence_revision"] = row["source_commit"]
            citation.update({key: row[key] for key in ("unmeasured", "outside_question", "certification_failures") if row.get(key)})
            evidence.append(citation)
        entry = dict(id=identity, **{key: finding[key] for key in fields[:3]}, section_url=BOOK + route)
        menu.append(entry)
        packets[route] = dict(**common, **entry, **{key: finding[key] for key in fields[3:]}, evidence=evidence)
        analysis_policy = next((row for row in evidence if row["url"] == release_trace_tool.CITATION), None)
        if analysis_policy:
            packets[route]["analyzer"] = analyzer
    if not menu:
        raise ValueError("Project mining requires a nonempty set of findings")
    scope_url = BOOK + PROJECT_MINING_SCOPE
    packets[PROJECT_MINING] = dict(
        schema_version="asi-stack.project-mining.v1", **common,
        purpose="Find what to test by job, constraint or failure mode.",
        no_fit_url=scope_url,
        reading=[
            "If project evidence decides it, cite it and stop. Otherwise name what could change the decision.",
            "Read up to three matching findings. Apply skip_if. For no fit, cite no_fit_url and name the next test.",
            "Cite evidence.url for the result, scope and baseline. Open a section only for a missing detail.",
        ], records=menu)
    packets[PROJECT_MINING_SCOPE] = dict(
        schema_version="asi-stack.project-mining-scope.v1", **common, url=scope_url,
        title="Project mining coverage and no-fit handoff", catalog_url=BOOK + PROJECT_MINING,
        scope="This revision's project-mining shortlist covers the jobs below through selected findings and their cited evidence. A no-fit decision applies to the material checked for a particular brief.",
        covered_jobs=list(dict.fromkeys(item["job"] for item in menu)), finding_count=len(menu),
        citation={
            "outside_coverage": "Cite this exact scope URL and its revision. Name the requested decision and which checked coverage fails to reach it. Bound the conclusion to the material checked.",
            "near_fit": "Cite the closest finding's exact evidence URL and name the missing prerequisite, evidence scope or constraint that blocks adoption. Cite this record for the shortlist coverage when relevant.",
        },
        follow_up={
            "local_check": "Match the comparison to the disputed claim. Vary its named factor against the current or strongest feasible baseline, holding other relevant conditions fixed. Name the outcome and the decision rule. If the factor cannot be varied, ask for a primary record that separates it under comparable conditions. Label the check as proposed.",
            "primary_source": "If a local check needs missing expertise, evidence or permission, name the appropriate primary specification, lab, maintainer or dataset and the exact question it should answer.",
            "missing_constraint": "If one missing detail determines fit, ask for that detail and say which next step depends on it.",
        },
        report="Give the bounded no-fit decision and citation, then one feasible next step. Leave the shortlist empty when the evidence supports that choice.")
    for route, packet in packets.items():
        if len(serialize(packet).encode()) > COMPACT_READ_BYTES:
            raise ValueError(f"Project mining route exceeds compact reading budget: {route}")
    return packets


def link_editions(site, files, commit, read, routes):
    pairs = json.loads(read(EDITION_PAIRS))
    seen = set()
    for pair in pairs:
        if set(pair) != {"reader", "technical"} or not pair["reader"].startswith("reader/"):
            raise ValueError("Invalid paired edition passages")
        for side, peer in (("reader", "technical"), ("technical", "reader")):
            current, alternate = pair[side], pair[peer]
            if current in seen:
                raise ValueError("Repeated edition passage: " + current)
            seen.add(current)
            path, anchor = section_target(current)
            peer_path, peer_anchor = section_target(alternate)
            route = routes[path, anchor]
            packet = json.loads(files.text(site / route))
            packet["alternate_edition"] = dict(url=BOOK + alternate,
                                                section_url=BOOK + routes[peer_path, peer_anchor])
            files.write(site / route, serialize(packet))
    files.write(site / PASSAGE_EDITIONS, serialize(dict(source_commit=commit, pairs=pairs)))


def investigations(data):
    """Small discovery vocabulary. Facts here are projections of the checked profiles."""
    index = {r["id"]:r for r in data["models"]}
    a,b = (index["google/gemma-"+suffix] for suffix in ("3-12b-pt","4-12B-it"))
    branch = [dict(id=r["id"],global_key=[r["global_kv_override"] or r["kv_heads"],
                       r["global_dim_override"] or r["head_dim"]],
                   source=r["config"] or r["evidence"]["inheritance"]["locator"]) for r in (a,b)]
    return dict(checkpoints=list(index),branches=branch,
                disagreement=dict(id="ByteDance/Ouro-2.6B",card_layers=24,
                                  config_layers=index["ByteDance/Ouro-2.6B"]["blocks"],
                                  report=index["ByteDance/Ouro-2.6B"]["references"][0]),
                reader="reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#parameter-history-reader",
                lessons={
        "parameter-history": ["architecture parameter weight attention depth layer head expert sparse cache context recurrence block prefill decode footprint",
                              "Compare access and stored weights", "same schedule", "Change eviction. Inspect retained arrays.", "No measured speed or intelligence threshold"],
        "notice-budget": ["notice bulletin customer draft inspect revision kiosk translation verification check hold refusal available missed release browser",
                          NOTICES["notice-budget"], "newest first", "Trace which request runs out of checks", "Fictional service"],
        "notice-skill": ["training acquisition purchase publisher correction approval signoff stale observation label feedback cost learner",
                         NOTICES["notice-skill"], "free cue", "Buy a different rank and replay at equal cost", "Constructed worlds only"],
        "editor-test": ["edit lift transfer walking station railway threshold diagnostic patch arithmetic solver elevator",
                        "Choose a threshold after a paid diagnostic", "target arithmetic", "Count retained and lost trips", "Synthetic transfers"],
        "last-shift-kit": ["rider receiver lost retry reservation booking transaction duplicate receipt request",
                           "Recover an uncertain effect", "retry immediately", "Count duplicate effects", "No field trial"],
        "withdrawal-drill": ["recovery service restore fallback outage withdrawal missing status source",
                            "Remove a source", "ordinary fallback", "Inspect unclosed obligations", "Simulated only"],
        "five-paths": ["offline editable code exercise phone paper download start lesson browser",
                       "Choose a starting mode", "paper", "Predict and change one input", "Practice only"]})


def publish(site, files, commit, read):
    from book_knowledge_graph import PASSAGES

    routes = section_exports(site, files, commit)
    graph = site / DIRECTORY
    manifest = json.loads((graph / "manifest.json").read_bytes())
    catalog = json.loads((graph / manifest["evidence_catalog"]).read_bytes())
    if catalog["snapshot_id"] != manifest["snapshot_id"] or catalog["source_commit"] != commit:
        raise ValueError("Agent index differs from the graph revision")
    # Keep discovery distinct from exact case lookup and the downloadable bulk graph.
    fields = ("id", "kind", "title", "aliases", "question", "measurement", "url", "locators", "record_version",
              "compact_context", "decision")
    records = []
    source_by_id = {}
    for row in catalog["records"]:
        if row.get("measurement") == "Case identifier":
            continue
        record = {key: row[key] for key in fields if key in row}
        if row.get("measurement") == "Formal declaration":
            record.update(premises=row["limit"], conclusion=row["summary"],
                          title=row["title"].replace("_", " "))
        elif row.get("record_version") or (row.get("disposition") and row.get("locators")):
            record.update(summary=row.get("summary"), disposition=row.get("disposition"), limit=row.get("limit"))
        if row.get("measurement") == "Worked sensitivity calculation":
            record.update(disposition=row["disposition"], limit=row["limit"])
        records.append(record)
        source_by_id[row["id"]] = row
    primary = attach_sections(site, files, commit, records, routes)
    for record in records:
        if record.get("compact_context"):
            kind, _, identity = record["id"].partition(":")
            record["section_url"] = f"{BOOK}agent/compact/evidence/{kind}/{artifact_anchor(identity)}.json"
    authored_passages = json.loads(read(PASSAGES))
    attach_corrections(records, authored_passages)
    related_packets = linked_packets(records, authored_passages)
    # Alternate locators carry their own canonical URL and text. Add the
    # evidence only to each record's deciding passage.
    enriched = [dict(source_by_id[record["id"]], **{field: record[field] for field in
                     ("locators", "section_url", "superseded_by") if field in record}) for record in records]
    _, analyzer = release_trace_tool.artifact(lambda path: read(path.as_posix()), commit)
    attach_evidence(site, files, enriched, primary, routes, commit, read, analyzer)
    link_editions(site, files, commit, read, routes)
    for record in records:
        if not record.get("compact_context"):
            continue
        contexts = [selected_context(json.loads(files.text(site / unquote(locator["section_url"].removeprefix(BOOK)))),
                                     locator["section_url"], locator) for locator in record["compact_context"]]
        original = json.loads(files.text(primary[record["id"]]))
        packet = focused_evidence(original, contexts, contexts[0]["section_url"], related_packets[record["id"]])
        files.write(site / unquote(record["section_url"].removeprefix(BOOK)), serialize(packet))
    files.write(site / "agent/discovery.json", serialize(dict(source_commit=commit, snapshot_id=manifest["snapshot_id"], records=records)))
    files.write(site / "agent/lookup.json", serialize(dict(source_commit=commit, snapshot_id=manifest["snapshot_id"],
                                                         reading=READING, records=lookup_rows(records))))
    files.write(site / SCIFACT_LOOKUP, serialize(dict(source_commit=commit, snapshot_id=manifest["snapshot_id"],
                                                        reading=READING, records=scifact_lookup_rows(records))))
    files.write(site / STUDY_PROOF_LOOKUP, serialize(dict(source_commit=commit, snapshot_id=manifest["snapshot_id"],
                                                           reading=READING, records=study_proof_lookup_rows(records))))
    files.write(site / PROOF_LOOKUP, serialize(dict(source_commit=commit, snapshot_id=manifest["snapshot_id"],
                                                     reading=PROOF_READING, records=proof_lookup_rows(records))))
    topics = {"Proofs": PROOF_LOOKUP, "SciFact": SCIFACT_LOOKUP, "Studies and proofs": STUDY_PROOF_LOOKUP}
    for name, (path, rows) in focused_topics(records).items():
        topics[name] = path
        files.write(site / path, serialize(dict(source_commit=commit, snapshot_id=manifest["snapshot_id"],
                                               reading=TOPIC_READING, records=rows)))
    for path, packet in project_mining(json.loads(read(PROJECT_FINDINGS)),
                                      {row["id"]: row for row in enriched}, commit, manifest["snapshot_id"], analyzer).items():
        files.write(site / path, serialize(packet))
    subject = json.loads(files.text(site / "terminology/subject-index.json"))
    for path, decision in lab_decisions(site, read, commit, manifest["snapshot_id"]):
        files.write(site / path, serialize(decision))
    for path, packet in practice_descriptors(site, read, commit, manifest["snapshot_id"], subject["volumes"]):
        files.write(site / path, serialize(packet))
    for path, packet in word_shards(subject["volumes"], commit, manifest["snapshot_id"]):
        files.write(site / path, serialize(packet))
    for path, packet in route_shards(subject["volumes"], lookup_rows(records), commit, manifest["snapshot_id"]):
        files.write(site / path, serialize(packet))
    index = dict(schema_version="asi-stack.agent-index.v1", book_url=BOOK, source_commit=commit,
                 investigations=investigations(json.loads(read("assets/architecture/layers.json"))),
                 word_lookup=WORD_LOOKUP,
                 route_lookup=dict(version=1, template=SECTION_LOOKUP, prefix_length=2),
                 snapshot_id=manifest["snapshot_id"], project_mining=PROJECT_MINING, passage_editions=PASSAGE_EDITIONS,
                 lookup=dict(algorithm="sha256", encoding="UTF-8",
                 prefix_length=manifest["shard_prefix_length"], template=DIRECTORY+manifest["shard_template"]),
                 evidence_lookup=dict(catalog="agent/lookup.json", match="id, title, aliases, or question",
                                      topics=topics,
                                      read="Open section_url for the passage, evidence scope, and citation. Cite its url."),
                 evidence_discovery="agent/discovery.json", terms=DIRECTORY+"dictionary.json",
                 reading=READING, chapter_directory=CHAPTER_DIRECTORY, chapter_index_template=CHAPTER_INDEX_DIRECTORY + "/{volume_id}.json",
                 section_index="agent/sections.json", section_template="agent/sections/{volume_id}/{anchor}.json",
                 proof_declarations="products/evidence-registry/proof-declarations.html",
                 graph_manifest=DIRECTORY+"manifest.json",
                 citation_history="products/evidence-registry/citation-history.html",
                 semantic_review="products/evidence-registry/semantic-review.json",
                 reader_skill="products/evidence-registry/SKILL.md",
                 cli="products/evidence-registry/read_book.py",
                 example="agent/scifact-claim-7.md")
    files.write(site / "agent-index.json", serialize(index))
    chapters = [v for v in subject["volumes"] if v["scope"] == "technical" and v["kind"] == "chapter"]
    canonical = [c["id"] for part in json.loads(read("book_structure.json"))["parts"] for c in part["chapters"]]
    chapters.sort(key=lambda v: canonical.index(v["id"]))
    if [v["id"] for v in chapters] != canonical:
        raise ValueError("incomplete technical index")
    chapter_list = "\n".join(
        f"{i}. [{v['title']}]({CHAPTER_INDEX_DIRECTORY}/{v['id']}.json) · {len(v['headings'])} sections"
        for i, v in enumerate(chapters, 1))
    from research_studies import short_table
    decisions = json.loads(files.text(site / "products/evidence-registry/research-studies.json"))
    if decisions["source_commit"] != commit:
        raise ValueError("study edition drift")
    table = "\n".join(short_table(decisions["studies"], "products/evidence-registry"))
    files.write(site / "llms.txt", f"""# The ASI Stack

Corben Sorenson’s book for people and agents building and checking AI systems. ASI means hypothetical capability far beyond human experts across many kinds of cognitive work. Edition {commit}.

[Ask a question or quote a phrase](explore/search/). For programmatic access use [search and passage](explore/agents/#try-tools). Cite the returned revision, section heading, URL and evidence limit. For a result include its file digest. [Download the comparisons](products/evidence-registry/results.csv).

Five findings to investigate

1. A confidence check before erasing beat a tuned constant on three synthetic history lengths.
2. Asking for names and values reversed Qwen’s ranking of two memory prompts on 25 logs.
3. A simple vote beat the learned clock on repeating sequences.
4. Twenty audits beat two hundred extra logs at one percent coverage in a simulation.
5. Plain text led the index on 64 plan choices. Finding a page and using it correctly are separate tests.

[Start with the evidence and next tests](explore/research/).

- Observed. Scoped Git tied the decisions for a known repair and saved 14 receipts.
- Proposal. Test whether a pending note helps the next owner.
- Withdrawn. The [P4 comparison](products/evidence-registry/claim-citations.html#governed-usefulness.held-out-local-policy-effect) used the answer key to choose releases. Its nine releases cannot show a policy gain.
- [Retry after silence](reader/quickstart.html#retry-table). Check the destination, permission and late arrivals.

{table}

In 64 local plan choices, plain text scored 39, chapter index 35, checklist 33 and no reference 29. Ten index choices were unsafe. [Costs and uncertainty](https://github.com/corbensorenson/asi-stack-book/tree/main/experiments/decision_studies#e3-result--plain-search-led-in-this-test).

[Download the decisions, costs, limits and run histories](products/evidence-registry/research-studies.json). Human time remains unpriced. A rule check establishes conformance to its assumptions. Use a separate observation to judge delivery.

- [Mine this for your project](agent/project-mining.json). Cite a finding's linked evidence and open compact sections for missing detail. If nothing fits, use the [citable coverage and follow-up](agent/project-mining/no-fit.json).
- [Compare release observers on your trace]({release_trace_tool.POLICY_EXPORT}). This compact policy includes the analyzer, its exact citation, and the separate scheduler and commit ledger requirements. [Download the analyzer]({release_trace_tool.TOOL_PATH}) to apply the policy. Trace-only placement stays unresolved.
- [Check the SciFact certification diagnostics]({scifact_certification.EXPORT}) for the one-versus-three-paper decision, the reason counts, and the gates for a paired follow-up.
- [Choose a Dory serving depth]({DORY_POLICY_EXPORT}). Cite this export directly for its rule, worked lookup screen and measured numbers.
- [Agent index](agent-index.json) provides the revision, lookup rules, and routes below.
- [Read the Atlas catalog](agent/topics/atlas.json) for Table 5, budget guidance, and the historical E16 decision. Use its methods packet for the inference unit, bootstrap estimator, and the oracle's scope.
- [Find SyGuS work counters and the selector theorem](agent/topics/cost-accounting.json). Open the exact export for each question. Cite the selector export's pinned `declaration.url` for the theorem.
- [Read the receiver runs](agent/topics/receiver.json). Open the entire list once and keep the exact run links. Use the transport run's `measurements_url` for condition totals and exact package observations. Cite the package export's `section_url` with its condition and arm when it answers the question.
- Find a named section across chapters, Reader units, courses and practical appendices using `route_lookup` in the agent index. A lesson gives a reading destination. Check the separate evidence record before reporting a result.
- [Look up several evidence topics in one read](agent/lookup.json). Keep the returned section URLs and open those passages together.
- [Find Lean declarations in one pass](agent/topics/proofs.json). Keep the matching section links. Each proof export includes the exact statement, pinned source line, and a cited passage on applying the result.
- [Find studies, cases, and Lean declarations](agent/topics/studies-and-proofs.json) in a smaller catalog. A run export gives the pinned protocol, original result, and exact case links.
- [Look up SciFact studies and cases](agent/topics/scifact.json) when every clue concerns scientific citation. Use the same section links.
- Cite each compact export's `url` directly once the evidence answers the question. Use `superseded_by.section_url` for the governing decision and the historical export for a historical question. Check `unmeasured` and `outside_question` before using a result for a broader claim. Open a pinned protocol for missing method details, a full page for material outside the exports, and a replay kit to reproduce a run.
- [Discover evidence](agent/discovery.json) by title, alias, or question. Open a result’s `section_url` to read and cite its exact passage. Use the stable ID for graph relationships or case provenance.
- [Look up an AI term](products/evidence-registry/knowledge-graph/dictionary.json) by headword or alias.
- [Find a chapter or Reader unit](agent/chapters.json), then open its section index and a matching section export. Follow a listed subsection when you need its details. The [complete section list](agent/sections.json) is available for bulk use.
- [Replay SciFact claim 7](agent/scifact-claim-7.md) from the observation and result pointers.
- [Reader instructions](products/evidence-registry/SKILL.md) explain how to cite scope and trace a correction.

## Chapters in reading order

Each index gives section sizes and links. Fetch only the passages you need.

{chapter_list}
""")
    files.write(site / "agent/scifact-claim-7.md", """# Replay SciFact claim 7

Use the identifier `evidence_case:three-paper-selection--7` with the [agent index](../agent-index.json). The book's shard rule is SHA-256 over the UTF-8 record ID. Use the first two lowercase hex characters in the shard template. Select the ID from `records` and match the shard and index snapshot IDs.

Download [read_book.py](../products/evidence-registry/read_book.py), then run `python3 read_book.py --scifact-example` with Python 3.10 or later. It verifies the pinned file digests, resolves the two published JSON Pointers, reproduces the first-paper and three-paper decisions from the retained model readings, and checks each against the reported result.

Both policies held this claim. The first used two readings and 157 input tokens on paper 10511066. The wider selector used six readings and 615 input tokens, then selected paper 25847842. A held claim supplies no justified verdict. Cite the case, the book and evidence revisions, and the scope of the paired study.

[Published case](../products/evidence-registry/study-citation-retrieval.html#run-three-paper-selection--case-7)
""")
