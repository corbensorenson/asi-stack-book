"""Compare the authored terminology and evidence records used to build the book."""
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import zlib
from urllib.parse import quote

from repository_custody import offline_git_environment
import book_knowledge_graph as graph
import research_dictionary as dictionary
import research_bibliographies as bibliography_tools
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
              "result", "result_sha256", "protocol", "protocol_sha256", "inputs", "command",
              "input_blobs", "replay_review")),
)
PATHS = tuple(dict.fromkeys(registry.path for registry in REGISTRIES))


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False,
                            env=offline_git_environment(), timeout=30)
    if result.returncode:
        raise ValueError(result.stderr.decode().strip() or "Git could not read the comparison revision")
    return result.stdout


def resolve(root, ref):
    return git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()


def git_reader(root, revision, *, paths=PATHS):
    available = set(git(root, "ls-tree", "-r", "--name-only", revision, "--", *paths).decode().splitlines())

    def read(path):
        if path in available:
            return git(root, "show", f"{revision}:{path}")
        return None

    return read


def worktree_read(root, path):
    source = root / path
    if path.startswith("chapters/") and (source.is_symlink() or source.parent.is_symlink()):
        raise ValueError(f"Expected a regular chapter at {path}")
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
            for name in ("aliases", "links", "inputs"):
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
    return dict(schema_version="asi-stack.semantic-review.v1", base_revision=base_revision,
                current_revision=current_revision, missing_registries=dict(before=absent_before, after=absent_after),
                changes=_changes(before, after))


def _changes(before, after):
    changes = []
    for identity in sorted(before.keys() | after.keys()):
        old = before.get(identity)
        new = after.get(identity)
        previous = old["fields"] if old is not None else {}
        current = new["fields"] if new is not None else {}
        fields = {}
        for field in changed_fields(previous, current):
            values = dict(before=previous.get(field), after=current.get(field))
            if values["before"] is None and values["after"] is None:
                values["present"] = "before" if field in previous else "after"
            fields[field] = values
        if fields or old is None or new is None:
            changes.append(dict(id=identity, change="added" if old is None else "removed" if new is None else "changed",
                                fields=fields, sources={side: record["source"] for side, record in
                                                       (("before", old), ("after", new)) if record is not None},
                                public_url=new["public_url"] if new is not None else None))
    return changes


CHAPTER_PATHS = ("book_structure.json", "sources/bibliographic_metadata.json")


