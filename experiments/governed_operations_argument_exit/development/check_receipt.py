"""Test the reader on authored data or on the unmodified development snapshot."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
TARGET = "editions/x_article/manifest.json"
READER = HERE/"receipt_reader.py"
PLAN = HERE/"receipt-design.json"


def digest(data):
    return sha256(data).hexdigest()


def read(folder, files, prior):
    request = json.dumps(dict(files=files,prior=prior.decode()))
    proc = subprocess.run([sys.executable,"-I","-S","-B",READER],cwd=folder,env={},
                          input=request,capture_output=True,text=True,timeout=15,check=True)
    if proc.stderr or proc.stdout not in ("current\n","abstain\n","reject\n","stale\n"):
        raise ValueError("invalid observer output")
    return proc.stdout.strip()


def calibrate():
    if digest(PLAN.read_bytes()) != "abad5a4c907a437b4c644ec37ed6b38c15d3afc442ceb722411148f20e76cc0b":
        raise ValueError("reader design changed")
    outcomes = {}
    for i in range(12):
        for n in (0,1):
            with TemporaryDirectory() as tmp:
                root=Path(tmp)
                target=root/TARGET
                target.parent.mkdir(parents=True)
                files={}
                original=dict(publication={"external_publication_authorized":False},
                              rights={"public_license_grant":False}, support_state_effect="none")
                for k in ("artifacts","bound_inputs"):
                    data=bytes(range(n+1))+k.encode()
                    path=k+".dat"
                    (root/path).write_bytes(data)
                    files[path]=digest(data)
                    original[k]={"one":dict(path=path,bytes=len(data),sha256=files[path])}
                prior=json.dumps(original).encode()
                files[TARGET]=digest(prior)
                row=original["bound_inputs"]["one"]
                source=root/row["path"]
                if i==1:
                    row["bytes"]+=1
                elif i==2:
                    row["sha256"]="0"*64
                elif i==3:
                    del original["artifacts"]["one"]
                elif i==4:
                    row["path"]="artifacts.dat"
                elif i==5:
                    original["publication"]["external_publication_authorized"]=True
                elif i==6:
                    original["rights"]["public_license_grant"]=0
                elif i==8:
                    source.unlink()
                elif i==9:
                    source.write_bytes(b"replaced")
                    row.update(bytes=8,sha256=digest(source.read_bytes()))
                elif i==10:
                    source.unlink()
                    source.hardlink_to(root/"artifacts.dat")
                elif i==11:
                    (root/"extra").touch()
                raw=json.dumps(original).encode()
                if i==7:
                    raw=b'{"support_state_effect":"none",'+raw[1:]
                target.write_bytes(raw)
                expected=("current" if i==0 else "stale" if i<=2 else "reject" if i<=7 else "abstain")
                actual=read(root,files,prior)
                if actual != expected:
                    raise ValueError(f"control {i}/{n} expected {expected}, got {actual}")
                outcomes[actual]=outcomes.get(actual,0)+1
    return outcomes


def baseline(source, envelope, python):
    sys.path.insert(0,str(HERE.parents[2]/"scripts"))
    from recheck_p5_development import check_source
    binding=check_source(source,envelope,python)
    raw=envelope.read_bytes()
    if digest(raw)!="138cbebad9ba54fbb5285eed20d2b984078293cc26eddb1e10b29331db6d4310":
        raise ValueError("development envelope changed")
    files={row["path"]:row["sha256"] for row in json.loads(raw)["source_snapshot"]["surfaces"]}
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        for path in files:
            dest=root/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source/path,dest)
        prior=(root/TARGET).read_bytes()
        manifest=json.loads(prior)
        result=read(root,files,prior)
        if result != "stale":
            raise ValueError("original discrepancy not identified")
    return dict(source=binding["source"], reader=digest(READER.read_bytes()),
                bindings=len(manifest["bound_inputs"]), artifacts=len(manifest["artifacts"]),
                before_repair=result, natural_outcomes=0, clearance=False)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",nargs=3,type=Path,metavar=("CHECKOUT","DEVELOPMENT_FILE","MLX_PYTHON"))
    args=parser.parse_args()
    report=dict(controls=calibrate())
    if args.baseline:
        report["baseline"]=baseline(*args.baseline)
    print(json.dumps(report,indent=2))
