import ast
import json
import sys


TOKENS = frozenset(("True", "False", "not", "and", "or", "(", ")"))
LABELS = ("True", "False")


def evaluate_node(node):
    if isinstance(node, ast.Constant) and type(node.value) is bool:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not evaluate_node(node.operand)
    if isinstance(node, ast.BoolOp):
        # Check every operand, including those a Boolean operation can skip.
        values = [evaluate_node(value) for value in node.values]
        return all(values) if isinstance(node.op, ast.And) else any(values)
    raise ValueError("Unsupported Boolean expression")


def evaluate(expression):
    tokens = expression.replace("(", " ( ").replace(")", " ) ").split()
    if tokens and tokens[-1] == "is":
        tokens.pop()
    if not tokens or any(token not in TOKENS for token in tokens):
        return None
    try:
        tree = ast.parse(" ".join(tokens), mode="eval")
        return str(evaluate_node(tree.body))
    except (SyntaxError, ValueError, RecursionError):
        return None


def analyze(filename):
    report = {
        "n": 0,
        "evaluations_saved": 0,
        "baseline_correct": 0,
        "candidate_correct": 0,
        "decision": "hold",
        "latency": None,
    }
    if filename is None:
        return report
    try:
        with open(filename, encoding="utf-8") as source:
            data = json.load(source)
    except (OSError, ValueError, RecursionError):
        return report
    if not isinstance(data, dict) or not isinstance(data.get("examples"), list):
        return report

    examples = data["examples"]
    report["n"] = len(examples)
    cache = {}
    valid = True
    for example in examples:
        if not isinstance(example, dict) or not isinstance(example.get("input"), str):
            valid = False
            continue

        expression = example["input"]
        baseline = evaluate(expression)
        if expression in cache:
            report["evaluations_saved"] += 1
        else:
            cache[expression] = evaluate(expression)
        candidate = cache[expression]

        target = example.get("target")
        if baseline is None or candidate is None or target not in LABELS:
            valid = False
        if target in LABELS:
            report["baseline_correct"] += baseline == target
            report["candidate_correct"] += candidate == target

    if valid:
        report["decision"] = "baseline"
        if (
            examples
            and 10 * report["evaluations_saved"] >= report["n"]
            and report["baseline_correct"] == report["candidate_correct"] == report["n"]
        ):
            report["decision"] = "candidate"
    return report


if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) == 2 else None
    print(json.dumps(analyze(filename)))
