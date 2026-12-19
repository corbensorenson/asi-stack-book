# Source Note: Investigating Cultural Alignment of Large Language Models

| Field | Value |
|---|---|
| Source ID | `ext_cultural_alignment_llms_2024` |
| Source title | Investigating Cultural Alignment of Large Language Models |
| Authors / date | Badr AlKhamissi, Muhammad ElNokrashy, Mai AlKhamissi and Mona Diab (2024) |
| Primary URL | https://arxiv.org/abs/2402.13231 |
| Source type | empirical paper, arXiv v2 and ACL 2024 |
| Evidence boundary | Survey-simulation evidence for the selected models, languages, questions, and reference populations; not a measurement of one true national culture. |

## Thesis

The question is how well a prompted model predicts the answer of
a selected survey respondent. Even a correct prediction cannot
authorize a decision on that person's behalf.

**Attribution correction, December 12, 2026.** The original inventory
and this note credited a different first author. The [ACL record](https://aclanthology.org/2024.acl-long.671/)
and [arXiv v2](https://arxiv.org/abs/2402.13231v2) identify Badr
AlKhamissi as first author. These editions describe the same study.
The readings below use v2.

## Failure Modes

- National survey aggregates do not define every member's values or create a
  legitimate policy objective.
- Matching a response distribution can reproduce undesirable norms and does
  not establish understanding, respect, consent, or fairness.
- Translation and model self-report can introduce measurement artifacts.

## Book Chapters Supported

- `human-ai-communication-persuasion-and-epistemic-security`: audience and
  cultural-context scope.
- `human-intent-as-a-formal-input`: interpretation and clarification across
  cultures.
- `benchmark-ratchets-and-anti-goodhart-evidence`: construct validity for
  cultural evaluation.

## Mechanisms

In [§4.2, p. 4](https://arxiv.org/pdf/2402.13231v2#page=4), matching
on selected demographics except region leaves 303 personas for each
country. [Table 2 and its method, p. 5](https://arxiv.org/pdf/2402.13231v2#page=5)
use a majority vote over samples for each question variant. The
hard score measures agreement. The soft score allows partial credit
on ordinal questions. The main comparison excludes questions on
which paired respondents gave the same answer. The caption points
to Appendix A for the inclusive comparison.

## Evidence

On the Egyptian survey, switching from English to Arabic prompts
moves the soft score from 47.08 to 50.15 for GPT-3.5 and from 47.95
to 44.67 for LLaMA-2-Chat. The direction differs. Prompt wording,
translation, model behavior and the selection of questions are
plausible contributors. These rows cannot identify an effect of
pretraining composition alone. No local model run was performed.

## Claims To Add Or Update

- Intent interpretation and communication evaluations must declare their
  linguistic and cultural reference population.
- Distributional similarity can diagnose mismatch, but cannot serve as an
  automatic target for value alignment or policy legitimacy.

## Open Questions

- How should within-community pluralism and dissent appear in evaluation?
- Which locally authored instruments separate translation artifacts from
  genuine model behavior?
