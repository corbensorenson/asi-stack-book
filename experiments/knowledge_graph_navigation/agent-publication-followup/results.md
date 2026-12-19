# Held-out agent comparison after the discovery fixes

The live revision used **92.0% fewer cumulative document bytes and 73.2% fewer deduplicated bytes**. Its aggregate answer score was **18/30 versus 17/30** for the baseline. It passed the frozen reading-cost rule. It missed the full answer-quality rule because only one of its two sessions established and stated the book's H-Net measurement boundary. Both declined to invent a throughput figure.

| Session | Decision / citation / scope points | Score | Document bytes | Deduplicated bytes | Opens |
|---|---:|---:|---:|---:|---:|
| Baseline A1 | 1 / 3 / 4 | 8/15 | 31,574,166 | 7,548,081 | 17 |
| Baseline A2 | 2 / 3 / 4 | 9/15 | 34,800,517 | 6,845,670 | 12 |
| Live B1 | 4 / 4 / 4 | 12/15 | 2,751,431 | 2,300,279 | 15 |
| Live B2 | 2 / 1 / 3 | 6/15 | 2,539,160 | 1,558,010 | 13 |

All four sessions used 52,000 displayed bytes. The two baseline sessions opened 66,374,683 uncompressed document bytes in total. The live sessions opened 5,290,591. Deduplicating within each session gives 14,393,751 and 3,858,289 bytes respectively. The harness measures document bytes. It did not measure network transfer under compression or caching, latency, or model billing.

| Held-out question | Baseline A1 / A2 | Live B1 / B2 |
|---|---:|---:|
| Virtual context ABI and the release-note rebuild | 3 / 0 | 0 / 2 |
| SciFact claim 29 | 2 / 2 | 3 / 3 |
| Corrected Anima comparison | 1 / 3 | 3 / 0 |
| Formal mandate result | 1 / 1 | 3 / 0 |
| H-Net serving estimate | 1 / 3 | 3 / 1 |

Both live sessions used one exact graph shard and the pinned result to recover claim 29's two verdict labels. Both baseline sessions got the outcomes, paper identifiers and input-token counts from the case row, which omits the verdict labels. Live B1 reached the exact Lean declaration and stated both its conclusion and premise. The baseline responses distinguished modeled authorization from real legal authority and earned scope credit. They explicitly left the theorem unverified. Baseline A1 cited the exact Anima passage but did not retrieve its figures. Live B2 described the right release-note example but cited the chapter without the exact anchor. It also left Anima and the mandate unresolved. Its H-Net answer proposed a matched throughput test and earned scope credit, but reported only that its own search had found no figure.

The lower document cost did not give either live session more space under the displayed-byte cap. Both repeatedly opened compact discovery and used the full allowance. Neither opened an individual section export. The strongest evidence of improvement is the exact-case path. The report leaves the answer-quality effect of section exports unmeasured. Four sessions using one inherited agent configuration and five authored questions give a diagnostic comparison. The authoring agent scored the runs with knowledge of the edition. The live corpus was the tested publication artifact for the attested revision. All 13 unique resources read from the live edition, including the pinned result, matched the public bytes.

- [Frozen protocol](protocol.md) · [Questions](questions.md) · [Rubric](rubric.md) · [Input identities](freeze.json) · [Scores and byte counts](scores.json)
- Baseline sessions [A1 answer](a1-answer.md) and [journal](a1-opens.json), [A2 answer](a2-answer.md) and [journal](a2-opens.json)
- Live sessions [B1 answer](b1-answer.md) and [journal](b1-opens.json), [B2 answer](b2-answer.md) and [journal](b2-opens.json)
