# Intent-Governed Replacement Bridge

Run:

```bash
python3 scripts/validate_intent_governed_replacement_bridge.py --write-result
python3 scripts/validate_intent_governed_replacement_bridge.py
```

The result record is written to:

```text
experiments/intent_governed_replacement_bridge/results/2026-07-02-local.json
```

This bridge checks command authority into replacement admission with synthetic
public-safe records only. It is not a deployed parser, dispatcher, replacement
runner, approval service, monitor, rollback service, or support-state
promotion.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
