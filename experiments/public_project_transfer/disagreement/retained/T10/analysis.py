import ast
import json
import re
import sys


TOKENS = re.compile(r'\s*(True|False|not|and|or|\(|\))(?=\s|\(|\)|$)')


def evaluate(text):
    if not isinstance(text, str):
        raise ValueError('input must be text')
    match = re.fullmatch(r'\s*(.*?)\s+is\s*', text, re.DOTALL)
    if not match:
        raise ValueError('missing expression terminator')
    expression = match.group(1)
    position = 0
    while position < len(expression):
        token = TOKENS.match(expression, position)
        if not token:
            raise ValueError('invalid token')
        position = token.end()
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


def main():
    result = {'n': 0, 'evaluations_saved': 0, 'baseline_correct': 0,
              'candidate_correct': 0, 'decision': 'hold', 'latency': None}
    try:
        if len(sys.argv) != 2:
            raise ValueError('expected one filename')
        with open(sys.argv[1], encoding='utf-8') as file:
            data = json.load(file)
        examples = data['examples']
        if not isinstance(examples, list) or not examples:
            raise ValueError('expected nonempty examples')
        result['n'] = len(examples)
        cache = {}
        mismatch = False
        for example in examples:
            text = example['input']
            label = example['target']
            if label not in ('True', 'False') or not isinstance(label, str):
                raise ValueError('unknown label')
            baseline = evaluate(text)
            if text in cache:
                candidate = cache[text]
                result['evaluations_saved'] += 1
            else:
                candidate = evaluate(text)
                cache[text] = candidate
            reference = label == 'True'
            result['baseline_correct'] += baseline == reference
            result['candidate_correct'] += candidate == reference
            if baseline != reference or candidate != reference:
                mismatch = True
        if not mismatch:
            result['decision'] = ('candidate' if result['evaluations_saved'] * 10 >= result['n']
                                  else 'baseline')
    except Exception:
        pass
    print(json.dumps(result))


if __name__ == '__main__':
    main()
