# Learning investigations · three milestones

**Completed locally on 20 December 2026.** Base revision `d5890fd5e`. This is a bounded
course and book work order under the existing maintenance roadmap. It
does not authorize publication, a human study or a change of support.

**Question.** Which observations would distinguish learning a skill from
following a shortcut, inheriting a solution or changing the score?
Give readers a prediction to make, a competing explanation and a check
that distinguishes the two. Keep 89 technical chapters, 56 main entries,
26 Reader units and the v1 course archive. Preserve the original experiments.
Use local CPU arithmetic, existing code and small saved outputs. Keep new lab
data below 100 KB. No downloads of weights, containers or participant data.

## M1 · Understanding and debugging learning

1. Extend attention replay with a backward check. Compare the full prompt,
   connected cache and deliberately detached cache on the first training
   example, first ticket, float64, target seed 41. Recheck gradients as
   well as logits. Explain why the inference case differs.
2. Give readers a faulty batch. Check shifted targets, uniform logits,
   a content-free baseline, clean row isolation and deliberate mixing.
   Print decoded inputs and identify the first discriminating test.
3. Visualize a fixed panel through learning. Start with the course model
   and its seed 13 pretraining. Keep the supervised recipe, row draws
   and optimizer. Observe all 27 validation requests after 0, 1, 5, 25,
   50 and 100 supervised updates. Save the emitted token and probability
   of the correct ticket. Show validity, correctness, gains, losses and
   retained passes. No checkpoint selection or test evaluation.

Exit after matching the original supervised endpoint, replaying the
supplement, checking fault sensitivity and providing a static reading path.
The cache contrast was explored before this order. The panel is new.

## M2 · Testing genuine skill acquisition

4. Recount the previously observed destination and itinerary ceilings for
   all 135 training rows. Compare ordered walking with one output per
   start and unordered moves. Extend the lesson to temporal perception.
5. Build an exact two-decision environment. Pay 0.1 to inspect or skip,
   then choose a platform at a discount of 0.9. Enumerate balanced states
   and reliable, useless and reversed signals. Compare following, ignoring
   and inverting the signal. Check delayed credit and the break-even point.
6. Let a score choose a station-sign crop. Compare the untouched sign, a
   proxy maximizer and a choice constrained by independent digit evidence.
   Test missing digits and a stale sign.

Exit after exhaustive checks on the finite examples and a reader exercise
for each. Keep information limits distinct from actual learner performance.

## M3 · Comparing intelligence and attributing progress

7. Create a clearly invented paired human/model review exercise with time
   limits, practice and assistance. Count timeouts, unique and shared errors,
   corrections and regressions. Provide a reusable study design. No people
   will be tested and no population comparison will be asserted.
8. Audit the historical reconstruction in Karpathy’s LeCun retrospective.
   Distinguish approximations and bundled changes. Run a separate railway
   factorial. Freeze data (first 45 after a seed-independent shuffle with
   Python Random(19), or all 135 in that order), activation (tanh or ReLU),
   optimizer recipe (SGD 0.1 or AdamW 0.003, both zero decay), and budget
   (25 or 100 updates). Use the existing five-input model, fresh supervised
   starts at 13, 37, 73, batch 45 with replacement, one CPU thread, same
   per-seed initial weights and uniform draws across arms. Score exact
   tickets on all 27 validation requests. Keep every cell and paired seed,
   including reversals. Count training rows and fixed inference dimensions.
   No claim of reconstructing a historical score, equal wall time, optimal
   tuning or independent generalization.

Exit after a paired recount and explicit limits on attribution. The factorial
is a new teaching exercise. No changes to this design after observing outcomes
without recording them.

## Delivery and verification

- Keep the teaching sources at point of use. Attribute blog examples and
  link primary historical reports. Each new case should lead to an existing
  lesson or a decision in the Reader.
- Provide offline checks on saved numbers and optional fresh PyTorch runs.
  Test altered records and publication downloads. Keep weights in memory.
- Run the short courses, source, scaffold, proof, reader, evidence, graph,
  clean local HTML, link and browser checks. Remove the temporary site.
  Record outcomes and open questions here. No push or release.

## Execution record

The design was committed in `d30f9dc2f` before the new observations. M1, M2 and M3 were completed in that order.

### M1 verified

Seed 13 matched the saved parent and supervised weight digests. At steps
50 and 100 three tickets were right each time, with only one shared.
The viewer carries all 162 observations. The connected prefix retained
the early position gradient (0.06460), the detached one lost it and the
planted row swap changed the cross-row gradient norm from 0 to 0.228.
The original training baseline and course archive remain unchanged.
Fresh CPU replay, offline checks, the two viewer and mutation tests and
source course validation passed. No inference about performance between
checkpoints or on a new population follows.

### M2 verified

The order-blind training ceiling is 135 destinations and 64 full paths.
Each single position in the six light sequences is balanced. The platform
exercise checked all eight outcomes at each of five reliabilities, including
the endpoints. Finite differences reproduced the change in gradient sign.
Ten windows on each of four signs reproduced the loss of the digit and the
two reasons to abstain. Short-course source validation passed. These are
finite examples and provide no evidence of an actual learner using a shortcut.

### M3 verified

The eight-case exercise is invented. Every input, timeout and paired
change can be recounted. The historical comparison distinguishes stand-in
digits, missing design information, optimizer defaults and training time.

The railway experiment used Python 3.12.5, PyTorch 2.8.0 and NumPy 2.4.2
on macOS CPU. All 48 observations (24 starts and two budgets) retained
all 27 emitted token IDs each. Increasing the pool won 1, tied 6 and lost
17 times. Increasing steps won 6, tied 12 and lost 6. These are dependent
descriptions with weak learners on a single split. Pool size also changed
practice per example. Vary subsets and match exposures before generalizing.

A fresh extraction of the unmodified v1 ZIP plus the two supplement files
passed offline and fitted replay. Five supplement tests check the static
tables, interactive data, finite examples, paired counts and corruptions.
All 26 Reader units are in range. No human participants, historical model
replication, support promotion or external publication are implied.

### Final local verification

The clean render at `29074b5c1` includes the viewer width fix and a
regression test that rejected the original wrapped label. All 152 PR
checks passed. The rendered course suite passed 53 tests. The full
browser sweep covered 182 technical and 52 Reader page and viewport
pairs plus six controls. The focused check compared all 162 displayed
choices and probabilities with the saved data at two widths and opened
the worked answer without JavaScript. The links from Units 10, 20 and
22 and both downloadable files passed. Both local channels matched.

The link check covered 118,338 links across 728 pages. The graph had
zero unresolved references. The 133-job Lean build and the source,
schema and publication checks passed. The book structure and course
v1 ZIP are unchanged. The two new download files total 38,025 bytes.
Both temporary render checkouts were removed. The closing entry is
documentation only.

For a local replay from the repository root run
`python3 -ISB experiments/course_lab/learning.py`. Add the tensor
runtime for `python3 -B experiments/course_lab/learning.py --fresh`.
The [course guide](../training/guide.qmd#learning-supplement) explains
the path for readers without a checkout.
