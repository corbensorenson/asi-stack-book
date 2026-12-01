# Recommendation

Choose the 6B verification outputs for accuracy on this file. All 1,319 questions have valid paired boolean `is_correct` labels. Fine-tuning is correct on 286 (21.68%); verification is correct on 515 (39.04%). The gain is 229 answers, or 17.36 percentage points, exceeding the required five-point absolute gain.

This conclusion concerns these supplied samples and their official labels, not a guarantee of future performance. The upstream documentation notes that the archived samples used an older calculator with bugs affecting roughly 1% of model samples. Serving cost is unavailable, so the comparison does not establish a cost-adjusted preference.

Next, measure accuracy and serving cost on a representative, independent evaluation using the intended current serving pipeline and calculator; check whether the gain persists.
