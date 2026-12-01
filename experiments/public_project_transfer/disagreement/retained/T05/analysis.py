import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def evaluate(expression):
    tokens = re.findall(r"\w+|[^\w\s]", expression)
    if tokens[-1:] == ["is"]:
        tokens.pop()

    tokens = iter(tokens)
    current = next(tokens, None)

    def accept(token):
        nonlocal current
        if current != token:
            return False
        current = next(tokens, None)
        return True

    def parse_or():
        value = parse_and()
        while accept("or"):
            right = parse_and()
            value = value or right
        return value

    def parse_and():
        value = parse_operand()
        while accept("and"):
            right = parse_operand()
            value = value and right
        return value

    def parse_operand():
        if accept("not"):
            return not parse_operand()
        if accept("("):
            value = parse_or()
            if not accept(")"):
                raise ValueError("expected ')'")
            return value
        if accept("True"):
            return True
        if accept("False"):
            return False
        raise ValueError(f"expected a Boolean operand, found {current!r}")

    result = parse_or()
    if current is not None:
        raise ValueError(f"unexpected token {current!r}")
    return result


def predict(expression, route, issues):
    try:
        return evaluate(expression)
    except (ValueError, RecursionError) as error:
        issues.append(f"{route} evaluation failed ({error})")
        return None


def report_issue(filename, revision, **details):
    diagnostic = {"file": str(filename), "reference_revision": revision, **details}
    print(json.dumps(diagnostic), file=sys.stderr)


def analyze(filename):
    result = {
        "n": 0,
        "evaluations_saved": 0,
        "baseline_correct": 0,
        "candidate_correct": 0,
        "decision": "hold",
        "latency": None,
    }
    revision = None
    try:
        data = filename.read_bytes()
        revision = f"sha256:{hashlib.sha256(data).hexdigest()}"
        document = json.loads(data)
        if not isinstance(document, dict) or not isinstance(document.get("examples"), list):
            raise ValueError("expected an 'examples' array")
    except (OSError, ValueError, RecursionError) as error:
        report_issue(filename, revision, issues=[f"could not load the reference ({error})"])
        return result

    examples = document["examples"]
    result["n"] = len(examples)
    cache = {}
    for request, example in enumerate(examples, start=1):
        if not isinstance(example, dict):
            report_issue(filename, revision, request=request, issues=["expected an example object"])
            continue

        issues = []
        expression = example.get("input")
        baseline = candidate = None
        if isinstance(expression, str):
            baseline = predict(expression, "baseline", issues)
            if expression in cache:
                candidate = cache[expression]
                result["evaluations_saved"] += 1
            else:
                candidate = predict(expression, "candidate", issues)
                if candidate is not None:
                    cache[expression] = candidate
        else:
            issues.append("input is missing or is not a string")

        target = example.get("target")
        if target in ("True", "False"):
            expected = target == "True"
            for route, prediction in (("baseline", baseline), ("candidate", candidate)):
                if prediction is expected:
                    result[f"{route}_correct"] += 1
                elif prediction is not None:
                    issues.append(f"{route} prediction disagrees with the reference")
        else:
            issues.append("target is missing" if "target" not in example else "unknown target label")

        if issues:
            report_issue(
                filename,
                revision,
                request=request,
                input=expression,
                target=target,
                baseline=baseline,
                candidate=candidate,
                issues=issues,
            )

    n = result["n"]
    if result["baseline_correct"] == result["candidate_correct"] == n:
        result["decision"] = "candidate" if n and 10 * result["evaluations_saved"] >= n else "baseline"
    return result


def main():
    parser = argparse.ArgumentParser(description="Evaluate literal caching on BBH Boolean expressions.")
    parser.add_argument("filename", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.filename)))


if __name__ == "__main__":
    main()
