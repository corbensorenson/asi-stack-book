# Full-Duplex-Bench

| Field | Value |
|---|---|
| Source ID | `ext_full_duplex_bench_2025` |
| Publication | [Primary paper](https://arxiv.org/abs/2503.04721) |
| Passage checked on December 13, 2026 | [Abstract (v3)](https://arxiv.org/abs/2503.04721v3) |

## Thesis

A system can answer quickly and still mishandle a pause or an interruption.

## Mechanisms

Time the system’s responses to pauses, short acknowledgments and genuine interruptions. An acknowledgment can invite the speaker to continue while an interruption calls for yielding the floor.

## Evidence

The benchmark separates four conversational behaviors and uses automatic scoring. That lets a researcher check whether a fast response also cut off a speaker.

## Failure Modes

The benchmark covers speech behavior. Timing an external tool effect requires an additional observation.

## Book Chapters Supported

- [From Chat to Organizations: AI Work Surfaces and Agent Harnesses](../../chapters/ai-work-surfaces-agent-harnesses-and-organizational-absorption.qmd)

## Claims To Add Or Update

On an AI work surface, log when speech stops and when a pending operation is cancelled as separate events.

## Open Questions

Can a system stop speaking promptly while a queued operation still takes effect after the user says stop?