def _chapter_snapshot(read, revision, owner):
    """Read public indexes only. A locator in the book is data, never a file to open."""
    manifest, bibliography = CHAPTER_PATHS
    if not owner.strip():
        raise ValueError("Specify a chapter ID from book_structure.json")
    raw = read(manifest)
    if raw is None:
        raise ValueError(f"Missing {manifest} at {revision}")
    parts = json.loads(raw)["parts"]
    matches = [(f"/parts/{i}/chapters/{j}", row) for i, part in enumerate(parts)
               for j, row in enumerate(part["chapters"]) if row["id"] == owner]
    if len(matches) > 1:
        raise ValueError(f"Duplicate chapter {owner} at {revision}")
    metadata = read(bibliography)
    missing = [bibliography] if metadata is None else []
    if not matches:
        return {}, None, missing

    pointer, chapter = matches[0]
    ids = chapter["source_ids"]
    if (not isinstance(ids, list) or any(not isinstance(key, str) or not key for key in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError(f"Invalid or duplicate source IDs for {owner} at {revision}")
    mappings = chapter.get("claim_source_mappings", [])
    if not isinstance(mappings, list):
        raise ValueError(f"Invalid mappings for {owner} at {revision}")
    records = {}

    def add(key, path, location, fields):
        if key in records:
            raise ValueError(f"Duplicate {key} for {owner} at {revision}")
        source = dict(path=path, pointer=location)
        if revision != "worktree":
            source["url"] = f"{REPO}/blob/{revision}/{path}"
        records[key] = dict(fields=fields, source=source, public_url=None)

    # The source rows have stable IDs and are compared separately below.
    add("chapter:" + owner, manifest, pointer,
        {k: v for k, v in chapter.items() if k not in {"id", "source_ids", "claim_source_mappings"}})
    for index, identity in enumerate(ids):
        add("assignment:" + identity, manifest, f"{pointer}/source_ids/{index}", {})
    for index, row in enumerate(mappings):
        fields = dict(row)
        identity = fields.pop("source_id")
        if identity not in ids:
            raise ValueError(f"Unassigned mapping {identity} for {owner} at {revision}")
        if "passage_refs" in fields:
            if not isinstance(fields["passage_refs"], list):
                raise ValueError(f"Invalid passage references for {identity} at {revision}")
            fields["passage_refs"] = sorted(fields["passage_refs"])
        add("mapping:" + identity, manifest, f"{pointer}/claim_source_mappings/{index}", fields)
    if metadata is not None:
        for index, row in enumerate(json.loads(metadata)):
            if row["id"] in ids:
                add("citation:" + row["id"], bibliography, f"/{index}",
                    {key: value for key, value in row.items() if key != "id"})
    return records, dict(title=chapter["title"], assigned=len(ids), mapped=len(mappings),
                         unmapped=sorted(set(ids) - {row["source_id"] for row in mappings})), missing


SOURCE_PATHS = (*CHAPTER_PATHS, graph.INVENTORY)
SOURCE_NOTICES = ("broken-link", "relocation", "revision", "correction", "retraction", "supersession")


def _source_snapshot(read, revision, identity):
    """Join one public source to its actual assignments, never paths in a record."""
    manifest, bibliography, inventory = SOURCE_PATHS
    records, dependencies, missing = {}, {}, []
    inputs = {"inventory": {}, "citation": {}}
    for name, path, fields in (
        ("inventory", inventory, ("title", "priority", "source_type", "published", "updated",
                                  "doi", "arxiv_id", "venue", "url", "edition_url",
                                  "citation_label", "passage_review_limits", "source_crosswalk_review_state")),
        ("citation", bibliography, ("title", "authors", "date", "venue", "doi", "metadata_url", "version_used")),
    ):
        raw = read(path)
        if raw is None:
            missing.append(path)
            continue
        for index, row in enumerate(json.loads(raw)):
            if row["id"] in inputs[name]:
                raise ValueError(f"Duplicate source {row['id']} in {path} at {revision}")
            inputs[name][row["id"]] = row
            if row["id"] != identity:
                continue
            if name == "inventory" and row["priority"] != "external_literature":
                raise ValueError("Use --chapter for author and local materials")
            source = dict(path=path, pointer=f"/{index}")
            if revision != "worktree":
                source["url"] = f"{REPO}/blob/{revision}/{path}"
            values = {k: row[k] for k in fields if k in row}
            records[name] = dict(fields=values, source=source, public_url=None)

    # Follow an edition, identifier or catalog address one step. Byline
    # coincidences alone must never send a correction to another paper.
    pairs = bibliography_tools.source_matches(inputs["inventory"], inputs["citation"])
    related = {other: dict(matches=sorted(signals), chapters={})
               for other, signals in sorted(pairs.get(identity, {}).items())
               if set(signals) - {"byline"}}
    raw = read(manifest)
    if raw is None:
        raise ValueError(f"Missing {manifest} at {revision}")
    for i, part in enumerate(json.loads(raw)["parts"]):
        for j, chapter in enumerate(part["chapters"]):
            owner = chapter["id"]
            prefix = f"/parts/{i}/chapters/{j}"
            matches = [(k, m) for k, m in enumerate(chapter.get("claim_source_mappings", []))
                       if m["source_id"] == identity]
            ids = chapter["source_ids"]
            for other, data in related.items():
                if other in ids:
                    data["chapters"][owner] = f"{prefix}/source_ids/{ids.index(other)}"
            if identity not in ids and not matches:
                continue
            if ids.count(identity) != 1 or len(matches) > 1 or owner in dependencies:
                raise ValueError(f"Ambiguous assignment or mapping for {identity} in {owner} at {revision}")
            item = dict(chapter_file=chapter["file"], assignment=f"{prefix}/source_ids/{ids.index(identity)}",
                        mapping=None, passage_refs=[], mapped_support=None, limits=None)
            if matches:
                index, mapping = matches[0]
                item.update(mapping=f"{prefix}/claim_source_mappings/{index}",
                            passage_refs=mapping.get("passage_refs", []),
                            mapped_support=mapping.get("mapped_support"), limits=mapping.get("limits"))
            dependencies[owner] = item
    return records, dependencies, missing, related


def compare_source(base_revision, base_read, current_revision, current_read, identity, notice=None):
    if not identity.strip() or notice not in (None, *SOURCE_NOTICES):
        raise ValueError("Specify an external source ID and a recognized notice")
    old, previous, left, earlier_links = _source_snapshot(base_read, base_revision, identity)
    new, current, right, current_links = _source_snapshot(current_read, current_revision, identity)
    if "inventory" not in old and "inventory" not in new:
        raise ValueError(f"No external inventory record for {identity} in either revision")
    editions = {label: {key: value["fields"] for key, value in rows.items()}
                for label, rows in (("before", old), ("after", new))}
    for path, key in ((graph.INVENTORY, "inventory"), (CHAPTER_PATHS[1], "citation")):
        if path in left or path in right:
            old.pop(key, None)
            new.pop(key, None)
    changes = _changes(old, new)
    # An access report alone says nothing about the original finding. A changed
    # edition, missing input or unresolved difference needs a passage check.
    fields = {field for change in changes for field in change["fields"]}
    if (left or right or any(c["change"] != "changed" for c in changes)
            or fields - {"updated", "url", "metadata_url"}
            or notice in ("revision", "correction", "retraction", "supersession")):
        action = "review_passage"
    elif notice or fields & {"url", "metadata_url"}:
        action = "verify_access_and_identity"
    elif fields:
        action = "catalog_date_only"
    else:
        action = "no_source_change_detected"
    return dict(schema_version="asi-stack.source-review.v1", source_id=identity,
                base_revision=base_revision, current_revision=current_revision,
                missing_registries=dict(before=left, after=right), reported_notice=notice,
                suggested_action=action, editions=editions, changes=changes,
                dependencies=dict(before=previous, after=current),
                related_sources=dict(before=earlier_links, after=current_links))


def source_review_lines(report):
    actions = {
        "review_passage": "Check the affected passages and suspend reliance on disputed findings pending review.",
        "verify_access_and_identity": "Check access and edition identity first. A broken link cannot refute a result. Check the passage if the edition differs or cannot be identified.",
        "catalog_date_only": "Only the catalog date changed. This gives no new evidence about the source.",
        "no_source_change_detected": "No source change detected in the compared fields. Revisions elsewhere remain possible.",
    }
    lines = [actions[report["suggested_action"]]]
    if report["reported_notice"]:
        lines.append(f'User-reported event `{report["reported_notice"]}` awaits verification.')
    lines.extend(["No remote checks or changes to support. These assignments identify passages to inspect.",
                  "Use the chapter comparison for wording changes."])
    for key, label in (("after", "Current assignments"), ("before", "Earlier assignments")):
        rows = report["dependencies"][key]
        edition = report["editions"][key]
        source = edition.get("inventory", {})
        citation = edition.get("citation", {})
        lines.extend(("", f"## {label} ({len(rows)})", ""))
        for field, value in (("Inventory publication", source.get("published")),
                             ("Inventory route", source.get("url")),
                             ("Edition route", source.get("edition_url")),
                             ("Bibliography date", citation.get("date")),
                             ("Version used", citation.get("version_used"))):
            if value:
                lines.append(f"- {field} — `{value}`")
        lines.append("")
        for owner, row in sorted(rows.items()):
            pointer = row["mapping"] or row["assignment"]
            lines.append(f'- `{owner}` · `book_structure.json{pointer}`')
            if row["mapped_support"]:
                lines.append(f'  - {row["mapped_support"]}')
            if row["limits"]:
                lines.append(f'  - {row["limits"]}')
            if row["passage_refs"]:
                lines.append("  - " + ", ".join(f"`{p}`" for p in row["passage_refs"]))
            else:
                lines.append("  - No passage reference recorded.")
        if links := report["related_sources"][key]:
            lines.extend(("", "### Other records to inspect", "",
                          "Check edition identity before applying a correction to another record."))
            for other, details in links.items():
                lines.append(f'- `{other}` · {", ".join(details["matches"])}')
                for owner, pointer in sorted(details["chapters"].items()):
                    lines.append(f'  - `{owner}` · `book_structure.json{pointer}`')
    return lines


def compare_chapter(base_revision, base_read, current_revision, current_read, owner):
    before, start, left = _chapter_snapshot(base_read, base_revision, owner)
    after, end, right = _chapter_snapshot(current_read, current_revision, owner)
    if start is None and end is None:
        raise ValueError(f"No chapter with ID {owner} in either revision")
    # A missing bibliography is missing evidence about the earlier edition.
    # Do not report every current citation as a bibliographic change.
    if left or right:
        before = {k: v for k, v in before.items() if not k.startswith("citation:")}
        after = {k: v for k, v in after.items() if not k.startswith("citation:")}

    def assignments(records):
        return {key.removeprefix("assignment:") for key in records if key.startswith("assignment:")}

    earlier, later = assignments(before), assignments(after)
    return dict(schema_version="asi-stack.chapter-review.v1", chapter_id=owner,
                added_sources=sorted(later - earlier), removed_sources=sorted(earlier - later),
                base_revision=base_revision, current_revision=current_revision,
                before=start, after=end, missing_registries=dict(before=left, after=right),
                changes=_changes(before, after))


def chapter_path(owner):
    # Resolve only a canonical chapter ID supplied by the contributor. A file
    # name or passage link in an old manifest never selects a worktree file.
    if not re.fullmatch(r"[a-z][a-z0-9-]*", owner):
        raise ValueError("Specify the chapter ID without a path or file extension")
    return f"chapters/{owner}.qmd"


def chapter_text(base_read, current_read, owner):
    """Describe line ranges without inferring meaning from identical word counts."""
    path = chapter_path(owner)
    before, after = base_read(path), current_read(path)
    result = dict(path=path, before_sha256=sha256(before).hexdigest() if before is not None else None,
                  after_sha256=sha256(after).hexdigest() if after is not None else None, spans=[])
    if before is None and after is None:
        result["status"] = "missing"
    elif before is None or after is None:
        result["status"] = "added" if before is None else "removed"
    elif before == after:
        result["status"] = "identical"
    else:
        result["status"] = "whitespace" if before.split() == after.split() else "edited"
        old, new = before.splitlines(keepends=True), after.splitlines(keepends=True)
        for tag, a, b, c, d in SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if tag != "equal":
                result["spans"].append(dict(before=[a + 1, b] if a < b else None,
                                            after=[c + 1, d] if c < d else None))
    return result


def owner_index(read, revision):
    raw = read(CHAPTER_PATHS[0])
    if raw is None:
        raise ValueError(f"Missing {CHAPTER_PATHS[0]} at {revision}")
    owners = {}
    manifest = json.loads(raw)
    for part in manifest["parts"]:
        for row in part["chapters"]:
            owner = row["id"]
            if owner in owners:
                raise ValueError(f"Duplicate chapter {owner} at {revision}")
            owners[owner] = {**row, "part_id": part.get("id")}
    return owners, sha256(raw).hexdigest(), sha256(graph.json_bytes(manifest)).hexdigest()


def changed_fields(old, new):
    # JSON null and an absent value have different meanings. So can false and 0.
    return [name for name in sorted(old.keys() | new.keys())
            if name not in old or name not in new or graph.json_bytes(old[name]) != graph.json_bytes(new[name])]


def compare_owners(base_revision, base_read, current_revision, current_read):
    before, old_hash, old_data = owner_index(base_read, base_revision)
    after, new_hash, new_data = owner_index(current_read, current_revision)
    changed = {}
    for owner in sorted(before.keys() & after.keys()):
        fields = changed_fields(before[owner], after[owner])
        if fields:
            changed[owner] = fields
    # Report changes in relative order independently of insertions.
    earlier = [key for key in before if key in after]
    later = [key for key in after if key in before]
    return dict(schema_version="asi-stack.owner-review.v1", base_revision=base_revision,
                current_revision=current_revision, before_sha256=old_hash, after_sha256=new_hash,
                same_manifest_data=old_data == new_data, added=sorted(after.keys() - before.keys()),
                removed=sorted(before.keys() - after.keys()), changed=changed,
                reordered=[key for i, key in enumerate(later) if earlier[i] != key])


def owner_markdown(report):
    lines = ["# Chapter ownership review", "",
             f"Comparing `{report['base_revision']}` with `{report['current_revision']}`.", ""]
    for side in ("before", "after"):
        lines.append(f"- {side.title()} manifest SHA-256 · `{report[side + '_sha256']}`")
    lines.append("")
    if report["same_manifest_data"]:
        lines.append("The parsed manifest matches, including list order. File formatting and object key order may differ.")
    else:
        lines.append("Manifest data changed. The lists below cover chapters. Review part and book metadata separately.")
    lines.append("")
    for key in ("added", "removed", "reordered", "changed"):
        lines.append(f"## {key.title()} ({len(report[key])})")
        for owner in report[key]:
            suffix = " · " + ", ".join(report[key][owner]) if key == "changed" else ""
            lines.append(f"- `{owner}`{suffix}")
        lines.append("")
    lines.append("This list compares manifest entries and their relative order. Use `--chapter ID` "
                 "for claim, source and manuscript changes. Check the Reader routes after a move.")
    return "\n".join(lines)


def chapter_review_lines(report):
    fields = {name for row in report["changes"] if row["id"].startswith("chapter:") for name in row["fields"]}
    lines = []
    if fields & {"core_claim", "evidence_level", "claim_label", "open_evidence_gaps", "draft_maturity", "status"}:
        lines.append("Recheck the claim decision, supporting evidence and any open objection.")
    if any(not row["id"].startswith("chapter:") for row in report["changes"]) or "source_queue" in fields:
        lines.append("Check the source edition, assigned passages and limits before relying on a citation.")
    if fields & {"lean_module", "proof_targets", "codex_tests", "minimal_implementation", "beyond_state_of_art"}:
        lines.append("Compare the proposed build with exercised behavior and the premises of each proof.")
    if fields & {"problem", "insufficient", "mechanism", "interfaces", "invariants", "failure_modes"}:
        lines.append("Check the mechanism against its counterexample, interface and failure conditions.")
    if fields & {"publication", "human_reader_unit_id", "file", "title"} or not all((report["before"], report["after"])):
        lines.append("Check the chapter route, Reader crosswalk and preserved links.")
    prose = report.get("manuscript")
    if prose:
        lines.extend(["", "## Manuscript", "", f"`{prose['path']}` · {prose['status']}"])
        for side in ("before", "after"):
            lines.append(f"- {side.title()} SHA-256 · `{prose[side + '_sha256'] or 'unavailable'}`")
        if prose["status"] == "whitespace":
            lines.append("Whitespace changed. Check rendering, lists, math and code before accepting the edit.")
        if prose["spans"]:
            def locator(span):
                return f"L{span[0]}–L{span[1]}" if span else "∅"
            lines += ["", "Review changed passages for scope and evidence. Line numbers are one-based and inclusive."]
            lines.extend(f"- {locator(row['before'])} → {locator(row['after'])}" for row in prose["spans"][:20])
            if len(prose["spans"]) > 20:
                lines.append("Use `--format json` for every changed range.")
        lines.append("The text comparison cannot establish equivalent meaning. Check paper contents separately.")
    return lines


def _graph_snapshot(path):
    """Read a generated navigation graph and verify the compiler's exact payload digest."""
    raw = Path(path).read_bytes()
    try:
        data = json.loads(gzip.decompress(raw))
    except (OSError, EOFError, zlib.error) as exc:
        raise ValueError(f"Cannot decompress the graph at {path}") from exc
    if not isinstance(data, dict) or data.get("schema_version") != graph.SCHEMA_VERSION:
        raise ValueError(f"{path} needs a current knowledge graph")
    identity = data.pop("snapshot_id")
    if identity != sha256(graph.json_bytes(data)).hexdigest():
        raise ValueError(f"{path} does not match its snapshot ID")
    if data["authority"] != "navigation_only":
        raise ValueError(f"{path} has an unexpected graph authority")
    nodes = {row["id"]: row for row in data["nodes"]}
    if len(nodes) != len(data["nodes"]):
        raise ValueError(f"{path} repeats a node ID")
    if any(row[key] not in nodes for row in data["edges"] for key in ("from", "to")):
        raise ValueError(f"{path} has an unknown relationship endpoint")
    origin = dict(file_sha256=sha256(raw).hexdigest(), snapshot_id=identity,
                  source_commit=data.pop("source_commit"), worktree=data.pop("worktree"))
    inputs = data.pop("inputs_sha256")
    if not isinstance(inputs, dict):
        raise ValueError(f"{path} needs an input digest map")
    return origin, inputs, data, nodes


def _record_changes(left, right):
    """Preserve parallel edges, qualifiers and the source locator of each record."""
    before, after = (Counter(map(graph.json_bytes, rows)) for rows in (left, right))

    def expand(counts):
        return [dict(record=json.loads(key), count=n) for key, n in sorted(counts.items())]

    return dict(removed=expand(before - after), added=expand(after - before))


def compare_graphs(previous, current):
    """Report graph changes separately from changes to bytes that fed the compiler."""
    before, earlier, left, old = _graph_snapshot(previous)
    after, later, right, new = _graph_snapshot(current)
    changes = {
        "added": sorted(new.keys() - old.keys()),
        "removed": sorted(old.keys() - new.keys()),
        "modified": {
            key: changed_fields(old[key], new[key])
            for key in sorted(old.keys() & new.keys())
            if graph.json_bytes(old[key]) != graph.json_bytes(new[key])
        },
    }
    fields = [key for key in sorted(left.keys() | right.keys())
              if key not in {"nodes", "edges", "unresolved"} and
              (key not in left or key not in right or graph.json_bytes(left[key]) != graph.json_bytes(right[key]))]
    return dict(
        schema_version="asi-stack.graph-review.v1", before=before, after=after,
        changed_inputs={name: dict(before=earlier.get(name), after=later.get(name))
                        for name in sorted(earlier.keys() | later.keys())
                        if name not in earlier or name not in later or earlier[name] != later[name]},
        same_graph_payload=graph.json_bytes(left) == graph.json_bytes(right),
        nodes=changes, relationships=_record_changes(left["edges"], right["edges"]),
        unresolved=_record_changes(left["unresolved"], right["unresolved"]),
        other_changed_fields=fields,
    )


def graph_markdown(report):
    lines = ["# Knowledge graph review", ""]
    for side in ("before", "after"):
        entry = report[side]
        lines.append(f"- {side.title()} snapshot `{entry['snapshot_id']}`, file SHA-256 `{entry['file_sha256']}`")
    nodes = report["nodes"]
    lines += ["", "## Navigation records", ""]
    if report["before"]["file_sha256"] == report["after"]["file_sha256"]:
        lines.append("The compressed files match byte for byte.")
    elif report["before"]["snapshot_id"] == report["after"]["snapshot_id"]:
        lines.append("File bytes differ. Both files decode to the same graph snapshot.")
    elif report["same_graph_payload"]:
        lines.append("Input or revision metadata changed. The navigation records and coverage match exactly.")
    else:
        lines.append("Navigation data differs. Review the changed records and rerun the graph checks.")
    lines.append("")
    for kind, rows in nodes.items():
        lines.append(f"- {len(rows)} nodes {kind}")
        for name in list(rows)[:8]:
            suffix = " · " + ", ".join(rows[name]) if kind == "modified" else ""
            lines.append(f"  - `{name}`{suffix}")
    for name in ("relationships", "unresolved"):
        for kind, rows in report[name].items():
            label = "relationships" if name == "relationships" else "unresolved references"
            lines.append(f"- {sum(row['count'] for row in rows)} {label} {kind}")
            if name == "relationships":
                for item in rows[:8]:
                    edge = item["record"]
                    locator = edge["origin"]["locator"]
                    lines.append(f"  - `{edge['from']}` → `{edge['predicate']}` → `{edge['to']}` · `{locator}`")
    for field in report["other_changed_fields"]:
        lines.append(f"- Changed `{field}`")
    lines += ["", f"## Changed inputs ({len(report['changed_inputs'])})", ""]
    lines.extend(f"- `{name}`" for name in report["changed_inputs"])
    if not report["changed_inputs"]:
        lines.append("All declared input hashes match.")
    lines += ["", "Use `--format json` for all IDs, relationship details and changed input hashes.",
              "Check the affected source passages and their support separately. "
              "Identical navigation records cannot establish identical meaning or approval.",
              "Keep the exact file hashes for artifact review."]
    return "\n".join(lines) + "\n"


def latest_report(root, revision, read):
    latest = git(root, "log", "--first-parent", "-1", "--format=%H", revision, "--", *PATHS).decode().strip()
    base = resolve(root, latest + "^")
    return compare(base, git_reader(root, base), revision, read)


def value_text(value):
    if value is None:
        return "∅"
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)


def review(root, args):
    """Keep each comparison restricted to its declared public inputs."""
    if args.graphs:
        if args.owners or any(value is not None for value in (args.chapter, args.source, args.notice, args.head)):
            raise ValueError("--graphs takes two files instead of Git or owner selectors")
        return compare_graphs(*args.graphs)
    if args.notice and args.source is None:
        raise ValueError("--notice requires --source")
    base = resolve(root, args.base)
    head = resolve(root, args.head) if args.head else "worktree"
    paths = PATHS
    if args.source is not None:
        paths = SOURCE_PATHS
    elif args.owners:
        paths = (CHAPTER_PATHS[0],)
    elif args.chapter is not None:
        paths = (*CHAPTER_PATHS, chapter_path(args.chapter))
    previous = git_reader(root, base, paths=paths)
    current = git_reader(root, head, paths=paths) if args.head else lambda path: worktree_read(root, path)
    if args.source is not None:
        return compare_source(base, previous, head, current, args.source, args.notice)
    if args.owners:
        return compare_owners(base, previous, head, current)
    if args.chapter is not None:
        report = compare_chapter(base, previous, head, current, args.chapter)
        report["manuscript"] = chapter_text(previous, current, args.chapter)
        return report
    return compare(base, previous, head, current)


def markdown(report):
    if report.get("schema_version") == "asi-stack.graph-review.v1":
        return graph_markdown(report)
    if report.get("schema_version") == "asi-stack.owner-review.v1":
        return owner_markdown(report)
    lines = ["# Semantic changes", "", f'Compare `{report["base_revision"]}` with `{report["current_revision"]}`.',
             f'{len(report["changes"])} authored record changes. Inspect before promoting a change in meaning.']
    if "source_id" in report:
        lines[0] = f'# Review dependencies for `{report["source_id"]}`'
        lines.extend(source_review_lines(report))
    if "chapter_id" in report:
        lines[0] = f'# Changes to `{report["chapter_id"]}`'
        for side in ("before", "after"):
            item = report[side]
            summary = ("Chapter absent" if item is None else
                       f'{item["assigned"]} assigned sources, {item["mapped"]} claim mappings')
            lines.append(f'- {side.title()} — {summary}')
            if item and item["unmapped"]:
                lines.append("  - Missing mappings — " + ", ".join(item["unmapped"]))
        for label, key in (("Added", "added_sources"), ("Removed", "removed_sources")):
            if report[key]:
                lines.append(f'- {label} sources — ' + ", ".join(f"`{v}`" for v in report[key]))
        lines.extend(("", "Assignments count sources linked to this chapter. "
                      "A change in the count alone tells us nothing about support.",
                      "This comparison uses the manifest and available citation metadata."))
        lines.extend(chapter_review_lines(report))
        if "manuscript" not in report:
            lines.append("This comparison does not compare paper contents or chapter prose.")
        if any(report["missing_registries"].values()):
            lines.append("Citation metadata could not be compared across these revisions.")
    for side, paths in report["missing_registries"].items():
        if paths:
            lines.append(f'Missing registries ({side}) — {", ".join(paths)}')
    for row in report["changes"]:
        lines.extend(("", f'## {row["id"]} ({row["change"]})', ""))
        for field, values in row["fields"].items():
            if "present" in values:
                lines.append(f"- **{field}** — explicit null {values['present']} only")
            else:
                lines.append(f'- **{field}** — {value_text(values["before"])} → {value_text(values["after"])}')
        for side, source in row["sources"].items():
            lines.append(f'- {side.title()} source — `{source["path"]}{source["pointer"]}`'
                         + (f' [Git revision]({source["url"]})' if "url" in source else ""))
        if row["public_url"]:
            lines.append(f'- [Public destination]({row["public_url"]})')
    return "\n".join(lines)
