"""Local rehearsals must never accumulate or sweep earlier work."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import book_rehearsal as local
import validation_runtime as runtime


class RehearsalTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.work = self.root / "build/.book-rehearsal"
        self.keep = self.root / "build/previous/report"
        self.keep.parent.mkdir(parents=True)
        self.keep.write_text("retained")
        reader = self.root / "editions/reader_manuscript/current/_book/index.html"
        reader.parent.mkdir(parents=True)
        reader.touch()

    def tearDown(self):
        self.assertEqual(self.keep.read_text(), "retained")

    def test_nested_product_failure_leaves_outer_lease_intact(self):
        with local.workspace(self.root) as book:
            saved = book / "outer"
            saved.write_text("retained")
            with self.assertRaises(KeyboardInterrupt), local.workspace(self.root, product_check=True) as products:
                (products / "partial").touch()
                signal.raise_signal(signal.SIGTERM)
            self.assertFalse(products.exists())
            self.assertEqual(saved.read_text(), "retained")
        self.assertFalse(book.exists())

    def test_exclusive_and_abandoned(self):
        with local.workspace(self.root):
            with self.assertRaisesRegex(ValueError, "active or interrupted"), local.workspace(self.root):
                self.fail()
        self.work.mkdir()
        old = self.work / "unclassified"
        old.touch()
        with self.assertRaisesRegex(ValueError, "active or interrupted"), local.workspace(self.root):
            self.fail()
        self.assertTrue(old.exists())

    def test_unconfirmed_shutdown_preserves_workspace_and_prevents_retry(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(runtime.CleanupPending), local.workspace(self.root) as work:
            (work / "writer").touch()
            raise runtime.CleanupPending("still running")
        self.assertTrue((work / "writer").exists())
        with self.assertRaisesRegex(ValueError, "interrupted"), local.workspace(self.root):
            self.fail("reused potentially active files")

    def test_render_owner_loss_stops_writes_and_distinguishes_hard_stops(self):
        # Use the normal phase runner with a small, signal-resistant local
        # renderer. Never open the browser or touch the project's real site.
        payload = """
import os, signal, tempfile, time
from pathlib import Path
signal.signal(signal.SIGTERM, signal.SIG_IGN)
assert Path(tempfile.gettempdir()) == Path.cwd() / '.tmp'
Path('ready.tmp').write_text(str(os.getpid()))
Path('ready.tmp').rename('ready')
time.sleep(3)
Path('late').touch()
time.sleep(15)
"""
        source = f"""
import sys
from pathlib import Path
sys.path.insert(0, {str(Path(local.__file__).parent)!r})
import book_rehearsal as r
guard = r.execute_guarded
def run(command, **options):
    assert command[0] in ('node', 'quarto')
    code = 'print("probe")' if command[0] == 'node' else {payload!r}
    return guard([sys.executable, '-B', '-c', code], **options)
