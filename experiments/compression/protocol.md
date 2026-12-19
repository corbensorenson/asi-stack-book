# Compression as a purchasing decision · 19 December 2026

Freeze inputs, plans and generator before scoring. Check format on the two
development records (3 and 4), excluded even from distractors. No changes
after test access. One batch-one greedy MLX call per cell, thinking disabled,
512-token prefill steps, 64 answer tokens (six for one claim, 152 for a
note). English. Order shuffled within main brief by model except for write
dependencies. No prompt cache reuse. One warm-up. Local clock includes
preparing each request from the resident record dictionary, template, model
and synchronization, excluding weights, warm-up, diagnostics and logging.
Report separate load plus warm-up. MLX peak is not system memory. Stop
escalating above 4K if peak crosses 9 GiB. Keep raw malformed and cut outputs.

## Local test and boundaries

Ten purposively chosen pairs from a frozen copy of the book's evidence
catalog. Each request names two IDs and asks ten jointly decoded, shuffled
claims including one unanswerable. These are checks against what the
records say, not independent verification of underlying research. Author
keys cite minimum summary and limitation fields, not spans or verified
reasoning. Simple arithmetic allowed. Require Y, N or ? in order using
study.parse. Invalid sequence fails every position. Exact accuracy over
all ten including ?, unsupported = any decisive Y or N that is wrong
(including guesses on unknowns). Critical losses = previously correct
scope checks now missed. Also report missing required source fields
regardless of output. Correct guesses do not restore evidence.

Compare full with bare questions, summary-only and both fields via supplied
links on four cached 4-bit models. ID lookup is privileged, not discovery.
Approximate 512, 1024, 2048 and 4096 source-token targets use Qwen's
tokenizer. Vary the same two briefs 0 and 3 through 8192 and 16384 on E2B,
adding metadata from unrelated records at the two largest sizes. Never
pool these with baseline. E2B sweeps whole-field prefix, keyword-ranked
whole records and overlap-ranked individual fields, by 1/2, 1/4, 1/8,
1/16 of original source words, in original order. Allow empty selections.
Qwen repeats field extraction at 4×. Report measured source and actual
total input plus generation. Extra long rows pair full and 4× fields.

## Decisions, cooperation and persistence

Reconstruct policies using the identical measured calls, no new independent
samples. If a brief's short answer includes ? or is malformed buy full and
replace all ten answers. Contrast unconditional full and a preflight that
requires both requested summaries and limits, filling missing fields by
link before asking. Charge selection, decision checks and both calls on
retry. Count unrecovered errors. Test each model as note writer without
seeing claims on briefs 0, 2, 3 and 6. Gemma 12B reads each note. Charge
writer plus reader at warm prices and report separate process costs.
Compare against the same four full and linked calls.

E2B answers each of the 100 checks separately with linked context in
round-robin order. Model persistent reuse at prefixes 1, 5, 10, 25 and 100
using these calls, substituting measured cache operations for the build
portion. Store by pair, never cache answers. Compare direct assembly,
unchecked reuse, selective and full rebuild on two actual older revisions
and a separate controlled loss of all limit fields. Historical and
stripped-input decision effects use paired ten-answer calls. Charge
construction, read, version check and refresh separately. Use in-memory
serialized values, median of 101 trials. No disk or concurrency claim.

## Transfer, precision and adoption

BoolQ validation (Clark et al., NAACL 2019), four groups of ten distinct
passages, sample by length and fixed seed without label balancing. Force
Y/N, compare full with the highest-overlap sentence per question and
bare questions. No tuning on transfer. E2B repeats first group in a new
process. Check all rows independently. This public benchmark may have
appeared in training. No external laboratory replication is claimed.

Use paired resampling of complete briefs within each model and contrast,
10,000 bootstrap draws, seed 8173. Report percentile 95% intervals for
accuracy difference, ratios of summed token and time costs (as savings)
and unsupported-count difference. Require lower bounds of 30% total token
savings, 20% time savings and −2 percentage points accuracy, upper bound
of zero extra unsupported answers and zero observed critical losses.
No adoption for incomplete critical evidence, unresolved precision or
transfer-only scores. Interpret tiny strata descriptively, no population
or multiple-testing claim. Do not choose the best method post hoc.

External data [original release and licensing](https://github.com/google-research-datasets/boolean-questions)
(CC BY-SA 3.0, Wikipedia excerpts), [paper](https://aclanthology.org/N19-1300/).
external.py pins the exact mirror revision and file digest. Retain indices,
answer labels and model answer strings, no benchmark passages.

## Development amendment before the first test request

Three of eight preliminary requests returned the wrong sequence length
(E2B short, Qwen full, 12B short). Retain the first freeze, prompt code
and responses under preliminary. Request numbered answers, allow 64
tokens for ten items. Keep the original scoring grammar, including its
unambiguous unnumbered forms, and unchanged keys. No further tuning.
