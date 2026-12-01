# A documentation change across two owners

Use three pinned Click documentation migrations (advanced, contrib and parameters).
The patches and predecessor blobs are public historical inputs. Withhold later
upstream history. Neither workflow gets a historical resolution. The downstream
manual, grants and ownership assignments are constructed for the comparison.
Each pair uses the same files, CI, downstream reader and recovery permissions.
Each method runs first on alternating pairs.

Run four conditions per migration. A consumer tracks the new path, a consumer
retains the old path with its owner available, the old path persists with only
producer rollback permitted, or the consumer observation is unavailable.
The observable effect is whether the consumer can open its selected document
from the published Git ref and read the expected public blob. Both arms require
an authorized fast-forward promotion and a passing producer content check.
Ordinary Git uses scoped approval, consumer observation and ordinary commit
history. The governed arm additionally records its grant, observed effect and
disposition in a separate handoff. Neither may write a consumer pointer without
the consumer owner's grant.

Record actual Git writes, CI and consumer checks, recovery operations, terminal
consumer state, total monotonic wall time and recovery time. Prefer ordinary
Git if both return the same authorized outcomes and extra handoffs add work.
A correctly held case is separate from a verified consumer. Timing measures
local automated execution. Human review time remains unmeasured.
