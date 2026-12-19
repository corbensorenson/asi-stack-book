"""Run local render checks in a single disposable directory, without retaining a site."""

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import tempfile

from admission_guard import canonical_access, ordinary
from validation_runtime import CleanupPending, budget, execute_guarded, identity, remove_workspace


@contextmanager
def owned_workspace(work: Path):
    """Do not race a writer when the independent guardian is still running."""
    owned = work.lstat()
    try:
        yield work
    except CleanupPending:
        print(f"Shutdown unconfirmed. Retained {work}", file=sys.stderr)
        raise
    except BaseException:
        remove_workspace(work, owned)
        raise
    else:
        remove_workspace(work, owned)


@contextmanager
def workspace(root: Path, *, product_check: bool = False):
    # Product checks also run inside a full rehearsal. Never reuse its lease.
    work = root / ("build/.product-check" if product_check else "build/.book-rehearsal")
    ordinary(work)
    work.parent.mkdir(exist_ok=True)
    try:
        work.mkdir(mode=0o700)
    except FileExistsError as error:
        raise ValueError(f"active or interrupted rehearsal at {work}. Inspect it before retrying.") from error
    def interrupt(*_):
        raise KeyboardInterrupt

    with owned_workspace(work):
        previous = signal.signal(signal.SIGTERM, interrupt)
        try:
            budget(work)
            yield work
        finally:
            signal.signal(signal.SIGTERM, previous)


def sources(root: Path) -> dict[str, str]:
    import yaml
    project = yaml.safe_load((root / "_quarto.yml").read_bytes())["project"]
    if project["output-dir"] != "_site":
        raise ValueError("review the rehearsal output directory after Quarto changes")
    files = {"_quarto.yml", "book_structure.json", "scripts/admission_guard.py", *project["render"]}
    if "inference/guide.qmd" in project["render"]:
        # Quarto includes this source inline. It is not a standalone public page.
        files.add("inference/_lab.md")
    files.update(name for name in project["resources"] if not name.startswith("!"))
    paper = yaml.safe_load((root / "papers/_quarto.yml").read_bytes())["project"]
    if paper["output-dir"] != "../_site/papers":
        raise ValueError("review the paper output directory after Quarto changes")
    files.update("papers/" + name for name in paper["render"] + paper["resources"] if not name.startswith("!"))
    # Copy only versioned assets and paper inputs plus explicitly declared resources.
    tracked = subprocess.check_output(["git", "ls-files", "-z", "--", "assets", "papers"], cwd=root, timeout=30)
    files.update(os.fsdecode(name) for name in tracked.split(b"\0") if name)
    for name in files:
        path = root / name
        if path.relative_to(root).as_posix() != name or ".." in path.parts:
            raise ValueError(f"expected a literal project input: {name}")
        ordinary(path)
        if not stat.S_ISREG(path.stat().st_mode):
            raise ValueError(f"expected a regular project file: {name}")
    return identity(root, sorted(files))


@contextmanager
def assembled_site(work: Path, build):
    """Keep the mirror transaction outside Finder-indexed project folders on macOS."""
    site = work / "_site"
    if sys.platform != "darwin":
        build("build_release_channels", "--site", site, "--allow-local")
        yield
        return

    from build_tested_site_bundle import file_rows

    def payload(folder):
        return [row for row in file_rows(folder) if Path(row["path"]).name != ".DS_Store"]

    # Keep the original tree separate: a rename alone can carry an open
    # directory observer into the mirror build. Verify every payload byte.
    modes = {}
    source = work / "unmirrored"
    site.rename(source)
    before = payload(source)
    mirror = Path(tempfile.mkdtemp(prefix="book-mirror-", dir="/private/tmp")).resolve()
    with owned_workspace(mirror) as parent:
        target = parent / "site"
        (work / "mirror-location.txt").write_text(str(parent) + "\n")
        budget(work, parent, incoming=sum(row["size"] for row in before))
        shutil.copytree(source, target, symlinks=True, ignore=shutil.ignore_patterns(".DS_Store"))
        if file_rows(target) != before or payload(source) != before:
            raise ValueError("render changed while isolating the mirror")
        build("build_release_channels", "--site", target, "--allow-local", extra=(parent,))
        budget(work, parent)
        target.rename(site)
    try:
        for directory in (site, *site.rglob("*")):
            mode = directory.lstat().st_mode
            if stat.S_ISDIR(mode):
                modes[directory.relative_to(site)] = stat.S_IMODE(mode)
                directory.chmod(mode & 0o555)
        yield
    finally:
        for relative, mode in modes.items():
            ordinary(site / relative)
            (site / relative).chmod(mode)


