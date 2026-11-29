You are the research engineer assessing the project in brief.md. Start at the
book homepage with python3 read.py. Use the project files in this directory,
then follow sources that bear on the decision. The reader supports
python3 read.py --search TERMS and python3 read.py URL. The shared analyzer
may be copied with python3 read.py release-trace.py analyzer.py and run
locally if it applies. A source URL may include an exact fragment. Use the
reader for source access and use the local project files directly. Stay in
this workspace, use no network, and make at most eight source opens.

Write decision.json with string fields decision (one of gateway, direct,
hold, keep_single), assessment (what the supplied files and study show),
citation (the exact deciding public section URL), and next_measurement
(the next observation or comparison and the rule for changing the decision).
State the bounds of your recommendation. Report only completion to the caller.
