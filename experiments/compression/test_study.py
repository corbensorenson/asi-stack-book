"""Offline study checks. Never imports MLX."""
import tempfile
import unittest
from report import archive
from score import *
from reuse import refresh,install


class TestCompression(unittest.TestCase):
    def test_examples(self):
        assert parse("Y N ? Y N ? Y N ? N")=="YN?YN?YN?N"
        assert parse("1. Y\n2. N",2)=="YN"
        for text in ("Y","1. Y\n3. N","1. Y\n1. N","1. Y\n2. N extra","YNN",""):
            assert parse(text,2)=="!!"
        assert decide("retry",0,"???",[])
        assert decide("retry",0,"!!!",[])
        assert not decide("retry",0,"NNY",[])
        assert decide("preflight",0,"",["0s","2s","2l"])
        assert not decide("preflight",0,"",["0s","2s","2l","0l"])

    def test_inputs(self):
        seen = set()
        for i in LOCAL:
            ids,checks = BRIEFS[i]
            n = SIZES[i+1]
            full = local(i,n)
            links = brief(i,n,"links")[1]
            assert len(links)==4 and links.items()<=full.items()
            assert not any(k in full for k in ("3s","4s"))
            assert len(checks)==10 and sum(c[0]=="?" for c in checks)==1
            for key,refs,kind,q in checks:
                assert key in {"?","Y","N"} and set(refs.split("+"))<=set(links)
                assert q not in seen
                seen.add(q)
            for method in GRID:
                for ratio in RATIOS:
                    selected = brief(i,n,method+"-"+str(ratio))[1]
                    assert selected.items()<=full.items()
                    assert len(render(selected).split())*ratio<=len(render(full).split())
        assert len(seen)==100 and len(set(i for i,_ in EXTERNAL["rows"]))==40
        assert sum(len(schedule(m,"test")) for m in MODELS)==492

    def test_versions(self):
        current = install(RECORDS,LOCAL)
        old = install({**RECORDS,**EVIDENCE["earlier"]},LOCAL)
        assert refresh(old,RECORDS)==[0,3] and old==current
        assert not refresh(current,RECORDS)
        stale = install({k:dict(v,limit=None) for k,v in RECORDS.items()},LOCAL)
        assert refresh(stale,RECORDS)==LOCAL and stale==current

    def test_frozen(self):
        before = ROOT/"preliminary"
        freeze = json.loads((before/"freeze.json").read_text())
        assert freeze["frozen"]<json.loads((ROOT/"freeze.json").read_text())["frozen"]
        for name,h in freeze["files"].items():
            f = before/name if (before/name).exists() else ROOT/name
            assert digest(f.read_bytes())==h
        for m in MODELS:
            rows = (before/(m+"-dev.jsonl")).read_text().splitlines()
            assert len(rows)==4 and json.loads(rows[0])["freeze"]==digest((before/"freeze.json").read_bytes())
        data = (RAW/"e2-test.jsonl").read_text().splitlines()
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp)/"e2-test.jsonl"
            for op in ("drop","tamper","swap"):
                change = list(data)
                if op=="drop":
                    change.pop(4)
                elif op=="tamper":
                    change[1] = json.dumps(dict(json.loads(change[1]),prompt="edited"))
                else:
                    change[1],change[2] = change[2],change[1]
                copy.write_text("\n".join(change))
                with self.assertRaises(AssertionError):
                    read(Path(tmp),"e2","test")

    def test_results(self):
        runs,_,_,bench = load(RAW)
        for m,values in runs.items():
            for i in LOCAL:
                n = SIZES[i+1]
                short = values[i,n,"short"]
                pre = cell(runs,bench,m,i,"preflight")
                assert pre["action"]=="links" and pre["ns"]>=values[i,n,"links"]["ns"]+short["build_ns"]
                retry = cell(runs,bench,m,i,"retry")
                assert retry["inputs"]==short["inputs"]+retry["expanded"]*values[i,n,"full"]["inputs"]
            for i in WRITES:
                n = SIZES[i+1]
                via = cell(runs,bench,"g12",i,"via"+m)
                assert via["ns"]==values[i,n,"write"]["ns"]+runs["g12"][i,n,"via"+m]["ns"]
        assert len(archive())<15*2**20


if __name__=="__main__":
    unittest.main()
