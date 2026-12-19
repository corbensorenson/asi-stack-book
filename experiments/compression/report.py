"""Build a portable, deterministic archive. Re-run with no flags to verify."""
import csv
import io
import sys
import zipfile
from score import *
from recount import recount


def interval(v):
    return f"{v[1]:.1f} [{v[0]:.1f}, {v[2]:.1f}]".replace("-0.0 ","0.0 ")


def doc(d, ledger):
    lines = ["# What survives compression?", "",
             "Start with the same question and count all calls. Each local brief contains ten claims. "
             "Full includes distractors. Links reads both fields for the two requested records. Short drops their limitations. "
             "Bare sees only the claims. Preflight adds missing fields before calling. Retry buys full after ? or an invalid sequence. "
             "The last two routes replay measured calls and include decision overhead.", "",
             "Read a row as correct decisions, invalid slots, decisive mistakes, previously correct scope checks lost and "
             "required fields absent (counted by affected checks). Missing fields are structural proxies. A correct guess can lack evidence. "
             "A malformed ten-answer response fails ten checks but contributes zero decisive mistakes. "
             "Times are warm seconds summed across briefs. Total tokens include all generation. "
             "Savings are positive when cheaper. Brackets show paired 95% bootstrap intervals over briefs. "
             "Accuracy differences are percentage points. These few purposive examples cannot characterize a population.", ""]
    def table(headers,rows):
        lines.extend(["| "+" | ".join(headers)+" |","|"+"---|"*len(headers)])
        for row in rows:
            lines.append("| "+" | ".join(str(x) for x in row)+" |")
        lines.append("")
    def comparison(block):
        table(["Route","Right","Invalid","Wrong Y/N","Scope lost","Fields missing","Source tokens","Total tokens","Seconds"],
              [[a,v["correct"],v["invalid"],v["unsupported"],v["scope_lost"],v["missing"] if v["missing"] is not None else "—",
                v["src"],v["tokens"],round(v["ns"]/1e9,2)] for a,v in block.items()])
        table(["Against full","Token savings %","Time savings %","Accuracy Δ","Wrong Y/N Δ","Clears screen"],
              [[a]+[interval(v[k]) for k in ("token_saving","time_saving","accuracy_pp","extra_unsupported")]+["yes" if v["passes"] else "no"]
               for a,v in block.items() if a!="full"])
    lines.extend(["## Paired evidence checks · 100 per model","",
                  "The unit for uncertainty is a brief. Budget, topic and distractor count vary together here. "
                  "Use the fixed-brief length sweep below for a closer comparison. The gate applies only to local contrasts. "
                  "See [protocol](protocol.md) for thresholds and the pre-test format amendment.", ""])
    for m,block in d["baseline"].items():
        lines.extend(["### "+MODELS[m][0],""])
        comparison(block)
        table(["Route",*block["full"]["by_type"]],
              [[k,*[f"{x}/{y}" for x,y in v["by_type"].values()]] for k,v in block.items()])
        r = block["retry"]
        lines.extend([f"Retry expanded {r['expanded']}/10 briefs, recovered {r['rescued']} initially wrong slots and left {r['remaining']} initial errors unresolved. "
                      f"Preflight expanded {block['preflight']['expanded']}/10. The ten briefs each contain an unknown, so honest abstention can trigger an unnecessary retry.", ""])
    lines.extend(["### How much hinges on output formatting?","",
                  "Post hoc diagnostic only. Restrict each comparison to briefs with valid sequences on both sides. "
                  "Selection depends on both responses, so this cannot replace the primary result or settle what caused the difference.", ""])
    table(["Model","Route","Full right","Route right","Common slots"],
          [[m,k,*v["paired_valid"]] for m,b in d["baseline"].items() for k,v in b.items() if k!="full"])
    lines.extend(["## Where compression fails · 100 per row","",
                  "Ratios refer to source words, before adding the questions. Prefix stops at a field boundary. Keyword keeps ranked record pairs of fields. "
                  "Extract ranks fields independently. Empty selections remain in the comparison. "
                  "Bare is a diagnostic for guessing and prior knowledge, never evidence.", ""])
    for m,block in d["grid"].items():
        lines.extend(["### "+MODELS[m][0],""])
        comparison(block)
    lines.extend(["### The same two briefs as the packet grows","",
                  "E2B only, 20 slots per row. Source lengths are means, total tokens and time are sums. "
                  "Target length uses the Qwen tokenizer. The longest inputs also change the mix of metadata. "
                  "Two briefs cannot identify a universal cutoff.", ""])
    table(["Target","Route","Source tokens/brief","Right","Invalid","Missing","Total tokens","Seconds"],
          [[n,a,v["src"]/2,v["correct"],v["invalid"],v["missing"],v["tokens"],round(v["ns"]/1e9,2)]
           for n,pair in d["long"].items() for a,v in pair.items()])
    lines.extend(["## Can one model prepare evidence for another?","",
                  "Gemma 12B reads notes on four briefs (40 slots). Via rows include writing and reading. "
                  "The writer sees IDs but no questions. Source counts sum both stages. A note has no mechanically certified coverage. "
                  "Rows below charge actual calls in both stages even if the writer stops mid-sentence. "
                  "Warm totals omit model switching. If loading from scratch, add the measured load plus warm-up for each distinct model used.", ""])
    comparison(d["cooperation"])
    table(["Writer","Write tokens","Read tokens","Write s","Read s","Writer load + warm s","Model run peak GiB"],
          [[m,v["writer"]["inputs"]+v["writer"]["outputs"],v["tokens"]-v["writer"]["inputs"]-v["writer"]["outputs"],
            round(v["writer"]["ns"]/1e9,2),round((v["ns"]-v["writer"]["ns"])/1e9,2),
            round(d["info"][m]["load_warm_ns"]/1e9,2),round(d["info"][m]["peak"]/2**30,3)]
           for m in MODELS for v in [d["cooperation"]["via"+m]]])
    lines.extend(["## Reuse and invalidation","",
                  "E2B answered 100 different questions individually, cycling through ten record pairs. "
                  "The prefix includes up to ten entries. Tokens and correct counts are measured. "
                  "For the modeled totals in summary.json, subtract the original prompt preparation time, then add these measured "
                  "in-memory operations. Direct reconstructs the fields. Checked reuse pays build, reads and one check of every "
                  "touched entry at a snapshot boundary. Unchecked omits that check. Neither removes repeated model prefill. "
                  "Payload bytes include digests and serialized values only. Microseconds are medians over 101 trials, not a timing guarantee.", ""])
    table(["Questions","Right","Tokens","Call s","Bytes","Build µs","Read µs","Check µs","Direct µs"],
          [[n,v["correct"],v["tokens"],round(v["measured_ns"]/1e9,3),v["payload_bytes"]]+[round(v[k]/1000,2) for k in ("build","read","check","direct")] for n,v in d["reuse"].items()])
    lines.extend(["Two actual revisions affect briefs 0 and 3. The other intervention deliberately removes the limitations from every pair. "
                  "The update check hashes the current contents, so it already pays much of the rebuild cost. Both refresh methods recover byte-identical current values. "
                  "Scores below use the paired ten-claim calls on affected briefs and current keys. Stale means unrefreshed. "
                  "The historical edit removed or added specific details, not an entire version service.", ""])
    table(["Change","Pairs","Stale build µs","Stale read µs","Refresh µs","Rebuild µs","Stale right","Current right","Slots"],
          [[k,len(v["changed"])]+[round(v[z]/1000,2) for z in ("stale_build","read","selective","rebuild")]+
           [b["old" if k=="historical" else "short"]["correct"],b["links"]["correct"],b["links"]["count"]]
           for k,v in d["updates"].items() for b in [d["revisions"][k]]])
    lines.extend(["## Independent questions · BoolQ validation","",
                  "Four groups, 40 questions per model. Each question maps to its own paragraph. Extraction keeps one sentence by word overlap. "
                  "This tests a different compressor and a forced binary decision. Grouping can introduce output and interference errors. "
                  "The public examples may have been in training. Here wrong Y/N means an incorrect answer, and no scope check is available.", ""])
    for m,block in d["transfer"].items():
        lines.extend(["### "+MODELS[m][0],""])
        comparison(block)
    lines.extend(["### Fresh process, same host",""])
    table(["Route","Identical text","Identical decisions","Original s","Repeat s"],
          [[k,v["same_text"],v["same_decisions"],*[round(ns/1e9,3) for ns in v["ns"]]] for k,v in d["repeat"].items()])
    lines.extend(["## Trace a disagreement","",
                  "First well-formed lost decision per available route below, ordered by brief and shuffled claim position. "
                  "Open ledger.csv for all responses and checks.txt for the source fields. See README.md to reproduce. "
                  "No example establishes why the model changed its answer.", ""])
    examples = []
    for m in MODELS:
        for arm in ["links","short","retry","extract-4","viae2"]:
            picks = sorted([r for r in ledger if r["model"]==m and r["arm"]==arm and r["i"]<10 and
                            r["n"]==SIZES[r["i"]+1] and not r["invalid"] and r["lost_which"]],key=lambda r:r["i"])
            if picks:
                r = picks[0]
                j = r["lost_which"][0]-1
                key,refs,_,q = gold(r["i"])[j]
                examples.append([m,arm,str(r["i"])+"/"+str(j+1),refs,q,key,r["answer"][j]])
    table(["Model","Route","Brief/item","Fields","Claim","Full and key","Response"],examples)
    return "\n".join(lines)+"\n"


