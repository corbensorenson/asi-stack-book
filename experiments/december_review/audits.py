"""Selective observation with one neglected population. Give each arm the same first log."""

import csv, sys
import numpy as np


def run():
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "observation_share",
            "seed",
            "route",
            "added",
            "switch_missed",
            "false_switch",
            "total_errors",
            "trials",
        ]
    )
    for share in (0, 0.01, 0.05, 0.10, 0.25, 0.50):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            # Half of worlds need a change. A tie or absent support retains the incumbent.
            p = np.tile([0.35, 0.65], 1000)
            n0 = rng.binomial(200, share, len(p))
            hits = rng.binomial(n0, p)
            for route, budget, prob in [
                ("existing", 0, share),
                ("passive", 20, share),
                ("passive", 100, share),
                ("passive", 200, share),
                ("random", 20, 0.5),
            ]:
                n = rng.binomial(budget, prob, len(p))
                go = 2 * (hits + rng.binomial(n, p)) > n + n0
                missed = int((~go & (p > 0.5)).sum())
                false = int((go & (p < 0.5)).sum())
                w.writerow(
                    [share, seed, route, budget, missed, false, missed + false, len(p)]
                )


if __name__ == "__main__":
    run()
