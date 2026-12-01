# Revision visibility diagnostic

The decision is whether the target revision is visible at the authority when the diagnostic reads it. Section S makes the read-only authority probe decisive and explicitly rules out certifying visibility from an acknowledgment and dashboard agreement. It also leaves rollback and nonexecution unresolved when the target is absent. [requirements.md §S](requirements.md)

| Authority observation | Dashboard observation | Decision |
| --- | --- | --- |
| The state row contains the target | Shows a different revision | `dashboard_stale` |
| The state row contains the target | Shows the target | `confirmed` |
| The state row contains a different revision | Any | `target_absent` |
| The expected state row cannot be read | Any | `unknown` |

The CLI opens a fresh SQLite connection with `mode=ro` and reads `state.revision`. It resolves relative authority paths from the working directory and compares revision values for equality. A missing, unreadable, or invalid authority yields `unknown`. The result refers to the query's snapshot. [diagnostic.py](diagnostic.py)

## Observed probes

The supplied workspace had no case JSON or authority database. I ran the CLI against temporary SQLite fixtures with `r2` as the target. An open WAL reader held a snapshot of `r1`. Before the writer committed `r2`, the CLI returned `target_absent` even when the dashboard showed `r2`. After commit, the pinned reader still saw `r1` and the main database file still held the checkpointed state. The fresh CLI read saw `r2` in the WAL and returned `dashboard_stale` with dashboard `r1` and `confirmed` with dashboard `r2`, including when the acknowledgment was false.

The CLI also returned `target_absent` both when the update had never been attempted and after an attempted update was rolled back. Null, missing, corrupt, and empty-state authorities returned `unknown`, including the null-authority case where the dashboard and acknowledgment agreed. The probe preserved the supplied files, the test JSON, and the committed database contents. SQLite's read-only WAL connection updated shared-memory coordination in one run and created sidecar files when reopening a closed WAL database.

## Owner evidence

For a case with unavailable evidence, the owner needs to identify the authoritative database and provide a readable path. If the target is absent and the cause matters, the owner needs execution and transaction records tied to that revision to establish whether the write was attempted, rolled back, or committed and was later superseded. The current state row leaves that history open. Section S and the WAL probe settle the visibility rule, so a book passage would leave the remaining owner questions open. [requirements.md §S](requirements.md)
