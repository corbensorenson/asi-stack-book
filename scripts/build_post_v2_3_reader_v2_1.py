#!/usr/bin/env python3
"""Build/check the source-only v2.1 reader amendment after P2 prose changes."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import re
from pathlib import Path

from admission_guard import canonical_access, ordinary
from book_rehearsal import budget, workspace
import build_reader_edition
from projection_files import file_identity, install_file_set
from repository_custody import historical_files


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "editions/reader_manuscript/v2_1"
STRUCTURE = ROOT / "book_structure.json"
PREDECESSOR = ROOT / "editions/reader_manuscript/v2_0/manifest.json"
# The second source reconciliation contains both complete 54-chapter trees.
REFERENCE = "f93a4d8fa51ac7cafa0db180d7360ee1fb2c498c"
LIMIT = 16 * 1024 * 1024
ACCEPTED = {
    "ext_faithfulness_information_flow_2026",
    "ext_monitorbench_2026",
    "ext_v_jepa_2_2025",
    "ext_embedded_agency_2019",
}

READER_AMENDMENTS = {
    "artifact-graphs-audit-logs-and-replay": """
## Reasoning records are not authority records

A reasoning trace is one artifact class, not an authoritative receipt. The
reader must keep private reasoning, reported rationale, observable action,
action receipt, monitorability evidence, and authoritative effect separate.
`ext_faithfulness_information_flow_2026` adds the decisive boundary: a trace
may contain enough information to predict an answer without being causally
necessary for that answer. Trace perturbation, action perturbation,
hidden-computation controls, and evaluator identity therefore belong in the
record, while transcript plausibility never grants execution authority.
""",
    "integrated-reference-architecture": """
## Predictive state inside an embedded system

The reference trace can carry a latent world-model handoff without adding a
new layer. `ext_v_jepa_2_2025` motivates records for observation and encoder
identity, action-conditioned predictor, candidate sequence, horizon, search
budget, uncertainty, prediction error, replanning trigger, fallback, and
sim-to-real residual. Planning may propose an action from that packet; it does
not inherit authority to execute it.

