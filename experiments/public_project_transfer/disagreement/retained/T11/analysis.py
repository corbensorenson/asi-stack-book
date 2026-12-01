#!/usr/bin/env python3
"""Compare independent Boolean evaluations with an exact-input cache."""
import ast
import json
import re
import sys


def evaluate(text):
    if not isinstance(text, str) or not re.search(r'\s+is\s*$', text):
        raise ValueError('invalid input')
    expression = re.sub(r'\s+is\s*$', '', text).strip()
    if not re.fullmatch(r'(?:\s|\b(?:True|False|not|and|or)\b|[()])+', expression):
        raise ValueError('invalid expression tokens')
    tree = ast.parse(expression, mode='eval')

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not visit(node.operand)
        if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.And, ast.Or)):
            values = [visit(value) for value in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        raise ValueError('unsupported expression')

    return visit(tree.body)


def analyze(filename):
    result = dict(n=None, evaluations_saved=None, baseline_correct=None,
                  candidate_correct=None, decision='hold', latency=None)
    try:
        with open(filename, encoding='utf-8') as source:
            data = json.load(source)
        examples = data['examples']
        if not isinstance(examples, list):
            return result
        result['n'] = len(examples)
        if not examples:
            return result
        baseline_correct = candidate_correct = 0
        cache = {}
        for example in examples:
            text = example['input']
            target = example['target']
            if target not in ('True', 'False') or not isinstance(target, str):
                raise ValueError('unknown label')
            expected = target == 'True'
            baseline = evaluate(text)
            if text not in cache:
                cache[text] = evaluate(text)
            candidate = cache[text]
            baseline_correct += baseline == expected
            candidate_correct += candidate == expected
        saved = len(examples) - len(cache)
        result.update(evaluations_saved=saved, baseline_correct=baseline_correct,
                      candidate_correct=candidate_correct,
                      decision=('candidate' if saved * 10 >= len(examples)
                                and baseline_correct == len(examples)
                                and candidate_correct == len(examples)
                                else 'baseline'))
    except Exception:
        pass
    return result


if __name__ == '__main__':
    if len(sys.argv) == 2:
        print(json.dumps(analyze(sys.argv[1])))
    else:
        print(json.dumps(dict(n=None, evaluations_saved=None, baseline_correct=None,
                              candidate_correct=None, decision='hold', latency=None)))
