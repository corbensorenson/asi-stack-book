# Which prediction deserves a second pass?

The development contract preceded the search. The registration and
its SHA-256 file preceded the evaluation. The outcome manifest records
the registration and both result files. These are local integrity records.
They cannot prove priority, establish a third-party timestamp or replace
independent replication. Both programs and the independent arithmetic
were written in the same project.

Use Python 3.12.5 for exact reproduction. Run the following from this
directory. The first command checks the saved experiment with the
standard library alone, including the decompressed cases and both
manifests. The remaining commands retrieve the pinned public corpus
over HTTPS into an empty data directory. Use a trusted certificate store.
Choose new directories outside the archive. The program refuses to
overwrite results. No model download or external service is used for
computation.

Recomputation also requires PyTorch 2.8.0 and NumPy 2.4.2. On the
reference host the study ran in under a minute with one CPU thread.
Allow 100 MiB of working space plus the Python environment.

```sh
python3 -B audit.py
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B study.py dev ../inputs3 ../practice3
python3 -B study.py replicate ../inputs3 ../replica3
```

The second run reconstructs the full selection record and compares
training hashes before opening evaluation cases. The optional
`python3 -B profile_dev.py ../inputs3` times a development batch.
A different linear algebra backend may change floating-point tie
decisions. Preserve a discrepancy and inspect it. Do not change the
reference file to accept a different result.

## Decode the measurements

In `evidence/results.json` each row names a seed, a speech year and
a count n. Read `evidence/cases.bin.gz` with Python's gzip module.
Each position is four unsigned bytes. Consume n positions in file
order for each row. The first three bytes give the observed character,
the rounded prediction and the original prediction. Space is zero
and a through z are 1 through 26. The last byte is a bit set for each
selector that chose the original prediction, starting at the least
significant bit in `columns` order. An unset bit keeps the rounded answer.
The answer-key selector is intentionally unavailable when serving.
Summing its score measures potential repair opportunities.

In all, 726,789 positions across three fits gave 1,148 more correct
answers for the squared rule than for the raw gap. The practical gate
was 364 additional answers. The evaluation and a fresh local process
using a new retrieval produced identical fitted weight and loss digests,
scores, decisions, compressed rows and result files. The increased
numerical accuracy at a matched switch count does not imply a faster
program. See `protocol.md` for the timing counterexample. The next
experiment should match total measured time with an optimized kernel
and choose thresholds without looking at the rest of the batch.

Reuse of listed author originals follows [LICENSE.md](../../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