def export(data,rows):
    buf = io.StringIO()
    cols = ["model","i","n","arm","action","answer","gold",*TOTALS,"peak","lost_which"]
    writer = csv.DictWriter(buf,fieldnames=cols,extrasaction="ignore",lineterminator="\n")
    writer.writeheader()
    for row in rows:
        x = dict(row)
        if row["arm"].startswith("via") or row["i"]>=10:
            x["missing"] = x["missing_scope"] = ""
        writer.writerow(x)
    return {"report.md":doc(data,rows),"ledger.csv":buf.getvalue(),"summary.json":json.dumps(data,indent=2,ensure_ascii=False)+"\n"}


def archive():
    files = list(FROZEN)+["freeze.json","report.md","summary.json","ledger.csv","README.md","score.py","report.py",
                         "reuse.py","recount.py","test_study.py"]
    files += ["raw/"+m+"-"+s+".jsonl" for m in MODELS for s in ("dev","test")]
    files += ["raw/e2-repeat.jsonl","raw/overhead.json"]
    files += ["preliminary/"+k for k in ["study.py","run.py","protocol.md","freeze.json"]+[m+"-dev.jsonl" for m in MODELS]]
    contents = {f:(ROOT/f).read_bytes() for f in sorted(files)}
    contents["SHA256SUMS"] = "".join(digest(b)+"  "+k+"\n" for k,b in contents.items()).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        for k,data in contents.items():
            z.writestr(zipfile.ZipInfo(k),data,compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()


if __name__=="__main__":
    updating = sys.argv[1:]==["--write"]
    assert updating or len(sys.argv)==1
    d,rows = summarize()
    for file,text in export(d,rows).items():
        if updating:
            (ROOT/file).write_text(text)
        assert (ROOT/file).read_bytes()==text.encode(),file
    assert recount()==492
    target = ROOT/"compression.zip"
    expected = archive()
    if updating:
        target.write_bytes(expected)
    if target.exists():
        with zipfile.ZipFile(target) as current, zipfile.ZipFile(io.BytesIO(expected)) as other:
            assert current.namelist()==other.namelist()
            assert all(current.read(k)==other.read(k) for k in current.namelist())
    print("Verified report, comparison ledger, summary, main call recount and replication contents")
