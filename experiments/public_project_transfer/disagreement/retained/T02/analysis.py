import json
import re
import sys


TOKEN = re.compile(r'\s*(True|False|not|and|or|is|\(|\))(?=\s|\(|\)|$)')


def evaluate(text):
    if not isinstance(text, str):
        raise ValueError('input is not text')
    tokens = []
    pos = 0
    while pos < len(text):
        if text[pos:].isspace():
            break
        match = TOKEN.match(text, pos)
        if not match:
            raise ValueError('unrecognized token')
        tokens.append(match.group(1))
        pos = match.end()
    index = 0

    def take(token):
        nonlocal index
        if index < len(tokens) and tokens[index] == token:
            index += 1
            return True
        return False

    def atom():
        if take('True'):
            return True
        if take('False'):
            return False
        if take('('):
            result = disjunction()
            if not take(')'):
                raise ValueError('missing closing parenthesis')
            return result
        raise ValueError('expected boolean or parenthesis')

    def negation():
        if take('not'):
            return not negation()
        return atom()

    def conjunction():
        result = negation()
        while take('and'):
            right = negation()
            result = result and right
        return result

    def disjunction():
        result = conjunction()
        while take('or'):
            right = conjunction()
            result = result or right
        return result

    result = disjunction()
    if not take('is') or index != len(tokens):
        raise ValueError('invalid expression ending')
    return result


def run(filename):
    output = dict(n=None, evaluations_saved=None, baseline_correct=None,
                  candidate_correct=None, decision='hold', latency=None)
    try:
        with open(filename, encoding='utf-8') as file:
            data = json.load(file)
        examples = data['examples']
        if not isinstance(examples, list):
            raise ValueError('examples must be a list')
        output['n'] = len(examples)
        if not examples:
            raise ValueError('empty dataset')
        cache = {}
        baseline_correct = candidate_correct = 0
        saved = 0
        for example in examples:
            expression = example['input']
            target = example['target']
            if not isinstance(target, str) or target not in ('True', 'False'):
                raise ValueError('unknown label')
            baseline = evaluate(expression)
            if expression in cache:
                candidate = cache[expression]
                saved += 1
            else:
                candidate = evaluate(expression)
                cache[expression] = candidate
            expected = target == 'True'
            baseline_correct += baseline == expected
            candidate_correct += candidate == expected
        n = len(examples)
        output.update(evaluations_saved=saved, baseline_correct=baseline_correct,
                      candidate_correct=candidate_correct,
                      decision=('candidate' if saved * 10 >= n and
                                baseline_correct == n and candidate_correct == n
                                else 'baseline'))
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        pass
    return output


if __name__ == '__main__':
    if len(sys.argv) == 2:
        result = run(sys.argv[1])
    else:
        result = dict(n=None, evaluations_saved=None, baseline_correct=None,
                      candidate_correct=None, decision='hold', latency=None)
    print(json.dumps(result))
