# Learning and Training · work order

**Completed locally December 18, 2026.** This is the delivery record
under the [book roadmap](post_v2_3_maintenance_transfer_and_publication_roadmap.md).
The original 114 recommendations and the separate research decisions retain
their own denominators. Completing this course grants no research or release credit.

## The question readers should be able to answer

A model gets a better reward after an update. Did it learn the task, imitate
an answer format, exploit the grader, or forget an earlier skill? Give the
reader the tools to distinguish those explanations, starting with the
probability of a single token. Use one small, inspectable language model
throughout. Keep its mistakes, and show the cheaper non-learning solution.

A first-time reader should be able to calculate an update, predict what will
change and explain the result without running code. A practitioner should be
able to reproduce it offline and debug a deliberate failure. A researcher
should be able to challenge the design, identify what the comparison can
establish and change one factor without losing the baseline.

## Delivery and sequence

Deliver eight linked course chapters with stable descriptive anchors. Give
the Reader a short path through the examples and the reference the derivations,
method comparisons, source locators and experiments. Reuse the current owners
of training, feedback, data and generalization. Preserve the historical
editions. Enter from the book start, Reader and relevant reference chapters.
Maintain a chapter map, prerequisite guide, notation, time and compute guidance,
and a compact guide to choosing a method. Every link must work in rendered HTML.

| ID | Chapter and required scope | What a reader must be able to do |
|---|---|---|
| T01 | How neural networks learn. Inputs, embeddings, forward pass, logits, softmax, cross-entropy, chain rule, automatic differentiation, gradient descent, initialization, normalization and regularization. | Compute a prediction and its loss, differentiate a weight by hand, compare with a finite difference and autodiff, take one step and diagnose a wrong sign. Explain why one correct step need not improve validation. |
| T02 | Pretraining foundation models. Corpus rights and provenance, filtering, quality, deduplication and contamination, splits, tokenizer design, packing, boundaries, attention masks, next-token prediction, masked and contrastive objectives, mixtures, curricula, scaling, compute allocation and continued pretraining. | Turn raw examples into shifted inputs and targets. Catch leakage, count real loss tokens, compare a cheap baseline and a pretrained checkpoint, and explain why perplexities across tokenizers can mislead. |
| T03 | Training recipes and optimization. SGD, momentum, AdamW and structural alternatives, learning rate, warmup, decay, clipping, batch size and accumulation, precision and loss scaling, initialization, checkpoint resume, data, tensor, pipeline and expert parallelism, memory and communication. | Budget a run, reconcile global batch and token counts, compare equivalent updates, recover a divergent run and isolate an unstable setting. Distinguish measured CPU work from an illustrative distributed budget. |
| T04 | Supervised fine-tuning and instruction learning. Demonstrations, synthetic data, templates and masks, full updates, LoRA, quantized adapters, multi-task balance and retention. | Trace which tokens get supervision, test a broken mask, count trainable parameters, compare adapter and full updates from a common checkpoint and distinguish formatting from correctness. |
| T05 | Preference learning and alignment. Pair collection, annotator ambiguity and disagreement, human and AI feedback, reward models, KL, DPO, IPO, KTO, ORPO and related choices, reference drift, proxy gaming and overoptimization. | Derive a pair probability and a DPO update, audit length bias and conflicting labels, train on pairs and compare independent correctness and retention to the same SFT parent. |
| T06 | Reinforcement learning and reasoning. Returns, exploration and entropy, credit assignment, baselines, REINFORCE, actor–critic, PPO, GRPO, verifiable rewards, process versus outcome feedback, reasoning budgets and tool use. | Calculate advantages, check a clipped ratio and a zero-variance group, run a sampled policy update, attack a toy verifier and separate success per sample from success with more attempts. |
| T07 | Alternative learning paradigms. Distillation and self-distillation, evolutionary optimization, local and Hebbian rules, predictive coding, energy-based learning, meta-learning, self-play, curricula, online and test-time learning. | Compare what carries the teaching signal, what changes and how much it costs. Work through a non-backprop update, compare to a competent ordinary rule and measure retention after a new task. |
| T08 | Experimental training science. Design, curves, ablations, accounting, contamination and memorization, diagnosis, evaluation, uncertainty, reproducibility and negative results. | Predeclare a comparison, inspect individual seeds and denominators, diagnose a misleading improvement, rerun from a clean directory, write a defensible result and propose a falsifying follow-up. |

**Teaching standard for every chapter.** Open with a decision. Show the
mechanism visually with a text equivalent, a worked numerical example with
units, an executable observation or experiment, a failure and its repair,
and a realistic limit. Define symbols at first use. Include a prediction,
a calculation and a transfer exercise with separate worked solutions. Give
researchers a primary source with a precise locator, an assumption to question
and an extension with a baseline, metric and stopping rule. Keep general
principles, sourced empirical findings, local measurements and conjectures
distinct. Avoid claiming expertise or transfer from completion counts.

