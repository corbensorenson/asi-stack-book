# Source Note: MoECOT Manifest Project

| Field | Value |
|---|---|
| Source ID | `moecot_manifest_project` |
| Source title | MoECOT Manifest compiler-era project |
| Ingestion date | 2026-07-10 |
| Source version / URL | `local-project:moecot-manifest@8398335bd01569d4bce7bc4ca2792d3ef48832f9` |
| Citation label | Corben Sorenson, MoECOT Manifest (pinned local project snapshot) |
| Source policy | Local private cache; public-safe note only; raw project tree is not copied into this repository. |
| Ingestion basis | Project goals, active architecture indexes, canonical architecture/research documents, semantic contracts, selected policy JSON, source-tree metrics, and presence checks for principal builders/gates. Expensive compiles, training, holdouts, and deployments were not rerun. |

## Thesis

MoECOT Manifest proposes a compiler-first AI systems architecture in which
human intent, semantic representations, model composition, runtime targets,
training/evaluation plans, deployment, provenance, and self-improvement are
all mediated by typed artifacts and fail-closed gates. Its most valuable
contribution to the ASI Stack is the combination of broad compiler/control
mechanisms with a candid negative record: strong internal contract scores and
architecture coherence coexisted with weak external task performance.

## Source posture

The pinned tree contains 67,809 tracked files and about 22,880 active files
outside deprecated, temporary, and worktree surfaces. Active-language totals
are approximately 305,937 Rust, 145,259 Python, 42,380 Elixir, and 23,946
TypeScript/TSX lines. The canonical semantic directory contains 124 JSON
contracts.

This scale is evidence of implementation breadth, not capability. Contract
presence, builder presence, deterministic fixtures, and source-reported
experiments are kept as distinct evidence classes.

## Mechanisms

### Compiler and semantic substrate

- Compiler-era authority chain from goals and semantic inputs through semantic
  compiler, shared registry, model compiler, target bundles, evidence, and
  Octopus deployment/control.
- Semantic-description IR preserving entities, actions, constraints, goals,
  deployment hints, provenance, and explicit ambiguity slots.
- SBL as deterministic machine-first representation with semantic primitives,
  relations, qualifiers, immutable invocations, strict/exploratory modes, and
  protected-token semantics.
- Four seed classes—identity-only, referential-lossless,
  constructive-semantic, and predictive-bounded—with frozen basis snapshots,
  expander contracts, residuals, and round-trip verification.
- Explicit goal/plan, semantic IR, target IR, plan graph, effect graph, backend
  lowering, and artifact projection surfaces.
- Pass-level input/output schemas, hash inputs, legality rules, strict failure,
  reproducer bundles, bounded equality saturation, and applied localized-repair
  receipts.

### Registry, runtime, and portability

- Registry V2 canonical events/graph/claims/evidence separated from disposable
  read models and watermark-bound caches.
- Shared registries for domains, clusters, policy experts/cores, toolsets, RL
  environments, benchmarks, holdouts, training data, voice filters, and model
  manifests.
- Explicit locality rules: shared experts remain benchmark-agnostic; track
  routers and fuzzy specialists remain local until promotion; holdouts cannot
  enter training.
- Manifest/compiled-bundle runtime identity distinguished from source-code
  constants.
- Multi-target compiler emitting resource-aware host, VM, edge, mobile, and
  Kubernetes bundles with target compatibility and resource caps.
- Portability acceptance defined as benchmark plus semantic/lowering/
  execution/equivalence survivability, not output-folder existence.
- Multi-objective target Pareto frontier across quality, portability, latency,
  cost, and memory.

### Evidence, authority, and supply chain

- Internal provenance packs with OpenTelemetry/OpenLineage projections rather
  than replacement by external standards.
- SLSA/DSSE-compatible release attestations, immutable artifact digests,
  competitive-run bundles, effect logs, replay checks, semantic patches, and
  obligation bundles.
- Evidence/promotion states from hypothesis through draft, candidate, stable,
  and deprecated, plus durable epistemic states and append-only revision.
- Agent identity, scoped delegation, revocation, trust decay, signatures, and
  hash-chained action attestations.
- Scale-indexed alignment obligations for shutdown, override, veto, replay,
  constitutional immutability, and adversarial evaluation families.
- Stronger alignment verification at durable high-cost commitment boundaries
  than at disposable chat/scratchpad surfaces.

### Context, memory, routing, and deliberation

- Ordered hot/warm/cold context slices with TTL/token bounds, pinned safety,
  goal, and policy constraints, plus capability-boundary attachments.
- Deterministic context freeze/thaw and probe-before-expensive-specialist
  routing with hard-policy escalation receipts.
- KV/episodic persistence and memory consolidation across scratch, task, user,
  world, and policy classes using privacy, utility, evidence, replay,
  calibration, and lineage gates.
- Graph-overlay world state with contradiction recovery, relevance, decay,
  repeated-evidence supersession, counterfactual checks, and drift-triggered
  plan repair.
- Shared-attention, router, fuzzy-expert, and RLM policies selected through
  ablation, target health telemetry, robust/minimax ranking, and clamp penalties.
