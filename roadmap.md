<!-- SPDX-License-Identifier: MPL-2.0 -->

# How Gergo should evolve

Gergo asks whether coding agents can make and hand over correct changes more reliably. The first deliverable is a reproducible benchmark in ordinary Go.

1. **M0 and M1a · Build the benchmark.** Choose a real Go repository. Publish practice tasks and a reproducible way to run them. Keep the main test tasks and expected results private. Use a small pilot to test the setup, estimate costs, and plan the main comparison. [Go benchmark](project-plan.md#go-benchmark)
2. **M1b · Compare editing workflows.** Start with a strong text editor and an existing symbol-level editor. Build only the missing revision and contract checks. Test what happens when the source changes during a task, and when a second agent takes over. Publish the results, including results that show little or no benefit. [Go experiment](project-plan.md#go-experiment-on-text-patches-and-structured-edits)
3. **M2 · Decide whether to build Gergo Core.** Start a small typed core only if the Go study finds a recurring, important failure that practical Go checks leave open and a specific language rule could address. Give that rule its own test. If the evidence is unclear, keep working on the benchmark. If Go tools are enough, continue with the useful Go work. [Decision rules](project-plan.md#decision-rules-for-gergo-core)
4. **M3 · Test exit to Go if Core proceeds.** Export readable Go and ask an outside maintainer to make a follow-up change using standard Go tools. Set clear license terms for any Gergo code included in the output.
5. **M4 · Test what transfers.** Repeat useful results in other projects. Changes to program state and file formats remain the main cases. Test data pipelines separately, using SQL or Python where useful.
6. **M5 · Publish a release and decide what to expand.** Publish the benchmark and reproducible results. Release tools or a language profile when the evidence supports them. Add one capability or target at a time.