@contextmanager
def local_browser():
    """Keep hosted browser selection unchanged and respect explicit local overrides."""
    key = "PLAYWRIGHT_CHROMIUM_EXECUTABLE"
    chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    use_mac = sys.platform == "darwin" and key not in os.environ and chrome.is_file() and os.access(chrome, os.X_OK)
    if use_mac:
        os.environ[key] = str(chrome)
    try:
        yield
    finally:
        if use_mac:
            del os.environ[key]


def rehearse(root: Path, html_plan, html_inputs, check_html) -> None:
    """Consume the normal reader render. All other renders live inside the lease."""
    def run(*command, cwd=root, timeout=1200, extra=()):
        print("Running", *command, flush=True)
        log = work / "phase.log"
        log.unlink(missing_ok=True)
        result = execute_guarded(list(command), source_root=root, cwd=cwd, log=log, timeout=timeout,
                                 environment=env, check_resources=lambda: budget(work, *extra))
        if result["status"] != "passed" or result["log_truncated"]:
            print(log.read_bytes()[-3000:].decode(errors="replace"), file=sys.stderr)
            reason = result["status"] if result["status"] != "passed" else "output truncated"
            raise ValueError(f"rehearsal phase {reason}: {command}")

    def build(script, *args, extra=()):
        run(sys.executable, "scripts/" + script + ".py", *map(str, args), extra=extra)

    reader = root / "editions/reader_manuscript/current/_book/index.html"
    ordinary(reader)
    if not reader.is_file():
        raise ValueError("first run python3 scripts/admission_guard.py --run quarto render editions/reader_manuscript/current --to html")
    with canonical_access(root), workspace(root) as work, local_browser():
        temp = work / ".tmp"
        temp.mkdir(mode=0o700)
        env = {**os.environ, "TMPDIR": str(temp)}
        site = work / "_site"
        plan = html_plan(root, site, local=True)
        run("node", "scripts/validate_public_reading_routes_browser.js", "--probe-browser", timeout=45)
        print((work / "phase.log").read_text().strip(), flush=True)
        before = html_inputs(root, plan["checks"])
        inputs = sources(root)
        budget(work, incoming=sum((root / name).stat().st_size for name in inputs))
        for name, digest in inputs.items():
            target = work / name
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(root / name, target)
            with target.open("rb") as stream:
                staged = hashlib.file_digest(stream, "sha256").hexdigest()
            if staged != digest:
                raise ValueError(f"input changed while staging: {name}")
        budget(work)
        run("quarto", "render", "--to", "html", cwd=work)
        run("quarto", "render", "papers", "--to", "html", cwd=work)
        build("build_human_reader_public_site", "--site", site)
        build("build_human_reader_public_site", "--site", site, "--check")
        status = site / "status/canonical-public-status.json"
        build("build_canonical_public_status", "--output", status)
        build("build_product_projections", "--output", site / "products", "--status", status)
        build("finalize_public_reading_routes", "--site", site)
        with assembled_site(work, build):
            budget(work)
            report = check_html(plan, root, site, diagnostics=work, environment=env,
                                check_resources=lambda: budget(work))
        if report["status"] != "pass":
            raise ValueError("local HTML rehearsal failed")
        if before != html_inputs(root, plan["checks"]) or inputs != sources(root):
            raise ValueError("declared inputs changed during rehearsal")
        summary = {"scope": "local diagnostic", "checks": len(report["units"]),
                   "files": len(report["site_sha256"]), "working_bytes_at_finish": budget(work)}
        for key in ("site_sha256", "input_sha256"):
            summary[key] = hashlib.sha256(json.dumps(report[key], sort_keys=True).encode()).hexdigest()
    print(json.dumps(dict(summary, status="pass", workspace_removed=True)))
