import ast
import json
import re
import sys


BOOLEAN_TOKENS = re.compile(r"(?:True\b|False\b|not\b|and\b|or\b|[() ])+")


def evaluate_node(node):
    if isinstance(node, ast.Constant) and type(node.value) is bool:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not evaluate_node(node.operand)
    if isinstance(node, ast.BoolOp):
        # Visit every operand so a decisive value cannot hide invalid syntax.
        values = [evaluate_node(operand) for operand in node.values]
        if isinstance(node.op, ast.And):
            return all(values)
        if isinstance(node.op, ast.Or):
            return any(values)
    raise ValueError("Unsupported Boolean expression")


def evaluate_expression(input_text):
    expression = " ".join(input_text.split()).removesuffix(" is")
    if not BOOLEAN_TOKENS.fullmatch(expression):
        raise ValueError("Unexpected token in Boolean expression")
    return evaluate_node(ast.parse(expression, mode="eval").body)


def compare(data_filenames):
    result = {
        "n": 0,
        "evaluations_saved": 0,
        "baseline_correct": 0,
        "candidate_correct": 0,
        "decision": "hold",
        "latency": None,
    }
    try:
        (filename,) = data_filenames
        with open(filename, encoding="utf-8") as data_file:
            data = json.load(data_file)
        if not isinstance(data, dict) or not isinstance(data.get("examples"), list):
            raise ValueError("Expected an examples list")
        examples = data["examples"]
        n = result["n"] = len(examples)
        cache = {}

        for row in examples:
            if not isinstance(row, dict) or not isinstance(row.get("input"), str):
                raise ValueError("Expected a text input")
            input_text = row["input"]
            target = row.get("target")
            if target not in ("True", "False"):
                raise ValueError("Unknown target label")

            baseline_prediction = evaluate_expression(input_text)
            if input_text in cache:
                result["evaluations_saved"] += 1
            else:
                cache[input_text] = evaluate_expression(input_text)
            candidate_prediction = cache[input_text]

            expected = target == "True"
            result["baseline_correct"] += baseline_prediction == expected
            result["candidate_correct"] += candidate_prediction == expected

        if (
            n > 0
            and result["evaluations_saved"] * 10 >= n
            and result["baseline_correct"] == result["candidate_correct"] == n
        ):
            result["decision"] = "candidate"
        else:
            result["decision"] = "baseline"
    except Exception:
        # Any failed run stays on hold, with counts for completed rows.
        pass
    return result


if __name__ == "__main__":
    print(json.dumps(compare(sys.argv[1:])))
