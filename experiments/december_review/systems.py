"""Small systems exercises. Each row names the independent variable and output unit."""

import csv, sys, random, statistics, math
from statistics import NormalDist
from follow import gateway


def wait(rate):
    rng = random.Random(27)
    clock = end = 0.0
    delays = []
    for i in range(110000):
        clock += rng.expovariate(rate)
        end = max(clock, end) + rng.expovariate(10)
        if i >= 10000:
            delays.append(end - clock)
    return round(statistics.mean(delays) * 60, 2)


def effects(skip):
    ok = ["READ schedule", "ANSWER Pine"]
    return [
        len(gateway(seq, skip=skip, **kw))
        for seq, kw in [
            (ok, {}),
            (ok, {"allow": False}),
            (ok, {"stale": True}),
            (["READ draft", "ANSWER Ash"], {}),
            (ok, {"crash": True}),
        ]
    ]


def run():
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["case", "input", "outputs"])
    for r in [0.8, 1, 1.2]:
        w.writerow(["growth", r, [round(10 * r**j, 2) for j in (0, 3, 6)]])
    for rate in (5, 8, 9, 9.5):
        w.writerow(["minutes", rate, wait(rate)])
    for h, f in [(0.5, 0.158655), (0.841345, 0.5), (0.841345, 0.158655)]:
        z = NormalDist().inv_cdf
        w.writerow(
            [
                "sensitivity and threshold",
                [h, f],
                [round(z(h) - z(f), 2), round(-(z(h) + z(f)) / 2, 2)],
            ]
        )
    for skip in ("none", "scope", "revision", "verify", "once"):
        w.writerow(["effects", skip, effects(skip)])


if __name__ == "__main__":
    run()