- Difficulty-scaled heterogeneous verification with bounded disagreement and a
  verifier-of-verifiers.

### Training and self-improvement

- Three-copy round-robin participant/adversary rotation with optional external
  reviewer, repair passes, adaptive curriculum, hard-case replay, holdout
  probes, checkpointing, and all subset collapse evaluation.
- Flood multi-generation candidate batches, promotion sets, mutation reseeding,
  convergence records, and artifact/proof/policy gates.
- Superloop escalation from bounded hyperparameters to training overlays,
  prototype-only tracks, and approval-gated compiler architecture.
- Self-improvement mutation scopes with protected governance/alignment/safety
  paths and evidence requirements.
- Improvement-rate and meta-improvement monitoring.
- ATTD-inspired architecture-debt audit, lane-local non-compensation,
  behavior-guarded simplification credit, bounded maintenance packets, and a
  RED growth guard that pauses autonomous candidate generation.
- Trace-to-training exchange with encrypted raw traces, retention limits,
  distilled capsules, separate training/payout gates, and anti-gaming decay.

## Evidence

The following are project-reported and were not reproduced by this book work:

- Aggregate internal ablations favored keeping shared attention and a shared
  world model enabled.
- A five-seed project comparison reported graph-overlay world memory at
  `13.4/21` versus `11.0/21` mean full-suite contracts and `5/5` versus `2/5`
  on its targeted world-model suite.
- RLM budget search retained a target-aware profile after rejecting a slightly
  higher-scoring challenger whose gain depended on extra target clamping.
- Fresh patched holdouts recorded MMLU-Pro `10.49%`, HumanEval+ `5.49%`, and
  MBPP+ `6.88%`; speech WER remained near one.
- Speculative decode matched an internal aggregate score but collapsed coding
  holdouts to zero and was therefore not promoted.

### Local follow-up · December 20, 2026

A reviewer reported the following checks at the same pinned revision
as the July inspection. The private scripts, outputs and build inputs
remain with the project. These are local diagnostics from one lineage.
The book did not repeat the private runs. The downloadable exercise
uses invented inputs. No support rating changes.

**Answer origin and selection.** Five older answer-key dry runs each
scored 64/64 and counted toward one readiness subcheck. The overall
check failed on other dimensions. These fixtures establish no model
baseline. This observation does not regrade other evaluations.

The reviewer regenerated five deterministic synthetic language suites
of 64 items each with seed 20260323. A local V6 HTTP run at the 32-token
setting completed all 320 requests without request errors. The scorer
parsed 192 replies and credited 49. Command-line replay agreed with
the HTTP scoring. All 64 forecasting replies echoed options, accounting
for 11 credits. In two other suites, 128 replies opened with an explicit
answer and 38 matched the key. That grouping was identified after
inspection. No reply consisted of the requested letter alone.
These counts separate service completion, extraction, apparent choice,
format and credit.

With the same items and pinned scorer, offline controls substituted
synthetic text without calling a model. The first standalone A–D rule
after capitalization credited 58 of 320 refusals containing the article
*a*. Substituting *any* yielded no extracted choices. Explicitly
rejecting B earned 94 credits. The control tests the parser. It supplies
no estimate of how often a model refuses.

**Repair.** A single V6 executable handled eight selected Python
prompts with a clean process and isolated state per request, seed zero.
The stock compiler rejected a two-line floor. A disposable compiler
copy lowered only the admissible minimum to generate two-, three- and
six-line configurations. The reviewer checked the packaged settings
and used the source manifest for direct command-line runs. No model
artifact changed. Experimental six reproduced stock. Three yielded
the same answers as six. Two triggered no rewrites. At six, every
initial rejection was solely for length.

All eight final programs satisfied their respective structural rules
at two and six. Four type-sensitive examples per task were written
after earlier outputs had been inspected. Under the two-line rule
three tasks passed all four examples. At six, one did. None passed
under both settings, three were lost, one recovered and four remained
unresolved. The reviewer varied a threshold. Testing proposed repairs
in observation mode is a suggested next control. Neither the best
threshold nor performance on fresh requests is established.

**Build checks.** All 13 model references resolved and 83 of 83 model
compiler tests passed. With registry expansion and existing registry
inputs, two host build sweeps rejected the same 12 packages for stale
metadata. The accepted candidate declared fewer derived fields to
cross-check. Across two builds of its local and Kubernetes packages,
22 of 40 corresponding files matched exactly, two more parsed to equal
JSON, and the remaining 16 matched after removing the top-level
generation time. The comparison concerns contents under that rule.
Deployment and behavioral equivalence remain untested.

**What was counted?** Two tools reported totals of 57,073,994,284 and
68,261,671,064. Different metadata choices for 79 of 423 entries
accounted for the entire difference of 11,187,676,780. Reconciling
the reports leaves the number of learned values loaded or used for
an individual answer unknown.

## Claims To Add Or Update

1. **Compilation all the way down:** source authority and verified lowering
   for intent, plans, effects, runtime, deployment, research, and promotion.
