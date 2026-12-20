# How much work did the operator do?

The [next intake](next-intake.md) calls for a record at request entry.
A worker that never calls a model may still require a person to enter
the request, check permissions, repair a failed attempt or maintain
the extra handoff. A timer on the worker misses that effort.

Use [activity.py](activity.py) for **one owner on one host during one
boot**. It only records clock boundaries. It cannot authenticate the
operator, authorize a write or tell whether someone was working. Keep
the raw logs in a private folder outside the book. They contain timing
information and a digest. Do not put task text or credentials in them.
Do not use this tool to inspect an unopened assignment.

## At intake

Keep the original event and its time. Use its SHA-256 as `EVENT` and an
empty private directory as `LOGS`. The caller's submitted event and the
admission evidence can be distinct. Retain the mapping privately.
Start timing before processing the event. If the event had to be
entered manually before a digest existed, retain that time separately
and leave the entry record incomplete until it can be reconciled.
Never backdate an event or estimate a missed interval from memory.

```sh
meter=experiments/maintenance_observation/explicit/activity.py
python3 -ISB "$meter" begin "$LOGS/entry" entry "$EVENT" operator
```

Record changes **as they happen**. Here the owner has finished typing
and a program is checking the input.

```sh
python3 -ISB "$meter" mark "$LOGS/entry" request automatic
```

Use `operator` for active human work, `automatic` for a period known
to require no active owner and `unknown` for missing coverage. Close an accurate complete record
with `end "$LOGS/entry" attested`. Retain the contemporaneous basis
for that choice. A fully instrumented automatic intake can record its
own coverage. A gap in human observations cannot be inferred away
from program activity. Otherwise use the command below.
Closure is final. Preserve partial records, including a sealed assignment's
entry cost, in the appropriate private custody.

```sh
python3 -ISB "$meter" end "$LOGS/entry" incomplete
```

## If a pair qualifies

Use separate logs named `ordinary` and `handoff` in the allocated order.
An unattended run needs instrumented transitions for full coverage.
Start each member before setup with `begin "$LOGS/$lane" "$lane" "$EVENT"
automatic` or the observed mode. Mark each transition with
`mark "$LOGS/$lane" PHASE MODE`. Use `setup`, `operation`, `intervention`,
`recovery`, `upkeep`, `verification` or `waiting`. Waiting is passive.
Charge active troubleshooting to the relevant active phase. Mark each
distinct operator intervention once, including consecutive interventions.
End after the last independent observation, with the same attestation
rule as entry. Keep times for resource sampling separate.

```sh
python3 -ISB "$meter" report "$LOGS/entry"
python3 -ISB "$meter" pair "$LOGS/entry" "$LOGS/ordinary" "$LOGS/handoff"
```

The report order is fixed even if the handoff ran first. Record the
returned receipt digests separately at closure. A local hash chain
detects accidental changes. Someone able to replace the entire log can
also rebuild the chain. Review clock disagreement and the original
operator observations before using a comparison. If recording stops,
a reboot intervenes or coverage is uncertain, leave costs unresolved.

Entry is shared. Count it once in total study effort, then include its
full cost in **each** standalone alternative. Do not add the two
standalone totals. The comparison rejects overlapping owner intervals
and mismatched events. Incomplete logs leave the corresponding totals
and operator criterion unknown. No elapsed-time, CPU, memory, storage,
outage, engineering or recovery conclusion follows from this timer.
It supplies no measurements for earlier studies.
