import argparse
import json


def correctness(record, model):
    result = record.get(model)
    if isinstance(result, dict):
        return result.get("is_correct")
    return None


def main():
    parser = argparse.ArgumentParser(description="Compare paired GSM8K labels.")
    parser.add_argument("filename")
    args = parser.parse_args()

    n = paired = baseline_correct = candidate_correct = 0
    with open(args.filename, encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            n += 1
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(record, dict):
                continue

            baseline = correctness(record, "6b_finetuning")
            candidate = correctness(record, "6b_verification")
            if not isinstance(baseline, bool) or not isinstance(candidate, bool):
                continue
            paired += 1
            baseline_correct += int(baseline)
            candidate_correct += int(candidate)

    decision = "hold"
    if n and paired == n:
        # Five percentage points is 1/20. Compare exact counts at the cutoff.
        decision = "candidate" if 20 * (candidate_correct - baseline_correct) >= n else "baseline"

    print(json.dumps({
        "n": n,
        "paired": paired,
        "baseline_correct": baseline_correct,
        "candidate_correct": candidate_correct,
        "decision": decision,
        "serving_cost": None,
    }))


if __name__ == "__main__":
    main()
