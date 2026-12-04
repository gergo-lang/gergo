<!-- SPDX-License-Identifier: MPL-2.0 -->

# Gergo benchmark handbook

This benchmark asks whether an AI coding agent can make several correct changes to a Go program and hand the work over. Start with the [public booking task](tasks/booking-cancellation/README.md). It is a small example with a runnable starter and visible checks. The [study plan](../project-plan.md#go-experiment-on-text-patches-and-structured-edits) describes the planned comparison with private tasks. See the [two architecture diagrams](architecture.md) for the planned runner and evaluator.

For a reproducible revision test on an existing Go project, run the [public `robfig/cron` pilot](pilot/README.md). It replays two scripted changes so the Git and scoring behavior is easy to check.

## Run a public task

1. Start from the task's starter revision. Record the full Git commit ID and Go version. Use a fresh checkout for each run.
2. Read the task brief. Run the starter tests before editing. Give the first agent the first part of the task, then check and save each step in order. Agents may use the public checks on this practice task.
3. Give the second agent the saved code and the follow-up brief in a fresh session. Give it the same repository access and the agreed budget. Keep the first agent's chat history out of the handover.
4. Run all checks at the end. Review the final diff for unrelated edits, unapproved changes to the task or tests, and regressions. Record the outcome and the results of each check.

## Score and record the result

Each task lists its required steps and check commands. Award one point for each step that passes its check when handed in. Run the full suite again at the end. **Accept the sequence** when every step passed, the final suite passes, and review confirms the allowed scope and the handover. For example, a score of **3/3** with a final regression is a failed sequence. A blocked or unfinished step earns zero points. The [booking task](tasks/booking-cancellation/README.md#worked-scoring-example) shows a full example.

Keep three facts separate in the run record:

| Record | Examples |
|---|---|
| Edit outcome | Applied, blocked because the revision changed, or blocked because the tool cannot express the edit. |
| Check result | Passed, failed, or skipped. Name the check and the revision it used. |
| Sequence decision | Accepted, failed review or checks, or unfinished. A correctly blocked edit can still leave the sequence unfinished. |

Record the task ID, starting and ending revisions, model and tool versions, allowed tools, time and retry limits, step results, and review decision. Keep the final diff and check output with the record. Count all attempts and record time, tokens, and human help. If a number is unavailable, mark it as missing. To reproduce a result, replay the saved change from the starting revision and rerun the recorded checks. A fresh agent run measures how well the workflow repeats.

## Prepare the main study

Use the public task to check the workflow. Choose the repositories and tasks for the main study separately. Before the main run, fix the task set, workflow versions, budgets, scoring rules, and smallest worthwhile improvement. Keep the main study tasks and expected results private before the run. Give agents only the task material meant for their step and keep the scoring checks in the evaluator. Save a review copy of each diff in a common format so reviewers can assess it without knowing which editing workflow produced it.

Keep one `gergo-bench-canary` marker in the source of each public task brief. Use a unique random marker and keep it fixed for that task version. Strip the marker from agent prompts and task copies. Check for possible prior exposure in a fresh session with retrieval and browsing off. Give the model the task ID and a neutral recall prompt without the marker, and compare its output with the marker outside the session. Record the model, date, and any exact match. A match flags possible exposure. A missing match leaves exposure unknown.
