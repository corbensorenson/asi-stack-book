import json
import re
import sys


def evaluate(input_text):
    tokens = iter(re.findall(r"[()]|[^\s()]+", input_text))
    token = next(tokens, None)

    def consume(expected):
        nonlocal token
        if token != expected:
            return False
        token = next(tokens, None)
        return True

    def parse_or():
        value = parse_and()
        while consume("or"):
            right = parse_and()
            value = value or right
        return value

    def parse_and():
        value = parse_not()
        while consume("and"):
            right = parse_not()
            value = value and right
        return value

    def parse_not():
        negate = False
        while consume("not"):
            negate = not negate
        value = parse_atom()
        return not value if negate else value

    def parse_atom():
        if consume("True"):
            return True
        if consume("False"):
            return False
        if consume("("):
            value = parse_or()
            if consume(")"):
                return value
        raise ValueError("Expected a Boolean literal or a balanced group")

    value = parse_or()
    consume("is")
    if token is not None:
        raise ValueError("Unexpected trailing token")
    return "True" if value else "False"


def analyze(filename):
    report = {
        "n": None,
        "evaluations_saved": None,
        "baseline_correct": None,
        "candidate_correct": None,
        "decision": "hold",
        "latency": None,
    }
    if filename is None:
        return report

    try:
        with open(filename, encoding="utf-8") as source:
            data = json.load(source)
        if not isinstance(data, dict) or not isinstance(data.get("examples"), list):
            raise ValueError("Expected an examples list")

        examples = data["examples"]
        n = report["n"] = len(examples)
        cache = {}
        baseline_correct = candidate_correct = 0
        for example in examples:
            if not isinstance(example, dict) or not isinstance(example.get("input"), str):
                raise ValueError("Expected a string input")
            input_text = example["input"]
            baseline = evaluate(input_text)
            if input_text not in cache:
                cache[input_text] = evaluate(input_text)
            candidate = cache[input_text]

            target = example.get("target")
            if target not in ("True", "False"):
                raise ValueError("Unknown target label")
            baseline_correct += baseline == target
            candidate_correct += candidate == target
    except (OSError, ValueError, RecursionError):
        return report

    saved = n - len(cache)
    decision = "baseline"
    if n > 0 and saved * 10 >= n and baseline_correct == candidate_correct == n:
        decision = "candidate"
    report.update(
        evaluations_saved=saved,
        baseline_correct=baseline_correct,
        candidate_correct=candidate_correct,
        decision=decision,
    )
    return report


if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) == 2 else None
    print(json.dumps(analyze(filename)))
