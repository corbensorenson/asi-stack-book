"""Plot stable simultaneous cells from the retained local HTTP experiment."""

import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
strata = json.loads((HERE / "analysis.json").read_text())["strata"]
fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.7), layout="constrained")
n = [2, 8, 16]
for shares, color in (("shared", "#245478"), ("isolated", "#a24b31")):
    rows = [strata[f"{size:02d}-{shares}-simultaneous-stable"]["arms"] for size in n]
    for ax, key, unit in zip(
        axes, ("requests", "http_bytes", "p95_ms"), ("Requests / burst", "HTTP kB / burst", "All-attempt p95 (ms)")
    ):
        div = 8 if key == "requests" else 8000 if key == "http_bytes" else 1
        for arm, line in (("direct", "-"), ("gateway", "--")):
            ax.plot(n, [row[arm][key] / div for row in rows], line, marker="o", color=color,
                    label=f"{arm.capitalize()}, {shares} direct cache" if arm == "direct" else f"Gateway vs. {shares}")
        ax.set(xlabel="Callers per burst", ylabel=unit, xticks=n)
        ax.grid(axis="y", alpha=.25)
axes[0].legend(loc="upper left", fontsize=7)
fig.suptitle("Release observer placement on stable, simultaneous bursts", fontsize=13)
fig.savefig(HERE / "crossover.png", dpi=170)
