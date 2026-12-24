# Research snapshot · December 2026

[Find the next test](https://corbensorenson.github.io/asi-stack-book/explore/research/) · [Load the comparisons](results.csv) · [Replay the memory corrections](../experiments/december_review/README.md) · [Choose a research problem](agenda.md)

Run from the checkout root to list rows where the named baseline won on the displayed measure.

```bash
python3 -c 'import csv; print(*[r["study"] for r in csv.DictReader(open("research/results.csv")) if r["winner"]=="baseline"], sep="\n")'
```

Each row is one selected contrast. Positive differences mean alternative minus baseline is positive. For costs and harms lower can win. A win on a column does not decide adoption. The interval column reports the stated units where available. Missing intervals carry no precision claim. The original 16 study histories remain under `studies` in the [agent file](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/research-studies.json). The additional `comparisons` field and the research page read the same CSV. Preserve run histories and qualifications when extracting a number.

## Cite this result

Use Corben Sorenson, *The ASI Stack*, research-2026-12, followed by the study, date, task family, model and unit from the row. Include its immutable source link, full commit and file SHA-256. Cite both measurements for a correction. The file reference identifies the measured data. Its source revision may predate the December licence. Consult [the path list](../licensing/research-2026-12.csv) for the snapshot's author-owned portions. The general book citation and earlier version are in [CITATION.cff](../CITATION.cff). No DOI has been assigned.

Build a deterministic archive from the tagged tree with `python3 research/snapshot.py research-2026-12`. The output directory is ignored. Its checksum file covers the archive. [Deposit metadata](deposit.json) is prepared for review. Deposit only the cleared payload after an author review of third-party exclusions. The repository archive is a mixed-rights source record.

## Finish a study

1. Run `python3 scripts/study_start.py` for the development questions. Add a short slug, `--question` and `--rival` to create a starter.
2. Commit the protocol before opening final outcomes. Freeze predictions separately from truth. Commit results, unsuccessful comparisons and the scorer.
3. Fill a folder’s `summary.json` with a list of comparisons following [this example](../experiments/decision_studies/summary.json). Give the exact commit that contains the evidence and its path. Run `python3 scripts/compare_studies.py` and review the CSV, then run it with `--check`. The generator reads historical files from Git. Use a checkout with history.
4. Add an entry to the current research questions only if a result changes what someone should try. Keep the old observation and state which comparison replaced it.
