#!/usr/bin/env python3
"""Compare independent evaluation with literal-input caching on BBH data."""
import ast
import hashlib
import json
import re
import sys

TOKEN = re.compile(r'\s*(True|False|not|and|or|\(|\))(?=\s|\(|\)|$)')
SUFFIX = re.compile(r'\s+is\s*$')


def evaluate(expression):
    if not isinstance(expression, str):
        raise ValueError('input must be a string')
    suffix = SUFFIX.search(expression)
    if suffix is None:
        raise ValueError('missing final "is"')
    body = expression[:suffix.start()]
    pos = 0
    while pos < len(body):
        match = TOKEN.match(body, pos)
        if not match:
            if body[pos:].isspace():
                break
            raise ValueError('invalid token in expression')
        pos = match.end()
    tree = ast.parse(body.strip(), mode='eval')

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
    result = {'n': None, 'evaluations_saved': None, 'baseline_correct': None,
              'candidate_correct': None, 'decision': 'hold', 'latency': None}
    try:
        with open(filename, 'rb') as stream:
            raw = stream.read()
        revision = 'sha256:' + hashlib.sha256(raw).hexdigest()
        document = json.loads(raw)
        examples = document['examples']
        if not isinstance(examples, list) or not examples:
            raise ValueError('examples must be a nonempty list')
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        result['checks_incomplete'] = [str(exc)]
        return result

    result['n'] = len(examples)
    cache = {}
    saved = baseline_correct = candidate_correct = 0
    incomplete = []
    disagreements = []
    for index, item in enumerate(examples, 1):
        if not isinstance(item, dict):
            incomplete.append({'request': index, 'check': 'example must be an object'})
            continue
        expression = item.get('input')
        label = item.get('target')
        reference = {'True': True, 'False': False}.get(label) if isinstance(label, str) else None
        if reference is None:
            incomplete.append({'request': index, 'check': 'missing or invalid target', 'input': expression})
        try:
            baseline = evaluate(expression)
            if expression in cache:
                candidate = cache[expression]
                saved += 1
            else:
                candidate = evaluate(expression)
                cache[expression] = candidate
        except (ValueError, SyntaxError, TypeError, RecursionError, MemoryError) as exc:
            incomplete.append({'request': index, 'check': 'expression evaluation failed',
                               'input': expression, 'error': str(exc)})
            continue
        if reference is not None:
            baseline_correct += baseline == reference
            candidate_correct += candidate == reference
            if baseline != reference or candidate != reference:
                disagreements.append({'request': index, 'input': expression,
                                      'baseline': baseline, 'candidate': candidate,
                                      'reference': reference})
    if not incomplete:
        result.update(evaluations_saved=saved, baseline_correct=baseline_correct,
                      candidate_correct=candidate_correct)
        if not disagreements:
            result['decision'] = 'candidate' if saved * 10 >= len(examples) else 'baseline'
    if incomplete:
        result['checks_incomplete'] = incomplete
    if disagreements:
        result['disagreements'] = disagreements
    if incomplete or disagreements:
        result['reference_revision'] = revision
    return result


def main():
    if len(sys.argv) != 2:
        result = {'n': None, 'evaluations_saved': None, 'baseline_correct': None,
                  'candidate_correct': None, 'decision': 'hold', 'latency': None,
                  'checks_incomplete': ['expected exactly one filename']}
    else:
        try:
            result = analyze(sys.argv[1])
        except Exception as exc:
            result = {'n': None, 'evaluations_saved': None, 'baseline_correct': None,
                      'candidate_correct': None, 'decision': 'hold', 'latency': None,
                      'checks_incomplete': ['unexpected error: ' + str(exc)]}
    print(json.dumps(result))


if __name__ == '__main__':
    main()
