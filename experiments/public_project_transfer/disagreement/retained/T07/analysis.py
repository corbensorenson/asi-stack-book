#!/usr/bin/env python3
"""Compare independent evaluation with literal-input caching on BBH JSON data."""
import ast
import hashlib
import json
import re
import sys


def evaluate(text):
    if not isinstance(text, str):
        raise ValueError('input is not a string')
    match = re.fullmatch(r'\s*(.*?)\s+is\s*', text, re.DOTALL)
    if not match:
        raise ValueError("expected an expression followed by 'is'")
    tree = ast.parse(match.group(1), mode='eval')

    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not value(node.operand)
        if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.And, ast.Or)):
            # Evaluate all operands, including those that would be short-circuited,
            # so unsupported syntax cannot hide inside an expression.
            operands = [value(operand) for operand in node.values]
            return all(operands) if isinstance(node.op, ast.And) else any(operands)
        raise ValueError('unsupported expression syntax')

    return value(tree.body)


def main():
    result = {'n': None, 'evaluations_saved': None, 'baseline_correct': None,
              'candidate_correct': None, 'decision': 'hold', 'latency': None}
    issues = []
    try:
        if len(sys.argv) != 2:
            raise ValueError('expected exactly one filename')
        with open(sys.argv[1], 'rb') as source:
            raw = source.read()
        revision = 'sha256:' + hashlib.sha256(raw).hexdigest()
        document = json.loads(raw)
        if not isinstance(document, dict) or not isinstance(document.get('examples'), list):
            raise ValueError('expected an object containing an examples array')
        examples = document['examples']
        result.update(n=len(examples), evaluations_saved=0, baseline_correct=0,
                      candidate_correct=0)
        if not examples:
            issues.append({'check': 'workload', 'error': 'no requests'})
        cache = {}
        for index, example in enumerate(examples):
            if not isinstance(example, dict):
                issues.append({'request': index + 1, 'check': 'request', 'error': 'expected an object'})
                continue
            expression = example.get('input')
            label = example.get('target')
            valid_label = isinstance(label, str) and label in ('True', 'False')
            if not valid_label:
                issues.append({'request': index + 1, 'check': 'reference', 'input': expression,
                               'reference': label, 'reference_revision': revision,
                               'error': 'missing or invalid label'})
            try:
                baseline = evaluate(expression)
                if expression in cache:
                    candidate = cache[expression]
                    result['evaluations_saved'] += 1
                else:
                    candidate = evaluate(expression)
                    cache[expression] = candidate
            except (ValueError, SyntaxError, RecursionError, TypeError, MemoryError) as exc:
                issues.append({'request': index + 1, 'check': 'evaluation', 'input': expression,
                               'error': str(exc), 'reference_revision': revision})
                continue
            if valid_label:
                expected = label == 'True'
                result['baseline_correct'] += baseline == expected
                result['candidate_correct'] += candidate == expected
                if baseline != expected or candidate != expected:
                    issues.append({'request': index + 1, 'check': 'reference disagreement',
                                   'input': expression, 'baseline_prediction': str(baseline),
                                   'candidate_prediction': str(candidate), 'reference': label,
                                   'reference_revision': revision})
        if not issues:
            result['decision'] = ('candidate' if result['evaluations_saved'] * 10 >= len(examples)
                                  else 'baseline')
    except (OSError, ValueError, TypeError, UnicodeError, RecursionError, MemoryError) as exc:
        issues.append({'check': 'workload', 'error': str(exc)})
    if issues:
        result['issues'] = issues
    print(json.dumps(result))


if __name__ == '__main__':
    main()
