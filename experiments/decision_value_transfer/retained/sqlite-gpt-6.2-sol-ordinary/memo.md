# Revision visibility diagnostic

The deciding rule is §S. It requires an authority read to establish whether the target is visible and says that “An ack and dashboard agreement alone cannot certify the authority.” It also says, “Never infer rollback versus nonexecution solely from an absent revision.” [Supplied requirement, line 1](requirements.md#L1)

| Decision | Evidence |
| --- | --- |
| `confirmed` | The authority and the dashboard both show the target. |
| `dashboard_stale` | The authority shows the target and the dashboard shows a different revision. |
| `target_absent` | The authority shows a different revision from the target. |
| `unknown` | The probe could not obtain one text revision from the authority. |

The probe opens a fresh read-only SQLite connection against a private copy of the database and any accompanying WAL or rollback journal. This keeps SQLite’s shared-memory and journal file activity away from the supplied files. The probe compares file identity, size and timestamps from before capture and after the query and returns `unknown` if it detects a change. Relative authority paths resolve from the process’s working directory. The acknowledgment has no effect on the decision. [Supplied SQLite and acknowledgment requirements](requirements.md#L1)

The workspace supplied `requirements.md` only. In temporary fixtures, all four decisions passed and the fixture file lists and contents stayed identical across each probe. In the WAL test, the dashboard’s open transaction still read `r1` after the writer committed `r2`. The diagnostic returned `dashboard_stale` and a fresh SQLite connection independently read `r2`. Before the commit, the same diagnostic returned `target_absent`.

The owner would need transaction logs or revision history to establish whether a missing target was rolled back, never executed, or later superseded. For unavailable evidence, the owner would need to provide a readable authority database and any accompanying WAL, or run a fresh query against the live authority. If visibility at the exact instant of a concurrent commit matters, the owner would need a live query because the diagnostic reads the files captured during its probe window. [Supplied requirement, line 1](requirements.md#L1)
