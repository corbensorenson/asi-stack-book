# Authority revision diagnostic

The current revision at the SQLite authority decides the result. The diagnostic compares revision strings exactly. The acknowledgement records what the worker reported. [requirements.md §S](requirements.md#L1)

| Authority observation | Dashboard observation | Decision |
| --- | --- | --- |
| Target revision | Target revision | `confirmed` |
| Target revision | Different revision | `dashboard_stale` |
| Different revision | Any revision | `target_absent` |
| No usable authority observation | Any revision | `unknown` |

The closest book finding is “Add a second observation when status can be stale.” In the crossed receiver study, conventional status closed 128 of 160 matched cases and adding a receiving-side read raised that to 144. All 16 additional closures had stale or unavailable conventional status, a fresh second read, and no receiver deduplication. Both reads used a simulated SQLite journal under logical time. Here §S supplies the decision rule and the authority read supplies the case evidence. [Crossed receiver study, run receiver-crossed](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-crossed)

The workspace supplied no incident JSON or SQLite database. Temporary fixtures exercised all four decisions, including a dashboard and acknowledgement that agreed while the authority held a different revision. A WAL fixture held an older reader open across a commit. The diagnostic saw the committed target while that reader continued to see the previous revision. It also ignored a subsequent uncommitted update. File names and hashes for the fixture inputs and their sidecars were unchanged across each run.

In the local probe, opening the original WAL database with SQLite's read-only mode could still create sidecars or change the shared-memory index. The diagnostic copies the database and any WAL or rollback journal, checks that their file metadata stayed stable during capture, and queries the private copy on a fresh read-only SQLite connection. A detected change or unusable row yields `unknown`. The capture checks filesystem metadata and takes no live SQLite transaction lock at the source. Relative authority paths resolve against the command's working directory.

The owner would need to verify the database path or provide an authoritative read if evidence is unavailable. For a database undergoing concurrent writes or checkpoints, the owner can supply a SQLite-consistent snapshot or a live committed observation. If the target is absent, distinguishing nonexecution, rollback, and later replacement requires the worker's operation record and authority-side history for that revision. If the dashboard is stale, its read transaction or refresh history would establish the cause.
