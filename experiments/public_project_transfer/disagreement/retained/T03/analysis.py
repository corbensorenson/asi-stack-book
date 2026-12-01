import ast
import json
import re
import sys


def evaluate(text):
    if not isinstance(text, str):
        raise ValueError('input must be text')
    match = re.fullmatch(r'\s*(.*?)\s+is\s*', text, re.DOTALL)
    if not match:
        raise ValueError('missing terminal is')
    expression = match.group(1)
    # Only the benchmark's Boolean language is accepted, including inside
    # branches that would otherwise be skipped by short-circuit evaluation.
    if not re.fullmatch(r'(?:\s|True\b|False\b|not\b|and\b|or\b|[()])+', expression):
        raise ValueError('invalid token')
    tree = ast.parse(expression.strip(), mode='eval')

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not visit(node.operand)
        if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.And, ast.Or)):
            values = [visit(value) for value in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        raise ValueError('invalid expression')

    return visit(tree.body)


def analyze(filename):
    result = {'n': 0, 'evaluations_saved': 0, 'baseline_correct': 0,
              'candidate_correct': 0, 'decision': 'hold', 'latency': None}
    try:
        with open(filename, encoding='utf-8') as source:
            data = json.load(source)
        examples = data['examples']
        if not isinstance(examples, list):
            return result
        result['n'] = len(examples)
        cache = {}
        error = not examples
        for example in examples:
            try:
                text = example['input']
                baseline = evaluate(text)
                if text in cache:
                    candidate = cache[text]
                    result['evaluations_saved'] += 1
                else:
                    candidate = evaluate(text)
                    cache[text] = candidate
                label = example['target']
                if not isinstance(label, str) or label not in ('True', 'False'):
                    error = True
                    continue
                reference = label == 'True'
                result['baseline_correct'] += baseline == reference
                result['candidate_correct'] += candidate == reference
                if baseline != reference or candidate != reference:
                    error = True
            except (KeyError, TypeError, ValueError, SyntaxError, RecursionError, MemoryError):
                error = True
        if not error:
            result['decision'] = ('candidate' if result['evaluations_saved'] * 10 >= result['n']
                                  else 'baseline')
    except (OSError, ValueError, TypeError, KeyError, RecursionError, MemoryError):
        pass
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(json.dumps({'n': 0, 'evaluations_saved': 0, 'baseline_correct': 0,
                          'candidate_correct': 0, 'decision': 'hold', 'latency': None}))
    else:
        print(json.dumps(analyze(sys.argv[1])))
