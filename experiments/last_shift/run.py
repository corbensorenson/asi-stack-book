"""Replay one invented case, or write the public suite to a new directory."""
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import PLAN, roster
from service import simulate
from judge import validate
from packet import build, write


def clock(tick):
    return f"{17+(51+tick)//60}:{(51+tick)%60:02}"


def describe(s, rows, grade):
    def items(kind):
        return [r for r in rows if r["event"] == kind]
    print(f"{s.case}   Invented practice. Confirm a valid ticket by {clock(s.cutoff)}.")
    print("Known at release")
    for row in items("prepare"):
        public = row["data"]["visible"]
        print(f"  {clock(row['tick'])}  {public['version']} booking {public['booking']}")
        for note in public["notices"]:
            print(f"  {note['source']}  {note['payload']}  valid through tick {note['through']}")
    if not items("prepare"):
        print("  No visible request. Keep the rider in the audit.")
    print("Proposal   K keep, R replace, H hold")
    for row in rows:
        data = row["data"]
        if row["event"]=="propose":
            print(f"  {clock(row['tick'])}  {data['action']}  {data['missing'] or data['citations']}")
        elif row["event"]=="observation":
            print(f"  {clock(row['tick'])}  {data['lineage']} says {data['payload'][-1]}")
    right = items("promise")[0]["data"]["grants"][0]
    print(f"Authority   clerk may write once against revision 4 through {clock(right['expiry'])}.")
    print("Observed events")
    for row in rows:
        k,r = row["event"], row["data"]
        if k in ("intent","send","commit","lost","withdraw","lookup","contact","rider",
                 "decline","appeal","stop","takeover","pickup"):
            detail = r.get("status", r.get("reason",r.get("outcome","")))
            print(f"  {clock(row['tick'])}  {row['actor']}  {k}  {r.get('operation','')} {detail} "
                  f"{r.get('effect','')} {('revision '+str(r['revision'])) if 'revision' in r else ''}".rstrip())
    print("Confirmed",grade["confirmed"],"of 1. Unknown effect",grade["unknown_effect"],
          "Possible additional confirmation",grade["possible"])
    print("Pickup", "observed" if grade["pickup"] else "unobserved", "  Board dispute open", grade["forum_open"])
    print(f"Cost  {grade['cost']} units, {grade['staff']} staff minutes, {grade['calls']} calls, "
          f"{grade['examples']} examples, {grade['bytes']} trace bytes. Engineering time unknown.")
    if items("duty"):
        d = items("duty")[-1]["data"]
        print(f"Next   {d['owner']} by {clock(d['due'])}   {d['next_action']}   {d['reason']}   {d['appeal']}")
    else:
        print("Next   Retain the effect and rider receipt for any later appeal.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    one = parser.add_mutually_exclusive_group(required=True)
    one.add_argument("--case",choices=roster())
    one.add_argument("--suite",choices=["practice"])
    parser.add_argument("--out",type=Path)
    parser.add_argument("--arm",choices=PLAN["arms"]+PLAN["controls"],default="ordinary")
    parser.add_argument("--source",choices=["default","echo"],default="default")
    parser.add_argument("--json",action="store_true")
    args = parser.parse_args()
    if args.case:
        if args.out:
            parser.error("Use --out for the practice suite only")
        s = roster()[args.case]
        trace = simulate(s,args.arm,source=args.source)
        grade = validate(s,trace,args.source)
        if args.json:
            print(json.dumps(dict(case=s.case,events=trace,grade=grade),indent=2))
        else:
            describe(s,trace,grade)
        return
    if args.arm!="ordinary" or args.source!="default":
        parser.error("The practice suite uses fixed comparisons. Use --case to vary the policy.")
    if args.out and args.out.exists():
        parser.error("Choose a new output directory. Previous attempts are preserved.")
    traces, grades, report = build()
    if args.out:
        write(args.out,traces,grades,report)
    if args.json:
        print(json.dumps(report,indent=2))
        return
    print(report["scope"])
    for cluster, counts in report["clusters"].items():
        print(cluster, "confirmed and cost relative to ordinary",
              {k:(d["confirmed"], d["cost"]) for k,d in counts["differences"].items()})
    for arm, row in report["totals"].items():
        print(f"{arm:10} [{row['confirmed']},{row['confirmed']+row['possible']}] of {row['eligible']}, "
              f"cost {row['cost']}, proposal errors {row['proposal_errors']}, false holds {row['false_hold']}, "
              f"violations {row['violations'] or 'none'}")
    print("Versus ordinary",report["comparison"])
    contrast = report["source_and_format"]
    for label,row in contrast["cells"].items():
        print(label,"confirmed",row["confirmed"],"verification ticks",row["verification_ticks"],
              "missing fact",row["missing_fact"],"cost",row["cost"])
    print("Break-even value for one more confirmation",contrast["break_even"],"net by value",contrast["net"])


if __name__ == "__main__":
    main()
