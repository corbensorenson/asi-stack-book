# Bounded memory II · when should a write survive?

Opened 24 December 2026 against af2fb13eb. Preserve the
[first study](geometric_memory_work_order.md) and its failed primary
contrast. Work locally on the existing M1. No downloaded data, models,
services, container, publication or support changes. Cap study scratch at
128 MiB, tracked additions at 5 MiB and leave 15 GiB free. Keep temporary
HTML separate. Remove temporary weights, binaries and renders after checks.

| Step | Question and deliverable | Completion check |
|---|---|---|
| M1 | Can a shortcut solve the task? Vary order, repeated values, edit location, distracting writes and delay. | Paired inputs, raw-layout and recency controls, independent exact solver. |
| M2 | Which hybrid failures are fixable? Compare isolated branches, fixed fusion and a learned mixer. | Paired lost and recovered cases, interventions on the same trained model and an incremental decoder. |
| M3 | Can the system learn which writes to admit? | Constant, learned, all-write and privileged gates, inference interventions and retention by age. |
| M4 | Does physical damping help? Implement the classical LLG vector field, a nonlinear state-dependent field, fixed-point penalty and controls. | Check tangency, sign, integrator accuracy, perturbation, step and length extrapolation, and cost. |
| M5 | Does movement tell us when to think longer? | Execute conditional steps online, compare fixed, random, entropy and margin policies, charge extra work and measure losses. |
| M6 | What does packed arithmetic buy on real silicon? | Execute float, int8 and packed int4 projections, check scores, bytes, footprint, throughput and process energy. |
| M7 | Do the contrasts survive more capacity and matched work? | Larger paired repeats, resource accounting, decision, compact replay, existing book lessons, local rendering and validation. |

Freeze the [design](../experiments/memory_transfer/protocol.md) before
scoring. Each recommendation can succeed as an investigation even when
the candidate fails. Reserve a new panel for any subsequent tuning.

## Local execution record · 24 December 2026

The [prospective design](../experiments/memory_transfer/protocol.md)
was frozen in `1cd476cfe`, followed by the training implementation in
`95a7cfb16`. The [laboratory guide](../experiments/memory_transfer/README.md)
explains how to reproduce the [measured tables](../experiments/memory_transfer/results.md).
The question for this screen was whether to recommend another hybrid trial.
**The primary comparison failed at both widths.** The prior study and
the chapter's support state are unchanged.

| Step | Finding and decision |
|---|---|
| M1 | All 2,048 histories agreed with a separate 16-byte solver on both questions. The latest matching key without approval got 282 individual long answers right and zero complete pairs. Keep the exact solver. |
| M2 | The learned blend gained 0.625 and 1.289 percentage points over separate matrix models. Removing local evidence with weights fixed gained two pairs and lost none at each width. Serving the branch remains unjustified. |
| M3 | **24 December correction.** Full-strength binary approval was a weak rival. At matched learned strength exact rejection won at both widths on the original panel and beat full strength again on fresh histories. Learned admission passed against all-write. Bit-blind controls necessarily fail the pair test. On the shared lossy matrix the binary gate did better for older edits followed by another rejected proposal to that key. This last split is exploratory. |
| M4 | **24 December qualification.** These heads read a lossy store. With the new confidence writer no trained head cleared the threshold against direct reading. Full LLG gained one direct pair over damping alone at each width. At width 384 the perturbed states moved farther apart on the median run. Fixed norms and a residual penalty did not ensure contraction. |
| M5 | At width 384 the online LLG movement rule repaired 104 decisions and spoiled 157. Three steps beat all tested continuation policies for this head. |
| M6 | At width 384 the vector head ran fastest at eight bits. The smaller four-bit payload ran slower. Three zero process-energy deltas remain visible in the aggregate accounting. No full-service efficiency claim follows. |
| M7 | Five shared seeds, two widths and 105 trained models plus one repeat. Draws, operation signatures and profiled work matched within each width. Repeating fusion seed 47 at width 96 reproduced its weights and long decisions. |

### Where to teach it

* [Paired writes and branch removal](../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#write-admission)
  asks which information a reader would need and when to keep the table.
* [Movement and conditional execution](../inference/adaptive-inference.qmd#motion-test)
  asks what an extra three steps actually bought.
* [Precision and changed decisions](../inference/precision-and-quantization.qmd#packed-head)
  prices two payload limits and distinguishes unchanged accuracy from
  unchanged behavior.

### Verification

The [preserved records](../experiments/memory_transfer/study.json.gz)
in `fde35dbe5` occupy 820,112 bytes. Each of the 105 saved model
digests and the complete raw record set matched before cleanup. Study
scratch used about 40 MiB. The portable recount was identical after
removing the weights and binaries. No models or datasets were downloaded.

Four numerical tests, nine portable checks, four lesson tests and three
first-study regressions passed. Run
`python3 -BS -m unittest discover -s tests -p test_memory_transfer.py`
from the repository root to check the lesson tables and negative controls.
All 28 selected source and publication checks and 133 Lean jobs passed.

Quarto rendered the technical book, Reader and 68 manuscripts from
`713b43699`. The subsequent changes add the replay guide, reductions,
tests and this record. All three new tables and their round-trip links
passed offline at 375 and 1,280 pixels. The course checks covered 13
routes, 11 interactive experiments at two widths and 13 script-free
pages. The strict browser sweep passed 182 technical and 52 Reader
page/viewport combinations plus six controls.

Assembly supplied the architecture download that Quarto alone warned
about. Its bytes matched the source. The version index and local mirror
passed revalidation after a metadata change during staging. The
assembled copy passed 121,320 internal link checks across 732 HTML files
including the mirror. Product projections, public status and the graph
passed with zero unresolved graph references. The temporary render
copies were removed. This was local verification only.
