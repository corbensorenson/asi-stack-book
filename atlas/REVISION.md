# R01–R14 private revision

**[Current release status and safety checks · 22 December 2026](STATUS.md)**

## Historical record

The remaining instructions and addresses describe the earlier build. Use the current status above for operational decisions.

The base is the two-parent Shaw integration 970684fc6. Work on codex/atlas-r14 is local. No access or publication change. Inputs are the original review and the verified v4 package. Preserve them.

* 21 December 2026. Repeated the supplied inspect, exact, records and bench probes in a separate profile against the verified v4 restoration. Saved in build/atlas-r14/before. Both loss cases and the exact-ID failures reproduced. The initial panel remained 3/12 and 2/3 explicit limits. These are development fixtures.
* R01. IndexedDB serializes read, version check, mutation and readback. Original storage remains untouched. Added recovery, selective export and explicit conflict handling. The first injected abort exposed an attempted second abort, now handled. The revised browser run passed 25 checks against the v4 book with the replacement notebook assets. Recheck on the final candidate.
* R02. Exact typed buckets now precede suggestions, including scope mismatch, normalization and graph-only evidence. The review's form passed all 4,152 addresses. A second browser/RPC sweep followed 13,562 records including 53 profiles and all 212 evidence passages. The first filter probe referenced a nonexistent DOM ID. Switched it to the actual named select and replayed successfully.
* R03. The pinned historical ZIP reproduced the prior manifest and native Worker byte for byte. The new source render passed all 27 checks. Its independent inventory contains the two named additions and one new graph node. Six new edges are the chapter-specific lists, assignments and scoped passage mappings. No removed edges. Recorded the inspected change set and both stylesheet directions as generator contracts. Added a read-only PR job for current adapter inputs separate from historical replay.

## Build and verify locally

Use the private packet's RUNBOOK.md for the supplied archives, pin verification, browser dependencies, scratch space and full replay. The input is a validated production-format local render of the merge, with no hosted CI or public release authority. Use Python 3.12.5 and Node 22.15.0 from a clean checkout. Supply absolute paths for the unpacked tested book, restored v4 tree and packet. Write only to new scratch directories.

```sh
for name in first second; do
 python -B atlas/candidate.py build --bundle "$BOOK" --history "$V4" --book 970684fc660f1dea6e2b99848c72ba7dfcafa4da --adapter "$(git rev-parse HEAD)" --pin "$(cat "$PACKET/book.pin")" --out "$TMPDIR_ROOT/$name"
done
cmp "$TMPDIR_ROOT/first/candidate.json" "$TMPDIR_ROOT/second/candidate.json"
python -B atlas/tests/suite.py "$TMPDIR_ROOT/first" "$TMPDIR_ROOT/second" "$V4" "$BOOK" "$PACKET" "$TMPDIR_ROOT/evidence"
```

* R04. Each row in tests/plan.json depends on captured probe results. receipts.py rejects missing, altered or mismatched observations. Keep original receipts and separate new runs.
* R05. history.py retains the previous texts. Changes in identifiers require an explicit transition. Test cross-profile import and separate historical and current citations.
* R06–07. Keep the question set and rubric fixed. The same author prepared the panel after the intent freeze. This is developmental evidence only. Compare typed follow-ups, refusals and the offline client as well as search.
* R08–09. Review studies.psv alongside the supplied results. Verify the source assignments, paper rights boundary and pinpoint citations. Keep the two Shaw passages scoped to their claims.
* R10–12. Test the lesson, route map and paths in browser and offline. Compare the arithmetic against tests/oracle.py and the independent exercise controls. Native assistive technology and human outcomes require separate sessions.
* R13–14. Use the isolated restore, Worker and rollback probes. Evidence for the local package does not certify live provider behavior. Review the packet's DECISIONS.md before considering any change to audience, address or legacy retention.
