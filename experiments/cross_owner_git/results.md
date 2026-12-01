# Does an extra handoff improve cross-owner recovery?

Keep ordinary scoped Git for these documentation changes. Across twelve
matched cases per arm, both methods verified three compatible changes,
repaired three downstream references, reverted three publisher changes,
and held three cases where the consumer could not be observed. Each arm
made 15 published-ref updates, ran nine producer checks, made 27 consumer
observations, and performed six recovery operations. The governed handoff
added twelve receipts totaling 2,993 bytes.

The three historical changes converted Click documentation from
reStructuredText to Markdown. Each pair runs in separate local producer
and consumer Git repositories. Both methods use an owner- and path-checked
fast-forward update, an expected-old-ref check, content CI and the same
downstream observation. The consumer and grants are study fixtures.
Later upstream fixes were withheld. The additional receipt records the
decision and effect. The two arms have identical detection and recovery
logic, so this tests the incremental record under matched capabilities.
It leaves open whether a different operator can use the record to recover
faster after a handoff.

Automated execution across the twelve cases took 1.292 seconds in each
arm. Recovery took 0.395 seconds for Git and 0.386 seconds for the governed
arm in this run. There was one paired run per cell. Human intervention time
and hosted branch-protection behavior remain unmeasured.

[Protocol](protocol.md) · [Original revisions and input hashes](inputs/cases.json) ·
[Per-case results](results.json). Replay with `python3 experiments/cross_owner_git/run.py`.
