# Does the preceding word earn its place?

December 15, 2026. Retrospective analysis of the [E11 result](result.json).
The combined gain, methods, earlier tuning and individual unit totals
are known. This local design precedes the split and permutation scores.
It cannot qualify a predictor, change a grant or supply a fresh test.

## Hold the training work fixed

Use the original Git blobs, parser and evaluation positions. Keep the
selected minimum of one for the fixed and refitted models. Use Units
1–4 for the base and 5–12 for the additional experience. Never train on
Units 13–26. Leave the qualification block alone. Use all five previous
use units, 22–26, including abstentions. Reproduce the two historical
endpoints per unit before interpreting contrasts.

Build both tables once and cross two switches. Each query attempts
exactly one previous-word lookup and one prefix lookup. When a pair
exists it wins. Otherwise the prefix supplies the fallback. Independently
choose the old or updated table for each lookup. There is no retraining
or additional tuning per switch. This holds inference operations and
shared training inputs fixed. It cannot equalize memory locality or time.

Measure both marginal changes in each order. Show the interaction
(full minus each single update plus base). Split that interaction
equally when reporting contributions, averaging the two orders. The
attribution is an accounting convention. Report corrections and losses
for the complete update separately on existing pairs, newly covered
pairs and positions still using fallback. These mutually exclusive
groups use lookup keys alone. An empty previous word never has a pair.

## Could the same-sized table do as well without the associations?

Within each two-letter prefix in the extra experience, permute target
words across previous words. Keep the base untouched. Use Python 3.12
Random with seeds 0 through 11 inclusive, groups in lexical order and
positions in their input order. Check the marginal word counts and
every previous-word and prefix count. Verify identical fallback values,
pair coverage, key count and number of lookups. Keep all seeds, including
ties and unchanged groups. This changes the learned association while
preserving the opportunity to use a pair. It can create implausible
phrases. It is a diagnostic, never a competing service.

## Reading rule

Report exact pooled counts, equal-unit percentage-point differences
and ranges dropping one unit. Compare the full update with the best
mean of the twelve perturbations and with both single updates. Require
positive mean increments in both orders and under every unit omission
to describe either component as consistently helpful here. Require the
full update to beat each perturbation under the same checks to credit
the specific associations beyond coverage. Otherwise retain the mixed
result. Seeds reuse the same texts. No population intervals, significance
test or independent replications. No retry or seed replacement. Stop
on input, score or invariant failure and retain that failure. Keep only
code, design and aggregate counts. No network, service writes or models.

This addresses prediction accuracy only. The original controller,
logging, verifier, fallback after retirement and authority checks remain
unchanged. None of those mechanisms receives credit for a gain in word
matches. The natural service comparison needs its own prospective tests.