## Continuous lab

Use a small language of journeys on a ring of numbered stops. The model sees
text and predicts tokens. An independent arithmetic rule knows the destination.
This lets the reader distinguish a fluent sentence, a valid answer and a
correct journey. A lookup or exact solver is a serious competitor. The setting
makes no claim about general reasoning, natural-language scale or human values.

1. **Freeze the task before measuring.** Record the grammar, split by journey
   before rendering variants, normalization, vocabulary, objectives, seeds,
   budget, primary and retention metrics, exclusions and failure criteria.
   Reserve novel combinations. Keep test answers out of training and selection.
2. **Carry one lineage.** Original text → tokenizer → random model → causal
   pretraining → instruction tuning → preference optimization → sampled RL
   → evaluation → continual update. Save lightweight identities and predictions.
   Branch at common parents for controls. Mark which stage changes weights,
   data, sampling or scoring. Use equal opportunities and report unequal costs.
3. **Make failure visible.** Include a majority or count baseline, exact solver,
   untouched checkpoint, matched alternative, controlled ablations, seed-level
   results, loss curves, task accuracy, format, reward and retained skills.
   Keep failed runs. Check leakage, masking, numerical errors, restart state,
   zero reward variance, proxy exploitation and forgetting. Do not require gains.
4. **Support two entry points.** A quick audit should need no data, network
   or accelerator. Supply an offline CPU training command with exact tested
   dependencies, seed settings, time, memory, storage, cleanup and a clear
   explanation of differences on other machines. Include Apple Silicon CPU
   guidance and optional scale-up advice. Avoid model downloads, cloud services,
   containers and large retained checkpoints.
5. **Leave a reproducible record.** Keep the specification, source, tiny results,
   inputs or generator, tests and replay instructions in versioned project
   files. Use disposable directories for checkpoints and renders. Validate
   once more from clean inputs, compare results and record any discrepancies.
   Make optional extensions clearly separate from the measured path.

## Acceptance ledger

Start at the [course guide](../training/guide.qmd). Each chapter includes
a diagram with a text equivalent, three exercises with worked solutions,
a primary reading with a passage locator and a proposed follow-up study.
The 24 exercises are teaching material. Their solutions and the local
runs make no claim about transfer to a new reader or task.

