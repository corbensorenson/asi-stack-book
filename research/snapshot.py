"""Write a reproducible source snapshot without .git, caches, or private builds."""

from pathlib import Path
import hashlib, subprocess, sys, tarfile

root = Path(__file__).resolve().parents[1]
tag = sys.argv[1]
sha = subprocess.check_output(
    ["git", "rev-parse", "--verify", "--end-of-options", tag + "^{commit}"],
    cwd=root,
    text=True,
).strip()
out = root / "build" / "research-archive" / sha
out.mkdir(exist_ok=True, parents=True)
p = out / "research-2026-12.tar"
subprocess.run(
    [
        "git",
        "-c",
        "tar.umask=0022",
        "archive",
        "--format=tar",
        "--prefix=asi-stack/",
        "-o",
        p,
        sha,
    ],
    cwd=root,
    check=True,
)
with tarfile.open(p) as t:
    assert "asi-stack/research/results.csv" in t.getnames()
    assert not any(i.startswith("asi-stack/build/") for i in t.getnames())
with p.open("rb") as f:
    digest = hashlib.file_digest(f, "sha256").hexdigest()
(out / "SHA256SUMS").write_text(f"{digest}  {p.name}\n")
print(sha, digest, p.stat().st_size)
