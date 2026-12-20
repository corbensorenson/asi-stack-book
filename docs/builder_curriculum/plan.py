"""Read the builder work order, check coverage and export the queue. No writes."""
import argparse
import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
RECURRING = ["R2", "R3"]
TICKETS = {"P0", "P1"} | {
    f"{g}{i}" for g, count in zip("ABCDHEFR", [5, 5, 7, 8, 7, 5, 3, 3])
    for i in range(1, count + 1)
}
REV = r"[0-9a-f]{40}"
DETAILS = """original_anchor checked_anchor learner_action plausible_wrong_answer
decisive_observation limitation reversal change_or_reason evidence_class check_result""".split()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def chapters():
    with (HERE / "chapters.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == 89 and {int(r["number"]) for r in rows} == set(range(1, 90)),
            "Expected each chapter number exactly once")
    root = HERE.parents[1]
    book = json.loads((root / "book_structure.json").read_text())
    owners = [c for part in book["parts"] for c in part["chapters"]]
    require(len(owners) == len(rows), "Chapter inventory changed")
    for r in rows:
        n = int(r["number"])
        c = owners[n - 1]
        expected = (c["id"], c["title"], c["file"], c["human_reader_unit_id"],
                    c["publication"]["visibility"])
        require(expected == tuple(r[k] for k in ("id", "title", "source", "reader_unit", "route")),
                f"Chapter {n} differs from book_structure.json")
        for field in ("source", "reader_file"):
            require((root / r[field]).is_file(), f"Missing {r[field]}")
        require(Path(r["reader_file"]).name.startswith(r["reader_unit"] + "-"),
                f"Wrong Reader file for chapter {n}")
        ids = r["work_items"].split()
        require("H7" in ids and set(ids) <= TICKETS and len(set(ids)) == len(ids)
                and all(r[k].strip() for k in ("question", "baseline", "proposed_challenge")),
                f"Incomplete assignment for chapter {n}")
        if r["status"] == "reviewed":
            require(r["disposition"] in {"keep", "link", "repair", "paper-test", "research"}
                    and re.fullmatch(REV, r["reviewed_revision"])
                    and all(r[k].strip() for k in DETAILS), f"Incomplete review for chapter {n}")
    return rows


