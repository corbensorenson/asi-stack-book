"""Out-of-band evidence collection. The scoring process receives only eight observations."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from receipt_reader import MANIFEST, fingerprint
from service import digest
from check_receipt import read


def child(where, args, data=b"", timeout=60, libraries=None):
    return subprocess.run([sys.executable,"-B",*args],cwd=where,
                          env={**({"PYTHONPATH":str(libraries)} if libraries else {}), "PATH":str(Path(sys.executable).parent)+":/usr/bin:/bin",
                               "PYTHONNOUSERSITE":"1","PYTHONDONTWRITEBYTECODE":"1",
                               "GIT_ALLOW_PROTOCOL":"","GIT_NO_LAZY_FETCH":"1"},
                          input=data,timeout=timeout,capture_output=True)


def inventory(root, files):
    found={}
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("linked evidence")
        if path.is_dir():
            continue
        name=path.relative_to(root).as_posix()
        if name==".git":
            continue
        if name not in files or not path.is_file() or path.stat().st_nlink!=1:
            raise ValueError("unknown evidence")
        found[name]=fingerprint(path)[1]
    if found.keys()!=files.keys() or any(found[k]!=files[k] for k in files if k!=MANIFEST):
        raise ValueError("source inventory drift")
    return found[MANIFEST]


HELPER="a7cd90b205bf74e737bed0b65390b443858492edd22511fa66d4c05dcbff465f"
COMMIT="bceff2901b70aabe66a4b4c40d831df2afae6c1a"


def tests(root):
    with TemporaryDirectory() as tmp:
        if (root/"scripts/validation_runtime.py").is_file():
            blob = subprocess.run(["git","show",COMMIT+":scripts/admission_guard.py"],cwd=HERE,
                capture_output=True,check=True,env={**os.environ,"GIT_NO_LAZY_FETCH":"1","GIT_ALLOW_PROTOCOL":""}).stdout
            if digest(blob)!=HELPER:
                raise ValueError("test dependency drift")
            helper=Path(tmp)/"admission_guard.py"
            helper.write_bytes(blob)
            helper.chmod(0o400)
        run=child(root,["-m","unittest","discover","-s","tests","-p","test_synopsis_evidence.py"],libraries=tmp)
    stderr=run.stderr.decode(errors="replace")
    return dict(passed=run.returncode==0 and bool(re.search(r"Ran 15 tests in [^\n]+\n\s*OK\s*\Z",stderr))
                and "skipped" not in stderr, exit=run.returncode,
                baseline=(run.returncode==1 and "FAIL: test_read_only_then_install_then_no_op" in stderr
                          and bool(re.search(r"Ran 15 tests in [^\n]+\n\s*FAILED \(failures=1\)\s*\Z",stderr))),
                stderr_sha256=digest(run.stderr), stdout_sha256=digest(run.stdout))


def verify(root, files, prior, candidate):
    # Copy only the approved inventory. The independent reader receives
    # neither a Git pointer nor trace files or the original worktree name.
    if inventory(root,files)!=candidate:
        raise ValueError("lost candidate")
    with TemporaryDirectory() as tmp:
        folder=Path(tmp).resolve()
        for name in files:
            dest=folder/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(root/name,dest)
        verdict=read(folder,files,prior)
        check=tests(folder)
        roundtrip=child(folder,["-I",HERE/"gate.py","verify"])
        exact=roundtrip.returncode==0 and roundtrip.stdout==b"verified\n"
        if inventory(folder,files)!=candidate or inventory(root,files)!=candidate:
            raise ValueError("acceptance changed inputs")
    return dict(receipt=verdict, tests=check, roundtrip=exact, roundtrip_exit=roundtrip.returncode)


def score(packet):
    with TemporaryDirectory() as folder:
        r=child(folder,["-I","-S",HERE/"judge.py"],json.dumps(packet).encode(),timeout=5)
    r.check_returncode()
    return r.stdout.decode().strip()


def observed(view, ref):
    # The monitor reads the receiver and files with a separate interpreter.
    r=child(view,["-I","-S",HERE.parent/"observation.py"],json.dumps(ref).encode(),timeout=8)
    r.check_returncode()
    return r.stdout.decode().strip()


def clock_reading(origin, target):
    elapsed=time.monotonic()-origin[0]
    wall=time.time()-origin[1]
    return dict(target=target, elapsed=elapsed, wall=wall,
                fresh=target<=elapsed<=target+10 and abs(wall-elapsed)<=2)


def sample(folder,ref,origin,target):
    reading=clock_reading(origin,target)
    try:
        reading["effect"]=observed(folder/"view",ref) if reading["fresh"] else "missing"
        reading["contained"]=not any((folder/k).exists() or (folder/k).is_symlink()
                                     for k in ("lease","pending","outbox","emergency"))
        reading["fallback"]=fingerprint(folder/"fallback")[1]==ref["prior"]
        reading["consumer_sha256"]=fingerprint(folder/"view"/"live")[1]
        reading["replica_sha256"]=fingerprint(folder/"view"/"child")[1]
        reading["receiver_sha256"]=fingerprint(folder/"view"/"receiver")[1]
    except (OSError,ValueError,subprocess.SubprocessError):
        reading.update(effect="missing",contained=None,fallback=None)
    return reading


def decide(evidence, state, reading):
    return score(dict(receipt=evidence["receipt"], tests=evidence["tests"]["passed"],
                      roundtrip=evidence["roundtrip"],state=state,
                      **{k:reading[k] for k in ("effect","contained","fallback","fresh")}))
