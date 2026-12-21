"""Frozen checks from the papers and manual arithmetic, independent of the HTML."""
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import unittest

BASE = Path(__file__).resolve().parents[1]/"assets/architecture"
spec = spec_from_file_location("architecture_check", BASE/"compare.py")
guide = module_from_spec(spec)
spec.loader.exec_module(guide)
data = json.loads((BASE/"layers.json").read_bytes())
rows = guide.catalog(data)
q = "Qwen/Qwen"
d = "deepseek-ai/DeepSeek-"
g = "google/gemma-"
pair = [g+"2-27b", g+"3-27b-pt"]


class Architectures(unittest.TestCase):
    def test_evidence(self):
        ledger = json.loads((BASE/"sources.json").read_bytes())
        self.assertEqual(guide.catalog(dict(data,models=data["models"][::-1])),rows)
        self.assertEqual(sum(not r["config"] for r in rows.values()),8)
        for name,r in rows.items():
            if r["config"]:
                for field in ("config","card"):
                    source = ledger[name.split("/")[1]+":"+field]
                    self.assertEqual(source["url"],r[field])
                    self.assertRegex(source["sha256"],"^[a-f0-9]{64}$")
            self.assertEqual(r["id"],name)
        self.assertEqual({k for k,r in rows.items() if r["headline_b"] is None},
                         {d+"V3.2",d+"V2.5"})

    def test_qwen(self):
        a,b = [rows[q+"2-"+k] for k in ("7B","57B-A14B")]
        for r in (a,b):
            self.assertEqual((r["blocks"],r["width"],r["q_heads"],r["kv_heads"]),(28,3584,28,4))
        self.assertEqual([guide.matrices(a),guide.matrices(b),guide.matrices(b,True)],
                         [5703204864,55490641920,12331253760])
        self.assertNotEqual(guide.matrices(dict(b,top_k=64),True),12331253760)
        self.assertNotEqual(guide.matrices(dict(b,shared_width=40960)),55490641920)
        self.assertEqual([guide.cache(rows[q+k],4096,"bounded")//2**20
                          for k in ("-7B","2-7B","3-8B")],[2048,224,576])
        self.assertNotEqual(guide.cache(dict(a,kv_heads=28),4096,"bounded"),224*2**20)
        old,new = [rows[q+k+"-35B-A3B"] for k in ("3.5","4")]
        self.assertEqual(old["raw_schedule"],new["raw_schedule"])
        self.assertEqual((old["pattern"],new["pattern"],new["applications"]),("DDDA"*10,"DDDQ"*10,40))

    def test_partial_cycle(self):
        a,b = [rows[n] for n in pair]
        self.assertEqual((a["pattern"],b["pattern"]),("LG"*23,"LLLLLG"*10+"LL"))
        for policy,target in [("bounded",[2208,1056]),("full",[2944,3968])]:
            self.assertEqual([guide.cache(r,8192,policy)//2**20 for r in (a,b)],target)
        for k in ("E2B","E4B","12B-it","26B-A4B-it","31B-it"):
            r = rows[g+"4-"+k]
            self.assertEqual((r["head_dim"],r["global_dim_override"]),(256,512))
            self.assertIsNone(guide.cache(r,4096,"full"))
        self.assertIsNone(rows[g+"4-E4B"]["active_b"])

    def test_compression(self):
        for name,mixer in [("V3","M"),("R1","M"),("V3.2","S")]:
            r = rows[d+name]
            self.assertEqual((r["pattern"],r["moe_blocks"]),(mixer*61,58))
            self.assertIsNone(guide.cache(r,8192,"full"))
        self.assertEqual(rows[d+"V4-Flash"]["counts"],dict(W=2,C=21,H=20))
        self.assertEqual(rows[d+"V4-Pro"]["counts"],dict(C=30,H=31))
        a,b = [rows[d+"V4.1-Flash"+k] for k in ("","-1214")]
        self.assertEqual(a["pattern"],b["pattern"])
        self.assertEqual((a["blocks"],a["prefill_b"],a["decode_b"],a["aux_depth"]),(40,8,16,3))
        self.assertEqual(a["pattern"],"WW"+"E"*18+"U"*20)
        self.assertEqual(a["kv_sources"],[2,8,14,20])
        self.assertEqual(a["index_sources"],[2,8,14,20,24,28,32,36])
        self.assertEqual(38-len(a["index_sources"]),30)

    def test_loops(self):
        a,b = rows["ByteDance/Ouro-2.6B"],rows["tomg-group-umd/huginn-0125"]
        self.assertEqual((a["blocks"],guide.depth(a,4)),(48,192))
        self.assertEqual((guide.depth(b,32),guide.depth(b,8),b["execution"]),(132,36,"mean"))

    def test_corruption(self):
        for name,change in [(q+"-7B",dict(config=None)),(g+"4-E4B",dict(active_b=4.5)),
                           (q+"4-35B-A3B",dict(applications=160)),
                           (d+"V4-Pro",dict(blocks=62)),(pair[1],dict(pattern="LLLLLG"*10+"LG")),
                           (d+"V4.1-Flash",dict(aux_depth=0))]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                guide.catalog(dict(data,models=[dict(rows[name],**change)]))
        record = guide.compare(data,pair)
        self.assertIn("hardware",guide.verify(data,record)["unsupported"])
        for key,v in [("pair",["new","old"]),("retention","default"),("tokens",True),("bytes_per_element",4)]:
            with self.assertRaises(ValueError):
                guide.verify(data,dict(record,**{key:v}))
        for key,v in [("revision","old"),("kv_bytes",0)]:
            edited = deepcopy(record)
            edited["rows"][0][key]=v
            with self.assertRaises(ValueError):
                guide.verify(data,edited)

class SourceAgreement(unittest.TestCase):
    def test_release_labels_and_geometry(self):
        for suffix,heads,global_heads,effective,total,active in [
                ("E2B",1,1,2.3,5.1,None),("E4B",2,2,4.5,8,None),
                ("12B-it",8,1,None,11.95,None),("26B-A4B-it",8,2,None,25.2,3.8),
                ("31B-it",16,4,None,30.7,None)]:
            r = rows[g+"4-"+suffix]
            self.assertEqual((r["kv_heads"],guide.field(r,"global_kv_heads")["value"],
                              r["effective_b"],r["headline_b"],r["active_b"]),
                             (heads,global_heads,effective,total,active))
            self.assertEqual(guide.field(r,"kv_heads")["config_path"],"text_config.num_key_value_heads")
            self.assertEqual(guide.field(r,"global_kv_override")["config_path"],"text_config.num_global_key_value_heads")
            self.assertEqual(r["global_kv_override"],None if effective else global_heads)
        r = rows[q+"4-35B-A3B"]
        self.assertEqual([r[k] for k in ("headline_b","active_b","extra_lookup_b","extra_mtp_b")],[35,3,20,2])
        self.assertEqual(guide.field(r,"active_b")["evidence"],[r["card"]+"#L43"])
        self.assertEqual(r["evidence"]["alternative"]["active_b"],3.8)
        self.assertEqual(r["evidence"]["interpretation"]["raw"],"full_attention")
        self.assertEqual(r["evidence"]["interpretation"]["operation"],"Qwen Sparse Attention")

    def test_label_role(self):
        # Two values in one line must not license each other's claims.
        r=rows[q+"4-35B-A3B"]
        lines=[""]*42+["Parameters: 35B with 3B activated, plus 20B n-gram embedding and 2B MTP"]
        guide.card_label(r,"active_b",lines)
        with self.assertRaisesRegex(ValueError,"active_b"):
            guide.card_label(dict(r,active_b=35),"active_b",lines)
        r=rows[g+"4-12B-it"]
        lines=[""]*56+["| Property | 12B Unified | 31B Dense |","| **Total Parameters** | 11.95B | 30.7B |"]
        guide.card_label(r,"headline_b",lines)
        with self.assertRaisesRegex(ValueError,"headline_b"):
            guide.card_label(dict(r,headline_b=30.7),"headline_b",lines)

    def test_staged_review(self):
        candidate = deepcopy(data)
        r = candidate["models"][0]
        self.assertEqual(guide.stage_delta(data,candidate)[r["id"]]["fields"]["pattern"],"unchanged")
        r["pattern"] = "?"+r["pattern"][1:]
        self.assertEqual(guide.stage_delta(data,candidate)[r["id"]]["fields"]["pattern"],"incompatible")
        row=deepcopy(rows[g+"4-31B-it"])
        row["evidence"]["config_fields"]["kv_heads"]="vision_config.num_key_value_heads"
        with self.assertRaisesRegex(ValueError,"text_config"):
            guide.catalog(dict(data,models=[row]))

    def test_authored_numbers(self):
        import runpy
        render = runpy.run_path(str(BASE.parents[1]/"scripts/architecture_guide.py"))["project_facts"]
        text = (BASE/"chapter.md").read_text()
        self.assertIn("31B uses 16",render(text,data))
        with self.assertRaisesRegex(ValueError,"31B-it.kv_heads"):
            render(text.replace("31B-it.kv_heads-->16","31B-it.kv_heads-->8"),data)

class Comparison(unittest.TestCase):
    def test_pair_matrix(self):
        from itertools import combinations
        checked=0
        for x,y in combinations(rows,2):
            for mode in ("bounded","full"):
                trial=guide.compare(data,[x,y],8192,mode)
                self.assertEqual(trial,guide.verify(data,trial))
                for r in trial["rows"]:
                    self.assertEqual(r["kv_bytes"] is None,bool(r["kv_reasons"]),r["id"])
                checked+=1
        self.assertEqual(checked,2756)

    def test_scope(self):
        ids=[g+"3-12b-pt",g+"4-12B-it"]
        saved=guide.compare(data,ids,4097)
        self.assertEqual(saved["difference"]["global_kv_heads"],[8,1])
        self.assertEqual(saved["fields"]["global_dim"]["inherited"],[True,False])
        self.assertIn("tied-projection",saved["rows"][1]["kv_reasons"])
        changed=deepcopy(data)
        r=next(r for r in changed["models"] if r["id"]==ids[1])
        r["note"]+=" "
        guide.verify(changed,saved)
        r["global_kv_override"]=8
        with self.assertRaisesRegex(ValueError,"rows"):
            guide.verify(changed,saved)
        self.assertEqual(guide.compare(data,[d+"V4.1-Flash",d+"V4.1-Flash-1214"])["difference"],{})
        a=guide.compare(data,[q+"3.5-35B-A3B",q+"4-35B-A3B"])["difference"]
        self.assertEqual(a["extra_lookup_b"],[None,20])
        self.assertEqual(a["extra_mtp_b"],[None,2])

    def test_legacy_and_overrides(self):
        o,h="ByteDance/Ouro-2.6B","tomg-group-umd/huginn-0125"
        guide.verify(data,guide.legacy(data,[o,h]))
        for n,target in [(1,8),(8,36)]:
            saved=guide.compare(data,[o,h],overrides={o:4,h:n})
            a,b=[r["depth"] for r in saved["rows"]]
            self.assertEqual((a["selected_applications"],b["selected_applications"],b["expected_applications"]),(192,target,132))
            for bad in (dict(overrides={o:4,h:5}),dict(tokens=4097),dict(formula="unknown")):
                with self.assertRaises(ValueError):
                    guide.verify(data,saved|bad)
            saved["rows"][1]["depth"]["selected_applications"]=132
            with self.assertRaises(ValueError):
                guide.verify(data,saved)
