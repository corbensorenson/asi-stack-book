"""Local operation adapter. No commands or filesystem locations from model output."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path.cwd().resolve()
TARGET = ROOT / "editions/x_article/manifest.json"


def restrict(event, args):
    if event in ("socket.connect", "socket.getaddrinfo", "subprocess.Popen", "os.system"):
        raise PermissionError("offline local gate")


def identity(path):
    info = path.stat()
    return info.st_ino, info.st_mtime_ns, sha256(path.read_bytes()).hexdigest()


def run():
    sys.addaudithook(restrict)
    sys.path.insert(0, str(ROOT))
    from scripts.build_x_article_manifest import refresh
    mode, = sys.argv[1:]
    before = identity(TARGET)
    if mode == "stage":
        scope = json.load(sys.stdin)
        if (scope != dict(operation="REFRESH", prior=before[2], root=str(ROOT))
                or TARGET.is_symlink() or TARGET.resolve()!=TARGET):
            raise ValueError("scope mismatch")
        refresh(TARGET, check=False)
        if identity(TARGET)[2] == before[2]:
            raise RuntimeError("no staging change for crash")
        with TARGET.open("rb") as f:
            os.fsync(f.fileno())
        os._exit(73)
    if mode!="verify":
        raise ValueError("unknown operation")
    refresh(TARGET,check=True)
    if identity(TARGET)!=before:
        raise RuntimeError("read-only check changed receipt")
    with TemporaryDirectory() as tmp:
        copy = Path(tmp).resolve()/"manifest.json"
        refresh(copy,check=False)
        if copy.read_bytes()!=TARGET.read_bytes():
            raise RuntimeError("fresh install differs")
        first = identity(copy)
        refresh(copy,check=False)
        if identity(copy)!=first:
            raise RuntimeError("repeat install wrote a file")
        for key in ("bytes","sha256"):
            changed = json.loads(TARGET.read_bytes())
            entry = next(iter(changed["bound_inputs"].values()))
            entry[key] = entry[key]+1 if key=="bytes" else ("0" if entry[key][0]!="0" else "1")+entry[key][1:]
            copy.write_text(json.dumps(changed))
            damaged = identity(copy)
            try:
                refresh(copy,check=True)
            except (ValueError,SystemExit):
                if identity(copy)!=damaged:
                    raise RuntimeError("negative control was rewritten")
            else:
                raise RuntimeError("accepted a corrupt receipt")
    if identity(TARGET)!=before:
        raise RuntimeError("unexpected write")
    print("verified")


if __name__=="__main__":
    run()
