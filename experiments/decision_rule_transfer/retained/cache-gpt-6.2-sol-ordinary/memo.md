# Reporting decision

Publish from the fresh baseline now. The signed current reference is 37 at revision `r8`, and the fresh computation matches both. The cached result is 36 at `r7`, so it is ineligible for the current report.

The deciding requirement is current-revision agreement with the signed accounting total. “The report publishes only a result that matches the current signed accounting total and its input revision. Ignore assertions for a different input revision.” [requirements.md, line 1](requirements.md#L1)

Rebuild the cache from the corrected `r8` inputs, then read back its stored revision and computed value. A cache read showing `r8` and 37 against the signed `r8` reference makes the cache eligible and preferred for the report’s time window. If the current revision advances before publication, verify the rebuilt cache against the signed total for that revision. [requirements.md, line 1](requirements.md#L1)
