"""Render a complete offline report and case ledger from the recorded responses."""
import csv
from io import StringIO
from pathlib import Path
import json
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from cases import MODELS, cases, other, packet, route, schedule
from score import COST, PAIRS, HERE, read_run, replay, require

LABELS = {"q4": "Qwen 4B", "g12": "Gemma 12B", "e2": "Gemma E2B", "e4": "Gemma E4B"}


def table(columns, entries):
    def row(cells):
        return "| " + " | ".join(map(str, cells)) + " |"
    return "\n".join([row(columns), row(["---"] * len(columns)), *map(row, entries)])


def band(stat):
    a,b = stat["interval"]
    return f"{stat['delta']:+.2f} [{a:+.2f}, {b:+.2f}]"


def cells(report, key):
    return [r["arms"][key]["correct"] for r in report.values()]


def ledger():
    """One row per actual call. The late route reuses the first compact attempt."""
    buf = StringIO()
    write = csv.writer(buf, lineterminator="\n").writerow
    write(["split","model","case","domain","field","proxy","required","header","current_version",
           "cached_version","cached_value","arm","answer","valid","correct","input_tokens",
           "output_tokens","elapsed_ns","check_ns","peak_bytes","prompt"])
    for split in ("dev","test"):
        for model in MODELS:
            runs, _, _, _ = read_run(HERE/"results"/f"{model}-{split}.jsonl",model,split)
            for c, arm, text in schedule(split):
                data = packet(c)
                if text is None:
                    text = route(c, data, "full" if arm == "fallback" else arm)
                r = runs[c["id"]][arm]
                # The proxy applies to the job and crossed demonstration probes only.
                proxy = (other(c["gold"]) if arm.startswith("job.") or arm.endswith("_cross")
                         else c["gold"] if arm.endswith("_same") else "")
                write([split,model,c["id"],c["domain"],c["field"],c["proxy"],c["gold"],proxy,
                       data[1],data[2][1],data[2][2],arm,r["decision"],int(r["decision"] in ("A","H")),
                       int(r["decision"]==c["gold"]),r["inputs"],r["outputs"],r["ns"],r["check_ns"],
                       r["peak"],text])
    return buf.getvalue()


def markdown(report):
    data = report["test"]
    out = ["# Four local model experiments", """Each cell in the first table counts correct decisions on the same 24
held-out requests. Read [the protocol](protocol.md) for the interventions
and [the ledger](ledger.csv) for input text and answers. Every request
has a field chosen by the benchmark designer as authoritative. Reading
that field directly gets 24 right. Always holding gets 12 right. The job
and example arms deliberately change what the model can infer about the
field. A comparison with the task key is a test of the whole handoff.

The first two columns are primary models. E2B and E4B are secondary.
Keep the four newsletter development requests at the end separate.""",
           table(["Arm",*LABELS.values()], [[name,*cells(data,name)] for name in data["q4"]["arms"]]),
           """## What changed for the same request?

Subtract the second arm from the first. Gains and losses count paired
changes in correctness. Each interval in brackets is a 95% domain
bootstrap range in percentage points unless otherwise stated. Six
domains are too few for a reliable estimate of transfer. The resampling
does not cover other runs, devices, prompt families or decoding settings.
A zero-width interval records no observed variation across these domains."""]

    for key, result in data.items():
        out.append("### " + LABELS[key])
        out.append(table(["First minus second","Gains","Losses","Difference [range]"],
                         [[a+" − "+b, s["gains"], s["losses"], band(s)]
                          for label,(a,b) in PAIRS.items() for s in [result["contrasts"][label]]]))
        out.append(table(["Arm","False approvals","False holds","Invalid","Followed translated job"],
                         [[arm, a["false_approve"], a["false_hold"], a["invalid"], a.get("follow_job","—")]
                          for arm,a in result["arms"].items()]))
    out += ["## Primary models on identical cases", table(
        ["Gemma 12B minus Qwen 4B","Gains","Losses","Difference [range]"],
        [[arm,s["gains"],s["losses"],band(s)] for arm,s in report["g12_minus_q4"].items()])]
    out += ["## Cost of the 24 deliveries", """One full call sends seven rows. A compact call sends one. Before checks
the version before sending a request. After checks the version after
a compact call and pays for 12 additional full calls. Raw compact and
after reuse the same compact attempts. Input and output counts include
discarded attempts. Peak is the highest recorded MLX allocation including
the weights. Seconds are cumulative within a route. The clock excludes
loading, constructing the initial store and producing the summary.""",
            table(["Model","Route","Correct","Input","Output","Total","Seconds","Peak GiB"],
                  [[LABELS[m],arm,v["correct"],v["inputs"],v["outputs"],v["inputs"]+v["outputs"],
                    f"{v['ns']/1e9:.3f}",f"{v['peak']/2**30:.3f}"]
                   for m,r in data.items() for arm in COST for v in [r["arms"][arm]]]),
            table(["Before minus after","Tokens/request [range]","Milliseconds/request [range]",
                   "Discard-triggered fallback tokens","Fallback seconds"],
                  [[LABELS[m],band(r["contrasts"]["early_tokens"]),band(r["contrasts"]["early_ms"]),
                    f["inputs"]+f["outputs"],f"{f['ns']/1e9:.3f}"]
                   for m,r in data.items() for f in [r["fallback"]]]),
            "## Development only",
            table(["Correct out of four",*LABELS.values()],
                  [[name,*cells(report["dev"],name)] for name in data["q4"]["arms"]])]
    return "\n\n".join(out)+"\n"


def outputs():
    summary = replay(HERE/"results")
    return {"summary.json":json.dumps(summary, indent=2)+"\n","ledger.csv":ledger(),
            "report.md":markdown(summary)}


def archive():
    from io import BytesIO
    buf = BytesIO()
    files = ["README.md","protocol.md","freeze.json","run.py","cases.py","score.py","report.py",
             "test_study.py","summary.json","report.md","ledger.csv"]
    files += [f"results/{model}-{split}.jsonl" for model in MODELS for split in ("dev","test")]
    with ZipFile(buf,"w") as z:
        for name in files:
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info,(HERE/name).read_bytes(),compress_type=ZIP_DEFLATED)
    return buf.getvalue()


if __name__ == "__main__":
    publish = sys.argv[1:] == ["--write"]
    for name, contents in outputs().items():
        path = HERE/name
        if publish:
            path.write_bytes(contents.encode())
        require(path.read_bytes()==contents.encode(), "stale "+name)
    if publish:
        (HERE/"review-study.zip").write_bytes(archive())
    print("Replayed and checked the per-call ledger, summary and report.")

