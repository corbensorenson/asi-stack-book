# Which change took effect?

**Correction · 24 December 2026.** The original table measures menu choices.
On the same 25 Qwen logs an exploratory direct-value test gave approved
records 96 instead of 44, hybrid 80 instead of 47 and full history 73
instead of 45 per 100. The ordering reversed. The prompt and decoder both
changed. [Follow-up and limits](../december_review/README.md#values).

The last line proposes a change. Should the answer change with it?
Start by checking that both versions of the question are answered
correctly. Then decide where the answer should come from.

[Work order](../../docs/memory_fieldwork_work_order.md) ·
[Protocol](protocol.md) · [Result tables](results.md) ·
[In the book](../../chapters/durable-semantic-memory-and-knowledge-lattices.qmd)

## What to build for these inputs

1. **Keep the key, decision and revision together.** A direct lookup
   after approval got every reference decision right. On these typed
   events it is the strongest baseline. Qwen3 4B got 451 of 1,000
   decisions with full logs. It solved nine whole logs out of 250.
   In zero of 25 pairs did it correctly answer the focal question
   both before and after approval of a late proposal. Even though
   the paired answer had to change, it changed only four times.
2. **Test the write and the read separately.** Qwen accepted 47 of
   137 invalid writes and missed one of 163 approvals. A fitted
   frequency rule made neither mistake on this vocabulary. Providing
   all current approved records still gave the model only 34 of 88
   known answers, plus 10 of 12 unknowns. Those figures are from a
   descriptive split after scoring. They motivate a test of how a
   model uses visible information.
3. **Do not adopt this hybrid.** It changed two things at once. It
   limited the state to three ranked keys and brought back the last
   three events. On the 25 reference logs the difference against all
   current records was +3 points, with a family bootstrap interval of
   −10 to +15. The screen required at least five, along with limits on
   false assertions and elapsed cost on every panel. Adding recent
   context without the cap got 48 of 100 on Qwen versus 47 with the
   cap. That alternative was only tested on Qwen.
4. **Keep changed and unchanged items separate.** On actual Git paths,
   Gemma 4 12B preserved all 18 before/after distinctions but got four
   unchanged paths wrong after applying the patch. Qwen3 4B got both
   sides right on seven changed paths. Use the exact trees while you
   can. The models were shown the patch, with no repository tools.
5. **Price the rejected answer.** Spending a second full read on high
   entropy logs lost two correct answers against stopping and took longer
   than asking the full question once. On the common 20 logs, asking
   Gemma 12B for its opinion and then escalating on disagreement invoked
   a full read on 19. It achieved 40 of 80 for 224.5 s. Going straight
   to full Gemma achieved 39 for 114.0 s. These are replays excluding
   model swaps. No router here receives the answer key.
6. **Keep a local rule executable.** The recovered mapping gave 100
   correct answers by direct application. Describing it to Qwen gave
   29, against 27 with no prior evidence. Storage and application can
   be tested independently.

7. **Specify when the question becomes available.** With a 1,024-token
   prefix, the rolling and pinned caches used 72 MiB each. The pinned
   strategy scored 40 of 80 versus 14. It used the known query names.
   Both had already seen a full prefill. On the same panel ordinary KV
   got 32, eight-bit 19, four-bit 22 and mixed 30. The precision order
   fails to predict the score. Memory formats, attention kernels and
   whether new writes are compressed change together. No saving in
   service time or superiority on future requests follows.
8. **Price the signal and try the destination first.** On single
   questions the five largest final-block movements picked five
   successful switches to a structured read, against two for a
   random five. This is an offline ranking on 25 logs. Using just
   the structured read got 18 right for 21.6 seconds. The movement
   policy got 13 right for 82.0 seconds. An experiment on an unseen
   stream would need a frozen threshold and a cheaper way to acquire
   the signal.

The panels use existing four-bit checkpoints and controlled, forced
choices. They supply local diagnostics. They do not replicate a proposed
biological model, test a new transformer architecture, or establish
improvements on natural conversations. The small Git exercise provides
a second input type. More informative next tests would change the event
grammar, hide future keys at eviction and evaluate on genuinely new
questions with independently justified answers.

## Try a handoff before opening the results

In this directory, with Python 3.11 or newer, no packages or model needed.

```sh
python3 -BS play.py show practice
python3 -BS play.py export practice > questions.jsonl
```

For each question, save one JSON line with its `id` and a four-letter
`answer` such as `"ACEA"`. Each letter answers the corresponding key.
Use E only for a key with no approved value. Order of lines is immaterial.
The export for `git` uses Y and N. Try moving the final rejection in the
first practice log to a different key. Would your rule change its answer?

```sh
python3 -BS play.py grade practice < answers.jsonl
```

The scorer rejects missing, duplicated, out-of-panel and malformed rows.
IDs bind the question and route. You can export `full`, `structured`,
`lexical` or `hybrid` for the matched 25 cases, `long` for all 250
full histories, and `git` for 18 prompts from the nine migrations.
Here is a deliberately weak baseline to replace with your own solution.

```sh
python3 -BS play.py export full | python3 -BS -c '
import sys, json
for line in sys.stdin:
    print(json.dumps(dict(id=json.loads(line)["id"], answer="EEEE")))
' | python3 -BS play.py grade full
```

For a tougher challenge, predict which of the four questions would change
after **one** record changes. Score both histories. A rule that always
keeps the old answer can look good on the unchanged slots. The generator
and answers are public. Use new hidden tasks to evaluate a new system.

## Verify the evidence without a model

```sh
python3 -BS evidence.py
python3 -BS -m unittest test_evidence
python3 -BS tables.py | diff -u results.md -
# With full repository history, also check both Git trees and the filler source
python3 -BS evidence.py --trees
```

[The archive](observations.json.gz) is compressed JSON, bound to a
[checksum](observations.sha256). It holds prompts by digest and generator
key, selected row indices, logits for every permitted choice, the
resulting letters, version and timing records, development rules and
cache measurements. It contains no weights, KV tensors or private logs.
The portable checks rebuild ordinary prompts, check checkpoint manifests
and code identities, follow the conditional calls, recount every choice
and compare a reverse scan with a forward interpreter. Verify token IDs
or numerical inference with the pinned runtime. The stored hashes alone
cannot prove that a model executed.

### Read a row

```sh
python3 -BS - <<'PY'
from bench import case, request
from evidence import read, verify, grade
data = read()
rows = verify(data)["q4"]
c = case(0, 1, "base")
for arm in ["structured", "hybrid"]:
    print(request(c, arm, data["gate"])[0])
    row = rows[0, 1, "base", arm]
    print("selected", row["selected"], "predicted", row["out"], "expected", grade(c))
PY
```

The generated panel contains five templates for work settings, five new
families per setting and ten closely related variants per family. All
use a common event grammar and shuffled labels. The 50 development logs
and 250 test logs share vocabulary and structure. The five demonstration
logs use other entities within the same domains and value menus. The
Git check uses actual paths, a supplied initial membership list and a
short patch from each commit. It asks about path membership, a much
narrower task than repository maintenance.

### What each comparison changes

* **E1 and E5.** The planted key starts with a valid value, receives a
  correction and ends with a rejected proposal. `other` moves the
  rejection to a distractor, `similar` to a name with a suffix,
  `same` changes its proposed value and `pending` changes its status.
  `repeat` replaces two rejected distractors with two more copies.
  `near` swaps the correction with a later distractor. `reverse`
  changes the field order. Only `accept` (the final write succeeds)
  and `refuse` (the correction fails) should change the answer.
* **E2 and E4.** Each input has twelve events. Recent and lexical take
  four. Concept takes the latest mention per requested name. Semantic
  retrieves four by pooled Qwen similarity. Structured takes the latest
  approval per requested key, learned substitutes a fitted text filter,
  and writer asks Qwen for twelve yes/no decisions first. Ranked selects
  three current entries using learned relevance. Hybrid adds the last
  three events to those three. Augmented adds them to the uncapped
  structured set. All restore log order and remove duplicate row IDs.
  Typed methods have direct access to keys and status. No charge here
  models extracting them from natural language or verifying authority.
* **E3.** Read the [cache specification](cache_protocol.md). A common
  prefix makes comparisons cheap. Every internal policy still needs
  that full prefill. Pinning can use the query. External reconstruction
  can distinguish archive from log by source. Both have stronger
  information than an indiscriminate window.
* **E6 and E8.** [Decision rules](decisions.md) were fixed using
  development examples. Each call scores one letter at a time with the
  earlier choices and commas in context. A mistaken choice can change
  later logits. The [separate follow-up](followup.md) changes the output
  burden, examines disagreement and tests a different retrieval method.
  Final-block movement is measured in the transformer, distinct from the
  damped iterative state in [study II](../memory_transfer/README.md).
* **E7.** Build a local rule by requiring consistency of all twelve
  audited examples in a setting. Store it persistently. Cold Qwen reads
  recoded logs with no prior, the whole transcript, three examples
  retrieved by word overlap, the rule, or a wrong mapping obtained by
  rotating the decisions assigned to codes. No gradient update. A
  separate interpreter executes the mapping directly.

### Repeat hardware measurements

Use an isolated checkout and an empty `build/memory_fieldwork` under
the root. The recorded machine was a 16 GiB M1 with Python 3.12.5, MLX
0.31.2, mlx-lm 0.32.2, transformers 5.17.0 and tokenizers 0.23.2.
Use existing MLX Community snapshots at their standard Hugging Face cache
locations. [The runner](engine.py) checks local file digests against
the earlier [compression records](../compression/raw) and fails closed
on missing files. The weight precision for every checkpoint is four bits.
Run one process at a time, with the environment already provisioned.

```sh
set -e
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
python3 test_cache.py
python3 check_prefix.py --dry
for phase in dev q4 cold e2 e4 g12
do
    python3 run.py "$phase"
done
python3 kv.py
python3 followup.py
python3 -BS -c 'from evidence import collect,verify; verify(collect())'
python3 -BS -c 'from evidence import collect; from tables import report; report(collect())'
```

These commands never replace the published observations. Use
`python3 check_prefix.py` to verify all 24 published input and pin counts
with the tokenizer. Keep the pinned
version of `products/evidence_passages.json` for the long prompts.
Timing, numerical ties and low-precision decisions may vary across runs.
Each warmup follows weight verification. Data generation, model swapping,
disk reads outside the stated boundaries and test instrumentation are
outside the simulated service bill. Model timings are single passes.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
