#!/usr/bin/env python3
"""Check the released v2.0 archive or render a prospectively selected, unreleased source."""

from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import zipfile

from admission_guard import canonical_access, ordinary
from book_rehearsal import workspace
import build_reader_edition
from build_tested_site_bundle import install_directory_noreplace
from projection_files import install_file_set
from review_capture import capture
from validation_runtime import budget


ROOT = Path(__file__).resolve().parents[1]
ED = ROOT / "editions/reader_manuscript/v2_0"
BUILD = ROOT / "build/curated_reader_v2_0"
ARCH = ED / "artifacts/asi-stack-curated-reader-v2.0-html.zip"
AM = ED / "html_artifact_manifest.json"
MAX_BYTES = 64 * 1024 * 1024


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require_new(paths):
    for path in paths:
        ordinary(path)
        if path.exists():
            raise ValueError(f"preserve existing Reader artifacts before rendering: {path}")


def site_files(site: Path, chapters: set[str]) -> dict[str, bytes]:
    ordinary(site)
    members = {}
    size = 0
    for path in sorted(site.rglob("*")):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError(f"unexpected Reader site entry: {path}")
        if path.is_dir():
            continue
        size += path.stat().st_size
        if size > MAX_BYTES or len(members) >= 1024:
            raise ValueError("Reader site exceeds archive budget")
        name = path.relative_to(site).as_posix()
        if "\\" in name:
            raise ValueError("ambiguous Reader site path")
        members[name] = path.read_bytes()
    html = {name for name in members if name.endswith(".html")}
    if len(html) != 59 or {name for name in html if name.startswith("chapters/")} != chapters:
        raise ValueError("Reader render differs from the 54 curated routes or 59-page selection")
    return members


def pack(members: dict[str, bytes]) -> tuple[bytes, str]:
    tree = hashlib.sha256()
    output = BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in sorted(members, key=Path):
            body = members[name]
            tree.update(name.encode() + b"\0" + body + b"\0")
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, body)
    if output.tell() > MAX_BYTES:
        raise ValueError("compressed Reader exceeds archive budget")
    with zipfile.ZipFile(output) as check:
        if set(check.namelist()) != set(members) or any(check.read(k) != v for k, v in members.items()):
            raise ValueError("Reader archive differs from the inspected site")
    return output.getvalue(), tree.hexdigest()


def source_digest(ids: list[str]) -> str:
    """Match the ordered live inputs used by build_post_v2_3_reader_successor."""
    structure = ROOT / "book_structure.json"
    ordinary(structure)
    body = structure.read_bytes()
    rows = [c for part in json.loads(body)["parts"] for c in part["chapters"]]
    if [(c["id"], c["file"]) for c in rows] != [(cid, f"chapters/{cid}.qmd") for cid in ids]:
        raise ValueError("live chapter selection differs from the Reader snapshot")
    tree = hashlib.sha256(body)
    for row in rows:
        path = ROOT / row["file"]
        ordinary(path)
        tree.update(path.read_bytes())
    return tree.hexdigest()


def pending_inputs():
    source = ED / "manifest.json"
    ordinary(source)
    m = json.loads(source.read_bytes())
    if (m.get("edition_id") != "asi-stack-curated-reader-v2.0" or m.get("status") != "reconciled"
            or m.get("selected_initial_format") != "canonical_curated_html"
            or m.get("release_state") != "not_yet_rendered"):
        raise ValueError("rendering requires a reconciled, unreleased v2.0 selection. Use --check for the release")
    ids = [r["chapter_id"] for r in m["chapter_records"]]
    if (len(ids) != 54 or len(set(ids)) != 54 or ids != m["source_snapshot"]["chapter_ids"]
            or any(not re.fullmatch(r"[a-z0-9-]+", cid) for cid in ids)):
        raise ValueError("invalid Reader chapter identities")
    paths = [ED / "chapters" / f"{cid}.qmd" for cid in ids]
    if [str(p.relative_to(ROOT)) for p in paths] != [r["file"] for r in m["chapter_records"]]:
        raise ValueError("unexpected curated source location")
    inputs = build_reader_edition.source_snapshot("reader_release", extra=[
        str(p.relative_to(ROOT)) for p in (source, *paths)])
    if source_digest(ids) != m["source_snapshot"]["source_tree_sha256"]:
        raise ValueError("live source differs from the Reader snapshot")
    if json.loads(source.read_bytes()) != m:
        raise ValueError("Reader selection changed during preparation")
    return m, inputs


