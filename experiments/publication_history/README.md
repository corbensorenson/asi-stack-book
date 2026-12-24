# Verify a historical comparison

From a Git clone containing the recorded result commits, run
`python3 scripts/verify_historical_comparison.py all` (Python 3.12).
To verify just one comparison, replace `all` with its directory name in
[the comparison index](comparisons.json). The command checks the exact
previously verified public route bytes and reruns each registered scorer
against its original submissions, inputs and grades at its results commit.
The content-addressed ZIP contains only the routes listed in the original
public receipts. The repository's Git history supplies the scoring inputs.
Current site availability is a separate live deployment check.

For the two Dory packets, the verifier also compares every published
measurement to the raw result at the tested site revision. Run
`python3 experiments/publication_history/test_dory_measurements.py`
to change a lookup acceptance count in memory and confirm that both versions
reject the altered measurement independently of the route digest.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
