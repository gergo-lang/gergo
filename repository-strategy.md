<!-- SPDX-License-Identifier: MPL-2.0 -->

# Repository strategy

Keep the current pilot in `gergo-lang/gergo`. The first proposed split is `gergo-lang/gergo-bench`, a public, independently versioned benchmark suite. It should be possible to run that suite with ordinary Go tools, Gergo tooling, or another editor. [Current pilot and results](bench/pilot/comparison/README.md)

## Proposed ownership

| Repository or workspace | What it owns | When to use it |
|---|---|---|
| `gergo-lang/gergo` | Project plan, roadmap, glossary, research library, language specification, compiler, edit protocol, and adapters. | This is the main project repo. Start the language specification and core implementation if the research supports them. |
| `gergo-lang/gergo-bench` | Benchmark protocol, task and result formats, public tasks, runner, evaluator code, and benchmark releases. | Split when several task sequences are maintained, an outside reader can replay a run, and the suite needs releases of its own. |
| Restricted study workspace | Private tasks, expected results, and sensitive raw logs. | Use it when private study material exists. Give access to the evaluator and named study owners. Publish eligible retired tasks when the study and their licenses allow it. |

The upstream Go repositories are benchmark inputs. Record their commit IDs and retain their license notices. Use isolated checkouts for runs. One pinned repo works for a small pilot. Use multiple Go repos in the wider study to test whether a result transfers.

## Suggested directories

```text
gergo/
  spec/         Language rules and public interfaces
  core/         Parser, checker, interpreter, and semantic queries
  tools/edit/   Structured editing and agent adapters
  targets/go/   Go export and its compatibility checks
  bench/        Current pilots and links to later benchmark releases
  decisions/    Decisions that change project behavior or scope

gergo-bench/
  protocol/     Study rules, scoring, and data formats
  runner/       Run tasks in isolated checkouts
  evaluator/    Run checks and score the results
  tasks/        Public practice tasks and their source pins
  results/      Published run records, summaries, and manifests
```

These are proposed directories. Add each one when it has work to hold. Keep adapters with the edit protocol while they change together. Revisit that choice if an adapter gains its own owners, release schedule, or users.

## Releases and the first split

1. Pick a Gergo commit that marks the starting point for the benchmark split. Move the maintained benchmark files to `gergo-bench`, preserve their licenses, and record where they came from. Keep published pilot records and their links in `gergo`.
2. Give the benchmark its own version. A run record should name the benchmark version, upstream revisions, tool versions, model settings, budget, and scoring rules. Changing the score or task contract requires a new benchmark version. Fix earlier records with a dated correction that preserves the original.
3. Have the benchmark call Gergo through a documented, pinned command or release. Gergo can pin a small set of public benchmark checks for its own tests. Keep each repo usable on its own, so a change in one repo never silently changes a result in the other.

Share a single current home for each rule. Language and edit protocol rules belong in `gergo`. Task formats, scoring rules, and benchmark results belong with the benchmark. Each repo should link to the other where readers need to cross that boundary.
