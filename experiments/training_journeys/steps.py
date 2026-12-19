"""Small deterministic controls for the optimization lesson. No training dependencies."""
from math import hypot, isfinite


def descent(rate, count=4):
    """Quadratic loss, target weight 3. Keep the original state as the first entry."""
    w = 0
    rows = [(w, (w-3)**2/2)]
    for _ in range(count):
        w -= rate * (w-3)
        rows.append((w, (w-3)**2/2))
    return rows


def weighted_microbatches(totals, lengths):
    if len(totals) != len(lengths) or not totals or any(n <= 0 for n in lengths):
        raise ValueError("Expected a positive number of targets per batch")
    return sum(totals) / sum(lengths)


def resume(velocity):
    return 2 - .1 * (.9 * velocity + 1)


def clipped(vector, limit):
    size = hypot(*vector)
    if not isfinite(size) or not 0 < limit < float("inf"):
        raise ValueError("Nonfinite gradient or invalid clipping bound")
    scale = 1 if size <= limit else limit/size
    return tuple(v * scale for v in vector)


def main():
    for rate in (.5, 2, 2.5):
        print("rate", rate, "→", [round(loss, 5) for _, loss in descent(rate)])
    print("resume and reset", resume(4), resume(0))
    print("weighted gradient", weighted_microbatches([2, 12], [2, 3]))
    print("clipped gradient", clipped((3, 4), 2))


def assistant_targets(prompt, answer, mask):
    """Labels aligned to the full sequence, before a library shifts its labels."""
    if not prompt or not answer or list(mask) != [0]*len(prompt) + [1]*len(answer):
        raise ValueError("Every answer token and no prompt token must be scored")
    return [token if selected else -100
            for token, selected in zip(list(prompt)+list(answer), mask)]


def dpo_margin_loss(chosen, rejected, ref_chosen, ref_rejected, beta=.5):
    from math import exp, log, log1p
    z = beta * (log(chosen) - log(rejected) - log(ref_chosen) + log(ref_rejected))
    return max(0., -z) + log1p(exp(-abs(z)))


def clipped_surrogate(ratio, advantage, radius=.2):
    return min(ratio * advantage, min(1+radius, max(1-radius, ratio))*advantage)


def group_advantages(rewards):
    """Population deviation with an explicit zero-variance convention."""
    mean = sum(rewards)/len(rewards)
    sd = (sum((r-mean)**2 for r in rewards)/len(rewards))**.5
    return [(r-mean)/sd if sd else 0. for r in rewards]


def probe_step(w=1., radius=.1, rate=.2):
    """Squared loss with a known optimum. Compare two queries to the exact slope."""
    def loss(value):
        return (value-3)**2/2
    slope = (loss(w+radius)-loss(w-radius))/(2*radius)
    return w-rate*slope, w-rate*(w-3)


def paired(stage_a, stage_b):
    from journeys import accepts, partition
    from verify import saved, verify
    data = saved()
    verify(data)
    for seed, rows in data["runs"].items():
        def successes(stage):
            return {j for j, a in zip(partition()["test"], rows[stage]["metrics"]["answers"])
                    if accepts(j, a)}
        a, b = successes(stage_a), successes(stage_b)
        yield seed, len(a & b), len(a-b), len(b-a), len(partition()["test"])-len(a | b)


if __name__ == "__main__":
    main()
    print("Mirrored queries and analytic step:", probe_step())
    for first, second in [("sft", "adapter"), ("imitation", "preference"), ("replay", "new_only")]:
        print(first, "versus", second, "(seed, both, first only, second only, neither)")
        for counts in paired(first, second):
            print(*counts)
