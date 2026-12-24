# When does a shorter brief pay?

Start with [the report](report.md), [protocol](protocol.md) and
[paired decisions](ledger.csv). One row of the CSV represents ten
checks on one model under one route. Filter on model, i (brief), n
(nominal source tokens) and arm together. The answer string follows
the shuffled question order. A question mark requests more evidence
on local briefs. An exclamation mark means the sequence was invalid.
The cost fields use tokens, bytes and nanoseconds. For a note handoff
the ledger sums both calls and shows reader peak. Raw records and the
report separate writer and reader. Summary tables include per-type
counts, bootstrap endpoints and unrounded operation timings.

## Verify without inference

Extract the archive into an empty folder. Python 3.11+ with its
standard library is sufficient to run the following there. Use normal
Python with assertions enabled.

```sh
python3 -B score.py
python3 -B recount.py
python3 -B test_study.py
python3 -B report.py
```

The first checks scheduled calls, frozen hashes, local prompt identity
and all derived totals. The second independently reads the keys and
raw replies across all main calls. The tests also check mutations,
stale entries and rejected formats. The last compares the regenerated
tables, ledger and archive contents. Only `report.py --write` replaces
derived files. SHA256SUMS covers the extracted files. This package
contains no model weights, benchmark paragraphs or prompt caches.

To inspect one item with no inference, run the following from the
extracted directory. The last letter of a field key distinguishes a
summary (s) from its qualification (l). Numbering starts at zero for
brief IDs and one for questions.

```sh
python3 -B -c 'from study import *; print(brief(3,4096,"links")[0]); print(BRIEFS[3][1])'
```

## Repeat on local checkpoints

The raw headers specify model file digests, exact snapshots, platform
and Python packages. Use a compatible Apple Silicon MLX environment.
The four cached mlx-community snapshots under the default Hugging Face
hub are required. Missing snapshots stop the run. Nothing here fetches
weights. Use an empty output directory and run models sequentially.
The writer order matters. A fresh process loads E2B again at the end.
Scores and timings can vary with system and library differences.

Obtain the pinned BoolQ validation parquet identified by `external.URL`
separately, respecting the [dataset terms and attribution](https://github.com/google-research-datasets/boolean-questions).
Use Python with pyarrow for the staging step. The script checks the
file digest, the selected indices and the input digest. Keep these
temporary paragraphs outside the archive. The original English
questions and Wikipedia excerpts come from Clark et al.,
[BoolQ](https://aclanthology.org/N19-1300/), CC BY-SA 3.0. Selected
labels are indexed in external.json. Rerunning the final scoring
command with that input also verifies the external prompts.

```sh
set -e
work=$(mktemp -d)
python3 -B external.py "$PARQUET" "$work/input.json"
for split in dev test; do
  for m in e2 e4 q4 g12; do
    python3 -B run.py "$m" "$split" "$work/raw" "$work/input.json"
  done
done
python3 -B run.py e2 repeat "$work/raw" "$work/input.json"
python3 -B reuse.py "$work/raw"
python3 -B score.py --raw "$work/raw" --external "$work/input.json"
```

The initial development format and outputs are in preliminary, sharing
the immutable data files at package root. Only the second freeze applies
to the main runs. No generation is necessary to inspect the local
evidence snapshot. evidence.json preserves record IDs and the source
digest, plus the earlier revision for two records. packets.json fixes
ordering, pack.py reconstructs it using the cached Qwen tokenizer.
Work with a copy when changing inputs. The same-host repeat and second
scoring implementation do not constitute independent lab replication.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
