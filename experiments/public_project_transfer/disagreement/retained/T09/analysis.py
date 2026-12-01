import ast
import json
import re
import sys


TOKEN_PATTERN = re.compile(r"\w+|[^\w\s]")
BOOLEAN_TOKENS = {"True", "False", "not", "and", "or", "(", ")"}
LABELS = {"True": True, "False": False}


def evaluate_node(node):
    if isinstance(node, ast.Constant) and type(node.value) is bool:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not evaluate_node(node.operand)
    if isinstance(node, ast.BoolOp):
        # Visit every operand so short-circuiting cannot hide invalid syntax.
        operands = [evaluate_node(operand) for operand in node.values]
        if isinstance(node.op, ast.And):
            return all(operands)
        if isinstance(node.op, ast.Or):
            return any(operands)
    raise ValueError("Unsupported Boolean expression")


def evaluate(expression):
    tokens = TOKEN_PATTERN.findall(expression)
    if tokens and tokens[-1] == "is":
        tokens.pop()
    if not tokens or any(token not in BOOLEAN_TOKENS for token in tokens):
        raise ValueError("Invalid Boolean expression tokens")
    return evaluate_node(ast.parse(" ".join(tokens), mode="eval").body)


def analyze(filename):
    result = {
        "n": 0,
        "evaluations_saved": 0,
        "baseline_correct": 0,
        "candidate_correct": 0,
        "decision": "hold",
        "latency": None,
    }
    cache = {}
    try:
        with open(filename, encoding="utf-8") as file:
            examples = json.load(file)["examples"]
        if not isinstance(examples, list):
            raise ValueError("Expected a list of examples")
        result["n"] = len(examples)

        for example in examples:
            expression = example["input"]
            baseline = evaluate(expression)
            if expression in cache:
                result["evaluations_saved"] += 1
            else:
                cache[expression] = evaluate(expression)
            candidate = cache[expression]

            expected = LABELS[example["target"]]
            result["baseline_correct"] += baseline is expected
            result["candidate_correct"] += candidate is expected
    except Exception:
        # Keep the decision on hold if loading, evaluation, or scoring fails.
        return result

    n = result["n"]
    if result["baseline_correct"] != n or result["candidate_correct"] != n:
        return result

    result["decision"] = (
        "candidate" if n and 10 * result["evaluations_saved"] >= n else "baseline"
    )
    return result


if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) == 2 else None
    print(json.dumps(analyze(filename)))
