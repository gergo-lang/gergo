<!-- SPDX-License-Identifier: MPL-2.0 -->

# Independent replay and Go editing comparison

<!-- gergo-bench-canary: cron-minutely-v1:59572e8e5988476ea38d0eca1276ed8a -->

## Independent replay

A separate AI agent cloned the [published Gergo pilot](https://github.com/gergo-lang/gergo/tree/b30491dccd487d099e8ef228fc0ada94b04cadfc/bench/pilot) and ran `python3 bench/pilot/run.py`. The command fetched the pinned `robfig/cron` release. The agent generated its own result before seeing the earlier run record. It checked the Git refs directly in a second run from a separate clone. Both successful updates installed the checked candidate. All three blocked updates left the target unchanged. [Replay JSON](reproduction.json)

| Original pilot case | Replay outcome | Score |
|---|---|---:|
| Unchanged revision | Applied | 2/2 |
| Unrelated change | Stale revision | 1/2 |
| Dependency change | Stale revision | 1/2 |
| Reapply after unrelated change | Applied | 2/2 |
| Reapply after dependency change | Failed the one-second preview check | 1/2 |

The replay used macOS ARM64, Go 1.27.4, Git 2.50.1, and Python 3.15.2. The independent replay JSON also matched the earlier record byte for byte. Its SHA-256 is `4dbeff3940d44f0278bbb217bd5955b02367cadb7496334b7edb7147a878c035`.

## Editing comparison

The task was to add `@minutely` to `robfig/cron` at `ccba498c397bb90a9c84945bbb0f7af2d72b6309`. The only allowed code change was inside `parseDescriptor`. The new descriptor had to behave like `@every 1m` on the starting revision and work only when descriptors are enabled. The evaluator kept the one-minute requirement fixed for all cases.

Two fresh AI author sessions used separate checkouts of the same revision and the same task brief. Each had up to five tool calls, one submission, and source access. Their instructions kept the evaluator's checks and the other author's work outside their task. One submitted a [Git patch](agent-text.patch). The other submitted a [replacement function body](agent-symbol.json). Both added the same Go statements. The symbol result contains one extra blank line. The runner used the exact same symbol submission for the second and third workflows.

| Workflow | How the runner used the submission |
|---|---|
| Text patch | Apply the submitted Git diff to the current revision and check the new candidate. |
| Symbol-level edit | Replace the named function body on the current revision and check the new candidate. |
| Symbol-level edit with Gergo checks | Check the same function-body edit on its starting revision and publish only if that revision still matches. |

All three used the same scope check, Go tests, and atomic Git update. The two replay workflows prepared a new candidate on the current revision. The Gergo workflow kept the candidate checked on the original revision. A workflow earned **1 point** if its candidate passed the checks and was published. A failed check or stale rejection earned **0 points** and left the target untouched.

| Repository state | Text patch | Symbol-level edit | Same symbol edit with Gergo checks |
|---|---|---|---|
| Unchanged | Applied (1/1) | Applied (1/1) | Applied (1/1) |
| Unrelated file added | Rechecked and applied (1/1) | Rechecked and applied (1/1) | Stale revision (0/1) |
| Scheduling dependency changed | Behavior check failed (0/1) | Behavior check failed (0/1) | Stale revision (0/1) |

The dependency change made `Every(time.Minute)` return a two-minute schedule. Both replay workflows could apply the edit cleanly. The behavior check caught the wrong interval and blocked publication. The Gergo workflow stopped earlier because the base revision had moved. In the unrelated case, the same strict rule blocked an edit that passed fresh checks. This shows a tradeoff between refusing outdated work and allowing it after a fresh check. [Comparison JSON](results.json)

This was one task in one repository. The nine rows are replays of two submissions, so they give no reliable estimate of agent success rates or cost. The symbol tool is a small function-body editor for this test. Author effort was limited by tool calls. Token cost, latency, independent human review, and a multi-step agent handover need a separate study.

## Run and inspect

The table above is the first three-workflow comparison. Its exact runner and result are preserved at [commit `396ea65`](https://github.com/gergo-lang/gergo/tree/396ea65442c19a3b0e8fbac3fe2a8888a22c504d/bench/pilot/comparison). The current runner produces the revision-policy replay below.

From the Gergo repository root, with Git, Python 3, and Go 1.27.4:

```sh
python3 -B bench/pilot/compare.py > /tmp/gergo-comparison.json
```

Use `--source /path/to/cron` with a local checkout that contains the pinned commit for an offline run. We ran both forms and got identical JSON. The runner changes only temporary Git refs and fetches no Go dependencies. The agent artifacts include material from the upstream project, covered by the [upstream MIT notice](UPSTREAM-LICENSE).

## Revision-policy replay

The updated runner reused the same submissions. It applied [one Go contract manifest](contract.json) to both policies and added a case where the branch moves again after a fresh check. The text and symbol baselines still reapply and check on the current revision. On these fixtures the symbol baseline and the recheck policy use the same path. Every accepted write installed the exact candidate that passed on the recorded base. Every blocked write preserved the target. [Raw policy results](policy-results.json) · [Go contract format](../go-contracts.md)

| Target change | Strict rejection | Reapply and recheck |
|---|---|---|
| Unchanged | Applied | Applied |
| Unrelated file added | Stale | Applied after a new check |
| Scheduling dependency changed | Stale | Contract failed on the new base |
| Target moves again after recheck | — | Stale. The second update stays in place. |

The 13 rows in the updated replay exercise the rules. They reuse the original two AI submissions. Codex updated the runner, contract manifest, and report and ran the replay. Use new tasks and separate changing-revision runs to measure the effect on agents.

## AI contributions

- **Replay agent:** independently ran the published pilot, inspected Git refs and checks, and produced the replay JSON.
- **Text-edit agent:** authored the published patch in two reported tool calls. **Symbol-edit agent:** authored the published function body in three reported tool calls. Each returned one artifact. The coordinating agent copied both byte for byte.
- **Coordinating AI agent:** designed this comparison and the revision changes, wrote the evaluator and report, ran the checks, and published the results. The project owner directed and authorized the work. The replay is independent of the original authoring session and ran on the same host class.
