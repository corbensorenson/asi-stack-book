import ast
import hashlib
import json
from pathlib import Path
import re
import sys


LABELS = {"True": True, "False": False}
TOKENS = set(LABELS) | {"and", "or", "not", "(", ")"}
EXPRESSION_ERRORS = (SyntaxError, ValueError, RecursionError, OverflowError)


def evaluate_node(node):
    if isinstance(node, ast.Constant) and type(node.value) is bool:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not evaluate_node(node.operand)
    if isinstance(node, ast.BoolOp):
        # Visit every operand so a short circuit cannot conceal invalid syntax.
        operands = [evaluate_node(operand) for operand in node.values]
        if isinstance(node.op, ast.And):
            return all(operands)
        if isinstance(node.op, ast.Or):
            return any(operands)
    raise ValueError("unsupported Boolean expression")


def evaluate(expression):
    tokens = [part for part in re.split(r"([()])|\s+", expression) if part]
    if tokens and tokens[-1] == "is":
        tokens.pop()
    if not tokens or any(token not in TOKENS for token in tokens):
        raise ValueError("expected a Boolean expression using True, False, not, and, or")
    tree = ast.parse(" ".join(tokens), mode="eval")
    return evaluate_node(tree.body)


def report(**details):
    print(json.dumps(details), file=sys.stderr)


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
        content = Path(filename).read_bytes()
        revision = "sha256:" + hashlib.sha256(content).hexdigest()
        dataset = json.loads(content)
        if not isinstance(dataset, dict) or not isinstance(dataset.get("examples"), list):
            raise ValueError("expected an object with an examples list")
    except (OSError, ValueError, RecursionError) as error:
        report(check="load workload", filename=filename, reference_revision=revision, error=str(error))
        return result

    examples = dataset["examples"]
    result["n"] = len(examples)
    cache = {}
    has_errors = False
    for request, row in enumerate(examples, start=1):
        if not isinstance(row, dict):
            report(request=request, reference_revision=revision, error="expected an example object")
            has_errors = True
            continue

        expression = row.get("input")
        target = row.get("target")
        issues = []
        baseline = candidate = None
        if isinstance(expression, str):
            try:
                baseline = evaluate(expression)
            except EXPRESSION_ERRORS as error:
                issues.append(f"baseline evaluation failed: {error}")

            try:
                if expression in cache:
                    candidate = cache[expression]
                    result["evaluations_saved"] += 1
                else:
                    candidate = evaluate(expression)
                    cache[expression] = candidate
            except EXPRESSION_ERRORS as error:
                issues.append(f"candidate evaluation failed: {error}")
        else:
            issues.append("missing or invalid input")

        label = LABELS.get(target) if isinstance(target, str) else None
        if label is None:
            issues.append("missing or invalid target label")
        else:
            for route, prediction in (("baseline", baseline), ("candidate", candidate)):
                if prediction is label:
                    result[f"{route}_correct"] += 1
                elif prediction is not None:
                    issues.append(f"{route} disagrees with target")

        if issues:
            has_errors = True
            report(
                request=request,
                input=expression,
                baseline_prediction=baseline,
                candidate_prediction=candidate,
                target=target,
                reference_revision=revision,
                issues=issues,
            )

    if not has_errors:
        result["decision"] = "baseline"
        if examples and 10 * result["evaluations_saved"] >= len(examples):
            result["decision"] = "candidate"
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 analysis.py FILENAME")
    print(json.dumps(analyze(sys.argv[1])))
