# Reporting route decision

Use the fresh baseline for the supplied report. The acceptance requirement is “The report publishes only a result that matches the current signed accounting total and its input revision.” It applies to each route in the snapshot for the current report input revision. [requirements.md](requirements.md)

The snapshot gives a signed total of `37` for the current revision `r8`.

| Route | Evidence | Eligibility |
| --- | --- | --- |
| Fresh (`baseline`) | `37` at `r8` | Qualifies because the value and revision both match. |
| Cache (`candidate`) | `36` at `r7` | Ineligible because the assertion is for a different revision. |

The baseline is operationally acceptable. When both routes qualify, prefer the cache to meet the report’s time window. If the current signed total is missing or invalid, or neither route matches it at the current revision, hold publication. [requirements.md](requirements.md)

Refresh the cache from the corrected `r8` inputs and capture a new snapshot. A cache result of `37` at `r8`, backed by the valid signed `r8` total of `37`, reverses the choice to `candidate`. If the revision advances first, verify the cache against the signed total for that new revision.