2. **Ambiguity debt:** unresolved intent remains visible through lowering and
   blocks strict execution where required.
3. **Applied localized-repair receipts:** scope proposals must be matched by
   proof that actual mutations stayed inside the affected subgraph.
4. **Semantic portability:** a target is supported only when behavior,
   policies, interfaces, and acceptance evidence survive lowering/execution.
5. **Clamp-safe resource promotion:** a policy dependent on deployment clamps
   is not a robust default.
6. **Maintenance packets and growth guards:** governance failures compile into
   bounded repair objectives; architecture-debt RED stops autonomous growth.
7. **External-holdout reality:** internal contracts and architecture quality
   require a separate capability scoreboard.
8. **Execution versus mutation authority:** replayable run effects do not by
   themselves authorize source-of-truth changes.

## Book Chapters Supported

Primary destinations:

- `integrated-reference-architecture`
- `cognitive-compilation-and-semantic-ir`
- `artifact-graphs-audit-logs-and-replay`
- `ai-supply-chain-integrity-and-lifecycle-provenance`
- `routing-heads-and-specialist-cores`
- `open-ended-improvement-engines`
- `recursive-self-improvement-boundaries`
- `benchmark-ratchets-and-anti-goodhart-evidence`
- `readiness-gates-residual-escrow-and-quarantine`
- `artifact-steward-agents-and-living-project-governance`

Secondary destinations:

- `evidence-states-and-claim-discipline`
- `human-intent-as-a-formal-input`
- `intent-to-execution-contracts`
- `runtime-adapters-tool-permissions-and-human-approval`
- `security-kernel-and-digital-scifs`
- `planning-as-a-control-layer`
- `virtual-context-abi`
- `context-transactions-snapshots-mounts-and-taint`
- `procedural-memory-and-cognitive-loop-closure`
- `claim-ledgers-and-belief-revision`
- `spinoza-verification-and-proof-carrying-claims`
- `system-boundaries-and-authority`
- `governed-deliberation-and-test-time-scaling`
- `resource-economics-and-token-budgets`
- `policy-optimization-and-learning-from-feedback`
- `data-engines-continual-learning-and-unlearning`
- `capability-thresholds-and-deployment-commitments`
- `safety-cases-and-structured-assurance`
- `executable-specifications-and-lean-proof-envelope`

### Formal semantic-depth boundary

- The project contains abundant contracts, builders, gates, and typed records,
  but their presence is a shallower evidence lane than a finite route, a
  derived invariant, or an executable-model bridge.
- Pass hashes, legality rules, reproducer bundles, and localized-repair receipts
  help bind an executable model to artifacts; they do not by themselves bind
  that model to deployed runtime behavior.
- The negative external-capability record is a useful proof-envelope warning:
  broad internal contract coverage and coherent architecture can coexist with
  weak behavior outside the modeled or internally tested boundary.

No new chapter is recommended. The project is a convergence reference whose
mechanisms already have layer owners.

## Open Questions

- Which compiler, provenance, attestation, and supply-chain mechanisms are
  directly evidenced in the pinned project versus only described in documents or
  schema surfaces?
- Which SLSA/DSSE-compatible fields can be publicly cross-walked to the book's
  supply-chain records without implying that signing, verification, or release
  workflows were executed?
- Which duplicated or inherited mechanisms belong to MoECOT Manifest versus CCA,
  BeastBrain, Trainer, Best Model, or BugBrain primary provenance?

## Limitations and provenance warnings

- The July mining pass did not rerun expensive builds, tests, benchmarks,
  training or deployments. The December observations are separately attributed.
- Contract and script presence do not establish deployed enforcement.
- Project thresholds are local policy constants unless separately calibrated.
- Internal world-model and architecture suites are not independent external
  evidence.
- The project's external citations must be ingested as their own sources before
  supporting book claims.
- MoECOT overlaps CCA and likely inherits mechanisms from BeastBrain, Trainer,
  Best Model, and BugBrain; repeated ideas are not independent support.
- The existing connector-only source ID `moecot` remains distinct from this
  pinned local-project record.

## Failure Modes

- Internal success can coexist with severe external capability gaps.
- Reward improvements can conceal routing or holdout regressions.
- Harness bugs can erase evidence or create false zeroes; fixes require a fresh
  baseline.
- A descriptor bundle is not a backend implementation.
- A seed identity is not reconstructable content.
- Memory composition is not parameter merging.
- Frozen configuration is not demonstrated quality.
- Contract abundance can create handoff confusion without a canonical active
  index and deprecation policy.
- Architecture governance must govern its own complexity and stop growth when
  verification capacity is being eroded.

## Non-claims

- Does not claim MoECOT achieved AGI, ASI, flagship capability, safe
  self-improvement, corrigibility, production security, or deployment safety.
- Does not reproduce the project's benchmark, training, world-model, routing,
  attestation, portability, or hardware results.
- Does not treat 124 contracts as 124 implemented capabilities.
- Does not promote an ASI Stack support state.
- Does not authorize publication of the raw private project tree.
