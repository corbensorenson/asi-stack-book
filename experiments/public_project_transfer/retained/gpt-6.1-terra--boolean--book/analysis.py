#!/usr/bin/env python3
"""Compare independent evaluation with an exact input-text cache."""
import ast
import json
import re
import sys


def evaluate(text):
    if not isinstance(text, str):
        raise ValueError("input must be text")
    match = re.fullmatch(r"\s*(.*?)\s+is\s*", text, re.DOTALL)
    if not match or not match.group(1):
        raise ValueError("missing expression or final 'is'")
    expression = match.group(1)
    # Only the benchmark's Boolean vocabulary and parentheses are permitted.
    if re.search(r"[^A-Za-z()\s]", expression):
        raise ValueError("invalid character")
    tokens = re.findall(r"[A-Za-z]+|[()]", expression)
    if any(token not in {"True", "False", "not", "and", "or", "(", ")"} for token in tokens):
        raise ValueError("invalid token")
    tree = ast.parse(expression.strip(), mode="eval")

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not visit(node.operand)
        if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.And, ast.Or)):
            values = [visit(value) for value in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        raise ValueError("unsupported expression")

    return visit(tree.body)


def main():
    result = {"n": None, "evaluations_saved": None, "baseline_correct": None,
              "candidate_correct": None, "decision": "hold", "latency": None}
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected one data filename")
        with open(sys.argv[1], encoding="utf-8") as source:
            records = json.load(source)["examples"]
        if not isinstance(records, list):
            raise ValueError("examples must be a list")
        result["n"] = len(records)
        if not records:
            raise ValueError("empty dataset")
        cache = {}
        baseline_correct = candidate_correct = 0
        for record in records:
            text, label = record["input"], record["target"]
            if not isinstance(label, str) or label not in ("True", "False"):
                raise ValueError("unknown label")
            baseline = evaluate(text)
            if text not in cache:
                cache[text] = evaluate(text)
            candidate = cache[text]
            expected = label == "True"
            baseline_correct += baseline == expected
            candidate_correct += candidate == expected
        n = len(records)
        saved = n - len(cache)
        result.update(evaluations_saved=saved, baseline_correct=baseline_correct,
                      candidate_correct=candidate_correct,
                      decision="candidate" if saved * 10 >= n and
                      baseline_correct == n and candidate_correct == n else "baseline")
    except Exception:
        # Partial counts cannot establish correctness or the savings rate.
        pass
    print(json.dumps(result))


if __name__ == "__main__":
    main()
