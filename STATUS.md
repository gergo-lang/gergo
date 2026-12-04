<!-- SPDX-License-Identifier: MPL-2.0 -->

# Gergo status

**Current stage · M1, Go benchmark.** The public booking task, original revision pilot, separate AI replay, and four-workflow policy replay are available. The next study needs several real Go tasks, matched agent runs, and thresholds fixed before testing. Gergo Core and Go export still depend on the study. [Roadmap](roadmap.md) · [Pilot results](bench/pilot/comparison/README.md#revision-policy-replay)

## Research questions

| Question | Milestone | Test and status |
|---|---|---|
| F1. Edits when the revision changes | M1b | Strict and recheck policies replayed on one task. Measure accepted sequences on changing revisions and guard against stable-run regressions. [Main comparison](project-plan.md#go-experiment-on-text-patches-and-structured-edits) |
| F2. Value of types and contracts | M1b / M2 | Go contract format runs in the replay. Test early feedback separately with the final evaluator fixed. [Go contracts](bench/pilot/go-contracts.md) |
| F3. Value of a new notation | M2 | Planned if Core proceeds. Match syntax familiarity, documentation and examples. [Research questions](project-plan.md#1-idea-scope-and-research-questions) |
| F4. Exit to ordinary Go | M3 | Planned if Core proceeds. Check exported behavior and have an outside maintainer make a follow-up change. [Milestones](project-plan.md#6-milestones-and-decisions) |
| F5. Results across tasks and repos | M4 | Planned. Repeat on several repos and compare inherited runs with fixed-revision replays. [Study plan](project-plan.md#4-areas-of-work-and-experiments) |

## Design principles

| Principle | Question or measure | First planned test |
|---|---|---|
| Canonical syntax | F3, accepted changes and repairs | M1 Go style pilot. M2 notation test if Core proceeds. [Experiment](project-plan.md#1-canonical-syntax) |
| Explicit semantics | F2, boundary errors | M1 pass the clock as an input and test deadline cases. [Experiment](project-plan.md#2-explicit-semantics) |
| Intent-first | F2, rule violations | M1 compare the same booking rules in text and named contract fields. [Experiment](project-plan.md#3-intent-first) |
| Machine-readable diagnostics | F1, first correct repair | M1 compare plain text and JSON with the same error facts. [Experiment](project-plan.md#4-machine-readable-diagnostics) |
| Verifiability | F2, missed violations and valid edits blocked | M1 compare ordinary tests with an added bounded check. [Experiment](project-plan.md#5-verifiability) |
| Context locality | F1/F5, source read and compatibility | M1 compare search with a focused context bundle. [Experiment](project-plan.md#6-context-locality) |
| Token efficiency | F1/F3, total tokens per accepted sequence | M1 compare repeated and shorter feedback. [Experiment](project-plan.md#7-token-efficiency) |
