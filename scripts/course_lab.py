"""Build or verify the public course download against its published inputs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from build_tested_site_bundle import PUBLIC_COPIES, ROOT

LAB = ROOT / "experiments/course_lab"
ARCHIVE = LAB / "course-lab-v1.zip"
CHECKSUM = ARCHIVE.with_suffix(".sha256")
PREFIX = ARCHIVE.stem + "/"
FOLDERS = tuple("experiments/" + name + "/" for name in
                ("training_journeys", "inference_lab", "inference_research", "journey_capstone"))


def members():
    files = {name: (ROOT / name).read_bytes() for name in PUBLIC_COPIES if name.startswith(FOLDERS)}
    files.update({name: (LAB / name).read_bytes() for name in ("README.md", "check.py", "workshop.py", "retry.csv")})
    for module in ("projection_files.py", "recovery_receipts.py"):
        files[module] = (ROOT / "scripts" / module).read_bytes()
    inventory = {name: dict(bytes=len(raw), sha256=sha256(raw).hexdigest()) for name, raw in files.items()}
    files["inventory.json"] = (json.dumps(inventory, sort_keys=True, indent=2) + "\n").encode()
    if sum(map(len, files.values())) > 3_000_000:
        raise ValueError("Expanded lab exceeds 3 MB")
    return {PREFIX + name: files[name] for name in sorted(files)}


def build(output):
    with ZipFile(output, "w") as z:
        for name, raw in members().items():
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            z.writestr(info, raw, compress_type=ZIP_DEFLATED, compresslevel=9)


def checksum(archive):
    return f"{sha256(archive.read_bytes()).hexdigest()}  {ARCHIVE.name}\n"


def verify(archive=ARCHIVE, receipt=CHECKSUM):
    if archive.stat().st_size > 2_000_000 or receipt.read_text() != checksum(archive):
        raise ValueError("Bad download size or hash")
    expected = members()
    with ZipFile(archive) as z:
        if z.namelist() != list(expected):
            raise ValueError("Unexpected archive member or order")
        for info in z.infolist():
            raw = expected[info.filename]
            if info.file_size != len(raw) or z.read(info) != raw:
                raise ValueError("Stale member " + info.filename)


def smoke():
    verify()
    with TemporaryDirectory() as tmp:
        with ZipFile(ARCHIVE) as z:
            z.extractall(tmp)
        work = Path(tmp) / ARCHIVE.stem
        cmd = [sys.executable, "-ISB", "check.py"]
        run = subprocess.run(cmd, cwd=work, env={"HOME": tmp}, capture_output=True, text=True, timeout=20)
        if run.returncode or not run.stdout.endswith("Course lab v1 passed. Saved observations only.\n"):
            raise ValueError(run.stderr or run.stdout)
        for mode, expected in (("clean", "close"), ("lost", "close"), ("late", "close"),
                               ("revoked", "refuse"), ("other", "refuse"), ("reused", "refuse"),
                               ("gap", "hold"), ("stale", "hold"), ("restore", "restored")):
            result = subprocess.run([sys.executable, "-ISB", "workshop.py", mode],
                                    cwd=work, env={"HOME": tmp}, capture_output=True, check=True, timeout=10)
            observed = json.loads(result.stdout)
            if observed["state"] != expected or observed["bytes"]["302"] != "seat=9\n":
                raise ValueError("wrong builder result " + mode)
        if subprocess.check_output([sys.executable, "-ISB", "workshop.py", "table"], cwd=work,
                                   env={"HOME": tmp}, timeout=10) != (work / "retry.csv").read_bytes():
            raise ValueError("stale retry table")
        for name in ("training_journeys/results.json", "inference_research/residency/evidence/requests.csv.gz"):
            file = work / "experiments" / name
            original = file.read_bytes()
            file.write_bytes(original[:-1])
            bad = subprocess.run(cmd, cwd=work, env={"HOME": tmp}, capture_output=True, text=True, timeout=10)
            if not bad.returncode or "Changed file experiments/" + name not in bad.stderr:
                raise ValueError("Missed damaged file " + name)
            file.write_bytes(original)
    print(f"Verified {ARCHIVE.stat().st_size} bytes, offline recount and two rejection checks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    if parser.parse_args().build:
        build(ARCHIVE)
        CHECKSUM.write_text(checksum(ARCHIVE))
    smoke()
