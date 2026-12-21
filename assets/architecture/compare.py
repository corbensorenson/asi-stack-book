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
            r["global_dim_override"] or r["global_kv_override"] or r["attention_k_eq_v"] or
            r["context_limit"] and tokens>r["context_limit"]):
        return None
    slots = sum(min(tokens,r["window"]) if x=="L" and retention=="bounded" else tokens for x in r["pattern"])
    return 4*slots*r["head_dim"]*r["kv_heads"]


def legacy(data, pair, tokens=8192, retention="bounded"):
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


# These properties identify a release or its documentation, not the mathematical operator.
METADATA = {"id","revision","config","card","references","family","note","year","release_date","method","evidence"}
RANK = ("global_kv_heads","global_dim","attention_k_eq_v","pattern","extra_lookup_b","extra_mtp_b",
        "context_limit","kv_heads","head_dim","window","kv_shared_layers","pool","top_k","streams")
LOOPS = {"ByteDance/Ouro-2.6B":4, "tomg-group-umd/huginn-0125":64}


def profile(r):
    """Static, shared browser/CLI input. The digest is a change detector, never provenance."""
    facts = {k:v for k,v in r.items() if k not in METADATA}
    inherited = []
    if "G" in r["pattern"] and r["kv_heads"]:
        for key,override,ordinary in (("global_kv_heads","global_kv_override","kv_heads"),
                                      ("global_dim","global_dim_override","head_dim")):
            facts[key] = r[override] or r[ordinary]
            if not r[override]:
                inherited.append(key)
    facts["unit"] = "operation slots" if "B" in r["pattern"] else "state blocks" if "T" in r["pattern"] else "blocks"
    # Bind interpreted fields, raw paths and source locators, excluding free editorial copy.
    evidence = {k:v for k,v in r["evidence"].items() if k in
                ("config_fields","interpretation","inheritance","labels","alternative")}
    payload = json.dumps([facts,r["revision"],evidence],sort_keys=True,separators=(",",":")).encode()
    return dict(identity=sha256(payload).hexdigest(),facts=facts,inherited=inherited,
                scope=r["basis"],released=r["release_date"] or r["year"])


def comparison_fields(left,right):
    result = {}
    a,b = left["facts"],right["facts"]
    for k in dict.fromkeys([*RANK,*sorted(a.keys()|b.keys())]):
        x,y = a.get(k),b.get(k)
        if k not in a and k not in b:
            continue
        if x is None or y is None:
            status = ("inapplicable" if (x is y and (k.startswith("n_layers_") or k in
                      ("passes","loop_core","moe_start","shared_count","expert_width","top_k")) and
                      not (a["pool"] or b["pool"] or a["loop_core"] or b["loop_core"])) else "unknown")
        elif k=="basis" and x!=y:
            status = "scope change"
        else:
            status = "equal" if x==y else "changed"
        result[k] = dict(values=[x,y],status=status,inherited=[k in p["inherited"] for p in (left,right)])
    return result


def reasons(r,tokens):
    return [code for code,applies in (
        ("position-limit",r["context_limit"] and tokens>r["context_limit"]),
        ("shared-kv",r["kv_shared_layers"]),("tied-projection",r["attention_k_eq_v"]),
        ("latent-state",r["latent_rank"]),("global-geometry",r["global_dim_override"] or r["global_kv_override"]),
        ("recurrent-depth",r["loop_core"]),("other-mixer",set(r["pattern"])-set("GL")),
        ("unknown-geometry",not r["head_dim"] or not r["kv_heads"])) if applies]


def scenario(r,passes):
    require(passes is None or r["id"] in LOOPS and type(passes)==int and 1<=passes<=LOOPS[r["id"]],
            "Unsupported complete-pass override for "+r["id"])
    pre,core,post = r["n_layers_in_prelude"] or 0,r["loop_core"] or 0,r["n_layers_in_coda"] or 0
    if core:
        require(pre+core+post==r["blocks"],"Inconsistent depth decomposition")
    return dict(nominal=r["blocks"],prelude=pre,core=core,coda=post,
                configured_passes=r["passes"] if r["execution"]=="configured" else None,
                mean_passes=r["passes"] if r["execution"]=="mean" else None,
                expected_applications=r["applications"] if r["execution"]=="mean" else None,
                selected_passes=passes,selected_applications=depth(r,passes) if passes else None,
                early_exit=False if passes else None)


def compare(data,pair,tokens=8192,retention="bounded",overrides=None):
    result = legacy(data,pair,tokens,retention)
    table = {r["id"]:r for r in data["models"]}
    overrides = {} if overrides is None else overrides
    require(type(overrides)==dict and set(overrides)<=set(pair) and None not in overrides.values(),
            "Overrides must identify a selected recurrent model")
    profiles = []
    for row in result["rows"]:
        r = table[row["id"]]
        p = profile(r)
        profiles.append(p)
        row.update(profile=p["identity"],released=p["released"],scope=p["scope"],
                   cache_input=dict(tokens=tokens,retention=retention),
                   depth=scenario(r,overrides.get(r["id"])),kv_reasons=reasons(r,tokens))
    fields = comparison_fields(*profiles)
    return result | dict(formula="architecture/2",overrides=overrides,fields=fields,
                         difference={k:f["values"] for k,f in fields.items() if f["values"][0]!=f["values"][1]})


