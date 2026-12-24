# Two tiny-model decisions a reader can check

From this directory, run the following commands with Python 3.

| Command | What it checks |
|---|---|
| `python3 aggregate.py` | Recomputes the two corpus losses and document wins from 96 paired rows in english58-documents.csv. The CSV holds normalized document hashes and summed natural-log losses. Divide the loss sum by the number of scored characters. |
| `python3 public_mixer.py` | Downloads one pinned Tiny Shakespeare file, checks its SHA-256, fits both count tables, selects the mixture on development data, and scores the remaining bytes. A local copy of the file can be passed as an argument. Compare with public-mixer.json. |
| `python3 check_stream.py` | Runs the original ULP deque, ring, writer and independent last-64 reference on the prospectively specified new stream. Compare with fresh-stream.json. |

The historical English58 scoring used the private Adder checkpoint described in Chapter 62. Readers can recompute 93/96 wins and both weighted averages from the published scores. Recreating the original probabilities also requires the author's checkpoint and code. The original score export had SHA-256 `ee68759fd84c1b3f99497f625a49856e0d4ce14584c0426bb7a7e382965c84ad`. The separate public mixer uses an 80/10/10 contiguous split of one corpus and a 256-byte alphabet, and charges compressed count-table sizes. File order can affect this comparison. It provides a reproducible architecture test at a different scope. [Pinned corpus](https://github.com/karpathy/char-rnn/blob/370cbcd448eb7daf32f21a6be560b70e0b33c4e3/data/tinyshakespeare/input.txt)

The ULP project owned its full-store experiment and wrote its decision margins before the scores according to its saved design. The book received both together. See the [original design](ulp/circle-round/design.md), [five paired workers and correctness cases](ulp/circle-round/memory.json), and [index implementation](ulp/indexed_store.py). Across the five pairs the full-store read p95 improved by a median 74.1%, while write p95 rose 21.8%. The original full-store rule accepted the index. Both systems met the original 256 KiB project-byte and 32 MiB process-memory limits. A stale handle for event 1 failed after event 129 reused slot 0. Rejected sentences explain why a 64-slot reuse can span 128 source events. These workloads use author-designed templates.

To remeasure the original machine-dependent timings, copy the ulp directory to a scratch location and run `python3 circle_memory_race.py` inside that copy with NumPy installed. It replaces the copy's circle-round/memory.json. The original resource measurement used macOS peak RSS units. Compare timings on your host separately. The [fresh book protocol](protocol.md) preceded the 257-admission follow-up. The book and ULP have the same author.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
