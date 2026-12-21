"""Offline comparisons from reviewed profiles. Python 3.12. No model code or networking."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
LIMIT = "Throughput and quality need matched workload, hardware, runtime and independent grades."


def require(test, reason):
    if not test:
        raise ValueError(reason)


def catalog(data):
    require(data["schema"]=="architecture/1","Unsupported dataset")
    rows = {}
    for r in data["models"]:
        name = r["id"]
        require(name not in rows and re.fullmatch("[a-f0-9]{40}",r["revision"]),name)
        rows[name] = r
        if r["config"]:
            prefix = "https://huggingface.co/"+name+"/blob/"+r["revision"]+"/"
            require(r["config"]==prefix+"config.json" and r["card"]==prefix+"README.md",name)
        else:
            require(r["family"]=="Gemma" and r["references"] and not r["card"],"Unbound source")
        if name.startswith("google/gemma-4-"):
            for k,path in r["evidence"]["config_fields"].items():
                require(path.startswith("text_config."),name+" "+k+" requires text_config")
        seq = r["pattern"]
        require(len(seq)==r["blocks"] and dict(Counter(seq))==r["counts"]
                and set(seq)<=set(data["legend"]),name+" schedule")
        raw = r["raw_schedule"]
        if isinstance(raw,list):
            if isinstance(raw[0],str):
                labels = dict(D="linear_attention",G="full_attention",L="sliding_attention",
                              Q="full_attention",A="full_attention")
                require(raw==[labels[x] for x in seq],name+" raw order")
            else:
                require(raw[:len(seq)]==[dict(W=0,C=4,H=128,E=2,U=1)[x] for x in seq]
                        and len(raw)-len(seq)==r["aux_depth"],name+" tail")
        require(depth(r,r["passes"] or 1)==r["applications"],name+" applications")
        if r["pool"]:
            require(0<r["top_k"]<=r["pool"] and 0<r["moe_blocks"]<=r["blocks"]
                    and r["moe_start"]==1+r["blocks"]-r["moe_blocks"],name+" routing")
        if r["effective_b"] is not None:
            require(r["active_b"] is None,name+" effective vs active")
    return rows


def depth(row, passes):
    require(type(passes)==int and passes>0,"Expected positive whole passes")
    return row["blocks"]+row["loop_core"]*(passes-1)


def matrices(r, active=False):
    """Gated FFN weights only, for the two matched Qwen2 checkpoints."""
    if r["id"] not in ("Qwen/Qwen2-7B","Qwen/Qwen2-57B-A14B"):
        return None
    f = r["dense_width"] or r["shared_width"]+r["expert_width"]*r["top_k" if active else "pool"]
    return 3*r["width"]*f*r["blocks"]


def cache(r,tokens,retention):
    require(type(tokens)==int and 1<=tokens<=1048576 and retention in ("bounded","full"),"Bad cache input")
    if (set(r["pattern"])-set("GL") or r["kv_shared_layers"] or r["loop_core"] or
            r["global_dim_override"] or r["attention_k_eq_v"] or
            r["context_limit"] and tokens>r["context_limit"]):
        return None
    slots = sum(min(tokens,r["window"]) if x=="L" and retention=="bounded" else tokens for x in r["pattern"])
    return 4*slots*r["head_dim"]*r["kv_heads"]


def compare(data, pair, tokens=8192, retention="bounded"):
    require(type(pair)==list and len(pair)==2,"Two exact IDs required")
    lookup = catalog(data)
    require(all(name in lookup for name in pair),"Unknown checkpoint")
    a,b = [lookup[k] for k in pair]
    def one(r):
        n = cache(r,tokens,retention)
        return dict(id=r["id"],revision=r["revision"],blocks=r["blocks"],pattern=r["pattern"],
                    applications=r["applications"],execution=r["execution"],kv_bytes=n,
                    ffn_stored=matrices(r),ffn_selected=matrices(r,True),
                    evidence=[u for u in [r["config"],r["card"],*r["references"]] if u],
                    unavailable=r["evidence"]["unresolved"]+([] if n is not None else ["plain KV formula"]))
    return dict(formula="architecture/1",snapshot=data["as_of"],pair=pair,tokens=tokens,
                retention=retention,bytes_per_element=2,sequences=1,rows=[one(a),one(b)],
                difference={k:[a[k],b[k]] for k in ("blocks","width","pattern","pool","top_k","kv_heads",
                    "head_dim","applications","headline_b","basis","active_b","prefill_b","decode_b") if a[k]!=b[k]},
                unsupported=LIMIT)


def verify(data, record):
    expected = compare(data,record["pair"],record["tokens"],record["retention"])
    require(json.dumps(expected,sort_keys=True)==json.dumps(record,sort_keys=True),
            "Changed comparison, input contract or source revision")
    return expected


def audit_sources(data,folder):
    ledger = json.loads((ROOT/"sources.json").read_bytes())
    count = 0
    for name,r in catalog(data).items():
        if not r["config"]:
            continue
        for ext,kind in [("json","config"),("md","card")]:
            key = name.split("/")[1]
            raw = (folder/(key+"."+ext)).read_bytes()
            item = ledger[key+":"+kind]
            require(item["url"]==r[kind] and sha256(raw).hexdigest()==item["sha256"],name+" changed "+kind)
            count += 1
            if kind=="card":
                for key,url in r["evidence"].get("labels",{}).items():
                    link,line = url.rsplit("#L",1)
                    require(link==r["card"] and str(r[key])+"B" in raw.decode().splitlines()[int(line)-1],
                            name+" changed "+key+" at "+url)
                continue
            obj = json.loads(raw)
            for field,path in r["evidence"]["config_fields"].items():
                val = obj
                for part in path.split()[0].split("."):
                    val = val[part]
                if " // 2" in path:
                    val //= 2
                require(r[field]==val,name+" changed "+field)
    return count



def field(r, key):
    """Trace one reviewed assertion. Never infer a card label from tensor geometry."""
    ev = r["evidence"]
    path = ev["config_fields"].get(key)
    refs = [r["config"]] if path else r["references"]
    if key == "global_kv_heads":
        override = r["global_kv_override"] is not None
        base = field(r,"global_kv_override" if override else "kv_heads")
        if not override:
            require("inheritance" in ev, "No licensed global default")
            base.update(basis="inherited", inheritance=ev["inheritance"])
        return dict(base,field=key)
    if key in ev.get("labels",{}):
        refs, basis = [ev["labels"][key]], "publisher table"
    elif key.endswith("_b") and r[key] is not None:
        basis = "checkpoint name" if r["basis"]=="nominal" else ev["counts"]
        refs = [r["card"]] if r["card"] else r["references"]
    elif path:
        basis = "config expression"
    elif r[key] is None:
        basis = "unassigned"
    elif key in ("pattern","counts","applications","moe_blocks"):
        basis = "derived"
        refs = [x for x in [r["config"],r["card"],*refs] if x]
    else:
        basis = r["method"]
    return dict(field=key,value=r[key],config_path=path,basis=basis,evidence=refs,
                note=r["note"],scope=r["basis"],interpretation=ev.get("interpretation"),
                alternative=ev.get("alternative"),locator=ev.get("inheritance"))


def stage_delta(old, new):
    """Read-only review. A proposal cannot install itself."""
    a,b = catalog(old),{r["id"]:r for r in new["models"]}
    report = {}
    for name in sorted(a.keys()|b.keys()):
        x,y = a.get(name,{}),b.get(name,{})
        fields = {}
        for k in sorted(x.keys()|y.keys()):
            if k not in y or y[k] is None:
                status = "unknown"
            elif (k=="pattern" and any(c not in old["legend"] or old["legend"][c]!=new["legend"].get(c) for c in y[k])
                  or k=="raw_schedule" and isinstance(y[k],list) and set(y[k])-set(x.get(k) or [])):
                status = "incompatible"
            elif k not in x:
                status = "introduced"
            else:
                status = "unchanged" if x[k]==y[k] else "changed"
            fields[k] = status
        report[name] = dict(previous=x.get("revision"),candidate=y.get("revision"),fields=fields)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ids",nargs="*")
    p.add_argument("--tokens",type=int,default=8192)
    p.add_argument("--retention",choices=["bounded","full"],default="bounded")
    p.add_argument("--verify",type=Path)
    p.add_argument("--candidate",type=Path)
    p.add_argument("--stage",type=Path)
    p.add_argument("--save",type=Path)
    p.add_argument("--field")
    p.add_argument("--performance",action="store_true")
    args = p.parse_args()
    data = json.loads((ROOT/"layers.json").read_bytes())
    rows = catalog(data)
    try:
        if args.candidate:
            output = stage_delta(data,json.loads(args.candidate.read_bytes()))
        elif args.stage:
            output = dict(checked=audit_sources(data,args.stage))
        elif args.verify:
            output = verify(data,json.loads(args.verify.read_bytes()))
        elif args.performance:
            output = dict(unsupported=LIMIT)
        elif len(args.ids)==1:
            output = rows[args.ids[0]]
            if args.field:
                r,k = output,args.field
                output = field(r,k)
        elif not args.ids:
            output = sorted(rows)
        else:
            output = compare(data,args.ids,args.tokens,args.retention)
        text = json.dumps(output,ensure_ascii=False,indent=2)
        if args.save:
            with args.save.open("x",encoding="utf8") as f:
                f.write(text+"\n")
        print(text)
    except (KeyError,TypeError,ValueError,OSError) as e:
        p.error(str(e))


if __name__=="__main__":
    main()
