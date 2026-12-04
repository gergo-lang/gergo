<!-- SPDX-License-Identifier: MPL-2.0 -->

# How Gergo should evolve

Gergo asks whether coding agents can make and hand over correct changes more reliably. Start by testing the tools in Go. Use the results to decide what an experimental language should add.

1. **Gergo Research.** State the hypotheses and measure complete sequences of changes, including code review and handover. Separate the effects of the tools, language rules, and syntax. Start with the [seven Go experiments](project-plan.md#how-to-test-the-seven-principles).
2. **Gergo for Agents.** Build a small tool for an existing Go project. The agent can inspect a function or type, propose a change to a specific revision, and get clear feedback. Start with a command-line tool that returns structured results. Add MCP as an adapter once the interface works.
3. **Gergo Core.** If the Go experiment reveals a specific remaining problem, build a small typed language and a reference interpreter for it. Test whether standard Gergo text adds value on top of the same language rules and checks. Readable Go is the first general-purpose output.
4. **Gergo for Data.** Use data pipelines to test whether the design works in another area. The primary cases are changes to programs such as a booking engine and a file format that must support older versions. Use SQL or Python where the data pilot needs them.
5. **Gergo Ecosystem.** Publish an open specification, runnable examples, and clear instructions for contributing. Add integrations and a collection of verified code examples when people outside the core team can use and maintain the project on their own.
6. **Gergo General Purpose.** Add one capability at a time after a useful result has been repeated in several kinds of real projects. Test wider effects, more output languages, and several agents editing one project as separate changes.

Expand when a benefit that matters in practice has been repeated. State where it applies. If Go with the same tools gives the same benefit, Gergo can continue as an open-source tool while a new language waits for a stronger reason to proceed.
