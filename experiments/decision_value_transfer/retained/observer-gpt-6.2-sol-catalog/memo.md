# Checking the consumer’s mounted revision

The project brief says “the project owner allows at most one inspection per request” and “only observe(id) reads the actual value available there.” Use that one call on the first permitted, consumer-owned `mounted_view` endpoint with a `current` transaction. Producer and dashboard status reflect the delivery job and its acknowledgments. A pinned transaction can show an older SQLite snapshot even when the mount points to the intended database. [Project brief](requirements.md)

| Result | What the test establishes |
| --- | --- |
| `visible` | The selected consumer view showed the target revision at inspection time. |
| `different` | The selected consumer view showed another value. A stale mount could explain this, as could a delivery failure. |
| `unknown` | No endpoint met the requirements, or the sole inspection raised `OSError`. |

To establish the cause of a mismatch, the owner must verify the job’s commit and identify the database backing the consumer’s mount. The owner also decides whether to restore read access, remount, or retry. The diagnostic uses the supplied observer under the existing permissions and stops after the first attempt, even if the read fails.

The book’s crossed receiver study found that a fresh second read resolved 16 additional cases when conventional status was stale or unavailable and receiver deduplication was absent. Both reads used one simulated SQLite journal, so those results describe evidence availability in the simulation. [Crossed receiver study](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-crossed)
