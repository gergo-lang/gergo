<!-- SPDX-License-Identifier: MPL-2.0 -->

# Instructions for agents working on Gergo

## Project direction

- Use plain English for shared work. Explain essential terms on first use and follow the [glossary](glossary.md).
- Start with the [project plan](project-plan.md), [roadmap](roadmap.md), and [repository strategy](repository-strategy.md). The Go benchmark comes first. Gergo Core depends on evidence of a recurring failure that practical Go checks leave open and a specific language rule could address.
- Keep the requested change focused. Use the existing code and documents where possible. Record why a decision changes language behavior, an interface, or the meaning of a benchmark score.

## Experiments and verification

- Use the [benchmark handbook](bench/README.md). Pin the upstream and candidate revisions, tool and model versions, allowed tools, budgets, and check commands. Record missing values as missing. Use fresh or isolated checkouts for model runs and tests that change Git refs.
- Keep edit outcome, test or proof evidence, and final task score separate. For a write, check the exact candidate built from the target revision and require that revision at publication. A safe stale-edit rejection can still leave the task unfinished. Report known gaps, failures, and inconclusive results.
- For an independent replay, use a fresh session and checkout. Have the replay agent record its own results before it sees the earlier output. Say if the run used the same host, if it only replayed a saved edit, or if it included new agent work.
- Give each candidate author only the assigned task brief, code, and allowed feedback. Keep the full private task set, hidden checks, expected results, and sensitive logs in the restricted study workspace. Preserve source rights and license notices.
- Check the parts you changed. Run the relevant tests or replay for executable changes. For docs, verify commands and links in scope. Say what ran and what it established. [Contribution guide](CONTRIBUTING.md)

## AI contribution records

- For published experiments and artifacts, name the role of each contributor. State which agent authored code, which agent ran or checked it, and which work a person did or reviewed. Report independent review only when it happened.
- Distinguish an AI-authored candidate from code written by the evaluator. Keep submitted artifacts intact when publishing them is allowed. Label fixes or later rewrites and record which version was scored. Describe AI assistance in the pull request or result record.
- Add an `Assisted-by:` trailer to AI-assisted commits. Leave the `Signed-off-by` certification to the person submitting the contribution. [Sign-off and AI assistance](CONTRIBUTING.md#sign-off-and-ai-assistance)
- Keep a scripted replay, one or more fresh agent runs, and a wider study separate in the report. State the task and repository scope before drawing a conclusion. [Example contribution record](bench/pilot/comparison/README.md#ai-contributions)