def render() -> None:
    stage = ROOT / "build/.reader-v2-incomplete"
    retained = [BUILD, ARCH, AM, ED / "reader_release_record.json"]
    with canonical_access(ROOT):
        selection = pending_inputs()
        require_new([stage, *retained])
    with workspace(ROOT) as work:
        with canonical_access(ROOT):
            m, inputs = selection
            if pending_inputs() != selection:
                raise ValueError("Reader input drift before assembly")
            draft = work / "draft"
            build_reader_edition.generate(draft, "reader_release", None)
            bundle = hashlib.sha256()
            routes = set()
            for row in m["chapter_records"]:
                data = (ROOT / row["file"]).read_bytes()
                header, _, body = data.partition(b"-->\n\n")
                if (not body or f"chapter_id: {row['chapter_id']}".encode() not in header.splitlines()
                        or digest(data) != row["curated_source_sha256"]
                        or digest(body) != row["generated_baseline_sha256"]):
                    raise ValueError(f"curated source changed: {row['file']}")
                bundle.update(data)
                target = draft / "chapters" / (row["chapter_id"] + ".qmd")
                ordinary(target)
                if not target.is_file() or target.read_bytes() != body:
                    raise ValueError(f"live Reader baseline differs from {row['chapter_id']}")
                routes.add(str(target.relative_to(draft).with_suffix(".html")))
            profile = digest((draft / "_quarto.yml").read_bytes())
        capture(ROOT, ["quarto", "render", "--to", "html"], cwd=draft, work=work, timeout=600)
        budget(work)
        site = draft / "_reader_site"
        members = site_files(site, routes)
        data, tree = pack(members)
        report = {
            "schema_version": "asi_stack.curated_reader_html_artifact.v2",
            "edition_id": m["edition_id"], "format": "canonical_curated_html",
            "source_manifest": str((ED / "manifest.json").relative_to(ROOT)),
            "source_tree_sha256": m["source_snapshot"]["source_tree_sha256"],
            "curated_chapter_bundle_sha256": bundle.hexdigest(), "format_profile_sha256": profile,
            "local_site": str((BUILD / "_reader_site").relative_to(ROOT)),
            "archive": str(ARCH.relative_to(ROOT)), "archive_sha256": digest(data),
            "archive_bytes": len(data), "site_tree_sha256": tree,
            "html_page_count": 59, "chapter_entry_point_count": len(routes),
            "render_state": "rendered_pending_inspection", "support_state_effect": "none",
            "non_claims": ["Rendering does not approve editorial quality or accessibility.",
                           "The archive is not the canonical evidence authority.",
                           "No independent external-human review is claimed.",
                           "No support state, safety, readiness, AGI, or ASI claim changes."],
        }
        outputs = {ARCH: data, AM: json.dumps(report, indent=2) + "\n"}
        publish = work / "review"
        publish.mkdir()
        install_directory_noreplace(site, publish / "_reader_site")

        def verify():
            require_new([ED / "reader_release_record.json"])
            if (pending_inputs() != (m, inputs) or digest((draft / "_quarto.yml").read_bytes()) != profile
                    or site_files(BUILD / "_reader_site", routes) != members):
                raise ValueError("Reader inputs or local site changed before installation")
            return outputs

        with canonical_access(ROOT, write=True):
            require_new([stage, *retained])
            if pending_inputs() != selection:
                raise ValueError("Reader input drift during rendering")
            install_directory_noreplace(publish, BUILD)
            try:
                install_file_set(ROOT, stage, AM, outputs, verify,
                                 create_only=frozenset(outputs), limit=MAX_BYTES + 16384)
            except BaseException:
                # Leave an interrupted or modified site for inspection.
                if (not stage.exists() and set(BUILD.iterdir()) == {BUILD / "_reader_site"}
                        and site_files(BUILD / "_reader_site", routes) == members):
                    install_directory_noreplace(BUILD, publish)
                raise
        print(f"Rendered 59 pages pending inspection. Archive SHA-256 {digest(data)}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify saved release bytes without rendering")
    args = parser.parse_args()
    if args.check:
        try:
            from validate_post_v2_3_reader_html_artifact import main as check
        except ModuleNotFoundError as exc:
            if exc.name != "bs4":
                raise
            raise SystemExit("Reader checks need beautifulsoup4 from ci/linux_cpu_requirements.lock") from exc
        with canonical_access(ROOT):
            require_new([ROOT / "build/.reader-v2-incomplete"])
            check()
    else:
        render()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as error:
        raise SystemExit(f"Reader HTML operation refused: {error}") from error
