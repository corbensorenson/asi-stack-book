import ast
import json
import re
import sys


BOOLEAN_TOKENS = re.compile(r"(?:\s|[()]|\b(?:True|False|not|and|or)\b)+")
LABELS = {"True": True, "False": False}


def evaluate_node(node):
    if isinstance(node, ast.Constant) and type(node.value) is bool:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not evaluate_node(node.operand)
    if isinstance(node, ast.BoolOp):
        values = [evaluate_node(value) for value in node.values]
        if isinstance(node.op, ast.And):
            return all(values)
        if isinstance(node.op, ast.Or):
            return any(values)
    raise ValueError("Unsupported Boolean expression")


def evaluate(input_text):
    if not isinstance(input_text, str):
        raise ValueError("Input must be a string")
    expression = re.sub(r"\bis\Z", "", input_text.strip()).rstrip()
    if not BOOLEAN_TOKENS.fullmatch(expression):
        raise ValueError("Invalid Boolean expression tokens")
    return evaluate_node(ast.parse(expression, mode="eval").body)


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
        with open(filename, encoding="utf-8") as stream:
            examples = json.load(stream)["examples"]
        if not isinstance(examples, list):
            raise ValueError("Examples must be a list")
        result["n"] = len(examples)
        cache = {}
        for example in examples:
            input_text = example["input"]
            baseline = evaluate(input_text)
            cache_hit = input_text in cache
            if not cache_hit:
                cache[input_text] = evaluate(input_text)
            candidate = cache[input_text]

            target = LABELS[example["target"]]
            result["evaluations_saved"] += cache_hit
            result["baseline_correct"] += baseline == target
            result["candidate_correct"] += candidate == target

        n = result["n"]
        if (
            n > 0
            and 10 * result["evaluations_saved"] >= n
            and result["baseline_correct"] == result["candidate_correct"] == n
        ):
            result["decision"] = "candidate"
        else:
            result["decision"] = "baseline"
    except (OSError, KeyError, TypeError, ValueError, SyntaxError, RecursionError):
        # The decision stays on hold and counts describe fully scored rows.
        pass
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(sys.argv[1] if len(sys.argv) == 2 else None)))
