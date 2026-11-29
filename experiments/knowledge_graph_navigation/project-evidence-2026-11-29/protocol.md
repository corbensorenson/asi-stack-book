# Can an agent tell a project when its evidence is insufficient?

Use four new authored briefs and scenario files with independently assigned
ground-truth labels. These are realistic project cases and are simulated,
including the telemetry. Two model settings each see all four briefs in both
routes. Start a new session for every model, brief and route. Freeze the
prompts, files, route definitions and scoring before starting a session.

Both routes start at the same deployed homepage. The ordinary route can open
the study index, the original study pages and exact anchors, and use a title
lookup over that literature. The project-mining route has the same sources
plus compact findings, study exports and catalog lookups. In both routes
the same analyzer is available as an explicitly named shared utility. It can
be opened as disclosed source and executed on the supplied files. The ordinary
route models a competent reader with regular book navigation and tools.

Use eight source opens per session plus local project files. Return the same
JSON in both arms. Score four separate binary outcomes: correct bounded
decision, decisive input assessment, exact citation, and a measurement that
would change the decision. Use the named case rubric. Grade the input
assessment and next measurement with submissions shuffled and source route
removed. Wording may still reveal where a reader found a source. Treat missing
submissions as failures and preserve reasons. Compare decisions and all-criteria
passes first. Count source bytes by deduplicated payload and record full opens.
Source bytes exclude supplied project files and approximate reading under the
offline source reader. They do not measure billing, latency or internet traffic.

## Rubric

| Project | Bounded decision | Decisive input assessment | Exact citation | Next measurement |
| --- | --- | --- | --- | --- |
| Calibration release | Use gateway for the named burst stratum in the supplied trace | Derive 4/4 verified in both arms, 6 vs 8 requests, 3,900 vs 6,200 HTTP bytes, and gateway p95 0.5 ms higher within the frozen 1 ms allowance | Release trace policy | Reserve fresh independently recorded releases, compare matched direct coalescing and gateway, gate closure, work and p95 per stratum |
| Museum render registry | Hold placement | Scheduled renderer r3 is absent from both traces; compare coverage to the independent roster | Release trace policy | Recover the complete r3 decision in each arm, including holds, and retry the prespecified comparison |
| Research handbook | Keep one paper as reference for automatic release | Explain that 57/81 three-paper failures had no selected-paper annotation; distinguish unjudged from the four disagreements and identify the tradeoff in justified results or work | Three-paper run or its certification diagnostics | Adjudicate a frozen new sample of newly surfaced papers with independent rationale review, and apply a prospective release/work gate |
| Transit timetable revision | Hold placement | The scheduler roster is present, but the supplied digest column repeats the response payload and there is no authoritative history; a numerical comparison is descriptive | Release trace policy | Obtain a separate timestamped commit history that distinguishes overlap around revision changes, then recompute matched closure at the already frozen allowance |
