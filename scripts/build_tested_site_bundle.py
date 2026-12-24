#!/usr/bin/env python3
"""Copy a rendered site into a commit-bound, content-addressed deployment bundle."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import ctypes
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tempfile
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_NAME = "tested-site-bundle.json"
STATUS_PATH = PurePosixPath("status/canonical-public-status.json")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ordinary_path(path: Path) -> None:
    if any(item.is_symlink() for item in (path, *path.parents)):
        raise ValueError(f"site custody refuses symlink ancestry: {path}")


def file_rows(site: Path) -> list[dict[str, Any]]:
    ordinary_path(site)
    if site.is_symlink() or not site.is_dir():
        raise ValueError(f"site bundle requires an ordinary directory: {site}")
    rows: list[dict[str, Any]] = []
    directories = set()
    for path in sorted(site.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"site bundle refuses symlink: {path.relative_to(site)}")
        mode = path.stat().st_mode
        if stat.S_ISDIR(mode):
            directories.add(path.relative_to(site).as_posix())
            continue
        if not stat.S_ISREG(mode):
            raise ValueError(f"site bundle refuses special file: {path.relative_to(site)}")
        relative = path.relative_to(site).as_posix()
        if relative.startswith("../") or relative.startswith("/"):
            raise ValueError(f"site bundle path escapes root: {relative}")
        rows.append({"path": relative, "size": path.stat().st_size, "sha256": sha256_file(path)})
    # File inventories own their enclosing directories, not arbitrary empty
    # directory objects. Reject before adopting/replacing/copying that tree.
    implied = {parent.as_posix() for row in rows for parent in PurePosixPath(row["path"]).parents
               if parent != PurePosixPath(".")}
    if directories != implied:
        raise ValueError(f"site custody refuses unregistered directory objects: {sorted(directories - implied)[:8]}")
    return rows


STAGE_LIMIT = 2 * 1024**3
FREE_RESERVE = 4 * 1024**3


def payload_size(rows) -> int:
    return sum(row["size"] for row in rows)


def stage_directory(parent: Path, prefix: str, incoming: int, previous: int) -> Path:
    """Reserve for one replacement and account for earlier unconfirmed swaps."""
    ordinary_path(parent)
    # Either the candidate or the displaced tree may need to remain in
    # custody. The old live tree already occupies its space on this volume.
    allowance = STAGE_LIMIT - max(incoming, previous) - 64 * 1024
    remaining = 8
    for sibling in parent.iterdir():
        if not sibling.name.startswith(prefix):
            continue
        remaining -= 1
        if remaining <= 0:
            raise ValueError(f"inspect retained stages before retrying {parent / prefix}")
        stack = [sibling]
        while stack:
            path = stack.pop()
            info = path.lstat()
            allowance -= info.st_size
            if allowance < 0:
                break
            if stat.S_ISDIR(info.st_mode):
                stack.extend(path.iterdir())
        if allowance < 0:
            break
    if allowance < 0:
        raise ValueError(f"staging and retained outputs exceed 2 GiB for {parent / prefix}")
    if shutil.disk_usage(parent).free < incoming + 64 * 1024 + FREE_RESERVE:
        raise ValueError("staging would leave less than 4 GiB free")
    return Path(tempfile.mkdtemp(prefix=prefix, dir=parent))


def inspected_copy(root: Path, rows: list[dict]):
    """Bound each copy by the exact size observed before staging."""
    sizes = {row["path"]: row["size"] for row in rows}

    def copy(source, target):
        path = Path(source)
        relative = path.relative_to(root).as_posix()
        expected = sizes.get(relative)
        if expected is None:
            raise ValueError(f"source changed before copying {relative}")
        ordinary_path(path)
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as reader:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_size != expected:
                raise ValueError(f"source changed before copying {relative}")
            with open(target, "xb") as writer:
                remaining = expected
                while remaining:
                    block = reader.read(min(1024 * 1024, remaining))
                    if not block:
                        raise ValueError(f"source changed while copying {relative}")
                    writer.write(block)
                    remaining -= len(block)
                if reader.read(1):
                    raise ValueError(f"source changed while copying {relative}")
        shutil.copystat(source, target, follow_symlinks=False)
        return target

    return copy


def tree_sha256(rows: list[dict[str, Any]]) -> str:
    digest = hashlib.sha256()
    for row in rows:
        digest.update(f"{row['path']}\0{row['size']}\0{row['sha256']}\n".encode("utf-8"))
    return digest.hexdigest()


def build_manifest(site: Path, *, allow_local: bool) -> dict[str, Any]:
    # Inspect before reading status: it too may be a symlink or special file.
    rows = file_rows(site)
    status_file = site / STATUS_PATH
    if not status_file.exists():
        raise ValueError(f"rendered site is missing {STATUS_PATH}")
    status = load_json(status_file)
    if not isinstance(status, dict):
        raise TypeError("rendered canonical status must be an object")
    if not allow_local:
        if status.get("source_tree_state") != "clean" or status.get("build_context") != "tested_commit":
            raise ValueError("deployment bundle requires canonical status from a clean tested commit")
    commit = str(status.get("source_commit", ""))
    if len(commit) != 40 or any(ch not in "0123456789abcdef" for ch in commit):
        raise ValueError("canonical status source_commit must be a full lowercase SHA")
    return {
        "schema_version": "asi_stack.tested_site_bundle.v1",
        "artifact_name": f"asi-stack-pages-{commit}",
        "source_commit": commit,
        "source_tree_state": status.get("source_tree_state"),
        "build_context": status.get("build_context"),
        "assembly": {
            "builder": "scripts/build_tested_site_bundle.py",
            "builder_sha256": sha256_file(Path(__file__)),
            "allow_local": allow_local,
        },
        "canonical_status": {
            "path": str(STATUS_PATH),
            "status_id": str(status.get("status_id", "")),
            "sha256": sha256_file(status_file),
        },
        "site": {
            "file_count": len(rows),
            "total_bytes": sum(int(row["size"]) for row in rows),
            "tree_sha256": tree_sha256(rows),
            "files": rows,
        },
        "non_claims": [
            "Bundle integrity identifies the supplied files. Chapter claims, model quality, safety and security remain unverified.",
            "The builder digest identifies the assembly script. It does not attest the renderer, host, tests or workflow run.",
            "A successful deployment still requires independent post-deployment attestation.",
            "Any bundle assembled with --allow-local is diagnostic and ineligible for deployment.",
        ],
    }


def recompute(site: Path, recorded: dict, *, allow_local: bool) -> dict[str, Any]:
    """Inspection may permit both modes. Reproduce the original assembly choice."""
    if not isinstance(recorded, dict) or recorded.get("schema_version") != "asi_stack.tested_site_bundle.v1":
        raise ValueError("expected a v1 bundle. Preserve older bundles and check them with their original revision")
    details = recorded.get("assembly")
    if not isinstance(details, dict) or type(details.get("allow_local")) is not bool:
        raise ValueError("bundle is missing a Boolean assembly mode")
    diagnostic = details["allow_local"]
    if diagnostic and not allow_local:
        raise ValueError("diagnostic assembly requires --allow-local even for a clean site")
    return build_manifest(site, allow_local=diagnostic)


def exchange_directories(left: Path, right: Path) -> None:
    """One namespace operation; unsupported filesystems fail without a gap.

    Linux renameat2(RENAME_EXCHANGE) and Darwin renamex_np(RENAME_SWAP)
    exchange two complete directories, including nonempty destinations.
    Never fall back to moving the destination away first.
    """
    _rename_directories(left, right, exchange=True)


def install_directory_noreplace(left: Path, right: Path) -> None:
    """Install into an absent name, atomically refusing any intervening object."""
    _rename_directories(left, right, exchange=False)


def _rename_directories(left: Path, right: Path, *, exchange: bool) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        call = libc.renamex_np
        call.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
        # SDK sys/stdio.h: RENAME_SWAP=2, RENAME_EXCL=4.
        args = (os.fsencode(left), os.fsencode(right), 2 if exchange else 4)
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        call = libc.renameat2
        call.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        args = (-100, os.fsencode(left), -100, os.fsencode(right), 2 if exchange else 1)
    else:
        raise OSError(errno.ENOTSUP, "atomic directory installation unavailable")
    call.restype = ctypes.c_int
    if call(*args) != 0:
        code = ctypes.get_errno()
        raise OSError(code, "atomic directory installation failed; destination retained")


def sync_directory(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def sync_stage(stage: Path) -> None:
    for path in stage.rglob("*"):
        if path.is_file():
            with path.open("rb") as handle:
                os.fsync(handle.fileno())
    directories = [path for path in stage.rglob("*") if path.is_dir()]
    for path in sorted(directories, key=lambda item: len(item.parts), reverse=True):
        sync_directory(path)
    sync_directory(stage)


@contextmanager
def bundle_lock(output: Path):
    # Keep the lock inode stable across runs. Removing it after unlocking can
    # let two builders lock different inodes for the same destination.
    lock_path = output.parent / f".{output.name}.lock"
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError(f"another builder owns bundle destination: {output}") from exc
        yield
    finally:
        os.close(fd)


# These inputs are copied by Quarto, including documents it discovers
# through relative links. Adding a link does not select a new public file.
PUBLIC_COPIES = frozenset({
    "assets/diagrams/asi-stack-control-plane.svg",
    "assets/diagrams/authority-to-effect-path.svg",
    "assets/diagrams/compression-and-generation-acceptance.svg",
    "assets/diagrams/context-transaction-lifecycle.svg",
    "assets/diagrams/cyclic-substrate-adoption-gate.svg",
    "assets/diagrams/evidence-state-ladder.svg",
    "assets/diagrams/intent-to-artifact-trace.svg",
    "assets/diagrams/living-book-release-pipeline.svg",
    "assets/diagrams/readiness-residual-quarantine-map.svg",
    "assets/diagrams/route-selection-budget-tradeoff.svg",
    "assets/examples/memory-writer-routes.csv",
    "assets/examples/model-research-routes.json",
    "assets/examples/private-research-note.txt",
    "assets/images/asi-stack-hero.png",
    "assets/images/scifact-release-decisions.png",
    "research/figures/a-negative-effect.svg",
    "research/figures/alias-or-erase.svg",
    "research/figures/audit-or-log.svg",
    "research/figures/authority-vs-observation.svg",
    "research/figures/bias-cost.svg",
    "research/figures/bound-the-margin.svg",
    "research/figures/break-a-proxy.svg",
    "research/figures/cache-price.svg",
    "research/figures/congestion-toll.svg",
    "research/figures/consumer-truth.svg",
    "research/figures/control-the-destination.svg",
    "research/figures/cost-a-second-look.svg",
    "research/figures/count-the-outage.svg",
    "research/figures/loaded-copy.svg",
    "research/figures/looks-are-expensive.svg",
    "research/figures/one-transaction.svg",
    "research/figures/patch-the-probe.svg",
    "research/figures/pick-a-failure.svg",
    "research/figures/price-a-review.svg",
    "research/figures/price-the-retry.svg",
    "research/figures/queue-knee.svg",
    "research/figures/repair-frontier.svg",
    "research/figures/repeated-order.svg",
    "research/figures/residual-membership.svg",
    "research/figures/returns-to-research.svg",
    "research/figures/stack-break-even.svg",
    "research/figures/three-turn-agent.svg",
    "research/figures/two-bends.svg",
    "research/figures/two-sided-wins.svg",
    "research/figures/veto-price.svg",
    "research/figures/visible-audit.svg",
    "research/figures/which-loss.svg",
    "research/figures/who-gained.svg",
    "docs/contribution_novelty_ledger.md",
    "docs/defended_contribution_prior_art_positioning.md",
    "docs/evidence_quality_vectors.md",
    "docs/product_contracts.md",
    "docs/publication_readiness.md",
    "docs/three_defended_contributions.md",
    "experiments/decision_lab/check.py",
    "experiments/decision_lab/four_failures.py",
    "experiments/decision_lab/reader_lab.py",
    "experiments/decision_lab/investigations.py",
    "experiments/review_study/review-study.zip",
    "experiments/compression/compression.zip",
    "experiments/journey_capstone/compare.py",
    "experiments/journey_capstone/protocol.json",
    "experiments/journey_capstone/run.json",
    "experiments/journey_capstone/repeat.json",
    "experiments/course_lab/learning.py",
    "experiments/course_lab/learning.json",
    "experiments/course_lab/course-lab-v1.zip",
    "experiments/maintenance_observation/replay.zip",
    "experiments/review_capacity/replay.zip",
    "experiments/review_capacity/tradeoffs.svg",
    "experiments/review_capacity/explore.html",
    "experiments/builder_transfer/frontiers.py",
    "experiments/builder_transfer/edit_lab.py",
    "experiments/intelligence_development/dispatch.html",
    "experiments/intelligence_development/decisions.html",
    "experiments/intelligence_development/Promise.lean",
    "experiments/intelligence_development/practice.zip",
    "experiments/last_shift/last_shift.zip",
    "experiments/last_shift/desk.zip",
    "experiments/intelligence_development/acquisition.zip",
    "experiments/intelligence_development/oversight.zip",
    "experiments/intelligence_development/oversight_v2.zip",
    "experiments/intelligence_development/discovery.zip",
    "experiments/intelligence_development/transfer.zip",
    "experiments/course_lab/course-lab-v1.sha256",
    "experiments/inference_lab/README.md",
    "experiments/inference_lab/audit.py",
    "experiments/inference_lab/board.py",
    "experiments/inference_lab/board_protocol.json",
    "experiments/inference_lab/board_run.json",
    "experiments/inference_lab/check_tokens.py",
    "experiments/inference_lab/compare.py",
    "experiments/inference_lab/cpu_protocol.json",
    "experiments/inference_lab/cpu_run.json",
    "experiments/inference_lab/itinerary.py",
    "experiments/inference_lab/repeat.json",
    "experiments/inference_lab/repeat.py",
    "experiments/inference_lab/serve.py",
    "experiments/inference_lab/test_lab.py",
    "experiments/inference_research/precision/README.md",
    "experiments/inference_research/precision/audit.py",
    "experiments/inference_research/precision/data.py",
    "experiments/inference_research/precision/dev.json",
    "experiments/inference_research/precision/development.md",
    "experiments/inference_research/precision/development.sha256",
    "experiments/inference_research/precision/evidence/cases.bin.gz",
    "experiments/inference_research/precision/evidence/results.json",
    "experiments/inference_research/precision/fit.py",
    "experiments/inference_research/precision/independent.py",
    "experiments/inference_research/precision/outcome.sha256",
    "experiments/inference_research/precision/profile.txt",
    "experiments/inference_research/precision/profile_dev.py",
    "experiments/inference_research/precision/protocol.md",
    "experiments/inference_research/precision/rank.py",
    "experiments/inference_research/precision/registration.sha256",
    "experiments/inference_research/precision/study.py",
    "experiments/inference_research/residency/README.md",
    "experiments/inference_research/residency/audit.py",
    "experiments/inference_research/residency/dev.json",
    "experiments/inference_research/residency/develop.py",
    "experiments/inference_research/residency/development.md",
    "experiments/inference_research/residency/development.sha256",
    "experiments/inference_research/residency/evidence/requests.csv.gz",
    "experiments/inference_research/residency/evidence/results.json",
    "experiments/inference_research/residency/independent.py",
    "experiments/inference_research/residency/inputs.py",
    "experiments/inference_research/residency/model.py",
    "experiments/inference_research/residency/outcome.sha256",
    "experiments/inference_research/residency/protocol.md",
    "experiments/inference_research/residency/registration.sha256",
    "experiments/inference_research/residency/study.py",
    "experiments/training_journeys/README.md",
    "experiments/training_journeys/journeys.py",
    "experiments/training_journeys/positions.json",
    "experiments/training_journeys/positions.py",
    "experiments/training_journeys/protocol.json",
    "experiments/training_journeys/results.json",
    "experiments/training_journeys/steps.py",
    "experiments/training_journeys/test_lab.py",
    "experiments/training_journeys/train.py",
    "experiments/training_journeys/verify.py",
    "experiments/neural_architecture_diagnostics/README.md",
    "experiments/neural_architecture_diagnostics/digits/protocol.json",
    "experiments/neural_architecture_diagnostics/digits/replay.py",
    "experiments/neural_architecture_diagnostics/digits/results.json",
    "experiments/neural_architecture_diagnostics/digits/scale_probe.py",
    "experiments/neural_architecture_diagnostics/digits/scale_probe_results.json",
    "experiments/neural_architecture_diagnostics/protocol.json",
    "experiments/neural_architecture_diagnostics/replay.py",
    "experiments/neural_architecture_diagnostics/results.json",
    "experiments/neural_architecture_diagnostics/teaching_inputs.json",
    "experiments/neural_architecture_diagnostics/template.json",
    "experiments/neural_architecture_diagnostics/verify.py",
    "papers/library-filter.js",
})

QUARTO_ASSETS = frozenset({
    "site_libs/bootstrap/bootstrap-icons.css",
    "site_libs/bootstrap/bootstrap-icons.woff",
    "site_libs/bootstrap/bootstrap.min.js",
    "site_libs/clipboard/clipboard.min.js",
    "site_libs/quarto-diagram/mermaid-init.js",
    "site_libs/quarto-diagram/mermaid.css",
    "site_libs/quarto-diagram/mermaid.min.js",
    "site_libs/quarto-html/anchor.min.js",
    "site_libs/quarto-html/popper.min.js",
    "site_libs/quarto-html/quarto.js",
    "site_libs/quarto-html/tabsets/tabsets.js",
    "site_libs/quarto-html/tippy.css",
    "site_libs/quarto-html/tippy.umd.min.js",
    "site_libs/quarto-nav/headroom.min.js",
    "site_libs/quarto-nav/quarto-nav.js",
    "site_libs/quarto-search/autocomplete.umd.js",
    "site_libs/quarto-search/fuse.min.js",
    "site_libs/quarto-search/quarto-search.js",
})


def check_public_inputs(site: Path, rows: list[dict]) -> None:
    """Check new publication inputs separately from custody of earlier bundles."""
    from build_human_reader_public_site import install as check_reader
    from finalize_public_reading_routes import project_routes
    from sync_paper_library import approved_downloads, paper_file_errors

    indexed = {r["path"]: (r["size"], r["sha256"]) for r in rows}
    pages = {name: value for name, value in indexed.items() if not name.startswith("latest/")}
    mirror = {name.removeprefix("latest/"): value for name, value in indexed.items()
              if name.startswith("latest/")}
    if mirror != pages:
        raise ValueError("latest must match the public selection and bytes in the root edition")

    allowed = {str(STATUS_PATH), "index.html"}
    downloads = approved_downloads()
    errors = paper_file_errors(site, downloads)
    if errors:
        raise ValueError("; ".join(errors[:6]))
    for name, expected in downloads.items():
        if pages.get(name) != expected:
            raise ValueError(f"paper file changed during selection at {name}")
    allowed.update(downloads)
    papers = {"papers/" + Path(p).stem for p in downloads if p.endswith(".md")}
    allowed.update(name + ".html" for name in papers)
    allowed.add("papers/index.html")
    # Quarto can copy the generated projection of a paper cited by another
    # manuscript. It must be that projection, never a free-form source file.
    copies = PUBLIC_COPIES | {name + ".qmd" for name in papers if name + ".qmd" in pages}
    for name in sorted(copies):
        path = ROOT / name
        ordinary_path(path)
        if not path.is_file() or pages.get(name) != (path.stat().st_size, sha256_file(path)):
            raise ValueError(f"missing or changed public resource {name}")
    allowed.update(copies)

    produced = project_routes(site, write=False)
    allowed.update(produced)
    # The Reader’s install manifest predates its final terminology links.
    # Reconstruct the final files from the original render and check the full set.
    check_reader(site, check=True, finalized=True)
    allowed.update(name for name in pages if name.startswith("reader/"))
    install = "products/projection-install-manifest.json"
    allowed.add(install)
    for row in load_json(site / install)["files"]:
        name = "products/" + row["path"]
        if pages.get(name) != (row["size"], row["sha256"]):
            raise ValueError(f"installed resource differs at {name}")
        allowed.add(name)

    book = load_json(ROOT / "book_structure.json")
    for source in [*book["front_matter"], *(a["file"] for a in book["appendices"])]:
        allowed.add(Path(source).with_suffix(".html").as_posix())
    for name in ("training", "inference"):
        if not (course := book.get(f"{name}_course")):
            continue
        for source in [course["guide"], *course["chapters"]]:
            if not re.fullmatch(rf"{name}/[a-z][a-z-]+[.]qmd", source):
                raise ValueError("invalid learning chapter path")
            page = Path(source).with_suffix(".html").as_posix()
            if page not in pages:
                raise ValueError(f"missing {name} course page {page}")
            allowed.add(page)
    allowed.add("versions/index.json")
    for prefix in ("", "papers/"):
        allowed.update(prefix + name for name in QUARTO_ASSETS)
        allowed.update(prefix + name for name in ("robots.txt", "sitemap.xml"))
        for pattern in (r"site_libs/bootstrap/bootstrap-[a-f0-9]{32}\.min\.css",
                        r"site_libs/quarto-html/quarto-syntax-highlighting-[a-f0-9]{32}\.css"):
            match = [k for k in pages if re.fullmatch(prefix + pattern, k)]
            if len(match) != 1:
                raise ValueError(f"unexpected Quarto stylesheet selection for {prefix or 'book'}")
            allowed.update(match)
    extra = sorted(pages.keys() - allowed)
    if extra:
        raise ValueError(f"no public producer or source identity for {extra[:6]}")


def build_bundle(site: Path, output: Path, *, allow_local: bool, with_reader: bool = False) -> dict[str, Any]:
    ordinary_path(site)
    ordinary_path(output)
    if site.is_symlink() or output.is_symlink():
        raise ValueError("site and bundle roots must not be symlinks")
    site, output = site.resolve(), output.resolve()
    if site == output or site in output.parents or output in site.parents:
        raise ValueError("site and bundle directories must be disjoint, without ancestor overlap")
    output.parent.mkdir(parents=True, exist_ok=True)
    with bundle_lock(output):
        return stage_bundle(site, output, allow_local=allow_local, with_reader=with_reader)


def stage_bundle(site: Path, output: Path, *, allow_local: bool, with_reader: bool = False) -> dict[str, Any]:
    ordinary_path(site)
    ordinary_path(output)
    if output.is_symlink() or output.exists() and (
        not output.is_dir()
        or {path.name for path in output.iterdir()} != {"site", MANIFEST_NAME}
    ):
        raise ValueError("refusing to replace a directory that is not an owned site bundle")
    if output.exists():
        # Inspect the metadata file too before reading it.
        previous_rows = file_rows(output)
        previous = load_json(output / MANIFEST_NAME)
        if previous != recompute(output / "site", previous, allow_local=True):
            raise ValueError("previous bundle integrity failed; preserve it and use a new output path")
    else:
        previous_rows = None
    expected = build_manifest(site, allow_local=allow_local)
    check_public_inputs(site, expected["site"]["files"])
    if not with_reader and previous_rows is not None and previous == expected:
        if file_rows(output) != previous_rows or build_manifest(site, allow_local=allow_local) != expected:
            raise ValueError("bundle or source changed during unchanged-output inspection")
        print(f"Verified unchanged bundle at {output}", file=sys.stderr)
        return expected
    size = payload_size(expected["site"]["files"]) + len((json.dumps(expected, indent=2, ensure_ascii=False) + "\n").encode())
    # Reserve separately for the verified input and expanded reader. Leave
    # the public source allowlist and prior-bundle ownership checks intact.
    if with_reader and shutil.disk_usage(output.parent).free < FREE_RESERVE + size + 1_000_000_000:
        raise ValueError("insufficient space for a staged reader")
    container = stage_directory(output.parent, f".{output.name}-stage-", size, payload_size(previous_rows or []))
    attempted = installed = durable = False
    try:
        stage = container / "bundle"
        stage.mkdir()
        from projection_files import ProjectionFiles
        state = {"schema_version": "asi_stack.bundle_install_stage.v1", "state": "incomplete",
                 "destination": str(output), "source_tree_sha256": expected["site"]["tree_sha256"],
                 "support_state_effect": "none", "release_effect": "none"}
        def record():
            ProjectionFiles().write(container / "staging.json", json.dumps(state, indent=2) + "\n")
            sync_directory(container)
        record()
        # Preserve links, including ones introduced after the source scan.
        # The staged scan rejects them instead of dereferencing outside bytes.
        shutil.copytree(site, stage / "site", symlinks=True, copy_function=inspected_copy(site, expected["site"]["files"]))
        manifest = build_manifest(stage / "site", allow_local=allow_local)
        if manifest != expected:
            raise ValueError("source changed while the site bundle was being staged")
        if with_reader:
            import subprocess
            verified = container / "quarto"
            (stage / "site").rename(verified)
            subprocess.run([sys.executable, "-B", str(ROOT / "atlas/public_pages.py"),
                            str(verified), str(stage / "site"), *(["--allow-local"] if allow_local else [])],
                           cwd=ROOT, check=True)
            if build_manifest(verified, allow_local=allow_local) != expected:
                raise ValueError("reader assembly changed the verified input")
            manifest = build_manifest(stage / "site", allow_local=allow_local)
            if manifest["canonical_status"] != expected["canonical_status"]:
                raise ValueError("reader assembly changed the canonical book identity")
            # The reader replaces Quarto's index after the rendered-site checks.
            from validate_public_status_consistency import landing_navigation_errors
            issues = landing_navigation_errors(
                (stage / "site/index.html").read_text(encoding="utf-8"),
                "https://corbensorenson.github.io/asi-stack-book/",
                load_json(verified / STATUS_PATH),
            )
            if issues:
                raise ValueError("reader navigation failed before upload: " + "; ".join(issues))
            if manifest["site"]["total_bytes"] >= 900_000_000:
                raise ValueError("reader exceeds the 900 MB safety budget")
            shutil.rmtree(verified)
        (stage / MANIFEST_NAME).write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        staged_rows = file_rows(stage)
        sync_stage(stage)
        state["state"] = "prepared"; record()
        if (file_rows(output) if output.exists() else None) != previous_rows:
            raise ValueError("previous bundle changed during staging; preserving concurrent edits")
        if build_manifest(site, allow_local=allow_local) != expected:
            raise ValueError("source changed before bundle installation")
        state["state"] = "installation_attempted"; record()
        print(f"Installing verified stage at {output}", file=sys.stderr, flush=True)
        attempted = True
        if previous_rows is not None:
            exchange_directories(stage, output)
        else:
            install_directory_noreplace(stage, output)
        installed = True
        if previous_rows is not None and file_rows(stage) != previous_rows:
            raise ValueError("concurrently changed prior bundle is retained for inspection")
        if file_rows(output) != staged_rows or build_manifest(output / "site", allow_local=allow_local) != manifest:
            raise ValueError("installed bundle changed before acceptance")
        if build_manifest(site, allow_local=allow_local) != expected:
            raise ValueError("bundle source changed before acceptance; prior bundle retained")
        sync_directory(output.parent)
        durable = True
        return manifest
    finally:
        if attempted and not durable:
            state["state"] = ("installed_acceptance_or_durability_unconfirmed" if installed
                              else "installation_outcome_unconfirmed"); record()
        else:
            shutil.rmtree(container)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, default=Path("_site"))
    parser.add_argument("--output", type=Path, default=Path("build/pages-tested"))
    parser.add_argument("--allow-local", action="store_true")
    parser.add_argument("--with-reader", action="store_true",
                        help="Build the public reader from the verified Quarto selection")
    args = parser.parse_args()
    site = args.site if args.site.is_absolute() else ROOT / args.site
    output = args.output if args.output.is_absolute() else ROOT / args.output
    try:
        manifest = build_bundle(site, output, allow_local=args.allow_local, with_reader=args.with_reader)
    except (OSError, TypeError, ValueError) as exc:
        raise SystemExit(f"could not build tested site bundle: {exc}") from exc
    print(
        f"Built {manifest['artifact_name']}: {manifest['site']['file_count']} files, "
        f"{manifest['site']['total_bytes']} bytes, tree {manifest['site']['tree_sha256']}, "
        f"assembly {'diagnostic' if args.allow_local else 'tested commit'}."
    )


if __name__ == "__main__":
    main()