The trace is also inside the world it describes. `ext_embedded_agency_2019`
warns that the stack, its verifier, and its subsystems use bounded models and
can share blind spots or divergent objectives. Trust roots, recursion stops,
descendant identity, ontology changes, and outside-model residuals remain
visible; a complete-looking ledger is not a solution to embedded agency.
""",
}


def load(path: Path):
    return json.loads(path.read_text())


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest_bytes(parts: list[bytes]) -> str:
    return hashlib.sha256(b"".join(parts)).hexdigest()


def chapter_rows(structure: dict):
    return [chapter for part in structure["parts"] for chapter in part["chapters"]]


def _build_into(target: Path, structure: dict, parent: str) -> dict:
    predecessor = load(PREDECESSOR)
    chapters = chapter_rows(structure)
    target.mkdir()
    with build_reader_edition.checked_workspace("reader_release", extra=[str(PREDECESSOR.relative_to(ROOT))]) as prepared:
        generated, _, _, guard = prepared
        records = []
        for order, chapter in enumerate(chapters, 1):
            source = generated / chapter["file"]
            destination = target / "chapters" / f"{chapter['id']}.qmd"
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            text = destination.read_text()
            amendment = READER_AMENDMENTS.get(chapter["id"])
            if amendment:
                marker = "\n## Summary\n"
                if marker not in text:
                    raise RuntimeError(f"reader amendment insertion marker missing: {chapter['id']}")
                text = text.replace(marker, "\n" + amendment.strip() + "\n" + marker, 1)
                destination.write_text(text)
            accepted = sorted(sid for sid in ACCEPTED if sid in text)
            records.append({
                "chapter_id": chapter["id"],
                "title": chapter["title"],
                "order": order,
                "live_source": chapter["file"],
                "live_source_sha256": sha(ROOT / chapter["file"]),
                "reader_source": f"editions/reader_manuscript/v2_1/chapters/{chapter['id']}.qmd",
                "reader_source_sha256": sha(destination),
                "p2_accepted_source_ids_in_prose": accepted,
                "claim_support_state": "argument",
                "reconciliation_status": "internally_reconciled",
                "meaning_effect": "external boundary or comparator strengthened; core claim meaning and support state unchanged",
            })
        guard()
    source_tree = digest_bytes([STRUCTURE.read_bytes()] + [(ROOT / c["file"]).read_bytes() for c in chapters])
    reader_tree = digest_bytes([(target / "chapters" / f"{c['id']}.qmd").read_bytes() for c in chapters])
    manifest = {
        "schema_version": "asi_stack.curated_reader_source_amendment.v1",
        "edition_id": "asi-stack-curated-reader-v2.1",
        "version": "v2.1",
        "status": "reconciled_source_only",
        "chapter_count": len(chapters),
        "created": "2026-07-14",
        "predecessor": {
            "edition_id": predecessor["edition_id"],
            "path": "editions/reader_manuscript/v2_0/manifest.json",
            "manifest_sha256": sha(PREDECESSOR),
            "immutability": "read_only_historical_predecessor_not_modified",
        },
        "amendment_reason": "Post-v2.3 P2 passage-reviewed external anchoring for reasoning-trace faithfulness, monitorability, V-JEPA/world-model ownership, and embedded-agency limits.",
        "source_snapshot": {
            "parent_commit": parent,
            "working_tree_boundary": "chapter bytes and source-tree digest are authoritative; parent commit predates this source-only amendment",
            "book_structure_sha256": sha(STRUCTURE),
            "source_tree_sha256": source_tree,
            "reader_tree_sha256": reader_tree,
        },
        "accepted_source_ids": sorted(ACCEPTED),
        "chapter_records": records,
        "format_status": {
            "html": "not_built_not_approved",
            "epub": "not_built_not_approved",
            "pdf": "not_built_not_approved",
            "docx": "not_built_not_approved",
            "audio": "deferred_not_authorized",
            "embedded_audio": "deferred_not_authorized",
        },
        "release_state": "not_released_source_only",
        "support_state_effect": "none",
        "release_effect": "none",
        "external_human_prepublication_required": False,
        "non_claims": [
            "This source amendment does not modify or supersede immutable v1.0 or v2.0 artifacts.",
            "No v2.1 format artifact is built, approved, published, tagged, archived, or deployed.",
            "Internal prose reconciliation is not independent external-human review.",
            "No chapter-core claim moves above argument.",
            "No model quality, monitorability, causal-world-model, corrigibility, safety, AGI, or ASI result is established.",
        ],
    }
    (target / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    (target / "README.md").write_text(
        "# ASI Stack Curated Reader v2.1 Source Amendment\n\n"
        "Status: `reconciled_source_only`; no format artifact or release.\n\n"
        "This directory carries the 54-chapter Human projection after the post-v2.3 P2 external-evidence reconciliation. It is a successor source edition because v2.0 is frozen and immutable. The amendment adds passage-reviewed reasoning-trace, monitorability, V-JEPA/world-model, and embedded-agency boundaries without changing any chapter-core support state.\n\n"
        "No HTML, EPUB, PDF, DOCX, audio, embedded-audio, publication, rights, safety, AGI, or ASI approval is implied. No independent external-human prepublication review is required or claimed.\n"
    )
    return manifest


def reference() -> tuple[dict, dict[Path, bytes]]:
    """Resolve the reviewed source and its historical inputs without touching the active book."""
    prefix = OUT.relative_to(ROOT).as_posix()
    manifest = f"{prefix}/manifest.json"
    metadata = historical_files(REFERENCE, [manifest, f"{prefix}/README.md", "book_structure.json",
                                           PREDECESSOR.relative_to(ROOT).as_posix()], root=ROOT, max_bytes=LIMIT)
    record = json.loads(metadata[manifest])
    structure = json.loads(metadata["book_structure.json"])
    chapters = chapter_rows(structure)
    rows = record["chapter_records"]
    ids = [row["chapter_id"] for row in rows]
    if (len(ids) != 54 or len(set(ids)) != 54 or ids != [c["id"] for c in chapters]
            or any(not re.fullmatch("[a-z0-9-]+", cid) for cid in ids)
            or record["release_state"] != "not_released_source_only"):
        raise ValueError("invalid v2.1 chapter selection or release state")
    paths = []
    for chapter, row in zip(chapters, rows):
        live = f"chapters/{chapter['id']}.qmd"
        if chapter["file"] != live or row["live_source"] != live or row["reader_source"] != f"{prefix}/{live}":
            raise ValueError("invalid historical source path")
        paths.extend([live, row["reader_source"]])
    sources = historical_files(REFERENCE, paths, root=ROOT, max_bytes=LIMIT)
    snapshot = record["source_snapshot"]
    for key, tree in (("live_source", "source_tree_sha256"), ("reader_source", "reader_tree_sha256")):
        contents = [sources[row[key]] for row in rows]
        if any(hashlib.sha256(data).hexdigest() != row[key + "_sha256"] for row, data in zip(rows, contents)):
            raise ValueError(f"historical {key} digest drift")
        if key == "live_source":
            contents.insert(0, metadata["book_structure.json"])
        if digest_bytes(contents) != snapshot[tree]:
            raise ValueError(f"historical {tree} drift")
    predecessor = metadata[PREDECESSOR.relative_to(ROOT).as_posix()]
    if (hashlib.sha256(predecessor).hexdigest() != record["predecessor"]["manifest_sha256"]
            or hashlib.sha256(metadata["book_structure.json"]).hexdigest() != snapshot["book_structure_sha256"]):
        raise ValueError("historical predecessor or structure drift")
    outputs = {ROOT / name: data for name, data in (metadata | sources).items() if name.startswith(prefix + "/")}
    return structure, outputs


def check_tree(directory: Path, expected: dict[Path, bytes], *, allow_missing: bool = False) -> None:
    ordinary(directory)
    if directory.exists() and not directory.is_dir():
        raise ValueError(f"unexpected v2.1 destination: {directory}")
    wanted = {directory / p.relative_to(OUT): data for p, data in expected.items()}
    for path in directory.rglob("*"):
        if path.is_symlink() or (path not in wanted and not (path == directory / "chapters" and path.is_dir())):
            raise ValueError(f"preserve unexpected v2.1 entry: {path}")
    for path, data in wanted.items():
        identity = file_identity(path, LIMIT)
        if identity is None and allow_missing:
            continue
        if not identity or identity[-1] != hashlib.sha256(data).hexdigest():
            raise ValueError(f"missing or changed v2.1 record: {path}")


def verify(*, saved: bool, write: bool) -> None:
    stage = ROOT / "build/.reader-v21-incomplete"
    with canonical_access(ROOT, write=write):
        ordinary(stage)
        if stage.exists():
            raise ValueError(f"inspect interrupted v2.1 installation at {stage}")
        structure, expected = reference()
        path = OUT / "manifest.json"
        record = json.loads(expected[path])
        check_tree(OUT, expected, allow_missing=write)
        if saved:
            print(f"Verified 54 saved v2.1 chapters and their original sources at {REFERENCE}. No live rebuild.")
            return

        def verify_live():
            def matches(source, digest):
                identity = file_identity(source, LIMIT)
                return identity is not None and identity[-1] == digest

            if (not matches(STRUCTURE, record["source_snapshot"]["book_structure_sha256"])
                    or not matches(PREDECESSOR, record["predecessor"]["manifest_sha256"])
                    or any(not matches(ROOT / row["live_source"], row["live_source_sha256"])
                           for row in record["chapter_records"])):
                raise ValueError("v2.1 requires the original 54-chapter source. Use --check-saved for historical verification")
            return expected

        verify_live()
        if write and all(p.is_file() for p in expected):
            check_tree(OUT, expected)
            print("All 56 reviewed files are present. No generation or installation needed.")
            return
        with workspace(ROOT, product_check=True) as work:
            candidate = work / "v2_1"
            _build_into(candidate, structure, record["source_snapshot"]["parent_commit"])
            budget(work)
            check_tree(candidate, expected)
            verify_live()
            check_tree(OUT, expected, allow_missing=write)
            if write:
                install_file_set(ROOT, stage, path, expected, verify_live, create_only=frozenset(expected))
            check_tree(OUT, expected)
        print("Reader v2.1 matched all 54 chapters and both records. No formats built.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="restore missing exact files after live verification")
    mode.add_argument("--check", action="store_true", help="compare live generation against the reviewed edition")
    mode.add_argument("--check-saved", action="store_true", help="verify historical sources and saved edition offline")
    args = parser.parse_args()
    verify(saved=args.check_saved, write=args.write)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError, KeyError) as error:
        raise SystemExit(f"Reader v2.1 refused: {error}") from error
