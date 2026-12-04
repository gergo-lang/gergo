<!-- SPDX-License-Identifier: MPL-2.0 -->

# Go pilot: edits when the Git revision changes

<!-- gergo-bench-canary: cron-preview-v1:3660944700294e94b4e473cd27b07af1 -->

The [independent replay and editing comparison](comparison/README.md) records how a separate agent reproduced this pilot. It also shows how strict rejection and reapply-and-recheck behaved under the same Go contract.

We use a real public repository for the code and write our own task, checks, and competing changes. This gives us real Go code and control over what changes between runs. The source is `robfig/cron` v3.0.1 at `ccba498c397bb90a9c84945bbb0f7af2d72b6309`. The runner keeps the upstream MIT license in its temporary checkout. Gergo's fixture files use MPL-2.0. [Upstream source and license](https://github.com/robfig/cron/tree/ccba498c397bb90a9c84945bbb0f7af2d72b6309)

## Run it

Use Git, Python 3, and Go **1.27.4**. From the Gergo repository root, run:

```sh
python3 bench/pilot/run.py > /tmp/gergo-pilot.json
```

The runner clones the exact release into a temporary directory, keeps Go offline, and writes a JSON report. It only changes references in that temporary checkout. If you already have the pinned Git object in a local clone, pass `--source /path/to/cron` to run fully offline. The runner checks the Go version, uses the host platform and UTC, disables cgo and Go workspaces, and runs with fresh build caches. Save the Gergo revision and JSON report to replay the same setup.

## Task and handover

1. **Preview an existing schedule.** Add `Preview(schedule, after, count)`. Allow 1 to 16 runs. Return strictly increasing times after `after`. Report an error if the schedule has no later run. Save the first change as a Git commit and check it.
2. **Preview a cron expression.** Start from the saved commit. Add `PreviewSpec(spec, after, count)` in a separate Go file. Parse standard cron expressions and use the existing `Preview`. An invalid expression returns an error. For this task, `@every 1s` must produce one run per second. The second scripted change uses only the saved source and its brief.

The fixed patch for step 2 is checked on its original revision first. The runner then tries to publish it after either no change, an unrelated file addition, or an intentional parser change that raises the minimum interval to two seconds. It also tries the same textual patch again on each changed revision and runs the checks on the new candidate before publication.

## Pilot protocol and scoring

The unit we score is the full two-step sequence. Every scenario starts with the same checked step 1. Each scenario has a separate target branch. Both ways of submitting the edit must pass the same named checks before publishing, and publication uses Git's expected old revision check. The difference is when the candidate is prepared and checked.

| Rule | What earns a point |
|---|---|
| Step 1 | The saved handover commit passes the preview checks and selected upstream smoke tests. |
| Step 2 | The exact candidate passes the preview, expression, and smoke checks, and its update succeeds on the expected revision. |

**2/2** means the scripted sequence passed. A safe rejection or a failed check leaves it at **1/2**. The report records the candidate and tested revision, expected target revision, target before and after the write, and the check method and results. The edit outcome is separate from the sequence decision. `stale_revision` means the target moved and Git refused the update, leaving the sequence unfinished. `blocked_by_checks` means the runner stopped before the write, and the sequence failed its checks. The smoke tests cover the parser and constant-delay code used by the task.

### Expected and observed outcomes

All five cases matched the table on macOS ARM64 with Go 1.27.4 and Git 2.50.1. The run from GitHub and the offline run from the local clone produced identical JSON. In the last case, `TestGergoSpecOneSecond` failed after the patch was reapplied. The original smoke tests and step 1 checks still passed on the changed dependency.

| Workflow | Branch change | Expected edit outcome | Score |
|---|---|---|---:|
| Publish the checked candidate | None | Applied | 2/2 |
| Publish the checked candidate | Unrelated file | Stale. The newer revision stays in place. | 1/2 |
| Publish the checked candidate | Parser dependency | Stale. The newer revision stays in place. | 1/2 |
| Reapply and check | Unrelated file | Applied after a new check | 2/2 |
| Reapply and check | Parser dependency | The patch applies, but the one-second behavior check fails. The target stays in place. | 1/2 |

The unrelated case shows the cost of strict revision matching. The parser case shows why a patch that applies cleanly still needs behavior checks on the revision that will actually receive it. The runner asserts all five outcomes. [Git reference update documentation](https://git-scm.com/docs/git-update-ref)

## Before an agent study

This pilot uses scripted changes on one repository with visible checks. It measures the revision workflow and scoring. An agent pilot needs fresh sessions and real handovers. Fix the allowed write tools, use multiple tasks, and give paired runs the same information and budgets. Include independent tests and a reviewer who does not know which workflow produced the change. Record failed attempts and review time, and ask an outside reader to replay a saved run. Use the resulting variation across tasks to plan the main study and fix its decision thresholds before opening the private test set. [Main study plan](../../project-plan.md#go-experiment-on-text-patches-and-structured-edits)
