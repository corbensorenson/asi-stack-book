import argparse
from collections import deque
import json
import re


def evaluate(expression):
    """Evaluate the Boolean expression in a recorded input."""
    tokens = deque(re.findall(r"\w+|[^\w\s]", expression))
    if tokens and tokens[-1] == "is":
        tokens.pop()

    def parse_operand():
        if not tokens:
            raise ValueError("Expected a Boolean operand")
        token = tokens.popleft()
        if token == "True":
            return True
        if token == "False":
            return False
        if token == "not":
            return not parse_operand()
        if token == "(":
            value = parse_or()
            if not tokens or tokens.popleft() != ")":
                raise ValueError("Expected a closing parenthesis")
            return value
        raise ValueError("Unexpected Boolean token")

    def parse_and():
        value = parse_operand()
        while tokens and tokens[0] == "and":
            tokens.popleft()
            right = parse_operand()
            value = value and right
        return value

    def parse_or():
        value = parse_and()
        while tokens and tokens[0] == "or":
            tokens.popleft()
            right = parse_and()
            value = value or right
        return value

    value = parse_or()
    if tokens:
        raise ValueError("Unexpected tokens after the expression")
    return value


def try_evaluate(expression):
    try:
        return evaluate(expression)
    except (ValueError, RecursionError):
        return None


def analyze(filename):
    result = {
        "n": 0,
        "evaluations_saved": 0,
        "baseline_correct": 0,
        "candidate_correct": 0,
        "decision": "hold",
        "latency": None,
    }
    try:
        with open(filename, encoding="utf-8") as source:
            data = json.load(source)
    except (OSError, ValueError, RecursionError):
        return result

    if not isinstance(data, dict) or not isinstance(data.get("examples"), list):
        return result

    examples = data["examples"]
    result["n"] = len(examples)
    cache = {}
    labels = {"True": True, "False": False}
    for example in examples:
        if not isinstance(example, dict):
            continue
        expression = example.get("input")
        if not isinstance(expression, str):
            continue

        baseline = try_evaluate(expression)
        if expression in cache:
            result["evaluations_saved"] += 1
        else:
            cache[expression] = try_evaluate(expression)
        candidate = cache[expression]

        target = example.get("target")
        if isinstance(target, str) and target in labels:
            reference = labels[target]
            result["baseline_correct"] += baseline is reference
            result["candidate_correct"] += candidate is reference

    n = result["n"]
    if result["baseline_correct"] != n or result["candidate_correct"] != n:
        return result

    if n and 10 * result["evaluations_saved"] >= n:
        result["decision"] = "candidate"
    else:
        result["decision"] = "baseline"
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename")
    args = parser.parse_args()
    print(json.dumps(analyze(args.filename)))


if __name__ == "__main__":
    main()