r.execute_guarded = run
r.sources = lambda root: {{}}
r.rehearse(Path.cwd(), lambda *args, **kwargs: {{'checks': []}}, lambda *args: {{}}, None)
"""
        for stop in (signal.SIGTERM, signal.SIGKILL):
            with self.subTest(stop=stop), subprocess.Popen(
                [sys.executable, "-B", "-c", source], cwd=self.root,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            ) as parent:
                child = None
                try:
                    ready = self.work / "ready"
                    deadline = time.monotonic() + 10
                    while not ready.exists() and parent.poll() is None and time.monotonic() < deadline:
                        time.sleep(.02)
                    child = int(ready.read_text())
                    parent.send_signal(stop)
                    self.assertNotEqual(0, parent.wait(timeout=8))
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline:
                        try:
                            os.kill(child, 0)
                        except ProcessLookupError:
                            child = None
                            break
                        time.sleep(.02)
                    self.assertIsNone(child)
                    self.assertFalse((self.work / "late").exists())
                    self.assertEqual(stop == signal.SIGKILL, self.work.exists())
                finally:
                    if parent.poll() is None:
                        parent.kill()
                    if child is not None:
                        try:
                            os.kill(child, signal.SIGKILL)
                        except ProcessLookupError:
                            pass

    def test_linked_workspace_and_unrelated_target(self):
        self.work.symlink_to(self.keep.parent)
        with self.assertRaises(ValueError), local.workspace(self.root):
            self.fail()
        self.work.unlink()
        with local.workspace(self.root) as work:
            (work / "outside").symlink_to(self.keep.parent)
        self.assertFalse(self.work.exists())

    def test_refuse_replaced_root(self):
        with self.assertRaisesRegex(ValueError, "changed during run"), local.workspace(self.root) as work:
            work.rename(work.with_name("old"))
            work.mkdir()
            (work / "other").touch()
        self.assertTrue((self.work / "other").exists())

    def test_only_regular_file_payloads_and_incoming_bytes_count(self):
        with local.workspace(self.root) as work:
            nested = work / "nested"
            nested.mkdir()
            (nested / "empty").mkdir()
            (nested / "receipt").write_bytes(b"abc")
            (work / "shortcut").symlink_to(nested, target_is_directory=True)
            (nested / "cycle").symlink_to(work, target_is_directory=True)
            self.assertEqual(local.budget(work, incoming=7), 10)

    def test_free_space_and_growth(self):
        with patch.object(local.shutil, "disk_usage") as disk:
            disk.return_value.free = 0
            with self.assertRaisesRegex(ValueError, "free"), local.workspace(self.root):
                self.fail()
        self.assertFalse(self.work.exists())
        with self.assertRaisesRegex(ValueError, "exceeded"), local.workspace(self.root) as work:
            with (work / "large").open("wb") as sparse:
                sparse.truncate(2 * runtime.GIB + 1)
            local.budget(work)
        self.assertFalse(self.work.exists())

    def test_combined_limit_and_preflight_preserve_the_prior_site(self):
        mirror = self.root / "temporary-mirror"
        mirror.mkdir()
        with local.workspace(self.root) as work, patch.object(runtime, "GIB", 1024 * 1024):
            with (work / "draft").open("wb") as output:
                output.truncate(runtime.GIB)
            with self.assertRaisesRegex(ValueError, "exceeded"):
                local.budget(work, mirror, incoming=runtime.GIB + 1)
            with (mirror / "site").open("wb") as output:
                output.truncate(runtime.GIB + 1)
            local.budget(work)
            local.budget(mirror)
            with self.assertRaisesRegex(ValueError, "exceeded"):
                local.budget(work, mirror)
            with patch.object(local.shutil, "disk_usage") as disk:
                disk.return_value.free = 4 * runtime.GIB + 1
                with self.assertRaisesRegex(ValueError, "free"):
                    local.budget(work, incoming=2)

    def test_running_phase_stops_even_after_closing_output(self):
        for closed in (True, False):
            with self.subTest(closed=closed), patch.object(runtime, "GIB", 1024 * 1024):
                with local.workspace(self.root) as work:
                    script = (
                        "import os,time,pathlib; print('started',flush=True); "
                        + ("os.close(1); os.close(2); " if closed else "")
                        + "pathlib.Path('pid').write_text(str(os.getpid())); "
                          "open('large','wb').truncate(3*1024*1024); time.sleep(30)"
                    )
                    started = time.monotonic()
                    with self.assertRaisesRegex(ValueError, "exceeded"):
                        local.execute_guarded([sys.executable, "-c", script], source_root=self.root,
                                      cwd=work, log=work / "log",
                                      timeout=12, check_resources=lambda: local.budget(work))
                    self.assertLess(time.monotonic() - started, 10)
                    self.assertEqual("started\n", (work / "log").read_text())
                    with self.assertRaises(ProcessLookupError):
                        local.os.kill(int((work / "pid").read_text()), 0)
                self.assertFalse(self.work.exists())

    def test_finder_race_only_retries_late_metadata(self):
        original = local.os.rmdir
        for name in (".DS_Store", "another-file"):
            site = self.work / "_site"
            site.mkdir(parents=True)
            owned = self.work.lstat()
            def insert_then_remove(path, *args, **kwargs):
                if Path(path).name == "_site" and not inserted:
                    (site / name).touch()
                    inserted.append(name)
                return original(path, *args, **kwargs)
            inserted = []
            with patch.object(local.sys, "platform", "darwin"), patch.object(local.os, "rmdir", insert_then_remove):
                if name == ".DS_Store":
                    local.remove_workspace(self.work, owned)
                    self.assertFalse(self.work.exists())
                else:
                    with self.assertRaises(OSError):
                        local.remove_workspace(self.work, owned)
                    self.assertTrue((site / name).exists())
            self.assertEqual([name], inserted)

    def invoke(self, status="passed", *, change=False, checks="pass"):
        def phase(command, *, source_root, cwd, log, timeout, check_resources, environment):
            check_resources()
            self.assertEqual(self.root, source_root)
            self.assertEqual(self.work if command[0] == "quarto" else self.root, cwd)
            self.assertEqual(self.work / ".tmp", Path(environment["TMPDIR"]))
            self.assertTrue(log.is_relative_to(self.work))
            if command[0] == "quarto":
                (self.work / "_site").mkdir(exist_ok=True)
                (self.work / "_site/index.html").touch()
            log.write_text("diagnostic")
            if status == "interrupt":
                signal.raise_signal(signal.SIGTERM)
            return {"status": "passed" if status == "truncated" else status, "log_truncated": status == "truncated"}

        def review(plan, root, site, *, diagnostics, check_resources, environment):
            check_resources()
            self.assertEqual(site.parent, self.work)
            (diagnostics / "report").touch()
            return dict(status=checks, units=[{}], site_sha256={"x":"y"}, input_sha256={})

        out = io.StringIO()
        with patch.object(local, "execute_guarded", side_effect=phase), patch.object(local, "sources", return_value={}), redirect_stdout(out), redirect_stderr(out):
            states = iter([{}, {"changed": True} if change else {}])
            local.rehearse(self.root, lambda *a, **kw: {"checks":[]}, lambda *a: next(states), review)
        return json.loads(out.getvalue().splitlines()[-1])

    def test_mirror_isolated_and_permissions_restored(self):
        original = tempfile.mkdtemp
        with patch.object(local.sys, "platform", "darwin"), local.workspace(self.root) as work, patch.object(
                local.tempfile, "mkdtemp", side_effect=lambda **kw: original(dir=self.root)):

            site = work / "_site"
            site.mkdir(mode=0o700)
            (site / ".DS_Store").touch()
            (site / "index.html").write_text("book")
            def build(script, flag, target, mode, *, extra):
                self.assertEqual(extra, (target.parent,))
                self.assertFalse(site.exists())
                self.assertFalse((target / ".DS_Store").exists())
                self.assertEqual("book", (target / "index.html").read_text())
                (target / "latest").mkdir()
            with self.assertRaisesRegex(ValueError, "inspection"), local.assembled_site(work, build):
                self.assertFalse(site.stat().st_mode & 0o222)
                self.assertFalse((site / "latest").stat().st_mode & 0o222)
                raise ValueError("inspection failed")
            self.assertEqual(site.stat().st_mode & 0o777, 0o700)
            self.assertFalse(Path((work / "mirror-location.txt").read_text().strip()).exists())

    def test_twice_no_sites_or_reports_retained(self):
        for _ in range(2):
            self.assertTrue(self.invoke()["workspace_removed"])
            self.assertEqual(list(self.work.parent.iterdir()), [self.keep.parent])

    def test_failure_timeout_termination_and_drift(self):
        previous = signal.getsignal(signal.SIGTERM)
        for status in ("failed", "timed_out", "interrupt", "truncated"):
            with self.assertRaises(KeyboardInterrupt if status == "interrupt" else ValueError):
                self.invoke(status)
            self.assertFalse(self.work.exists())
            self.assertEqual(signal.getsignal(signal.SIGTERM), previous)
        with self.assertRaisesRegex(ValueError, "HTML rehearsal"):
            self.invoke(checks="fail")
        with self.assertRaisesRegex(ValueError, "inputs changed"):
            self.invoke(change=True)
        self.assertFalse(self.work.exists())

    def test_mac_browser_choice_is_local_and_respects_override(self):
        key = "PLAYWRIGHT_CHROMIUM_EXECUTABLE"
        with patch.dict(local.os.environ, {}), patch.object(local.sys, "platform", "darwin"), \
             patch.object(local.os, "access", return_value=True), patch.object(Path, "is_file", return_value=True):
            local.os.environ.pop(key, None)
            with self.assertRaises(KeyboardInterrupt), local.local_browser():
                self.assertIn("Google Chrome.app", local.os.environ[key])
                raise KeyboardInterrupt()
            self.assertNotIn(key, local.os.environ)
            local.os.environ[key] = "/explicit/path"
            with local.local_browser():
                self.assertEqual(local.os.environ[key], "/explicit/path")
            self.assertEqual(local.os.environ[key], "/explicit/path")

    def test_missing_browser_fails_before_copy_or_render(self):
        calls = []

        def fail_probe(command, *, source_root, cwd, log, timeout, check_resources, environment):
            calls.append(tuple(command))
            self.assertEqual(timeout, 45)
            log.write_text("missing browser")
            return {"status": "failed"}

        with patch.object(local, "execute_guarded", side_effect=fail_probe), \
             patch.object(local, "sources", side_effect=AssertionError("started staging before probe")), \
             redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()), self.assertRaisesRegex(ValueError, "failed"):
            local.rehearse(self.root, lambda *a, **kw: {"checks": []}, None, None)
        self.assertEqual(calls, [("node", "scripts/validate_public_reading_routes_browser.js", "--probe-browser")])
        self.assertFalse(self.work.exists())
