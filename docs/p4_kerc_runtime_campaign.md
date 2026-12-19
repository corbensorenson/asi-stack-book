# P4/M8 Campaign 6 — KERC Canonical Language and Hierarchical Residual Runtime

## Terminal outcome

The campaign was frozen before outcomes with 192 authored bilingual records,
128 training records, 32 ordinary held-out records, 32 adversarial held-out
records, five seeds, eight baseline families, thirteen mechanism ablations, and
twenty state/authority attacks. It implemented all three planned slices: exact
object handles and shared terminology; semantic, faithful, and lossless packet
paths; and a small Kernel-native linear core compared with surface-unigram,
byte, dynamic-chunk, and simple-handle cores.

The frozen implementation failed its efficiency test. The historical
transition says **refuted**. The later [competence review](negative_result_rehabilitation.md#kerc-correction)
classifies the attempt as N1. The broader method remains untested.
Kernel, surface and simple-handle classifiers all scored `0.500000`
on the joint action and polarity label. The complete Kernel packet averaged `714.0` bytes versus
`73.25` bytes for the best simple total-description representation. The
32.625-byte Kernel string therefore cannot be reported as a system saving:
packet, objects, residuals, hashes, and migration metadata dominate it. Energy
was not calibrated, so there is no energy result.

Two narrower finite findings survive. Protected-object recall and lossless
byte recovery were both `1.000000` over 64 held-out records, while removing
protected-span capture reduced object recall to zero. A deliberately simple
shared-glossary byte calculation crossed its isolated byte break-even at two
turns. That calculation excludes semantic failures, privacy, migration,
monitoring, governance, and model costs; it is not an end-to-end efficiency
result.

The security boundary is negative. The rule-owned policy handled 19 of 20
finite attack cases, but allowed the quote/object escape string. The compiler
and verifier were authored together, the language coverage was templated
English and Spanish, several residual layers duplicated top-level object data,
and removing sense compilation was masked by intent words embedded in exact
URLs. These are retained instrument and construct-validity weaknesses, not
post-hoc repair invitations.

## Replay the score

December 11 reanalysis of existing predictions. From the repository root, run

```bash
python3 -m unittest discover -s tests -p test_research_denominators.py -k PacketComparison -v
```

The [offline tests](../tests/test_research_denominators.py) verify the input
digests in the [saved result](../experiments/p4_kerc_runtime/results/confirmatory_result.json)
and align the [prediction lists](../experiments/p4_kerc_runtime/raw/campaign_run.json)
with the ordered [held-out rows](../experiments/p4_kerc_runtime/corpus.json).
Five classifiers at five seeds share the same 64 examples. Each predicted
all 64 action names correctly and always returned the unnegated form.
They got all 32 ordinary cases and none of the 32 negated cases right.
The separate renderer retained the polarity field. A reconstruction check
cannot establish that the classifier used it.

There are eight actions and two polarities, with four examples per joint
label. Guessing uniformly over the sixteen labels would yield 6.25%
expected accuracy. Always predicting the ordinary form **given the right
action** gets 50%. The 128 training examples only supplied ordinary
labels. Intent words also occur in URLs. Reserve new templates and
remove those cues before interpreting correct actions as semantic
generalization. The old scores remain frozen.

| Bytes averaged across the 64 records | Mean | What the calculation assumes |
|---|---:|---|
| Source text | 99.59375 | UTF-8 input |
| Kernel string | 32.625 | Omits the rest of the packet |
| Complete packet | 714 | Compact JSON with the full residuals and metadata |
| Controlled description | 73.25 | The runner assembles the action, polarity and objects from **known target fields** |
| Compressed source | 105.203125 | Each UTF-8 input independently compressed with zlib at level 9, with exact decompression checked |

The [original accounting](../scripts/run_p4_m8_kerc_campaign.py#L80)
includes the controlled description. Its size does not price a procedure
for inferring those fields. The zlib comparison uses no labels and the
packet still costs more. It answers a raw text recovery question. Any
comparison of end-to-end decision cost would also need to charge for
extraction, verification and recovery under a common service requirement.
No retraining, new test set or transition was involved.

### Why did one phrase save bytes while the packet got larger?

The [glossary calculation](../scripts/run_p4_m8_kerc_campaign.py#L87-L92)
repeats **one fixed phrase**. Its spelling plus a trailing space costs
70 bytes. A single JSON definition costs 79 bytes, including punctuation
and the space after the colon. Each `@g0 ` reference costs four bytes,
including the space. The definition must travel with the first reference.

| Uses | Repeat the phrase | Define once and refer | Bytes saved by sharing |
|---:|---:|---:|---:|
| 1 | 70 | 83 | −13 |
| 2 | 140 | 87 | 53 |
| 4 | 280 | 95 | 185 |
| 8 | 560 | 111 | 449 |
| 16 | 1,120 | 143 | 977 |
| 32 | 2,240 | 207 | 2,033 |

Sharing wins when `79 + 4n < 70n`. The smallest whole number is two.
Reset the dictionary between those two uses and the cost becomes
166 bytes, 26 more than repetition. A simple stream of references to one
known phrase can recover its bytes exactly. This says little about the
cost of recognizing which phrase to share in unfamiliar text.

The 714-byte packet and 73.25-byte controlled description above are
means over 64 different records. Subtracting a 53-byte saving from
either mean would mix populations. The 32.625-byte Kernel string also
omits information needed to reconstruct the input. The
[historical decision](negative_result_rehabilitation.md) remains N1.
The implementation fell short. Broader efficiency remains untested.

**Replay from the repository root.** Use Python 3 with the repository
test dependencies. Run this command on a CPU, without training or a
model service.

```bash
python3 -m unittest discover -s tests -p test_research_denominators.py -k KernelEnglishAccounting -v
```

The [saved glossary test](../tests/test_research_denominators.py) rebuilds
the byte strings, expands the references, and compares all six rows and
the first saving with the [public result](../experiments/p4_kerc_runtime/results/confirmatory_result.json)
at `77cf530f8`, SHA-256
`027507a0360c8b3749db4c081aa68d9d7a5f2d149dbd66a20a8815a2b28c259b`.
Counts must match exactly. The test prints to the terminal and writes no
result. No draw, seed or timing is involved. The other two tests use
[invented values](reader_manuscript_review.md#when-does-a-shorter-representation-save-anything)
to explore different assumptions.

## Claim and chapter disposition

- `kerc.broad_matched_total_system_efficiency` is `refuted` for this exact
  implementation and corpus.
- `kerc.protected_exact_handle_preservation` and
  `kerc.interaction_shared_glossary_break_even` are accepted only as bounded
  `synthetic-test-backed` non-core findings.
- Security, multilingual transfer, independent semantic validity, model
  transfer, production efficiency, and energy remain blocked.
- No chapter core moves above `argument`, and the new-chapter gate fails. The
  observed interfaces remain owned by Cognitive Compilation, Compact
  Generative Systems, Virtual Context, Context Transactions, Verification
  Bandwidth, Fast Generation, Replaceable Cognitive Substrates, Resource
  Economics, Security Kernel, Procedural Memory, Benchmark Ratchets, and the
  Integrated Reference Architecture.

Canonical records are
`experiments/p4_kerc_runtime/design.json`,
`experiments/p4_kerc_runtime/preregistration.json`,
`experiments/p4_kerc_runtime/raw/campaign_run.json`, and
`experiments/p4_kerc_runtime/results/confirmatory_result.json`. The validating
command is `python3 scripts/validate_p4_m8_kerc_campaign.py`.

This local campaign does not establish general semantic preservation,
independent verifier validity, security, multilingual fairness, model or domain
transfer, production or energy efficiency, SOTA, AGI, ASI, deployment
readiness, publication authority, release authority, or chapter-core support.
