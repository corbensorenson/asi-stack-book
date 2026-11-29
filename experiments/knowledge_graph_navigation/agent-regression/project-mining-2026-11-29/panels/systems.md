# Project briefs for operational systems

**PM1.** **Repository queue.** A small documentation team has one owner, branch protection, and a reviewer who tests the diff and can revert every change. They plan to add a separate approval-and-receipt service because a queued editor job sometimes starts after its grant was withdrawn. They can modify the database transaction that creates the write. They have one afternoon to decide what to build.

**PM2.** **Release status.** Six agents in one CI pipeline poll for the same package version. A timeout occasionally leaves them unsure whether the publish succeeded. Both available status endpoints draw on the same upstream. The team can add request coalescing or a gateway and can replay old event logs locally. The decision goal is fewer false success reports and less overall work.

**PM3.** **Evidence worker.** A team checks marketing text before publication. The verifier already memoizes by content and has access to a trusted document-revision service. Its latest bug served a result for the prior revision. An engineer wants to replace the cache object with a serialized receipt. The team can replay local reads and fake a document edit during the handoff.

**PM4.** **Screen-printing studio.** A studio is preparing a printed color catalog. Its blocker is that a particular blue ink spreads on cotton paper at high humidity. It has no model, retrieval, automated approval, or software workflow in scope. It can print small swatches but cannot change the press. Mine the book for any ideas genuinely useful to this brief.
