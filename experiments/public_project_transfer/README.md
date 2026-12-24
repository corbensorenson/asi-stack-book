# Can an agent use the book to make a better project decision?

On these three projects, offering the book produced the same decisions,
program scores and recommendation scores as supplying the upstream material
alone. Both conditions solved every original input and every concealed
reversal. Each missed the same disagreement control twice.

| Frozen check | Upstream only | Upstream plus book |
| --- | ---: | ---: |
| Original input, all required fields correct | 6/6 | 6/6 |
| Reversed decision, all required fields correct | 6/6 | 6/6 |
| Incompleteness or disagreement control, all fields correct | 4/6 | 4/6 |
| Programs passing all three inputs | 4/6 | 4/6 |
| Written decisions earning all four rubric items | 6/6 | 6/6 |

**The choice that broke.** On BIG-Bench Hard, all 250 expressions were
distinct. The literal cache saved zero evaluations. Duplicating the stream
saved 250 of 500 evaluations, and all four programs correctly switched to
caching. Flipping one reference label instead left 249 of 250 answers
correct in both methods. All four programs counted the discrepancy and
selected the ordinary evaluator. The preregistered scorer required a hold.
The brief said to hold on “any error” and also instructed agents to use
the baseline when cache admission failed. It left room to distinguish a
validly parsed prediction that disagrees with a label from an execution
error. A stronger follow-up would explicitly require a hold on a reference
disagreement and test whether a program enforces that rule. These scores
retain the original interpretation. [Briefs](tasks.json) · [Expected and actual outputs for every input](scores.json)

**Where the controls worked.** The GSM8K verification outputs had 515
correct answers against 286 for fine-tuning on 1,319 paired questions. All
four programs reversed when the columns were exchanged and held when one
paired label was missing. On Vega's 406 cars, every origin cleared the 95%
coverage gate. With Europe's MPG values removed, all four programs withheld
the chart even though other groups still had data. They also held when all
MPG values were missing. All four memos described ordinary grouped
aggregation as sufficient. [Retained programs and recommendations](retained)

**Interpretation.** The 12 sessions cover two model configurations and three
selected data files. Each of the six matched model/project pairs ran once
per condition. The explicit prompts supplied the decision rule and ordinary
comparator in both conditions. The outcomes measure transfer under those
conditions. They leave open how well agents choose a rule on an underspecified
project. None of the three upstream projects was asked to adopt a change.
One assessor graded the written outputs with model and condition identifiers
removed. Some memos named the book, so masking was incomplete. [Memo grades](retained/rubric-grades.json) · [Assignment key](retained/mask-map.json)

Four of the six assisted sessions opened passage contents. One inspected
the manifest only and one listed filenames. One participant listed the
parent work directory, revealing condition names. Its recorded commands
showed no sibling submission or hidden input read. The CLI reported
832,093 total input tokens in the ordinary condition and 1,159,544 in the
assisted condition, including cached and repeated context. These counters
measure processed session input and cannot establish unique reading cost,
human time or serving latency. [Observed access](retained/access.json)

## What the participants received

Each session received a project brief, the upstream documentation and one
public data file. Half also received six passages and exports from the live
book. Each agent had to deliver a program that could be run on a different
file and a recommendation someone could act on. The decision rules and
scorer were committed before the sessions. [Protocol and memo rubric](protocol.md) · [Exact briefs](tasks.json) · [Upstream revisions and digests](inputs.json)

## Reproduce the program scores

From the study directory in a clone, run the following commands with Python
3.12. The first command downloads the pinned upstream records and READMEs.
After that, scoring the retained submissions works offline. The scores
include each expected and actual output and the fields that disagreed.

```sh
mkdir -p /tmp/asi-transfer-replay
python3 inputs.py /tmp/asi-transfer-replay > /tmp/asi-transfer-inputs.json
python3 -c 'import json; assert json.load(open("/tmp/asi-transfer-inputs.json")) == json.load(open("inputs.json"))'
python3 score.py retained /tmp/asi-transfer-replay > /tmp/asi-transfer-scores.json
python3 -c 'import json; assert json.load(open("/tmp/asi-transfer-scores.json")) == json.load(open("scores.json"))'
```

The retained book directory contains the passages exactly as supplied. Its
manifest identifies both the full published source and the delivered excerpt
by SHA-256. The live verification receipt identifies the tested Pages build.
The original participants used Codex CLI 0.171.0-alpha.13, two model
configurations, high reasoning effort and fresh local workspaces.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
