#!/usr/bin/env python3
"""Compare the official 6B correctness labels in a GSM8K JSONL file."""
import json
import sys


def label(record, key):
    model = record.get(key) if isinstance(record, dict) else None
    value = model.get('is_correct') if isinstance(model, dict) else None
    return value if type(value) is bool else None


def analyze(filename):
    n = paired = baseline_correct = candidate_correct = 0
    with open(filename, encoding='utf-8') as data:
        for line in data:
            if not line.strip():
                continue
            record = json.loads(line)
            n += 1
            baseline = label(record, '6b_finetuning')
            candidate = label(record, '6b_verification')
            if baseline is None or candidate is None:
                continue
            paired += 1
            baseline_correct += baseline
            candidate_correct += candidate

    if n == 0 or paired != n:
        decision = 'hold'
    elif 20 * (candidate_correct - baseline_correct) >= n:
        decision = 'candidate'
    else:
        decision = 'baseline'
    return {
        'n': n,
        'paired': paired,
        'baseline_correct': baseline_correct,
        'candidate_correct': candidate_correct,
        'decision': decision,
        'serving_cost': None,
    }


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python analysis.py DATA_FILENAME')
    print(json.dumps(analyze(sys.argv[1])))