def read_plan():
    md = (HERE / "WORK_ORDER.md").read_text(encoding="utf-8")
    headings = re.split(r"^## (.+)\n", md, flags=re.M)
    sections = dict(zip(headings[1::2], headings[2::2]))
    deliveries = {}
    for line in sections["Delivery order"].splitlines():
        if re.match(r"^\| \d ·", line):
            _, name, ids, _, _ = line.split("|")
            deliveries[int(name.strip()[0])] = ids.split()
    require(list(deliveries) == list(range(1, 8)), "Expected seven deliveries in order")
    sequence = [k for ids in deliveries.values() for k in ids]
    require(len(sequence) == 43 and set(sequence) == TICKETS - set(RECURRING),
            "Missing, repeated or unknown task in delivery order")
    rows = chapters()
    groups, tasks, recipes = {}, {}, {}
    for name, body in sections.items():
        parts = re.split(r"^### ([A-Z]\d) · (.+)\n", body, flags=re.M)
        if len(parts) == 1:
            continue
        if name != "Check recipes":
            groups[name[0]] = parts[0].strip()
        for k, title, text in zip(parts[1::3], parts[2::3], parts[3::3]):
            require(k not in tasks and k not in recipes, f"Duplicate heading {k}")
            if k.startswith("K"):
                recipes[k] = title + "\n\n" + text.strip()
                continue
            require(name.startswith(k[0] + " ·"), f"Wrong section for {k}")
            fields = re.fullmatch(
                r"\*\*Depends on\*\* ([^\n]+)\n\n\*\*Size\*\* ([SML])\n\n(.+?)"
                r"\n\n\*\*Accept when\*\* (.+?)\n\n\*\*Checks\*\* ([K0-8 ]+)", text.strip(), re.S)
            require(fields, f"Missing task fields in {k}")
            deps, size, instructions, acceptance, checks = fields.groups()
            tasks[k] = dict(id=k, title=title, size=size, instructions=instructions,
                            acceptance=acceptance, checks=checks.split(),
                            depends_on=[] if deps == "none" else deps.split(),
                            chapters_assigned=[int(r["number"]) for r in rows
                                               if k in r["work_items"].split()],
                            markdown_line=md[:md.index("### " + k + " ·")].count("\n") + 1)
    require(tasks.keys() == TICKETS and recipes.keys() == {f"K{i}" for i in range(9)},
            "Expected 45 tasks and nine recipes")
    slots = [(d, k) for d, ids in deliveries.items() for k in ids + RECURRING]
    prior = set()
    for _, k in slots:
        t = tasks[k]
        require(set(t["depends_on"]) <= prior and k not in t["depends_on"],
                f"Unmet dependency in schedule for {k}")
        require(t["checks"] and set(t["checks"]) <= recipes.keys(), f"Invalid checks on {k}")
        prior.add(k)
    for k, deps in {"A2": ["P1", "A1"], "E5": ["E3", "E4"], "H7": ["E5", "H6"]}.items():
        require(set(deps) <= set(tasks[k]["depends_on"]), f"Missing prerequisite on {k}")
    reviewed = sum(r["status"] == "reviewed" for r in rows)
    receipts = {}
    for line in sections["Delivery receipts"].splitlines():
        if not line.startswith("- ") or line.startswith("- <"):
            continue
        number, ids, sha, result = (s.strip() for s in line[2:].split("|", 3))
        require(ids and re.fullmatch(REV, sha) and result, f"Incomplete receipt {line}")
        for k in ids.split():
            slot = int(number), k
            require(slot in slots and slot not in receipts, f"Invalid or duplicate receipt {slot}")
            if k in ("E3", "E4"):
                require(ids == k and re.match(r"(unmeasured|measured) .+", result),
                        f"Missing separate population decision for {k}")
            receipts[slot] = {"revision": sha, "result": result}
    done = set()
    for d, k in slots:
        if (d, k) in receipts:
            require(set(tasks[k]["depends_on"]) <= done, f"Open dependency for {k}")
            if k in RECURRING:
                require(all(s in receipts for s in slots[:slots.index((d, k))]),
                        f"Premature closure at delivery {d} {k}")
            require(k != "H7" or reviewed == 89, "H7 requires all 89 chapter decisions")
            done.add(k)
    schedule = [dict(delivery=d, id=k, receipt=receipts.get((d, k))) for d, k in slots]
    return dict(schema_version=2, project="The ASI Stack",
                reviewed_revision=re.search(REV, md).group(), assignments="chapters.csv",
                goal=sections["Goal to assign"].strip().removeprefix("> "),
                operating_agreement=sections["Operating agreement"].strip(),
                execution=sections["Start, resume and finish"].strip(),
                group_introductions=groups, suggested_sequence=sequence, recurring=RECURRING,
                schedule=schedule, tasks=[tasks[k] for k in sequence + RECURRING],
                recipes=recipes, reviewed_chapters=reviewed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="print the portable task queue")
    mode.add_argument("--task", choices=sorted(TICKETS), help="show a task and its checks")
    mode.add_argument("--complete", action="store_true", help="require all receipts and reviews")
    args = parser.parse_args()
    try:
        plan = read_plan()
    except (ValueError, OSError, KeyError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return
    if args.task:
        task = next(t for t in plan["tasks"] if t["id"] == args.task)
        print(plan["goal"], plan["operating_agreement"], plan["execution"],
              plan["group_introductions"][args.task[0]], task["id"] + " · " + task["title"],
              "Depends on " + (" ".join(task["depends_on"]) or "none"),
              "Assigned chapters " + (", ".join(map(str, task["chapters_assigned"])) or "none"),
              task["instructions"], "Accept when " + task["acceptance"],
              *(k + " · " + plan["recipes"][k] for k in task["checks"]), sep="\n\n")
        return
    missing = [f"{s['delivery']}.{s['id']}" for s in plan["schedule"] if not s["receipt"]]
    print("45 tasks, 7 deliveries, 9 recipes, 89 chapter assignments checked.")
    print(f"{57-len(missing)}/57 receipts, {plan['reviewed_chapters']}/89 chapters reviewed.")
    if missing:
        print("Next outstanding item", missing[0])
        if args.complete:
            raise SystemExit("Open items " + ", ".join(missing))
    else:
        print("Coverage complete. Inspect evidence and remaining scientific limits.")


if __name__ == "__main__":
    main()