def verify(data, record):
    require(type(record)==dict and record.get("formula") in ("architecture/1","architecture/2"),"Unknown comparison version")
    v1 = record["formula"]=="architecture/1"
    expected = (legacy if v1 else compare)(data,record["pair"],record["tokens"],record["retention"],
                                         **({} if v1 else dict(overrides=record["overrides"])))
    for k,v in expected.items():
        require(json.dumps(record.get(k),sort_keys=True)==json.dumps(v,sort_keys=True),
                "Changed comparison field "+k+" (check revision, inputs and result)")
    require(set(expected)==set(record),"Unexpected comparison field")
    return expected


def card_label(r,key,lines):
    """Bind the claim to its role and checkpoint, even on a line with several totals."""
    url = r["evidence"]["labels"][key]
    link,line = url.rsplit("#L",1)
    where = r["id"]+" changed "+key+" at "+url
    index = int(line)-1
    require(link==r["card"] and 0<=index<len(lines),where)
    row = lines[index]
    if r["id"]=="Qwen/Qwen4-35B-A3B":
        match = re.search(r"Parameters: ([\d.]+)B with ([\d.]+)B activated, plus "
                          r"([\d.]+)B n-gram embedding and ([\d.]+)B MTP\s*$",row)
        require(match,where)
        labels = dict(zip(("headline_b","active_b","extra_lookup_b","extra_mtp_b"),match.groups(),strict=True))
        require(labels.get(key)==str(r[key]),where)
        return
    variant = r["id"].split("gemma-4-")[-1].removesuffix("-it").split("-")[0]
    cells = [v.strip() for v in row.strip("| ").split("|")]
    header = next((s for s in reversed(lines[:index]) if s.startswith("| Property |")),"")
    columns = [v.strip().split()[0] for v in header.strip("| ").split("|") if v.strip()]
    title = "**Active Parameters**" if key=="active_b" else "**Total Parameters**"
    require(variant in columns and len(cells)==len(columns) and cells[0]==title,where)
    cell = cells[columns.index(variant)]
    if variant in ("E2B","E4B"):
        require(cell==f'{r["effective_b"]}B effective <br> ({r["headline_b"]}B with embeddings)',where)
    else:
        require(cell==str(r[key])+"B",where)


def audit_sources(data,folder):
    ledger = json.loads((ROOT/"sources.json").read_bytes())
    count = 0
    for name,r in catalog(data).items():
        if name=="google/gemma-3-27b-pt":
            require(r["pattern"]==("LLLLLG"*11)[:r["blocks"]],name+" reference schedule")
        if not r["config"]:
            continue
        for ext,kind in [("json","config"),("md","card")]:
            key = name.split("/")[1]
            raw = (folder/(key+"."+ext)).read_bytes()
            item = ledger[key+":"+kind]
            require(item["url"]==r[kind] and sha256(raw).hexdigest()==item["sha256"],name+" changed "+kind)
            count += 1
            if kind=="card":
                lines = raw.decode().splitlines()
                for key in r["evidence"].get("labels",{}):
                    card_label(r,key,lines)
                if name=="Qwen/Qwen4-35B-A3B":
                    note = r["evidence"]["interpretation"]
                    url,idx = note["locator"].rsplit("#L",1)
                    require(url==r["card"] and note["operation"]=="Qwen Sparse Attention"
                            and note["operation"] in lines[int(idx)-1] and note["raw"]=="full_attention"
                            and r["pattern"]=="DDDQ"*10,name+" QSA layout")
                continue
            obj = json.loads(raw)
            if "mean_recurrence" in obj:
                require(r["execution"]=="mean" and r["passes"]==obj["mean_recurrence"],name+" mean")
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
    p.add_argument("--tokens",type=int,default=None)
    p.add_argument("--retention",choices=["bounded","full"],default=None)
    p.add_argument("--passes",type=int,help="Complete passes for Huginn or the only recurrent model")
    p.add_argument("--ouro",type=int,help="Complete Ouro passes")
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
        require(sum(map(bool,(args.verify,args.stage,args.candidate,args.performance,args.ids)))<=1,"Conflicting operations")
        require(len(args.ids)==2 or all(x is None for x in (args.tokens,args.retention,args.passes,args.ouro)),"Specify a pair for scenario inputs")
        require(not args.field or len(args.ids)==1,"Specify one checkpoint with --field")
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
            overrides = {}
            if args.passes is not None:
                ids=[k for k in LOOPS if k in args.ids]
                require(ids,"No recurrent checkpoint in pair")
                overrides[ids[-1]]=args.passes
            if args.ouro is not None:
                require("ByteDance/Ouro-2.6B" not in overrides,"Duplicate pass override")
                overrides["ByteDance/Ouro-2.6B"]=args.ouro
            output = compare(data,args.ids,8192 if args.tokens is None else args.tokens,args.retention or "bounded",overrides)
        text = json.dumps(output,ensure_ascii=False,indent=2)
        if args.save:
            with args.save.open("x",encoding="utf8") as f:
                f.write(text+"\n")
        print(text)
    except (KeyError,TypeError,ValueError,OSError) as e:
        p.error(str(e))


if __name__=="__main__":
    main()