| Item | State | Evidence |
|---|---|---|
| T01 | Verified locally | [How neural networks learn](../training/how-neural-networks-learn.qmd#pencil-step). Hand differentiation, finite difference and autodiff give a slope of −0.5. The sign control raises loss to 0.7444. |
| T02 | Verified locally | [Pretraining](../training/pretraining-foundation-models.qmd#loss-by-position). Rebuild the shifted rows and compare [six positions](../experiments/training_journeys/positions.json). The grammar baseline beat all three mean losses. |
| T03 | Verified locally | [Optimization and recovery](../training/training-recipes-and-optimization.qmd#optimizer-memory). Check unequal microbatches, instability, clipping and a restart with missing optimizer state. Distributed memory and traffic are worked estimates. |
| T04 | Verified locally | [Instruction tuning](../training/instruction-tuning-and-adapters.qmd#answer-mask). Broken response masks fail the check. The full and rank-four branches share training draws. Score ticket format, exact destination and retained skill separately. |
| T05 | Verified locally | [Pair preferences](../training/preference-learning-and-alignment.qmd#dpo-step). Two distinct policies give the same pair loss. Continued imitation beat the tested preference update on exact tickets by 4, 5 and 10 cases. |
| T06 | Verified locally | [Reinforcement learning](../training/reinforcement-learning-and-reasoning.qmd#sampled-tickets). Check clipped objectives, a constant reward group and a format-only verifier. The sampled branch has no equal-step sibling from the same parent. |
| T07 | Verified locally | [Alternative learning rules](../training/alternative-learning-rules.qmd#mirrored-queries). The mirrored and analytic updates both reach 1.4. Replay preserved more old tickets in all seeds but lost four new-task answers in seed 73. |
| T08 | Verified locally | [Experimental training science](../training/experimental-training-science.qmd#six-passengers). Recover six changes behind a tie, interpret three sparse loss traces and separate variation across runs from variation across tasks. |
| L01 | Verified locally | [Design](../experiments/training_journeys/protocol.json), [generator](../experiments/training_journeys/journeys.py), [trainer](../experiments/training_journeys/train.py) and [all branches](../experiments/training_journeys/results.json). All 14 [lab tests](../experiments/training_journeys/test_lab.py) passed, including 10 with only the standard library. |
| L02 | Verified locally | [Replay and costs](../experiments/training_journeys/README.md#reproduce-the-experiment), [audit](../experiments/training_journeys/verify.py) and [follow-up](../experiments/training_journeys/positions.py). The final isolated run matched every deterministic field and the position replay matched all three pretrained identities. |
| E01 | Verified locally | All 19 primary readings were checked at the cited passages and matched to [inventory records](../sources/source_inventory.json). [Scalar controls](../experiments/training_journeys/steps.py), lab tests and [course checks](../tests/test_training_course.py) cover the worked examples, seed tables, trace values and individual predictions. |
| E02 | Verified locally | The landing page, Reader units 20 and 21 and two technical chapters link into the course. All nine pages were indexed. Browser checks covered 320, 390 and 1,280 pixels, eight diagrams, 236 math expressions, answer disclosures, search, return routes and ten byte-matched lab files. |
| E03 | Verified locally | Book, lab, Reader, source, roadmap and browser checks passed. The change review and local validation scope are recorded below. |

### Reproduction and scope · December 18, 2026

Run the [course guide's four quick checks](../training/guide.qmd#journey-lab)
first. Then use the [clean replay](../training/experimental-training-science.qmd#reproduction)
with the tested dependencies in the lab guide. With only the generator,
protocol and trainer copied into a fresh folder, a fresh home directory
and the same installed environment, the final training loop took 2.89 s.
Peak process memory was 276,889,600 bytes. The original recorded 2.42 s
and 277,348,352 bytes. Timings and memory vary. The comparison excludes
those fields. Replay on a second machine remains untested.

The measured model is a five-token neural language model with 6,966
parameters. It asks a small enough question that every answer can be
checked directly. The exact rule solves all 27 cases. Its success is a
reason to use arithmetic for routing. Keep the model for studying how
different updates change errors. Do not use these runs to rank methods
for general-purpose systems. The position analysis, paired cases and
illustrative error costs came after the initial measurements.

To check future edits, run the following from the project root, setting
`TRAINING_SITE` to a disposable reference render with the Reader installed.

```sh
python3 -B tests/test_training_course.py
python3 -B scripts/build_human_reader_public_site.py --site "$TRAINING_SITE" --check
```

Without `TRAINING_SITE` the first command skips the rendered-route check.
The navigation test follows local links and fragments. For direct browser
inspection, start at the book home, take the pencil exercise, return to
the lab and enter both Reader units. From the research route, follow the
paired results to the preference margin and sampled policy comparison.
Search for “Pretraining foundation models” and open the course result.
Check the diagrams at full size and fitted to the phone. Open the text
alternatives and worked answers.

### Integration review

The 89 technical owners and their 344 proof targets retain their
identities. The training course has its own [manifest entry](../book_structure.json)
and generated navigation. Moving the reference links out of a
mode-specific section made them available in both views. Splitting
long equations fixed page overflow. Wide diagrams now start on the
first node, with keyboard scrolling, an overview and a text reading.

The main reference render covered 114 pages and the Reader covered
29. The full browser check exercised 182 technical and 52 Reader
page and viewport combinations. The course added 27 checks across
its nine pages. All four course tests passed with the Reader installed.
The rehearsal and installation suites passed 15, 18 and 19 tests for
the book, Reader and product directories respectively.

Scaffold, proof manifest, book, chapter visuals, schema, fixture,
release profile, Reader, outline, publication source, source evidence,
roadmap and validation registry checks passed. The source-note check
identified eight existing Circle Math notes without their inventory
IDs. Matching titles and filenames supplied the IDs. The manuscripts
and provenance were unchanged. All 672 notes passed. The Lean build
completed 133 jobs. Its scope excludes the new numerical results.

The isolated book render warned about existing links into separate
paper pages, project documents and a development report outside that
preview. The course links, including Reader and reference destinations,
were checked in the combined local preview. There was no public release.
Retain the source, small JSON records and tests. Discard preview sites,
duplicate results and build logs after review. Recheck the course on
changes to its data, trainer, navigation or published file list.

## Delivery checks

Start with the task contract and T01–T02. Use the resulting training trace
for T03–T06. Then complete the alternatives, retention and experimental
critique in T07–T08. Finish with an end-to-end editorial and reproduction
pass. Test a reader route from the landing page and a researcher route
starting from a disputed result. Verify the math against the actual code.

Follow the [living workflow](living_update_workflow.md), chapter source queues,
source inventory and admission rules. Keep existing valid chapter IDs, proof
scope and evidence states intact. A training section does not by itself
justify changing a research claim. Do not reopen sealed tasks, rewrite
author decisions, publish, push or add a dependency on remote infrastructure.
Maintain storage headroom and keep only small, useful evidence.
