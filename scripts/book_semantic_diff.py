"""Compare the authored terminology and evidence records used to build the book."""
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
from urllib.parse import quote

import book_knowledge_graph as graph
import research_dictionary as dictionary
import research_studies as research

BOOK = "https://corbensorenson.github.io/asi-stack-book/"
REPO = "https://github.com/corbensorenson/asi-stack-book"


@dataclass(frozen=True)
class Registry:
    kind: str
    path: str
    collection: str | None
    identity: tuple[str, ...]
    fields: tuple[str, ...]


REGISTRIES = (
    Registry("concept", dictionary.TERMS, None, ("term",), ("term", "definition", "aliases", "chapter", "anchor")),
    Registry("dictionary_link", dictionary.EVIDENCE_LINKS, None, ("term", "relation", "target"),
             ("term", "relation", "target")),
    Registry("evidence_passage", graph.PASSAGES, None, ("id",),
             ("title", "aliases", "url", "question", "summary", "measurement", "limit", "disposition",
              "method", "source_section", "outside_question", "unmeasured", "record_version", "links", "locators",
              "compact_context")),
    Registry("study", str(research.RECORDS), "studies", ("id",),
             ("title", "aliases", "question", "change", "claim", "reader_anchor", "featured_run")),
    Registry("study_run", str(research.RECORDS), "runs", ("id",),
             ("study", "title", "aliases", "question", "format", "method", "result_summary", "limit",
              "outside_question", "unmeasured", "disposition", "follow_up_to", "source_commit",
              "result", "result_sha256", "protocol", "protocol_sha256")),
)
PATHS = tuple(dict.fromkeys(registry.path for registry in REGISTRIES))


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)
    if result.returncode:
        raise ValueError(result.stderr.decode().strip() or "Git could not read the comparison revision")
    return result.stdout


def resolve(root, ref):
    return git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()


def git_reader(root, revision):
    available = set(git(root, "ls-tree", "-r", "--name-only", revision, "--", *PATHS).decode().splitlines())

    def read(path):
        if path in available:
            return git(root, "show", f"{revision}:{path}")
        return None

    return read


def worktree_read(root, path):
    source = root / path
    return source.read_bytes() if source.is_file() else None


def destination(registry, row, identity):
    if registry.kind in {"concept", "dictionary_link"}:
        term = identity if registry.kind == "concept" else row["term"]
        term = term.removeprefix("concept:")
        return dictionary.PAGE + "#term-" + term
    if registry.kind == "evidence_passage":
        return row["url"]
    study = row["id"] if registry.kind == "study" else row["study"]
    fragment = "#current-decision" if registry.kind == "study" else "#run-" + row["id"]
    return "products/evidence-registry/" + research.study_page(study) + fragment


def snapshot(read, revision):
    documents = {}
    for path in PATHS:
        raw = read(path)
        documents[path] = json.loads(raw) if raw is not None else None
    records = {}
    for registry in REGISTRIES:
        document = documents[registry.path]
        if document is None:
            continue
        rows = document[registry.collection] if registry.collection else document
        for index, row in enumerate(rows):
            segments = [row[field] for field in registry.identity]
            if registry.kind == "concept":
                segments = [dictionary.term_id(segments[0])]
            key = registry.kind + ":" + ":".join(segments)
            if key in records:
                raise ValueError("Repeated semantic review identity " + key)
            identity = key.partition(":")[2]
            values = {field: row[field] for field in registry.fields if field in row}
            # Order is presentation-only for these sets. Preserve source words and every member.
            for name in ("aliases", "links"):
                if name in values:
                    values[name] = sorted(values[name], key=lambda value: json.dumps(value, sort_keys=True))
            pointer = ("/" + registry.collection if registry.collection else "") + "/" + str(index)
            source = dict(path=registry.path, pointer=pointer)
            if revision != "worktree":
                source["url"] = f"{REPO}/blob/{revision}/{quote(registry.path, safe='/')}"
            records[key] = dict(fields=values, source=source, public_url=BOOK + destination(registry, row, identity))
    return records, [path for path, document in documents.items() if document is None]


def compare(base_revision, base_read, current_revision, current_read):
    before, absent_before = snapshot(base_read, base_revision)
    after, absent_after = snapshot(current_read, current_revision)
    changes = []
    for identity in sorted(before.keys() | after.keys()):
        old = before.get(identity)
        new = after.get(identity)
        previous = old["fields"] if old is not None else {}
        current = new["fields"] if new is not None else {}
        fields = {field: dict(before=previous.get(field), after=current.get(field)) for field in
                  sorted(previous.keys() | current.keys()) if previous.get(field) != current.get(field)}
        if fields or old is None or new is None:
            changes.append(dict(id=identity, change="added" if old is None else "removed" if new is None else "changed",
                                fields=fields, sources={side: record["source"] for side, record in
                                                       (("before", old), ("after", new)) if record is not None},
                                public_url=new["public_url"] if new is not None else None))
    return dict(schema_version="asi-stack.semantic-review.v1", base_revision=base_revision,
                current_revision=current_revision, missing_registries=dict(before=absent_before, after=absent_after),
                changes=changes)


def latest_report(root, revision, read):
    latest = git(root, "log", "--first-parent", "-1", "--format=%H", revision, "--", *PATHS).decode().strip()
    base = resolve(root, latest + "^")
    return compare(base, git_reader(root, base), revision, read)


def value_text(value):
    if value is None:
        return "∅"
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)


def markdown(report):
    lines = ["# Semantic changes", "", f'Compare `{report["base_revision"]}` with `{report["current_revision"]}`.',
             f'{len(report["changes"])} authored record changes. Inspect before promoting a change in meaning.']
    for side, paths in report["missing_registries"].items():
        if paths:
            lines.append(f'Missing registries ({side}) — {", ".join(paths)}')
    for row in report["changes"]:
        lines.extend(("", f'## {row["id"]} ({row["change"]})', ""))
        for field, values in row["fields"].items():
            lines.append(f'- **{field}** — {value_text(values["before"])} → {value_text(values["after"])}')
        for side, source in row["sources"].items():
            lines.append(f'- {side.title()} source — `{source["path"]}{source["pointer"]}`'
                         + (f' [Git revision]({source["url"]})' if "url" in source else ""))
        if row["public_url"]:
            lines.append(f'- [Public destination]({row["public_url"]})')
    return "\n".join(lines)
