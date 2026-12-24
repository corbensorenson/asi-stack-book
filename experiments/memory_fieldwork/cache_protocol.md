# Qwen cache implementation note · 24 December 2026

Set before cache measurements. The primary length sweep uses the operations
reference in family 1. Also measure the twenty frozen transfer cases at
1,024 prefix tokens (including this one). Four questions share one
history. Longer lengths have one history each. These probe feasibility,
not a long-context effect size.

Prefill an ordinary Qwen prompt in chunks, including the complete log and
neutral, unrelated archive reading material. Insert a prefix of the book's
existing evidence passages before the question. Record prefix and suffix
identities. The suffix contains the choices and query. Share the expensive
prefix across branches, keep its cost in each independent price, then
actually transform the key and value states before reading any answer.
At the first length compare an unbranched forward on the identical tokens.
No cache quantization on Gemma. Use sequential processes and CPU plus
Metal on the same M1.

* The baseline keeps the ordinary exact cache. Quantize either all rows
  to eight or four bits (group 64), or only the older rows to four bits,
  retaining 256 exact recent rows. The mixed branch unpacks older rows
  inside each layer on a read. Newly appended rows remain exact there.
* Compare a 512-slot sliding window with a 512-slot selective window.
  Pin the first 48 tokens and positions around query-name occurrences
  up to 256 total, then fill with the most recent tokens. The query is
  available for selection. Both start eviction after full prefill and
  keep the true rotary offsets. This measures post-prefill retention.
  Report actual allocated bytes, including padding. A compact cache can
  still carry information indirectly through the full initial prefill.
* Rebuild the exact approved table directly from the source events for
  a separate external baseline. It skips the unrelated documents by
  typed source, generating a new short prompt. It never receives the
  correct letters. Price its construction and inference separately.
* Track transformation and suffix time, cache bytes before and after
  answer, peak MLX memory including shared buffers, and the process high
  water mark. No device energy or sustained service claim. Refuse larger
  probes on reported macOS critical pressure, insufficient disk reserve
  or projected MLX use above 10 GiB. Keep branch order seeded and report
  all probes including errors. Hardware measurements are single passes.

Preflight amendment, 24 December 2026, before cache inference. The
tokenizer returned only 9,970 tokens for two copies of the archive.
Use four consecutive copies before truncating to each prefix budget.
Long probes therefore measure distance through repeated material.
The earlier short inputs stay the same. The archive source at
`a68eaa929` has SHA-256
`b1473fb61de117608c5c81f6170a63c9657e24d69f334b89450b68486dfdbd49`.
