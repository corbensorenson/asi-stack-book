#!/usr/bin/env python3
"""Compare independent Boolean evaluations with a literal-input cache."""
import json
import re
import sys

TOKEN = re.compile(r'\s*(True|False|not|and|or|is|\(|\))(?=\s|\(|\)|$)')


def evaluate(expression):
    if not isinstance(expression, str):
        raise ValueError('expression must be a string')
    tokens = []
    position = 0
    while position < len(expression):
        match = TOKEN.match(expression, position)
        if not match:
            if expression[position:].isspace():
                break
            raise ValueError('invalid token')
        tokens.append(match.group(1))
        position = match.end()
    index = 0

    def consume(expected):
        nonlocal index
        if index < len(tokens) and tokens[index] == expected:
            index += 1
            return True
        return False

    def atom():
        if consume('True'):
            return True
        if consume('False'):
            return False
        if consume('('):
            value = parse_or()
            if not consume(')'):
                raise ValueError('missing closing parenthesis')
            return value
        raise ValueError('expected Boolean or parenthesis')

    def parse_not():
        if consume('not'):
            return not parse_not()
        return atom()

    def parse_and():
        value = parse_not()
        while consume('and'):
            right = parse_not()
            value = value and right
        return value

    def parse_or():
        value = parse_and()
        while consume('or'):
            right = parse_and()
            value = value or right
        return value

    result = parse_or()
    if not consume('is') or index != len(tokens):
        raise ValueError('expected final is')
    return result


def analyze(filename):
    result = dict(n=None, evaluations_saved=None, baseline_correct=None,
                  candidate_correct=None, decision='hold', latency=None)
    try:
        with open(filename, encoding='utf-8') as source:
            records = json.load(source)['examples']
        if not isinstance(records, list):
            raise ValueError('examples must be a list')
        result['n'] = len(records)
        if not records:
            return result
        baseline_correct = candidate_correct = 0
        cache = {}
        for record in records:
            expression = record['input']
            label = record['target']
            if not isinstance(label, str) or label not in ('True', 'False'):
                raise ValueError('unknown label')
            baseline = evaluate(expression)
            if expression not in cache:
                cache[expression] = evaluate(expression)
            candidate = cache[expression]
            target = label == 'True'
            baseline_correct += baseline == target
            candidate_correct += candidate == target
        n = len(records)
        saved = n - len(cache)
        result.update(evaluations_saved=saved, baseline_correct=baseline_correct,
                      candidate_correct=candidate_correct,
                      decision=('candidate' if saved * 10 >= n and
                                baseline_correct == n and candidate_correct == n
                                else 'baseline'))
    except Exception:
        pass
    return result


def main():
    if len(sys.argv) != 2:
        print(json.dumps(dict(n=None, evaluations_saved=None, baseline_correct=None,
                              candidate_correct=None, decision='hold', latency=None)))
        return
    print(json.dumps(analyze(sys.argv[1])))


if __name__ == '__main__':
    main()
