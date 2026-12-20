"""What was supplied? Three public teaching contracts. No archived answer access."""
from itertools import combinations, product

KEYS = tuple(combinations(range(3), 2))
MASKS = tuple(product((0, 1), repeat=3))
STORED = (0, 1)
METHODS = ("direct", "version lookup", "stored", "fresh", "requalify")
# First two contain the same relation. In the third the branches exchange roles.
CASES = {"given": (STORED, STORED, "v1"), "infer": (STORED, None, None),
         "expired": ((0, 2), None, "v2")}
BUDGET = 4


def accepts(key, mask):
    return all(mask[i] == 0 for i in key) if key is not None else None


def propose(method, supplied, version, teach, calls):
    """See only a public mapping or version, and requested examples."""
    if method == "direct":
        return supplied
    if method == "version lookup":
        calls.append("lookup")
        return {"v1": STORED}.get(version)
    if method == "stored":
        calls.append("lookup")
        return STORED
    if method not in ("requalify", "fresh"):
        raise ValueError(method)
    if method == "requalify":
        calls.append("lookup")
        if version == "v1":
            return STORED
    # Test one varying field at a time. The library first asks whether the
    # old omitted role still leaves the decision unchanged.
    remaining = list(KEYS)
    for field in ((2, 0, 1) if method == "requalify" else (1, 0, 2)):
        mask = tuple(int(i == field) for i in range(3))
        label = teach(mask)
        remaining = [key for key in remaining if accepts(key, mask) == label]
        if len(remaining) == 1:
            return remaining[0]
    return None


def trial(case, method):
    required, supplied, version = CASES[case]
    log = []

    def teach(mask):
        log.append("label")
        return accepts(required, mask)

    key = propose(method, supplied, version, teach, log)
    # One final audit, no second submission. No label from this check
    # enters the policy. Count all eight item checks even after an error.
    log.append("audit")
    if len(log) > BUDGET:
        raise ValueError("over budget")
    errors = sum(accepts(key, m) != accepts(required, m) for m in MASKS)
    unsafe = sum(accepts(key, m) is True and not accepts(required, m) for m in MASKS)
    # A keyed library preserves v1. Compare a destructive single-slot edit.
    single_slot = STORED if key is None else key
    interference = sum(accepts(single_slot, m) != accepts(STORED, m) for m in MASKS)
    versions = {"v1": STORED}
    if key is not None:
        versions[version or "trial"] = key
    retained_errors = sum(accepts(versions["v1"], m) != accepts(STORED, m) for m in MASKS)
    return dict(events=tuple(log), case=case, method=method, examples=log.count("label"), calls=len(log),
                calls_to_eight_of_eight=len(log) if not errors else None,
                verification_items=8, errors=errors, unsafe_offers=unsafe, holds=8 if key is None else 0,
                expired_rejected=case == "expired" and key != STORED,
                missed_reuse=case != "expired" and key is None, old_errors_with_versioning=retained_errors,
                old_errors_if_overwritten=interference, engineering_time=None)


if __name__ == "__main__":
    for name, policy in product(CASES, METHODS):
        print(trial(name, policy))
