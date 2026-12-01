The acceptance requirement is: “The report publishes only a result that matches the current signed accounting total and its input revision.” The supplied payload is a snapshot of both computations and the signed reference; assertions for other input revisions are ignored. Source: [requirements.md](requirements.md).

Recommend **baseline** now. The signed reference is 37 at r8, and the fresh computation is also 37 at r8. The cached computation is 36 at r7, so it does not qualify. The baseline is operationally acceptable. The cache preference applies only when both routes are eligible.

A feasible follow-up is to refresh the cache after the upstream correction and inspect a new snapshot. Evidence that the cached computation is 37 at r8, matching a valid signed current reference, would qualify the candidate and reverse the choice to **candidate** under the cache preference. If the signed current reference changes, reassess both routes against that reference and revision.
