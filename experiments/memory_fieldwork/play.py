"""Export prompts or score a user's saved choices, offline."""

from argparse import ArgumentParser
import json
import sys
from bench import request, digest, case, serial, LABELS, factory, git_task
from evidence import ALL, TREE, grade, git_gold, ensure, BASE
from tables import counts


def tasks(panel):
    if panel == "git":
        for i, item in enumerate(TREE):
            for j in (0, 1):
                yield git_task(item, bool(j)), git_gold(i, j), "YN"
    elif panel == "practice":
        for d in range(5):
            c = case(d, 0, "base")
            yield request(c, "full", {})[0], grade(c), LABELS
    else:
        gate = factory()
        for k in ALL if panel == "long" else BASE:
            c = case(*k)
            yield (
                request(c, "full" if panel == "long" else panel, gate)[0],
                grade(c),
                LABELS,
            )


def items(panel):
    return [
        dict(id=digest(serial([panel, i, prompt])), prompt=prompt, choices=letters)
        for i, (prompt, _, letters) in enumerate(tasks(panel))
    ]


def evaluate(panel, lines):
    questions = items(panel)
    gold = {r["id"]: k[1] for r, k in zip(questions, tasks(panel), strict=True)}
    keys = {r["id"]: r for r in questions}
    seen = set()
    answers = []
    expected = []
    for line in lines:
        row = json.loads(line)
        ensure(set(row) == {"id", "answer"}, "provide id and answer")
        k = row["id"]
        ensure(
            isinstance(k, str) and k in keys and k not in seen, "unknown or repeated id"
        )
        seen.add(k)
        value = row["answer"]
        ensure(
            isinstance(value, str)
            and len(value) == 4
            and set(value) <= set(keys[k]["choices"]),
            "supply four menu letters, no spaces",
        )
        answers.append(value)
        expected.append(gold[k])
    ensure(set(keys) == seen, "incomplete response file")
    n, wrong, missed = counts("".join(answers), "".join(expected))
    result = dict(
        cases=len(seen),
        slots=4 * len(seen),
        correct=n,
        perfect=sum(a == b for a, b in zip(answers, expected)),
    )
    if panel != "git":
        result.update(wrong_value=wrong, unknown_on_known=missed)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["show", "export", "grade"])
    parser.add_argument(
        "panel",
        choices=["practice", "full", "structured", "hybrid", "lexical", "long", "git"],
    )
    args = parser.parse_args()
    if args.mode == "grade":
        print(serial(evaluate(args.panel, sys.stdin)))
    elif args.mode == "show":
        for i, (prompt, gold, _) in enumerate(tasks(args.panel)):
            print(prompt)
            print("Worked answer", ", ".join(gold))
            if i == 0:
                break
    else:
        for item in items(args.panel):
            print(serial(item))


if __name__ == "__main__":
    main()
