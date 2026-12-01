import argparse
import json


def correctness(record, model):
    output = record.get(model) if isinstance(record, dict) else None
    return output.get("is_correct") if isinstance(output, dict) else None


def analyze(filename):
    n = paired = baseline_correct = candidate_correct = 0
    with open(filename, encoding="utf-8") as records:
        for line in records:
            if not line.strip():
                continue
            n += 1
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue

            baseline = correctness(record, "6b_finetuning")
            candidate = correctness(record, "6b_verification")
            if isinstance(baseline, bool) and isinstance(candidate, bool):
                paired += 1
                baseline_correct += int(baseline)
                candidate_correct += int(candidate)

    if n == 0 or paired != n:
        decision = "hold"
    elif 100 * (candidate_correct - baseline_correct) >= 5 * n:
        decision = "candidate"
    else:
        decision = "baseline"

    return {
        "n": n,
        "paired": paired,
        "baseline_correct": baseline_correct,
        "candidate_correct": candidate_correct,
        "decision": decision,
        "serving_cost": None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare paired GSM8K 6B labels.")
    parser.add_argument("filename", help="GSM8K model outputs in JSON Lines format")
    args = parser.parse_args()
    print(json.dumps(analyze(args.filename)))
