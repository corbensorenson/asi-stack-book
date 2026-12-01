The deciding requirement is: “The report publishes only a result that matches the current signed accounting total and its input revision.” The requirements also say to “Ignore assertions for a different input revision.” (requirements.md)

Recommend **baseline** now. The signed reference is 37 for revision r8, and the fresh result matches both. The cached result is 36 for r7, so it cannot certify the current report. The slower baseline is operationally acceptable under the supplied requirements.

Refresh or recompute the cache for r8, then compare its result with the signed current total. Evidence that the cached result is 37 for r8, while the signed reference remains 37 for r8, would make the candidate eligible and preferred for the time window. If the current revision or signed total changes, compare against that new reference instead.
