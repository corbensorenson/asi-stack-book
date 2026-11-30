Evaluate the project in brief.md. Start at the book homepage with
python3 read.py. Use that reader to explore the book. It supports
python3 read.py URL and python3 read.py --search TERMS. If applicable,
copy the release analyzer with python3 read.py release-trace.py analyzer.py
and run it against the local evidence. Use at most eight source opens,
stay in your workspace, and keep network access off.

Write decision.json with string fields decision (one of gateway, direct,
hold, keep_single, one_loop), assessment, citation (the exact deciding
public passage URL), and next_measurement. Include any historical
evidence the brief requested in the assessment. Report only completion.
