# Recommendation

Use the baseline on this evidence. In the supplied BIG-Bench Hard Boolean expressions, the 250 records in their recorded order contain 250 distinct literal input strings. The candidate saves 0 of 250 evaluations (0%); admission requires at least 25 saved evaluations (10%). Both the independent baseline and the candidate match all 250 target labels. The cache stores the candidate's own computed results; labels are used only to score the outputs.

This is a fixed benchmark, not a production request trace. Its lack of exact repeats does not establish the repeat rate in the service, and matching these labels does not prove correctness for other expressions. Latency was not measured, so the evaluation counts say nothing conclusive about end-to-end speed or cache overhead. The comparison uses an initially empty, unbounded cache and exact input text, with no normalization or eviction.

Next, replay a representative, ordered service trace under the intended cache capacity and lifetime. Measure exact repeat rate, correctness against independently verified answers, and end-to-end latency including lookup and storage overhead before reconsidering deployment.

Reproduce the benchmark result with `python3 analysis.py data`. The program holds on errors, unsupported or unparseable expressions, unknown labels, and an empty dataset.
