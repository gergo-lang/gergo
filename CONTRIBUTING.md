<!-- SPDX-License-Identifier: MPL-2.0 -->

# Contributing to Gergo

You can help by improving the docs, checking a research claim, or trying a [Go experiment](project-plan.md#how-to-test-the-seven-principles). Use plain English and explain new technical terms.

1. For a larger change, open a [GitHub issue](https://github.com/gergo-lang/gergo/issues) to discuss the idea. For a small fix, you can open a pull request directly.
2. Make a focused change. For a research claim, link to the source and say what the evidence covers. For an experiment, say what you ran and what happened.
3. Open a pull request. Explain what changed and what you checked. If an AI agent helped, say how. Review the change yourself before submitting it.

Contributions use the project's [Mozilla Public License 2.0](LICENSE). Share material you have the right to contribute and keep existing license notices.

## Local checks

Run these commands from the root of your checkout or worktree. Install Git, Make, Python 3, and Go 1.27.4 to run the full set.

| Command | What it runs |
|---|---|
| `make test` | The booking starter tests and the Python unit tests. Works offline. |
| `make replay` | The two public pilot replays. Fetches the pinned version of `robfig/cron` by default. |
| `make check` | The same tests and replays as GitHub Actions. |

If you already have a clone of `robfig/cron` with the pinned commit, run `make check CRON_SOURCE='/path/to/cron'` to run offline. To save one raw report, run `make replay-pilot > pilot.json` or `make replay-comparison > comparison.json`. [Benchmark handbook](bench/README.md)

## Sign-off and AI assistance

The DCO sign-off rule applies to new commits in future pull requests. Commits already published in Gergo keep their original history.

If you submit a contribution, add your own sign-off with `git commit -s`. Use your own name and email after checking that you have the right to submit the work. The `Signed-off-by` line records your certification under the [Developer Certificate of Origin](https://developercertificate.org/). Add the sign-off yourself, including when an AI agent helped with the contribution.

For each AI-assisted commit, add an `Assisted-by:` trailer with the tool or agent role, such as `Assisted-by: Codex (drafted tests)`. In the pull request or result record, say which artifacts AI produced and what a person or separate agent checked. Keep private benchmark tasks and results out of issues and pull requests.

Follow the [code of conduct](CODE_OF_CONDUCT.md). Report vulnerabilities through the [security policy](SECURITY.md).
