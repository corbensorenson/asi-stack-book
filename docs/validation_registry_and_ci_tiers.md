# Validation Registry and CI Tiers

Updated December 14, 2026

`validation/registry.json` is the sole declarative inventory and execution plan
for repository validation. It currently contains 477 ordered units and 3,406
required artifacts.
Every unit names an execution tier, validation class, input/output contract,
claim scope, negative-control status, and prohibited inference. The shared
execution defaults and reviewed per-unit overrides also control prerequisite
checks, side effects, dependency order, custody mode and wall-time budgets.
Unreviewed side effects are explicit; they are not silently treated as read-only.

The structural gate now uses the same local schema validator as chapter
admission. It needs `jsonschema` and `referencing` from the [small profile](#try-one-historical-result).
Preflight checks these even for a single standard-library reader. Missing
either dependency blocks readers that depend on the base gate.

## Completed migration boundary

The registry owns required artifacts, unit commands, order, tiers, classes, and
contracts. `validate_book.py` is only the structural base gate: it loads its
required-file list from the registry and contains no child-validator command
inventory. `scripts/run_validation_registry.py` runs that base and then the
selected registry units in order. `scripts/build_validation_registry.py`
checks the authoritative JSON and normalizes formatting and unit order.
It rejects duplicate keys and checks the proposed registry against the
current files and contracts. Writing takes an exclusive lease, stages the
file beside the original and checks for later edits before replacement.
An unchanged registry keeps its timestamp. `scripts/validate_validation_registry.py` rejects any return of
the legacy list, dispatcher, child-suppression environment, or dual authority.

## Tiers

- `pr` runs the base structural gate plus 150 fast publication, status,
  product, contribution, outline, proof-manifest, schema, and registry checks.
- `deep` includes PR checks and 299 deeper fixture, proof/evidence,
  reader-preparation, replay, and artifact checks.
- `release` adds 28 format/application/release-candidate checks and is manual;
  it does not approve artifacts merely because the tier exists.

The workflows are separated accordingly:

- `.github/workflows/validate-pr.yml` handles pull requests and supplies
  the required validation job for each tested Pages build. The build
  consumes its checked revision before starting the publication job.
- `.github/workflows/deep-validation.yml` handles scheduled/manual deep checks;
- `.github/workflows/major-release-validation.yml` handles manual major-edition
  preparation; and
- `.github/workflows/build-pages-artifact.yml` validates, builds, renders, and
  uploads the tested bundle; `.github/workflows/publish.yml` consumes that
  successful-run artifact without rebuilding and then attests the public site.

The three registry jobs require full history and run the shared setup before
the tier command. Pages uses a separate publication profile. On the Linux
runner, add `--preflight --ci-runtime` to the tier command to check the
installed versions without starting a validator. The job itself supplies
`--ci-runtime` so the same check runs immediately before the gate. A missing
prerequisite reports the failing capability and exits before any unit starts.

This checks Python 3.11, the 40 locked wheels including CPU Torch, Node 22,
Quarto 1.9.38, the Lean and Lake versions visible from `lean/`, a full Git
checkout and access to the receipt revision. A package version check alone cannot establish that every
import or historical object is available. The Linux MLX
stubs support preflight imports only. On macOS use ordinary `--preflight`
for local capabilities. Keep hosted results separate from local checks.
See the [December 14 review](ci_supply_chain_pinning.md#december-14-local-review)
for the dependency decisions that supersede earlier expiry observations.

For a check that needs a particular commit, `git:<full SHA>` requires that
object locally. A release check can require `git:v2.3.0@<full SHA>` to
verify the tag as well. The runner checks those requirements before the
selected command starts. Resolve missing history in the checkout. The
check never fetches objects or substitutes current files for missing ones.

## Class semantics

The five classes are publication gates, schema/structure checks, behavioral
fixtures, reader-artifact gates, and proof/evidence gates. Class contracts make
the default epistemic limit explicit. A behavioral fixture, for example, is
scoped to the named fixture or local replay and cannot imply deployment,
transfer, broad correctness, safety, or chapter-core promotion.

Class metadata does not prove every validator is semantically adequate. The
registry records `validator_owned` where a script declares expected-invalid,
mutation, or negative controls and `not_declared` otherwise. Future review must
upgrade generic inherited contracts to exact per-unit artifact inputs and
outputs where that precision changes a claim or release decision.

The first high-impact audit is recorded in
`validation/unit_contract_overrides.json`. It replaces inherited descriptions
for status/deployment integrity, supply-chain pins, release channels and
deterministic immutable-site archive preparation,
evidence-quality and reviewer records, decision/review packets, product and
contribution focus, executable product projections, licensing provenance, the governed vertical slice and trace invariants, proof
manifest synchronization, schemas, publication, and registry integrity with
exact input artifacts, output assertions, negative controls, scope, and
prohibited inference. These remain internal contract audits, not independent
semantic review.

## Commands

```bash
python3 scripts/build_validation_registry.py --check
python3 scripts/validate_validation_registry.py
python3 scripts/run_validation_registry.py --tier pr
python3 scripts/run_validation_registry.py --tier deep
python3 scripts/run_validation_registry.py --tier release
```

No tier proves ASI, model quality, safety, security, or chapter claims. No tier
promotes support state without an accepted evidence transition, and release
tier availability does not approve an edition artifact.

## Diagnostic execution and contributor entry points

The normal tier remains fail-fast. The runner saves a JSON result and a raw
log for every started unit, plus explicit `not_run` records for the remainder.
`--diagnostic` continues only reviewed read-only independent units. A failed
parent prevents its consumers from running; missing prerequisites, unreviewed
side effects and unresolved selections remain failures, never passes or
implicit skips. The initial execution-contract review covered nineteen named
units. Archive self-test execution became a twentieth reviewed contract: it
needs Python, Unix process groups and jsonschema, uses a 120-second budget,
has no network requirement, and creates only owned temporary diagnostics.
It is an ignored-output operation rather than a read-only diagnostic. Dynamic
status-envelope inputs remain a separate input-coverage limitation. The other
defaults remain unreviewed. The Living Book Lean compilation
is classified as an ignored-output operation and is excluded from read-only
diagnostics. This is a migration boundary, not a claim that all 477 capability
and effect contracts have been audited.

The October 10 continuation reviews eight more exact empty-argument variants,
bringing the current execution-contract count from 21 to 29. All use a
120-second process budget, Python/Unix process groups, no network and no source
or report writes. Their normal registered arguments are the boundary; in
particular, the proof-depth classifier's optional `--write` command is not
covered by this read-only review.

| Registered validator | Additional runtime | Custody mode and inspected behavior |
|---|---|---|
| Validator coverage | None | Current workflow/registry/allowlist and filename inventory; harness command strings are not executed. |
| Proof depth | None | Current Lean source text and existing report comparison; no compiler or proof execution. |
| Architecture red team | None | Current report structure and limitation phrases; no exploit or external review execution. |
| Release profiles | None | Current profile JSON and referenced-path existence; tool commands remain metadata strings. |
| Trust surface | None | Mixed current public surfaces and terminal disposition/transition records; no replay or publication. |
| Substrate neutrality | None | Current text/figure reads and one in-memory rejecting mutation; no source changes. |
| Evidence quality vectors | jsonschema | Mixed current policy/dispositions and terminal decision records; pure expected-value comparison and four in-memory mutations. Builder write paths and public-status Git/producer paths are not called. |
| Reviewer capacity | jsonschema | Current registry/schema and four in-memory mutations; no reviewer assignment, contact or measurement. |

The runner's selected deep-tier diagnostic actually starts and passes all eight
plus the base gate. Plan/preflight use the declared capabilities, and a Python
invocation without site-package loading rejects the missing jsonschema capability
before running the reviewer validator. The first harness mistakenly selected
the two deep-only units in PR; its correct out-of-tier refusal is retained and
excluded from the later passing selection. No unit was moved between tiers.

Execution review does not certify complete semantic input coverage. Five units
also receive explicit source/data/path scopes. Directory member inventories and
profile-referenced existence checks remain domain inputs; the runner does not
claim a byte-complete directory identity. The three existing exact input
contracts remain with their override owner. After the publication-process continuation, there are 447 unreviewed
execution defaults, so this migration and full tier/runtime qualification remain
open. The July action/installer reviews remain expired; selected diagnostics
cannot renew them or imply full CI/release readiness.

The later October 10 publication-source review brings the current total to
30 reviewed execution contracts. Its ordinary empty-argument command needs
Python, Unix process groups and Git, has a 360-second outer budget, and creates
only ignored diagnostics. The source gate now supervises Git at 30 seconds and
each paper/trust child at 120 seconds through the shared executor. Each invocation
owns a fresh `build/publication-source-*/` directory and retains stdout and stderr
separately under one combined retention cap: 4 MiB for Git and 1 MiB per child.
Excess output is drained. Complete NUL-delimited Git output is required; malformed
or truncated output fails even when Git exits zero. The default merged-log API
for other callers remains unchanged.

Before execution, the result records the child as running. An owner-lifetime
pipe ties the capture wrapper to the publication process; the existing independent
guardian stops the payload group and keeps its source lease until that group is
absent. Parent-only SIGTERM/SIGKILL and deadline controls pass on macOS, with
readiness, lease release and delayed-effect checks. Processes that escape their
owned group, simultaneous loss of wrapper and guardian, and physical power loss
remain outside this guarantee. CI uploads the fresh publication diagnostics with
its other retained reports. This repairs one audited pipeline; migration of other
subprocess callers and qualification of full tiers remain open.

The next continuation extracts that owner-lifetime mechanism into the existing
shared runtime and reuses it for publication, the compiled axiom builder,
ProofEnvelope and LivingBook. The source-root lease and command cwd are separate:
Lean executes from `lean/`, while its independent guardian retains the repository
lease. A linked, missing or outside cwd (including parent walking) refuses before
spawn. The payload does not inherit owner/control/lease descriptors. The original
bare `execute` API still provides bounded capture; caller death supervision is
provided by `execute_guarded`, not retroactively guaranteed for every caller.

Ordinary registry commands, chapter validation, render phases, local HTML checks and direct
`admission_guard.py --run` commands now use the same independent guardian.
A forced-stop test kills the runner after the validator signals readiness
and checks the validator exits before a delayed write. A hard stop can
still leave a workspace or partial logs for inspection.
On timeout the caller waits up to six more seconds for the guardian to
finish stopping the group. The rehearsal preserves its workspace if
shutdown remains unconfirmed. It refuses another run into the same path.

Run `python3 -B -m unittest tests.test_validation_runner.ExecutionTests`
to check child cleanup, retained logs and interpreter selection even when
another `python3` is first on the search path. The test also inspects the
base gate and every registered Python entry point. Direct subprocess
calls without their own timeout must run in a supervised disposable copy.
On December 15 that covered 14 calls in eight historical validators. Run
those through the registry. A direct invocation loses the outer timeout.
Three browser wrappers replace themselves with Node in the same process
group. The contributor command hands control to the registry using the
current interpreter. Neither path starts an extra waiting parent.

The axiom builder checks the Lean tree, including its cache, and its own
diagnostics against a 2 GiB working allowance with 4 GiB free in reserve.
It keeps failed runs under `build/proof_axiom_audit/run-*/`.
Library build, compiler-version
probe and elaborated query budgets are 1,800, 30 and 300 seconds. Wrong/truncated
compiler identity and malformed/truncated/unstable environment data are explicit
failed protocol outcomes even after a zero process exit. Exact ProofEnvelope and
LivingBook compilation each get 300 seconds and fresh ignored diagnostic directories.
Successful axiom checks and successful ProofEnvelope compilations remove their
own temporary logs. Failed ProofEnvelope compilations leave their results in
`build/proof-envelope-*/`. Previous runs stay intact. Both proof writers
recheck the inputs before replacement. The report writer refuses to replace
a valid report if any evidence check fails. Shared space checks live in
`validation_runtime.py`. A change confined to the browser rehearsal no
longer invalidates the compiled proof inventory.

The proof-depth and Reader continuity writers validate before replacing
their reports. They reuse the classification or Reader source from that
run and recheck input identities during installation. Inspect
`build/.proof-depth-incomplete/` or `build/.reader-continuity-incomplete/`
if a replacement was interrupted. A repeat with identical content leaves
the report in place.

The compiled proof audit and LivingBook units get 2,700 and 360 seconds respectively, allowing their
other stages; these are declared ceilings, not measured cold-build guarantees.
The proof audit uses only stdlib Python, and the corrected capability preflight
passes without site packages. LivingBook still needs jsonschema. All four CI
validation workflows retain these compiler diagnostics. Domain/model adequacy,
full cold builds, hosted tiers and dependency review renewal remain separate.

An earlier declared-source AST inventory scanned 950 Python scripts. 191 had
263 direct subprocess call sites, only 39 with explicit timeout keywords. This is
a syntactic review signal, not evidence that every other call needs a timeout or
that a keyword establishes adequate output, lifetime or environment control.
Dynamic wrappers and effects remain owner review work. In particular, an uncertain
guardian must retain its source lease until payload absence; a cleanup deadline
must not release custody while that payload remains. The 30/447 reviewed/default
execution counts and 20/114 scoped recommendation verification describe that checkpoint.

### What happens if an optional review tool hangs?

The ordinary checks for the saved Pages attestation, PDF page and viewer
reviews, and three key-figure reviews run offline. A pass describes the
saved records. It cannot attest to the current deployment or approve media.

Explicit capture paths use `scripts/review_capture.py` to supervise the
tool and its child processes. Tool deadlines range from 30 seconds for
text extraction to 300 seconds for an office conversion. A failed or
truncated capture cannot supply a review. Inspect `failure.json` and
the two logs under `build/review-tool-*/`. Each invocation shares 4 MiB
between its logs. Before starting another capture, the helper checks
that earlier diagnostics leave room in a 64 MiB allowance. Successful
logs are removed. Keep failed evidence until its owner has reviewed it.

Temporary work goes in `build/.review-capture` or `build/.office-review`.
Both use the local rehearsal space checks. A hard stop or uncertain
shutdown can leave a directory for inspection. The viewer also refuses to
clear a previous screenshot directory. Preserve any interrupted
`build/.viewer-review-incomplete` journal with its report and screenshots.
The dated Pages attestation cannot be overwritten by a different capture.

The saved figure and PDF page checks compare each Markdown report with
the text generated from its validated JSON. For the package, raster,
EPUB, PDF and DOCX figure checks,
`--write-doc` can restore a missing report from an intact record.
A differing file requires separate review. A new observation through
`--write-manifest` requires the original 44-chapter selection. The
separate PDF reading-flow command also checks that selection before
launching extraction. It writes its local report only with
`--write-manifest`. Inspect any `build/.reader-review-incomplete`
journal together with both destinations before retrying.

The shared format manifest also covers package contents, office export
and PDF layout, raster and reading flow. Each writer checks the observed
artifact hash and validates the whole proposed manifest before installing
changes. A different result requires a separate review. For the original
v1.0 PDF the manifest specifies 513 pages. An older standalone raster
command expected 511. The command now uses the manifest validator.

### Which checks can read the same checkout?

Use `--plan` before running a large diagnostic. Under `diagnostic_plan`,
`concurrent_readers` groups reviewed, offline, read-only checks with declared
inputs and available capabilities. Read each inner list as one possible
group after the base gate and previous prerequisites pass. Shared files are
fine when nobody changes them. Keep inputs fixed, use separate logs and keep
builders outside these groups. The runner still executes one command at a
time. A group says nothing about available memory or measured speedup.

Look in `excluded` before interpreting a small group. A missing tool, missing
input declaration or prerequisite outside the selection can leave a reader out.
An unreviewed effect, unknown historical mode or network requirement prevents
an offline diagnostic from starting that check. A required refusal fails the
run. The complete gate retains its existing order and failure rules.

As of December 15, all 477 commands declare inputs and have reviewed
execution contracts. The PR tier contains 150 commands, deep adds 299
and release adds 28. With prerequisites available, the release plan
groups 355 readers. The other 122 commands can write ignored outputs.
A plan describes requirements. It does not certify a successful run.
Verify the
current counts with `python3 scripts/run_validation_registry.py --tier release --plan`.
Count the **members** of each group in `diagnostic_plan.concurrent_readers`.

For 38 commands, `nested_validators` names the checks run inside the
parent process tree. Follow those links when diagnosing a missing file or
tool. The runner includes child inputs and prerequisites recursively.
A child that writes ignored output also keeps its parent out of the
concurrent reader group. A cycle or an ambiguous child fails validation.
The parent timeout covers the entire call, including its children.
For the migrated proof checks, old write flags now verify saved evidence
without replacing it. A mismatch needs review of the original inputs.

### Verify the saved release and cost records offline

Use a checkout with the original Git history and local release tag.

```sh
python3 -B scripts/validate_final_release_rights_routing.py
python3 -B scripts/build_resource_ci_cost_profile.py --check
python3 -B scripts/validate_resource_ci_cost_profile.py
python3 -B scripts/reconcile_p7_1c_reader_prose_claim_reviews.py
```

The release check compares the inventory with all 4,144 paths at v2.3.0
(`e2766116`). The cost check reads eight saved runs at `f27a6a8d`,
including three failures. To restore a missing record, use
`build_final_release_rights_routing.py --write` or
`build_resource_ci_cost_profile.py --write-result` from `scripts/`.
Both refuse changed bytes. Running the cost builder without flags requests
a live GitHub preview. It cannot replace the July record.

The last command reconstructs the August claim review in memory from
`068b080b` and `7380b4bb`. It compares all 53 reviews and the combined
record byte for byte. Later edits and current claim decisions stay separate.

### Replaying checks that rebuild evidence

Use the registry for five QCSA checks, five P5 checks and the frozen
post-v2.1 setup preflight. Calling the historical scripts directly bypasses isolation.
Some of them rewrite tracked files before they compare the bytes.

```sh
python3 -B scripts/run_validation_registry.py --tier deep --select validate_qcsa_evaluation_corpus.py
```

The `disposable_copy` flag stages exact input files under
`build/.book-rehearsal`. Staging allows up to 512 files and 16 MiB.
The supervisor samples working space against 32 MiB and keeps a bounded
log outside the copy. A zero exit still fails if a file disappears,
the replay leaves extra files, or staged or original bytes drift.
The registry removes the copy on exit. A leftover workspace after a
hard stop requires inspection before another rehearsal.

The P5 stateful service check binds IPv4 loopback and bypasses ambient
proxies. Two Git fixtures allow file transport to temporary local repositories.
Other staged checks disable Git transport. These are process settings,
not an operating system sandbox. The natural task admission check verifies the exact inventory
before and after staging. The source and temporary copy must each have
the same single redacted receipt, original July intake, live custody and
no active admission lock. Unexpected files stop the replay. Preserve
them for reconciliation. Never delete an admission to make a check pass.

The product validator takes a separate lease at `build/.product-check`
so that a running book rehearsal keeps its files. It checks the 64 MiB
Reader source inventory before and after generation and samples the
working directory against 128 MiB after each generation phase.
These are checks at phase boundaries. They cannot cap writes between
samples. A leftover lease needs inspection before reuse.

For the setup preflight the registry compares the three commands and
their implementation hashes with the setup commit before dispatch.
The staged CI stubs refuse model operations. A passing replay establishes
only that the no-model preflight still works. The separate protocol
preflight verifies each saved specification, final answer and evaluator
before reusing a result during its five negative tests. It starts four
child processes instead of 24 and retains no cache across runs.

These contracts apply to the arguments recorded in the registry. For
example, the external positioning check reads an existing report. Passing
`--write-report` explicitly rebuilds it. Five Theseus imports previously
overwrote July results and reports on an ordinary check. Each now compares
both saved files byte for byte with an in-memory replay. If either differs,
inspect the inputs and the historical decision before proposing any change.

The repository-change check runs each pair of disposable Git repositories
in a separate directory. It ignores inherited Git settings, uses the
invoking Python and keeps up to 1 MiB of logs on failure. The fixture
has two minutes inside a three-minute validator budget. Its companion
trace check reads the saved public log without running the fixture.
The planning check builds the two Lean imports it uses before checking
the planning module. The lifecycle check now compares the retained
July result with the replay, including its negative controls.

The December 14 review added 23 PR readers. These are registry positions
15, 354, 357, 358, 362, 364, 369, 386–388, 390–395, 421, 445, 446, 450,
451, 474 and 475. A Python audit hook refused writes, connections and
non-Git child commands during replay. Only the status check invoked Git,
to read the revision and tree state. The run exposed missing selectors
for chapter and schema directories, transition files, preflight records,
compressed logs and proof imports. Selectors for directories cover changes
under them. The report hashes individual files only. The 23 checks and
14 other readers passed with the base gate in a fresh environment in
11.43 seconds. These observations cover the registered invocation only.

The next ten reviews covered Reader checks, the policy lease fixture
and the media ledger. The three Node checks use `--tracked-only` and
compare historical review files. They do not start a browser. The policy
fixture checks saved bytes and proof text. The other six commands use
temporary files and stay outside read-only diagnostics. The media check
needs local Git history, NumPy, Pillow and jsonschema. It follows the
chapter assignments for source notes. Unassigned drafts stay outside
that selection. The check still rejects the four changed treatments.

An earlier review added 39 readers. The local diagnostic passed those 39
and the base gate. It covered the recorded commands with ordinary inputs.
For example, the historical DOCX review reads the saved record. Rebuilding
the fallback requires other tools. The curated edition builder remains
outside the group because one branch of its check creates a temporary
workspace even though the branch for the current 44-chapter snapshot
finishes without writing.

### How much does a saved public comparison need?

Run `python3 -B scripts/verify_historical_comparison.py all` from a
checkout containing the [recorded revisions](../experiments/publication_history/comparisons.json).
The verifier reads the saved ZIP and the original Git objects. It does
not contact the live site. Each comparison stages its inputs and the
sibling files its scorer uses. A new comparison needs a review of those
imports before the verifier accepts its name.

The December 15 replay matched seven score files across five comparisons
in 5.6 seconds. Staging used 1,833,877 bytes in total. The previous
whole-directory selections contained 258,666,497 bytes before counting
temporary tar files. These are logical file sizes, not a measurement of
physical disk writes.

The inventory has a 30-second limit. Each scorer gets 120 seconds and
1 MiB of combined output. Inputs are limited to 512 paths and 8 MiB per
comparison. The supervisor samples the workspace against 16 MiB.
Inspect `build/comparison-check-*/` after an execution failure.
A timeout, truncated output or mismatched score cannot pass.

### How do you replay a historical check after an edit?

Use the revision recorded for the decision. For example, the W2 narrative
audit checks the three original handoff passages at `493a3aa08308e66a342b550610b0ff9c9b31ea01`.
It separately checks that each current handoff links to the next chapter
with its current title. The historical receipt audit has an explicit mode.

```sh
python3 scripts/validate_receipt_repository_audit.py --historical
python3 scripts/validate_receipt_repository_audit.py
```

The first command checked 55 recorded digests and rejected five mutations.
The second still rejects the changed `integrated-reference-architecture.qmd`.
Keep the July evidence and investigate the new revision separately.

The R16 reader check now collects the requested Git blobs once per process
and reuses their verified bytes for its rebuild and 16 negative controls.
Each batch accepts up to 512 paths and 64 MiB of distinct blobs. In one
local before-and-after pair, Git invocations fell from 1,692 to four and
elapsed time from 18.84 to 2.39 seconds. No disk cache survives the command.

### What happens when a nested check fails?

Registry positions 346–350 replay five saved Python checks. Each uses the
parent interpreter, a 120-second deadline and 1 MiB of combined output.
If a command fails or its output is incomplete, inspect
`build/validator-replay-*/result.json` and `combined.log`. All five passed
in separate temporary directories containing only their declared inputs.
The checks left every input unchanged and removed their successful logs.

Positions 328, 465 and 467 check Lean from `lean/`. Position 465 preserves
the original stdout-then-stderr digest for each of its two compilations.
Position 467 builds its declared `IntentContracts` import first. With an
empty cache it took 2.92 seconds. The repeat took 2.54 seconds and changed
no files. The temporary checkout occupied 1,621,348 bytes after each run.
These measurements cover local saved examples only.

The resource and Theseus probes at positions 182, 194, 195 and 216
measure stdout followed by stderr. Their saved comparisons require
that ordering. The workload check runs each route five times, including
the fixed `/bin/echo` shortcut that must fail its quality test. Treat
new timings as including supervision overhead. Preserve the original
measurements.

The July reference trace includes the bytes of
`scripts/run_resource_flagship_lane.py`. Keep that file with the receipt.
The registry limits its validator to 120 seconds. Direct invocation of
the historical runner still lacks per-child limits. In a temporary
525-file checkout the resource checks passed inside the reference replay.
The current comparison rejected the changed chapter after 11.55 seconds.
All 525 files kept their original sizes and modification times.

The Phase 5 runner matches each harness to its registered validator.
It checks the declared inputs, capabilities and effects before replay and
applies the child time limit within a 900-second suite budget. All 22
passed in 21.49 seconds from a temporary checkout with 555 inputs. Only
two Lake configuration files appeared. The checkout used 4,679,258 bytes
before removal.

The two local artifact checks compare working files with committed blobs
and validator output. They reject a change of HEAD during the Git read.
The GitHub Pages and public-site checks read saved records by default.
Passing them gives no information about a new deployment.

### Which Reader checks use saved evidence?

* The HTML figure check compares the ten target IDs, asset names and
  chapter links to the archived probe when the active spine differs.
  It verifies the original result and review at `98483b1cf0e0d830b7fbbcc12094e687edd757ce`.
  The matching-spine branch can run Quarto. It has a separate render
  budget and stays out of the concurrent group.
* The viewer, PDF page, PDF layout and DOCX layout checks at positions
  43, 44, 47 and 48 read existing records. Each passed with only its
  declared files present. No browser, office suite or rasterizer ran.
* The v2.2 check verifies the July terminal record and the four records
  it binds before using any referenced files. Seven negative controls
  now reuse one set of observations. With the local HTML archive present,
  file hashes fell from 752 to 94, PDF and EPUB inspections from eight to
  one each, and elapsed time from 3.22 to 0.65 seconds in one local pair.
  The ignored HTML archive can be absent in a clean clone. An existing
  archive must match the original digest.
* The July 18 public Reader check verifies the source commit, the
  `reader-2026-07-18` tag, its ancestry and the recorded download URLs
  offline. Only `--check-assets` checks local copies of the downloads.
  The separate post-commit gate still rejects a dirty evidence tree.

The two script checks at positions 56 and 57 use disposable text files.
The release profile calls for 94 files, including 89 chapters. The saved
review covers 89 files in total. Three current chapters include the
phrase “Chapter status” and two contain link fragments longer than the
143-character word limit. Treatment counts also differ. Preserve the
old review and leave both checks open for the next authorized derivative
review. See [local storage](repository_map.md#local-storage).

### When should reading a file change a proof assessment?

Suppose a chapter validator starts reading a Lean module and a result file.
Add both files to its `input_artifacts` so that editing either reruns the
check. That says nothing about whether the experiment exercised the theorem.
Inferring a connection from these lists would have changed the levels of
44 theorems in the December 13 working copy without a new proof.

The [proof report](proof_semantic_depth_overlay.md) uses explicit
`proof_binding` entries in the registry. The migration recovered the same
104 module associations from commits `61c74d65a` and `77cf530f8`.
It preserved the machine record and report byte for byte. These are links
to inspect. They cannot establish that a theorem’s assumptions held during
a run. In particular, a reference ending in `#not_declared` records the
absence of a declared control.

For a new association, name the module, the exact input and the role it
plays. Use `binding` for an interface, `witness` for a concrete case and
`observation_contract` for what a run must measure. Use
`witness_and_observation_contract` only when the same artifact serves both
purposes. A wildcard, a filename containing “results” or a schema alone
cannot supply a witness. Eight `legacy_modules` links retain older
associations where the command does not list the Lean file as an input.
Inspect these individually before relying on them.

Commands marked `reads_proof_bindings` follow those files during planning
and include exact file hashes in their diagnostic reports. Try changing
a fixture in the plan and checking the two proof reports locally.

```sh
python3 -B scripts/book.py plan --changed experiments/plan_execution_contracts/fixtures/valid_dispatchable_linear_plan.json
python3 -B scripts/validate_proof_semantic_depth_overlay.py
python3 -B scripts/validate_proof_semantic_rationalization_ledger.py
```

The second validator requires local Git history at
`d0f9bda14f1253999f2c40d556d925d31e4b36a4`. The earlier transaction
closed with 1,219 theorems. The current report covers 3,153. In one
local comparison, reusing immutable objects during the 16 negative
controls reduced Git reads from 288 to 24 and elapsed time from 13.61
to 10.16 seconds. The cache ends with the command. The comparison
measures one pair of runs on this checkout.

### Earlier execution reviews

The December 13 review added 109 offline readers in three batches of 49,
59 and one. We recorded file reads and existence probes, inspected selectors
for new directory members and ran the ordinary commands with writes, network
access and child processes refused. This observation covers the exercised
paths. Revisit the contract when adding a new input branch or command option.

Twenty more commands call Lean and stay outside the concurrent group.
Each checks the pinned version and watches its standalone source, toolchain
pin, Lake configuration and manifest for changes. The version check has
60 seconds and an 8 KiB log limit. Compilation has 300 seconds and a 1 MiB
log limit. The outer command has 480 seconds. Success removes the logs
and their temporary directory. On failure look in the reported
`build/lean-module-*` directory for the log and `result.json`. Preserve the
diagnostic until the cause is understood. Lake can write to its own cache.

Four more commands review the Reader figures. Placement, geometry,
contrast and visual identity require local Git history at
`98483b1cf0e0d830b7fbbcc12094e687edd757ce`. That checkout preserves the
draft illustrations and reviews. Each replay compares the saved results
with the original inputs. Current files undergo separate source checks,
including the six-stage portrait layout, its five arrows, panel colors and
text. The historical metric summary describes the original landscape set.
The three review commands reject `--write-result` to protect those records.

For the rendered portrait, run the strict browser check on every chapter
and viewport. Find `checks.intent_figure` for `intent-to-execution-contracts`
in the report. The test focuses the named region, tries the right-arrow key
when content overflows, then measures the SVG label boxes at the displayed
width. Read these observations alongside the text alternative. They cannot
tell you whether a reader can apply the rule to an unfamiliar action.

The earlier group covered 37 consumers of the protocol validator.
Each read the local schema registry, including schemas outside its own
example. We observed the files each opened or probed and checked the
directory patterns in the code so that adding an example also selects
the consumer. The 37 individual checks passed with child processes,
network and file writes blocked. The standard runner then passed the
same selection and the base gate. Sixteen exact contracts retain their
named examples alongside the patterns. Their overrides must agree with
the registry. Changing a Lean file selects a check that reads that file.
The check itself does not compile the proof.

The second pass covered 27 additional offline checks of chapters, evidence,
figures and Reader records. All 27 passed individually with file reads and
path probes recorded, writes and child processes refused, and network use
blocked. The five earlier reviews without input lists now include the files
each command opens or tests for existence. A reviewed command with an
empty or malformed input list fails registry validation.

The chapter substance check also joined this group. Its earlier contract
still described an 84-chapter snapshot. It now follows chapter edits,
local schemas and proof records, and reports the [source of each kind of
reference](reader_manuscript_review.md#what-counts-as-a-reviewed-claim).

A schema change can affect more commands than its filename suggests.
Both the intake and protocol checks load the local schema registry. Each
requires `jsonschema` and `referencing`. The chapter review burndown uses
only the standard library. The residual trace needs Git and a specific
commit, even when all its current paths exist. Removing Beautiful Soup or
the schema package from that trace's prerequisites does not waive history.

For example, an extra HTML file in `chapters/` must trigger the redirect
check even if the file has never been registered. Try the following commands
without creating the example file.

```bash
python3 scripts/book.py plan --changed chapters/unexpected.html
python3 scripts/run_validation_registry.py --tier deep --plan \
  --select validate_chapter_source_hygiene.py
```

The December review followed the standard-library calls in 21 validators,
then monitored file opens, path probes, child processes and network use in
each default invocation. All 21 passed without an observed write, child
process or network call. Four read or probed 26 paths outside their lists.
The registry now includes those paths and a selector for new chapter HTML.
The selector drives change planning. Individual file hashes describe existing
files only. Monitoring a passing run cannot cover every conditional branch.

The base check now compares the proof manifest through the same function as
`sync_proof_manifest.py --check` in its own interpreter. A missing or outdated
manifest still fails without writing a replacement. This removes one child
process from every registry run. Other nested commands retain their own
review requirements.

```bash
# Inspect the environment and possible operations without running checks.
python3 scripts/run_validation_registry.py --tier pr --plan
python3 scripts/run_validation_registry.py --tier pr --preflight
# Run selected reviewed checks and retain all independent outcomes.
python3 scripts/run_validation_registry.py --tier pr --diagnostic \
  --select validate_schemas.py --select validate_protocol_examples.py
# Preserve the existing complete fail-fast admission gate.
python3 scripts/run_validation_registry.py --tier deep
```

An exact script selection resolves every registered argument variant of that
script inside the requested tier; use a registry unit ID to select one variant.
A selection outside the tier is an error. Reports must be under ignored
`build/`. Their counts separate selected, started, passed, failed, skipped,
timed-out, cancelled and not-run checks. Each unit has a stable ID, diagnostic
category, duration, command, exact declared file-input hashes and raw log.
Domain conclusions and rejected-case counts stay with the domain validator;
the runner does not infer them from one printed phrase. Directory-content
identity remains the domain owner's responsibility.

Execution supports Linux and macOS process groups. Every subprocess runs with
the runner's Python interpreter directory first on PATH. The default 1,800
second budget is an explicit provisional ceiling, not a measured runtime;
most reviewed small checks have 120 seconds. The claim census and claim
identity graph each have 180 seconds. The two proof checks above have
300 seconds each, LivingBook has 360 seconds and the complete proof-artifact
audit has 2,700 seconds.
`--timeout` is a visible per-run override. Timeout or interruption terminates
the entire child process group, including descendants after a leader exits.
Each run divides 64 MiB among its selected units including the base gate,
up to 10 MiB per unit. This reserves space for the last failure. Excess
output is drained. The report records retained bytes and truncation.
Separate child artifacts and prior reports have their own storage costs. A cancelled run exits 130, and any required non-pass exits 1.
CI retains these reports, browser outcomes and failure images on success or
failure for fourteen days.

For a prose edit, select its admission checks, refresh only current owners,
then render the changed HTML. For a source edit, follow the source-intake
sequence in `living_update_workflow.md` before selecting source/evidence gates.
For a proof edit, build Lean and run the exact formal consumer. For chapter
admission, use the complete birth and dependency transaction; a passing
schema check alone is insufficient. Historical commands must name retained
commit/byte custody; they do not refresh current outputs automatically.

## Runtime profiles and observed limits

The isolated record/publication profile is Python 3.11 with
`python3.11 -m venv build/record-runtime` followed by
`build/record-runtime/bin/python -m pip install -r ci/publication_requirements.txt`.
Its direct and transitive dependencies are pinned. On October 2, this fresh
macOS profile passed all 135 infrastructure/runner tests, 306 schemas and 96
protocol fixtures plus 17 release records. That is a selected clean-environment
replay, not fresh Ubuntu CI execution.

### Which question does a receipt answer?

Run these from the repository root with the local Git history available.

| Question | Command | What to inspect |
|---|---|---|
| Can the four retained receipts reproduce the saved audit? | `python3 scripts/validate_receipt_repository_audit.py --historical` | The 55 digest checks and five rejecting controls use the files at `5ae6da1ef0b653d1248f83ca633e7658ac13dc4e`. This reads saved command records. |
| Do those receipts still describe this checkout? | `python3 scripts/validate_receipt_repository_audit.py` | Each mismatched file remains a failure, even if the historical audit passes. |
| Does the original trace still match both command output and all 13 files? | `python3 scripts/validate_reference_trace_replay.py` | A changed chapter can invalidate the file comparison while the command still produces the same digest. |
| Can I repeat the command on my current files? | `python3 scripts/run_reference_trace_replay.py --write-result`, then `python3 scripts/run_reference_trace_replay.py --check-current` | Look at `changed_since_retained` in `build/reference-trace-replay.json`. Save any comparison you need before running the writer again. |

The last pair runs the resource validator twice. The first run writes one
disposable file under `build/`. The second compares its content with a
fresh run, allowing for different timestamps and elapsed times. Its ID binds
the parent commit, hashes of the listed working files and Python identity.
A dirty checkout can share its parent with another checkout and have a
different replay ID. Inspect the file list for scope. The comparison does
not attest an entire environment, change a claim or release an artifact.

### Try one historical result

Use Python 3.11 on macOS with Git, full local history and the project's
Lean 4.31.0 toolchain installed. From the root, inspect the two commits
and toolchain before installing packages. If either commit is missing,
the replay cannot distinguish the saved script from today's version.

```sh
git cat-file -e '1fb4e23fb5208d8798b89eb9cd1fc2e65eeaea78^{commit}'
git cat-file -e '9794918648ab2b06375f4adbc816c6597664b448^{commit}'
(cd lean && lake env lean --version)
python3.11 -m venv build/record-runtime
py=build/record-runtime/bin/python3
"$py" -m pip install --only-binary :all: -r ci/publication_requirements.txt
"$py" -m pip check
"$py" -B scripts/validate_schemas.py
"$py" -B scripts/validate_protocol_examples.py
"$py" -IB experiments/artifact_reality_refinement/replay_checkpoints.py
```

Use a fresh environment for the first comparison. Reuse it for the
same pins. The replay keeps one temporary directory at a time and
prints its file count, combined digest and result. See the [July and
August counts](reader_manuscript_review.md#which-july-checkpoint-replays)
and the failure that separates the two July revisions.

On December 13 a fresh macOS Python 3.11.5 environment passed the
registry, 307 schemas, 96 fixtures, 17 release records, 27 focused tests
and both replays. The offline installer lacked several wheels. The
successful installation used `uv` with caching disabled. A separate
clean `pip` installation with the same pins reproduced the schema,
protocol and historical results. For the [citation exercises](reader_manuscript_review.md#reproduce-the-pilot-calculations)
use the separate numerical environment.

### Full validation and publication

The full validation profile uses the composite action's Python 3.11, Node 22,
CPU PyTorch 2.7.1, the [Linux wheel lock](../ci/linux_cpu_requirements.lock),
Quarto 1.9.38, the exact Lean
toolchain and complete Git history. Elan is installed by the versioned archive
helper with the inventory's exact per-platform digests and a real-UTC review
expiry check. The helper explicitly installs the pinned toolchain, then checks
Lean and Lake under that exact selection without a hidden version-check
download. Elan initialization alone only selects a default and does not
establish compiler readiness. Its old shell source is retained context; no
moving Elan binary is fetched. Publication also uses Node 22 and
`npm ci --ignore-scripts --prefix ci/browser`, then the locked Playwright
Chromium/system-dependency installation. Per-unit capability review and a
fresh Linux tier replay remain open. Linux MLX
stubs only permit preflight import checks; native MLX model execution requires
its supported platform and its experiment-specific environment.

Use the following in a **fresh Linux x86-64 Python 3.11 environment** with
the full checkout and the tools above. The composite action runs the same
installation. An ordinary author edit needs only the smaller profile.

```sh
python3 -m pip install --disable-pip-version-check --no-cache-dir \
  --only-binary :all: --require-hashes -r ci/linux_cpu_requirements.lock
python3 -m pip check
PYTHONPATH="$PWD/ci/linux_mlx_preflight_stubs" python3 -B scripts/run_validation_registry.py --tier deep --ci-runtime --preflight
```

To refresh the Linux lock, resolve the direct requirements and the CPU
build together. Run this inspection from the repository root. The command
prints candidate metadata without installing packages.

```sh
printf '%s\n' 'torch==2.7.1+cpu' | uv pip compile --no-cache --format pylock.toml \
  --only-binary :all: --python-version 3.11 --python-platform x86_64-manylinux_2_35 \
  --torch-backend cpu ci/post_v2_requirements.txt -
```

Review the versions and choose the matching CPython 3.11 Linux x86-64
or universal wheel per package. Compare the wheel bytes with the listed
SHA-256 before changing the lock. Keep the CPU wheel URL explicit.
The release validator checks direct pins against both requirements files.
Pip verifies the hashes and rejects unpinned dependencies during installation.
The lock covers Python wheels. It does not identify the Ubuntu image,
system libraries, browser or compiler. Test the complete profile in CI
before attributing a result to it.

On October 3, all 180 infrastructure tests pass on macOS and in network-disabled
Linux containers: native ARM64 and emulated x86-64, Python 3.11.17, Node 22.23.3
and Git 2.39.5. The source copies contain 8,249 tracked or explicitly registered
files, including the improvement catalog consumed by the roadmap validator.
Unknown personal/attempt/cache directories are excluded without recursive
admission. The copies retain dirty local source identity and complete historical
Git objects; they are not clean release checkouts. Linux transaction targets use
owned tmpfs. This includes archive/product integration and all twenty admission
transaction/lease controls, whose accepted birth cases remain synthetic. An
atomic fixture-readiness repair preserves the original wrapper/descendant
termination assertions. The concurrent x86-64 timeout is retained separately
from its passing serial replay at the same 300-second budget. This qualifies
these mechanisms, not scientific dependencies, hosted Ubuntu, full registry
tiers or hardware durability. The fresh ARM64 Linux compiler setup passes;
its 1,200-second cold library build timed out after 102 of 133 jobs and remains
a failed observation rather than a completed qualification.

The October 10 continuation passes the complete current 219-test infrastructure
suite without skips on macOS, native ARM64 Linux and emulated x86-64 Linux.
All 39 controls added after the earlier 180-test replay now have both Linux
observations. The exact same retained image IDs, Python 3.11.17, Node 22.23.3 and
Git 2.39.5 are used. Each architecture installs the current nine-package profile
offline from exact wheel bytes; the two added package artifacts match official
exact-version metadata hashes. The source snapshot includes 8,254 declared files,
with independent file objects and matching before/after hashes. Linux executions
remain network-disabled, read-only source and owned tmpfs, serial at 300 seconds.

The first 218-test x86-64 replay fails one descriptor assumption: a focused probe
finds Python/Rosetta executable handles. The identity-based private-handle oracle
preserves those observations and detects an actual leaked source lease/control
pipe in a confined broken producer. The following 219-test matrix passes without
production guard changes or relaxed budgets. Docker returns to its observed
stopped state with images, volumes and receipts preserved. This closes the newer
infrastructure replay gap, not full registry/scientific/hosted tiers, real cold
Lean compilation, browser/publication renewal or physical durability. At that checkpoint nine dependency reviews had expired and 447 contracts
awaited review. See the current counts above.

The separate network-disabled ARM64 continuation now completes the remaining
library jobs and observes identical records for all 3,153 source theorems.
Its first check rejects a stale executor input digest; semantic review confirms
that sole difference, and the refreshed identity passes a second compiled query
and the registered LivingBook change-packet consumer. It reuses
the partial build from the retained cold timeout, not a clean single-pass build.
The axiom check is the existing producer re-query, not independent model
adequacy or compiler-correctness evidence. Full runtime/tier qualification and
the formal pin-review renewal remain pending.

## Current dependency planning and loaded registry custody

Use `python3 scripts/book.py projections` for the current list of owners,
including the complete public product payload. The [manifest workflow](living_update_workflow.md#what-happens-if-manifest-generation-stops)
traces a proof-table edit through the manifest and its consumers. `python3 scripts/book.py
plan --changed <path>` follows their explicit edges and lists output paths,
manual review boundaries, rebuild commands and registered consumers. Current
plans show the selecting owner/input, merged execution contract, output effects
and wall-time ceiling for every selected check. Unknown contract review is
explicit; these budgets are not runtime estimates. Current
Human Reader evidence routes reuse its existing crosswalk. Unknown input
coverage is reported explicitly (196 units on October 2); an empty targeted
selection cannot silently execute a full tier or claim a pass. Historical
terminal records are not current rebuild owners. This is a reviewed initial
graph, not complete dependency coverage or automatic review approval.

### What gets checked before merge?

Each of the 27 current projection owners must name a pull-request check.
The registry also rejects missing output selectors in those checks for
tracked artifacts. The product validator builds disposable products in
its own workspace.

On December 15, eleven checks moved from deep to PR. They cover source
evidence, chapter grounding, external comparisons, chapter packets,
proof depth, prose review, Reader continuity, reading modes, Human
reading paths, the Human view ledger and the v1 status snapshot.
The checks used 8.42 seconds in one local Python 3.11 run, excluding
the base gate. They added no new PR prerequisites. Deep still runs them.

Run `python3 -B scripts/validate_proof_depth.py --check-saved-audit` to
compare the saved declarations against the current source files, toolchain
and helper digests, then check both reports. This can catch stale inputs
and report edits. It relies on the recorded axiom lists. Deep validation
still runs `validate_proof_artifact_audit.py` to query Lean independently
of those lists and compile the exact ProofEnvelope module.

For the 23-chapter proof handoff, run
`python3 -B scripts/validate_p6_9_proof_evidence_handoff.py`. It checks
the full report and JSON against a fresh calculation. The builder stages
both, installs the JSON last and leaves identical files alone. If
`build/.proof-handoff-incomplete` remains, inspect its journal and both
destinations before [resuming the handoff](living_update_workflow.md#how-do-i-recover-a-refresh-that-changes-several-files).

The chapter substance check compares the saved contract with one fresh
calculation. Its fourteen negative controls then run without that comparison.
This tests whether each invalid change violates the schema or a chapter rule.
The builder runs those rules before replacing a contract.

The production ledger requires manual review. Run
`python3 -B scripts/sync_manim_v2_production_ledger.py --preview` to see
the diff and a digest covering both versions. The default and `--check`
are read-only. Only a separately authorized derivative review should
apply `--write-reviewed SHA256` using that digest. Recheck the diff if
either input changes. Updating the ledger grants no production or release
approval.

The December 14 planner indexes changed files and their parent directories
once, then reuses matches for shared globs. Across nine sample edits the
old and new selections agreed, including a proposed chapter and an
unrelated file. On macOS the Efficient ASI chapter plan took 0.15 seconds,
down from 1.27 seconds in the same test. The plan identifies possible
effects. It does not count actual writes.

In a disposable checkout the three freshness checks passed before editing.
Each then rejected a stale projection after the indicated change.

| Change | Observed effect | Repeat |
|---|---|---|
| Added one exercise to the Efficient ASI chapter | The language audit rewrote one JSON file. | Zero writes to source files |
| Extended its core claim | The claim check named the registry and that chapter’s dossier. | Stopped for review with zero writes |
| Edited one source title | The scaffold changed appendices A and H. | Zero writes to source files |

The trial took 28.36 seconds including staging and compared sizes and
modification times for 10,593 files. The graph has 27 current owners.
The registry now rejects missing or unsafe input selectors even for an
unreviewed command. Directory inputs and optional paths still need
review before claiming complete coverage.

The runner hashes the exact registry bytes it parses. Registry replacement or
deletion during a run blocks remaining units and final acceptance, including
when the last executed unit exits successfully. Reports retain loaded and
final identities and a `registry_drift` diagnostic. Per-unit input hashes are
still observations of declared file inputs, not a coherent snapshot of every
repository dependency.

The scaffold and paper-library read-only checks are registered PR gates; the
Pages scaffold step now uses `--check` directly. Shared text projection writes
leave identical bytes untouched and stage changed individual files. Whole
valid chapter birth and other multi-file generator staging remain open.

`book.py html --site <ignored-site-directory> --plan` previews the eight reviewed
post-render interfaces from `.github/workflows/build-pages-artifact.yml`, now
including installed-reader integrity and browser-report acceptance. The
report consumer uses the immediately preceding producer's unique diagnostic
path, requires complete/current coverage and rejects inconsistent outcomes.
Omit `--plan` to execute them with bounded logs and aggregate fail-fast outcomes.
Clean tested-commit status is required by default; `--local` permits diagnostic
dirty-worktree status without certifying a deployable artifact. Interface drift,
missing capabilities, linked site inputs and byte changes during checking reject.
The refreshed local site passed all eight interfaces, 234 strict browser
page-view pairs and six control cases on October 2, with unchanged site bytes
and declared inputs. A preceding run rejected an adapter change despite all
eight individual gates passing. The command does not render, install tools,
upload artifacts or replace the source CI tier.

`add_chapter.py` prepares non-admitted intent; `prepare_chapter_admission.py`
copies an authored complete candidate into isolation and runs registered birth
checks. Its failed-copy and rejecting-report receipts remain ignored diagnostics.
Explicit `--install` runs the full deep tier against that isolated workspace,
then uses a manifest-last recoverable transaction. Pending admission blocks
cooperating consumers; CI wraps all three Quarto renders in the shared source
lease. `recover_chapter_admission.py --rollback` restores retained objects
after preflighting all targets and preserves later edits by refusing unsafe
recovery. Inventory-only registry additions cannot change checking contracts.
Sixteen authored transaction/lease controls pass locally; an actual incomplete
candidate rejects without a canonical change. A real valid birth remains open
under D02; synthetic runner observations are not semantic admission.

Process-group cleanup refusal now remains a failed unit with retained log and
explicit `cleanup_failed` diagnostics, even after a zero-exit leader. Further
units stop in diagnostic mode too. A Darwin-only bounded zero-signal probe may
confirm disappearance after an exited-leader permission error; persistent
errors and live/non-Darwin leaders do not receive that fallback. Apple's
[group-signalling implementation](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/kern/kern_sig.c)
filters zombies and can return permission failure with no signalable member;
this is a possible explanation for the retained local failures, not proof of
their cause. Authored controls cover both disappearance and refusal. The
dynamic-spine validator now copies only indexed and explicitly registered
ordinary source, preserving unknown personal/attempt/cache trees outside its
workspace instead of recursively copying the working directory.

Schema-definition validity now uses a bounded content-keyed cache: at most
128 plain-JSON definitions with keys of at most 64 KiB. Schema mutation
changes the key; cached diagnostics receive the current owner's path.
Non-JSON Python shapes and larger definitions retain uncached standards
checking. Every instance is validated again, and offline reference resolution
and domain judgments remain with their existing consumers. A 50-call local
profile of the same browser AI-layout record changed from 9.365 to 0.503
seconds; these observations are not a universal speedup guarantee.
