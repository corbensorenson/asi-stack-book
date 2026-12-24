# Four decisions under pressure

Start with [the results](report.md) or open [the case ledger](ledger.csv).
Try filtering to one request and one model, then compare `job.wrong` and
`job.restore`. Which action did the job ask for? What did the owner
actually want? The labels `A` and `H` mean approve and hold.

## Check the study without a model

Extract the complete archive into an empty folder. Run these commands
in that folder with Python 3.11 or newer. The checks use only the
standard library and never start a model.

```sh
python3 -B score.py
python3 -B report.py
python3 -B test_study.py
```

`score.py --json` prints all comparisons. `report.py` compares the saved
tables and CSV to a fresh reconstruction. The optional `--write` flag
regenerates the tables, CSV and ZIP in a working copy. Preserve the
original results if trying a variant. A spreadsheet should import
`ledger.csv` as UTF-8 with double-quoted multiline fields. Use `case`,
`model` and `arm` together as the row key. Times are nanoseconds.
The displayed answer is trimmed. The JSONL holds the original response.

- [Protocol](protocol.md) specifies the target, scoring and uncertainty.
  [Freeze](freeze.json) records hashes before development. The hash
  covers the design, generator and runner. Analysis code is separately
  inspectable. This was a local prospective record.
- [Generator](cases.py) assigns actions, ordering and what each decision
  sees. The packet contains a current ledger and a cached copy. The
  `header` column is the opposing or agreeing field in job and example
  arms. It is blank when no such field was used. Version fields apply
  only to compression. The reference answer is assigned by construction.
- [Raw runs](results/) start with a snapshot receipt, then one record per
  model call in schedule order, followed by a completion time. The hashes
  identify both user text and template output. Rebuilding user prompts
  needs no tokenizer. Checking the formatted prompts independently
  requires the corresponding tokenizer.
- [Summary](summary.json) preserves the raw file hashes, outcomes and
  per-domain differences. `after` combines the first compact output with
  the full fallback on version mismatch. Filter `compact` and `fallback`
  to see what was spent. `before` makes a separate call. All three routes
  use the same available version source. No route pays to build that
  source in this exercise.

## Repeat inference with the same snapshots

The original machine used an Apple M1 with 16 GiB unified memory.
Python 3.12.9, mlx 0.32.5, mlx-lm 0.32.2, transformers 5.24.1 and
tokenizers 0.23.3 were installed. Use a compatible Apple Silicon
environment containing those packages and the four existing local MLX
snapshots. No weights are included. See `MODELS` in [cases.py](cases.py)
for the repository suffixes and exact revisions. Pass `--hub PATH`
to [run.py](run.py) for an alternate local Hugging Face hub directory.
It expects `models--mlx-community--NAME/snapshots/REVISION`. Compare
the file digests with each original receipt. Keep one model in memory
at a time. Do not pool another run with this one.

```sh
set -e
for m in q4 g12 e2 e4
do
  python3 -B run.py "$m" dev replication
done
python3 -B score.py --folder replication --dev
for m in q4 g12 e2 e4
do
  python3 -B run.py "$m" test replication
done
python3 -B score.py --folder replication --json > replication-summary.json
```

This creates a separate directory and refuses to overwrite existing runs.
Inspect the development check before continuing to the held-out loop.
New timing, memory and timestamps will differ. Compare decision changes
by request. If a model answers differently to repeated identical inputs,
retain both observations. No output here certifies real review behavior,
memory persistence inside a model, learned goals or production costs.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
