"""Exercise retention on invented data in a fresh temporary directory only."""
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
import calibrate as c


def visit(kind):
    first=c.response("badge")
    transfer=c.response("lamp")
    if kind=="confident_error":
        transfer.update(action=0,expr=0,confidence=.95)
    return dict(study="fictional",experience="new",edition="practice-1",
                retain=True,aggregate=True,first=first,first_place="requirement",
                elapsed=176,useful_at=93,confidence=.8,help=[],
                accommodation="large type",navigation="wrong anchor" if kind=="missed" else None,
                missing_fact="current permission bit if absent",reversal=first["edit"],
                follow_up=None if kind=="missed" else transfer,
                hours=None if kind=="missed" else 28)


def retain(folder, code, record, comment=None):
    if not record["retain"]:
        return False
    if record["study"]!="fictional" or code not in ("A","B","C","D"):
        raise ValueError("Fictional rehearsal only")
    with (folder/(code+".json")).open("x") as fh:
        json.dump(record,fh)
    if comment:
        with (folder/(code+".comment")).open("x") as fh:
            fh.write(comment)
    return True


def withdraw(folder,code):
    if code not in ("A","B","C","D"):
        raise ValueError("Unknown rehearsal code")
    for suffix in (".json",".comment"):
        (folder/(code+suffix)).unlink(missing_ok=True)


def count(records, allocated):
    if len(records)>allocated:
        raise ValueError("Impossible denominator")
    total=Counter(allocated=allocated,withdrawn=allocated-len(records))
    for row in records:
        if not row["retain"]:
            raise ValueError("Consent withdrawn")
        total["initial"]+=c.score("badge",row["first"])["joint"]
        total["navigation_issue"]+=int(bool(row["navigation"]))
        if row["follow_up"] is None or not 24<=row["hours"]<=48:
            total["missed"]+=1
            continue
        grade=c.score("lamp",row["follow_up"])
        total["followed"]+=1
        total["joint"]+=grade["joint"]
        total["confident_error"]+=int(not grade["original"] and row["follow_up"]["confidence"]>=.9)
    return dict(total)


def releasable(authorization,records,counts):
    if (not authorization or any(not r["aggregate"] for r in records)
            or count(records,counts["allocated"])!=counts
            or min(counts.get("joint",0),len(records)-counts.get("joint",0))<10):
        return None
    return {k:counts[k] for k in ("allocated","joint")}


def rehearse():
    with TemporaryDirectory(prefix="fictional readers ") as d:
        folder=Path(d)
        if retain(folder,"A",dict(visit("correct"),retain=False)) or list(folder.iterdir()):
            raise ValueError("Unconsented write")
        for code,kind in zip("ABCD",("correct","confident_error","withdrawn","missed")):
            retain(folder,code,visit(kind),"optional" if code=="C" else None)
        withdraw(folder,"C")
        if list(folder.glob("C.*")):
            raise ValueError("Withdrawal failed")
        records=[json.loads(p.read_bytes()) for p in folder.glob("*.json")]
        result=count(records,4)
        if releasable(False,records,result) or releasable(True,records,result):
            raise ValueError("Unauthorized or small disclosure")
        for code in "ABD":
            withdraw(folder,code)
        if list(folder.iterdir()):
            raise ValueError("Retention period exceeded")
        return result


if __name__=="__main__":
    print("Fictional only, no human measurement or release.",rehearse())
