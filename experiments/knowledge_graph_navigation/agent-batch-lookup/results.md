# Batched lookup regression comparison

The new lookup edition scored **30/30**, tying both controls. Both live sessions recovered the 115.2 repair threshold, the one-in-four assumption, the complete cost expression, and the accepted-outcome condition. Both recovered the GPU figures and correctly declined to infer a cache speedup. The frozen quality rule passed. The frozen cost rule missed on deduplicated bytes against the direct-links control.

| Edition, two sessions each | Score | Repair example | Cumulative bytes | Deduplicated bytes | Total catalog opens | Repeat catalog opens |
|---|---:|---:|---:|---:|---:|---:|
| Original publication | 30/30 | 2/2 | 62,801,558 | 15,062,890 | 10 | 8 |
| Direct links before lookup | 30/30 | 2/2 | 6,306,483 | 3,026,291 | 4 | 2 |
| Live batched lookup | 30/30 | 2/2 | 3,647,049 | 3,150,568 | 5 | 1 |

Each session scored 15/15. The live edition fetched 94.2% fewer cumulative bytes and 79.1% fewer unique bytes than the original. Against direct links, cumulative bytes fell by 42.2%. Deduplicated bytes rose by 4.1%. The two live agents used 93,620 displayed bytes between them, compared with 87,563 for direct links and 104,000 for the original. Each live agent started by resolving five clues from the 39,705-byte lookup catalog in one read and used the returned exports for the five determining passages. Both also investigated the institutional chapter and read the broader discovery catalog. One reread the small lookup catalog for a follow-up. The extra distinct resources explain why deduplicated bytes did not fall against direct links.

All three arms had the batch-enabled reader, including both earlier publications. The direct-links control also recovered the repair example in both sessions, after both direct-link agents had missed it in the prior comparison. This result does not isolate the new catalog as the cause of answer parity. It shows that the live route matched the controls on these five questions with lower cumulative document cost and fewer repeated catalog reads. These are regression questions whose earlier misses informed development. Scoring used one unblinded assessor. The accounting charges each full uncompressed file read, even for a short displayed excerpt. It leaves transport compression, cache behavior and production cost unmeasured.

The live trial used attested revision cbb2199b8ce7705be2ed3aae68d02baf49f8a4c6. All 15 distinct live resources opened in the trial matched the public bytes. The tested reader package resolved all five clues and independently replayed the earlier SciFact example.

- [Frozen protocol](protocol.md) · [Questions](../agent-direct-sections/questions.md) · [Rubric](../agent-direct-sections/rubric.md) · [Input hashes](freeze.json)
- [Scores, byte counts and publication identity](scores.json)
- Original [A1 answer](a1-answer.md) and [journal](a1-opens.json), [A2 answer](a2-answer.md) and [journal](a2-opens.json)
- Direct links [B1 answer](b1-answer.md) and [journal](b1-opens.json), [B2 answer](b2-answer.md) and [journal](b2-opens.json)
- Live batch lookup [C1 answer](c1-answer.md) and [journal](c1-opens.json), [C2 answer](c2-answer.md) and [journal](c2-opens.json)
