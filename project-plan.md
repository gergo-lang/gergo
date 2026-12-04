<!-- SPDX-License-Identifier: MPL-2.0 -->

# Gergo research program and project specification

**Version 0.1 · Proposal for review · 4 December 2026**

Gergo is an open-source research project about how coding agents make and hand over correct changes. The first deliverable is a [Go benchmark](#go-benchmark) for several changes to an existing program. Use it to compare existing editing tools with edits that check the source revision and expected behavior. Build Gergo Core only if the study identifies an important failure that practical Go checks leave open and a specific language rule could address. Go is the first planned output if Core proceeds. Data pipelines are a separate test of whether a result transfers.

**First hypothesis.** When the target revision changes during a Go task, reapplying the edit and rechecking it will recover more valid change sequences than strict rejection, while preserving the same behavior requirements. Measure the gain and full cost on changing-revision runs. On stable revisions, check that acceptance and cost stay within limits set in advance. Use pilot data to set the smallest worthwhile gain, the stable-run margin, and the cost limit before the main study.

[Roadmap](roadmap.md) · [Glossary](glossary.md) · [Research library](research-library.md)

## 1. Idea, scope, and research questions

An agent should be able to find the relevant part of a program, propose a bounded change, and report what was checked, under which assumptions, and what remains unknown. A local view can still miss a wider effect. A person should be able to review the change in Git and, once export exists, take over the result with normal Go tools.

Useful outcomes include a Go tool, a small language core whose behavior can be checked, a benchmark for sequences of changes, or a combination. Report meaningful results even when they show no benefit. Measure the contribution of each part before crediting the whole language. [Type-constrained code generation](https://doi.org/10.1145/3729274) · [SWE-agent](https://papers.nips.cc/paper_files/paper/2024/hash/5a7c947568c1b1328ccc5230172e1e7c-Abstract-Conference.html) · [Agentless](https://doi.org/10.1145/3715754)

| ID | Research question | Comparison and measure | What would weaken the idea |
|---|---|---|---|
| F1 | What helps agents finish a safe edit when the target revision changes? | Compare strict rejection and reapply-and-recheck using the same structured edits and final checks. Keep strong text and symbol editors as reference workflows. Report changing and stable runs separately. | Rechecking recovers few valid edits, raises behavior regressions, or costs too much. On stable runs, check for a drop in acceptance or a rise in cost beyond the agreed limit. |
| F2 | Do stated types, effects, and contracts make important errors cheaper to find? | Run the same candidates through different checks. Measure early detection, correct code that is rejected, unknown cases, and the cost of maintaining the rules. | Fewer type errors with no reduction in behavior errors, or repeated costs from false rejections and maintenance. |
| F3 | Does a new way to write Gergo add value? | Compare Gergo text with direct typed input and a familiar notation over the same language rules, facts, and checker. Add a renamed version of the familiar notation to test the cost of unfamiliar syntax. Give each option the same documentation and example budget. | The study rules out a benefit large enough to matter. A wide interval leaves the question open. |
| F4 | Can a team leave Gergo and still maintain code with the same behavior? | Compare the reference interpreter and built Go code with independent expected results. Ask an outside maintainer to change the export in clean CI. Measure compatibility, review time, help, and dependencies. | Unexplained changes in behavior, or a maintainer who needs Gergo or its author to make the change. |
| F5 | Does the benefit last over time and apply beyond the demo? | Use private tasks in which agents inherit their own code. Run separate replays from a working revision. Test two areas outside data engineering and report the data test separately. Let independent practitioners choose some tasks. | Gains appear only on the first change, with one model, or in a carefully selected part of the task. |

F1 needs no new language. An annotated Go baseline can also test F2. F3 needs an alternative way to write the same program and should be reported separately from the product comparison. Additional output targets and multiple agents editing together need their own tests and budgets.

### Design principles

- **Canonical syntax.** Define one preferred way to write each language construct. Keep extra forms only when they serve a clear purpose.
- **Explicit semantics.** Make the rules for program behavior clear. State how the language handles cases such as missing values, errors, and effects outside the program.
- **Intent-first.** Give programmers and agents a direct way to state what the code should do, what it must preserve, and what it expects from callers. Make contracts and expected behavior part of the language.
- **Machine-readable diagnostics.** Give compiler errors stable codes and structured details, such as the location and the rule that failed. Agents can use this information to identify the problem, propose a fix, and check it.
- **Verifiability.** Design the language so that tools can check whether code meets stated requirements. Report which properties were checked, how they were checked, and what remains unknown.
- **Context locality.** Give agents the code, contracts, and relevant dependencies they need to understand and change a specific part of the system. Flag changes that may affect other parts or need more context.
- **Token efficiency.** Reduce the total number of model tokens needed to complete and check a task. Count the prompts, code, tool results, and retries across the full task.

#### How to test the seven principles

**All seven can be tested in Go before Gergo Core.** For syntax, semantics, intent, and verification, the Go tests measure a specific convention or tool. Gergo Core would let us test what changes when the language itself defines or enforces the rule. Diagnostics, context locality, and token efficiency can be measured directly in the Go tool and its workflow.

Use the booking and file-format cases in section 4. Compare each pair on the same task and start from equivalent revisions. Use the same model, time and spending limits, and independent acceptance tests. Run each alternative in a fresh session. Give agents the same tools and information except where the experiment deliberately changes them. Repeat across tasks and report uncertainty. Before the main study, set the smallest gain worth pursuing and the largest acceptable drop in correctness. Record incomplete and failed attempts. A serious behavior regression stops the affected claim.

##### 1. Canonical syntax

- **Example.** Use early returns for booking rejections. An equivalent version puts the successful path inside nested conditions.
- **Go experiment.** Prepare two versions of the same starting code. In one, use the same style for each rejection. In the other, mix the two valid Go styles. Give the agent the same request to add a cancellation rule. Keep formatting, behavior, and final checks the same. Measure how many changes pass the acceptance tests on the first attempt and how many repair attempts each accepted change takes. Look for more first-attempt passes or fewer repairs with the same final acceptance rate.
- **With Gergo Core.** Compare a surface with one form against a surface with two forms over the same rules and checks. This tests the language's syntax separately from a Go style convention.

##### 2. Explicit semantics

- **Example.** A booking expires when `now` reaches its deadline. Pass `now` into the rule so the caller can see that the decision depends on time.
- **Go experiment.** Compare a rule that takes `now` as an input with an equivalent rule that reads time through a shared clock. Both versions use the same clock values in tests and start with the same behavior. Ask the agent to add a grace period. Measure the share of edits that fail any hidden test just before, at, or just after the deadline. Check that the overall acceptance rate holds as boundary errors fall.
- **With Gergo Core.** Test whether the compiler rejects a direct clock read inside a pure rule and still accepts a rule that receives time as an input.

##### 3. Intent-first

- **Example.** When a confirmed booking is cancelled, offer the slot to the person who has waited longest. Retrying the same cancellation must never create a second offer.
- **Go experiment.** Give one group of runs these requirements in a plain-text note and the other the same requirements in structured fields linked to the function. Ask both to add a retry path. Keep the rules, examples, normal feedback, and independent tests the same. Measure how many edits pass the new retry cases and all existing priority and duplicate-offer cases. A useful result is a higher share of edits that meet both sets of requirements.
- **With Gergo Core.** Test whether a contract in the language adds value over the same contract stored next to Go code. Give both versions equivalent checks so that the comparison measures where and how the contract is expressed.

##### 4. Machine-readable diagnostics

- **Example.** A call passes a string where a deadline value is required. The diagnostic gives a stable error code, the source location, and the expected and actual types.
- **Go experiment.** Take the same set of real build errors and present each as either plain text or structured JSON. Give both forms the same facts, including the code and location. Measure the share of errors fixed on the first attempt without a behavior regression. Also count repair attempts and time to an accepted fix. A useful result is more correct first fixes or faster repair at the same acceptance rate.
- **Before Core.** The Go tool can test the feedback format directly. Reuse the same measure for future Gergo diagnostics.

##### 5. Verifiability

- **Example.** A place and time may have at most one active booking, even after a retry. A checker explores all request sequences up to a stated length for a small test setup.
- **Go experiment.** Run the same set of valid and deliberately flawed Go changes through ordinary tests, then through the same tests plus the bounded checker. Include flaws that appear only after several steps, such as a cancellation followed by a retry. Use independent expected results to label the changes. Count flawed changes that pass, valid changes that are blocked, and extra check time. Look for fewer missed violations at an acceptable cost and false rejection rate. Record the length limit and treat longer sequences as unchecked.
- **With Gergo Core.** Test whether language rules make the same property cheaper or easier to check. Compare coverage and report the assumptions behind any proof.

##### 6. Context locality

- **Example.** When changing how a versioned file is read, the agent needs the reader, its format rules, and the callers that still use the old version.
- **Go experiment.** Give both groups the same repository access. One starts with normal search. The other starts with a small bundle containing the reader, its contract, and known callers. Either can look up more code. Include a task with a dependency the bundle cannot resolve. Measure how much source text the model receives, how often it asks for more context, and how many edits break an old caller. Look for less source text with no material drop in acceptance. Count missed dependencies separately from cases the tool correctly flags as uncertain.
- **Before Core.** Build and test the bundle from Go code. Use the same compatibility cases to judge any later Gergo tooling.

##### 7. Token efficiency

- **Example.** A checker can repeat the entire task summary after every attempt. A shorter response can give the same one-time summary up front and return only the new result on later calls.
- **Go experiment.** Run the same change sequence with both response styles. Keep the facts, call options, and limits the same. Count model input and output tokens across all runs, including instructions, source, tool replies, and retries. Divide the total by the number of sequences that pass the independent tests and review. Report that number and the acceptance rate for each option. If no sequence passes, report total tokens and zero passes. A useful result is fewer tokens per accepted sequence with no material drop in acceptance.
- **Before Core.** Measure the full Go workflow now. Apply the same accounting when comparing Gergo syntax with other ways to express the same program.

## 2. Proposed rules for the first Gergo core

These rules describe a proposed first profile, not an implemented language standard. Record changes and open decisions with a version. A syntax example can change without changing the meaning of the program.

| Area | Rule for the first profile | Later or open |
|---|---|---|
| Modules and bindings | Use named modules, explicit imports, and visible public signatures. Bindings cannot change. Resolve names before evaluation and report missing or ambiguous symbols. | Local type inference can be added without making public interfaces implicit. Broad support for generics waits for a use case. |
| Values and types | Use booleans, text, fixed-width signed integers, records, closed variants, and finite ordered lists. Values cannot change in the language, even if a backend shares storage internally. | Text values are equal when they match exactly in the specified Unicode representation for data exchange. Add normalization and language-specific sorting as separate operations if needed. |
| Absence and errors | Use `Option<T>` for presence or absence and `Result<T,E>` for a successful value or named error. Match all cases in a closed variant. Separate technical failures in the host from domain decisions. | Say which variant names and error codes are public and what an old client does with unknown values. |
| Evaluation and numbers | Pure functions give a deterministic result. Evaluate arguments from left to right. Evaluate only the chosen branch. Boolean operations short-circuit. Integer overflow and division by zero have an explicit typed error. | Avoid implicit conversions and target-specific rounding. Define currency and dates with explicit units, ranges, rounding, and calendar rules when introduced. |
| Termination | The first fragment has no unrestricted recursion or unbounded loops. It works on finite structures. Reaching a time or memory limit produces a separate technical result. | Termination does not promise that execution fits every machine's resources. |
| Effects and the host | The core has no implicit clock, randomness, network, database, or process access. The host can supply facts and act on a typed action proposal. | Test real Go integration. The host owns idempotency, transactions, and production guarantees until a specific Gergo profile models and tests them. |
| Contracts | A contract can specify a type, precondition, postcondition, invariant, or boundary to the host. Conditions in the first profile are pure and have a clear result or error. The edit protocol distinguishes a code change from a contract change. | Decide how a failed public precondition is reported before the pilot. Add formal verification only where its coverage and cost make sense. |
| Observable behavior | Compare result values or tags, error codes, explicit order, and typed action proposals. Test the reference interpreter and the built output against independently written examples. | A new target says which features it supports directly, emulates, or cannot support. It also states which behavior it promises to preserve. |

For example, adding one to the largest supported integer must give the declared overflow error in both the interpreter and the Go export. A normal negative result after wraparound in Go or a panic would be a defect. A booking rejection is also distinct from a storage adapter failure. [Testing Dafny](https://doi.org/10.1145/3533767.3534382) · [Go specification](https://go.dev/ref/spec)

Report checks per claim. Use `PROVEN` for a proof under stated assumptions, `RUNTIME_CHECKED` for an installed runtime check, `TESTED` for named tests, `UNKNOWN` when evidence is insufficient, and `UNSUPPORTED` when the profile does not cover the feature. A broken required property stops the edit. Decide in advance whether an unknown required property stops the edit or goes to a human. An unchanged contract file does not establish that the business intent is correct. [IronSpec](https://www.usenix.org/conference/osdi24/presentation/goldweber)

## 3. Architecture and component responsibilities

### Dual-interface design

The compiler supports two equally important workflows. **Build software.** Check the program and produce something that can run. Gergo starts with a reference interpreter and later uses the Go toolchain to build exported code. **Answer questions about software.** Give people and agents read-only access to types, contracts, known callers, and diagnostics from the same compiler rules.

For the prototype, keep readable source and approved contracts in Git as the source of truth. The compiler builds a typed view for the selected revision and build settings. A query names that revision and returns known facts together with any gaps. An agent can propose a structured edit against the same revision. The compiler checks the edit and shows a normal source diff for review. Keep comments and text outside the change intact. Start with the parser, type checker, semantic queries, and structured diagnostics. Add native optimization if a measured need appears.

For example, an agent changing `CancelBooking` can ask which callers and contracts it must consider. If the tool cannot resolve some callers, it says which part of the answer is uncertain. The agent can then propose a new function body. Type checks can catch a wrong return type. An independent behavior test can catch a duplicate offer after a retry.

Keep graph-first authoring an open research question. Later, compare writing text with submitting typed expressions and symbol references. Give both the same language rules, information, and checks. Measure correct accepted changes and the full cost of making them. This comparison can run while the source in Git remains readable text.

### Components and checks

```mermaid
flowchart LR
    Repo["Source and contracts in Git"] --> Index["Symbols, types, and impact"]
    Index --> Queries["Read-only queries and structured diagnostics"]
    Index --> API["Agent edit protocol"]
    API --> Candidate["Isolated candidate tied to a revision"]
    Candidate --> Check["Checks and independent tests"]
    Repo --> Core["Typed Gergo IR for the language experiment"]
    Candidate --> Core
    Core --> Interpreter["Reference interpreter"]
    Core --> Go["Go code generator and Go build tools"]
    Interpreter --> Check
    Go --> Check
    Check --> Review["Reviewable diff and check report"]
    Review --> Publish["Conditional publication"]
```

Git source and approved contracts are authoritative within each repository. The symbol index, typed syntax tree, and intermediate representation (IR) come from a versioned snapshot. The Go baseline can use the editing protocol and checks without the Gergo IR. Introduce language rules behind the same protocol so that the alternatives remain comparable. [Hazelnut](https://www.cs.cmu.edu/~comar/hazelnut-popl17/) · [Verified program merge](https://doi.org/10.1145/3276535) · [Language Server Protocol](https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/#workspaceEdit) · [Git reference updates](https://git-scm.com/docs/git-update-ref)

| Component | Responsibility and interface | First acceptance test |
|---|---|---|
| Source layer and symbol index | Read the exact project revision and build profile. Report ID, signature, contracts, source location, and dependencies with their level of certainty. Preserve comments and limit edits to intended spans. | Test a rename, move, similar declarations, and an uncommitted dependency change. Mark or reject ambiguous matches. |
| Query interface | Answer read-only questions about one revision. Return known facts with source locations and report any gaps. Make results available before a full build, even if some other code is unfinished. | Given a known caller and a call the tool cannot resolve, report the known caller and mark the answer as incomplete. Return the revision checked. |
| Semantic core and reference interpreter | Parse, resolve names, and type-check into a typed tree and small IR. Run the defined fragment with a deterministic result. | Run two saved examples with stated inputs and contracts. Write the expected cases independently of the interpreter. |
| Edit protocol and command-line tool | Provide `inspect`, `propose`, `check`, `preview`, and `apply`. Start with `replace_body` and a separate way to change a contract. Editors and agent platforms can use adapters later. | A valid patch, outdated base, wrong scope, changed protected contract, dependency change, and interrupted run each have clear results. A rejection leaves the managed reference as it was. |
| Checker and effect boundary | Check types, symbols, scope, and revision locally. Check behavior using the stated tests or another named method. Reject implicit input and output in the pure core. | Accept an alternative valid solution. Reject a type-correct change that breaks a domain rule. An unknown host call never counts as proven. |
| Go target profile | Translate values and errors into readable Go. Record the generator, formatter, built artifact, and versions in the export manifest. A small documented adapter can sit outside the exported pure core. | Build and test with a fixed Go version without Gergo, a model key, or a separate Gergo service. Compare the interpreter, built Go, and independent expected results across edge and version cases. |
| Benchmark, runner, and data | Use a task sample, isolated runs, fixed budgets, and event logs. Keep the evaluator and private expected results separate from agents and prototype teams. | An outsider can reproduce the score for a public demonstration from a saved run. Private test cases stay outside the codebase and agent context before the main study. |
| Open-source packaging | Provide installation, version rules, onboarding, conformance cases, and a way to export and leave. Document each supported integration as a profile. | An outsider can run the demo and make a compatible change from a fresh clone. Record who takes ownership after handover. |

**Publication rules.** Run the checks on the exact candidate built from the target revision that will receive the write. Record the base commit, candidate commit, protected contracts, build inputs, and check report. Update the target only if it still points to that base. A reapply or merge creates a fresh candidate and check report. If the target moves again after the check, the update must fail. This covers source publication. The host, deployment, and database have their own state changes. [Verified program merge](https://doi.org/10.1145/3276535) · [Git reference updates](https://git-scm.com/docs/git-update-ref)

**The two roles of Go.** Go is the first comparison language and the first proposed source export. The implementation language is a separate choice. Go is reasonable for the small editing tool. Use whichever language lets the team keep the reference interpreter small and easy to check. Test conformance before promising more targets. Give SQL a separate relational profile when the transfer test needs it. [Testing Dafny](https://doi.org/10.1145/3533767.3534382) · [Verified SQL translation](https://doi.org/10.1145/3527327) · [Go specification](https://go.dev/ref/spec)

## 4. Areas of work and experiments

| Area | First sequence of changes | Behavior to preserve |
|---|---|---|
| D1. State, primary | Add a waiting list to a booking engine in an existing Go repository. Change cancellation, then test a rule change during a retry or restart. | No double booking, clear priority, stable errors, and a safe result when the same request repeats. Include an old client and a Go adapter in at least one test sequence. |
| D2. Compatibility, primary | Add a variant or field to a versioned file or message format. Preserve old readers when the task requires it. | Defined round-trip behavior, stable errors, and version transitions. Let the Go baseline use suitable existing schema tools. |
| D3. Data, secondary | Change a source schema, the meaning of one output row, or a business rule in a batch transformation. Recalculate historical data. | Rules for NULL, duplicates, keys, row grain, and rule versions. Report SQL support separately. [Verified SQL translation](https://doi.org/10.1145/3527327) · [SQL test suites](https://aclanthology.org/2020.emnlp-main.29/) |

Run three experiments. The **product comparison** lets well-equipped Go and the available Gergo package use their best realistic setups. The **editing comparison** varies how the agent submits a change, while holding the notation, information, and final checks fixed. The **notation comparison** holds the IR, capabilities, information, and checker fixed. Test any new language rule as a separate intervention, with annotated Go or a simpler domain model as a possible control. [SWE-agent](https://papers.nips.cc/paper_files/paper/2024/hash/5a7c947568c1b1328ccc5230172e1e7c-Abstract-Conference.html) · [ChopChop](https://doi.org/10.1145/3776708) · [Gobra](https://doi.org/10.1007/978-3-030-81685-8_17)

The primary measure is the share of complete non-data sequences that independent reviewers accept within fixed time and spending limits. Include old requirements and handover where required. For cost per accepted sequence, count all model, computing, and human costs, including failed attempts and manual rescue. If no sequence passes, report the cost and zero deliveries. Track individual steps, unsupported cases, sound or false rejections, serious errors, review time, and changes in dependencies.

Pair alternatives on the same task. Record the main comparison, unit of analysis, dependencies, budget, smallest valuable gain, and tolerance for regressions before the main run. Freeze the private task set. Test the evaluator with incorrect variants and different valid solutions. Run both inherited agent sequences and replays from a fixed working version. Account for repeated runs and revisions that share a repository or task. Use another environment or model family to check the result. Report uncertainty if the evidence supports either decision. [EvalPlus](https://proceedings.neurips.cc/paper_files/paper/2023/hash/43e9d647ccd3e4b7b5baab53f0368686-Abstract-Conference.html) · [Equivalence tests](https://doi.org/10.1177/1948550617697177) · [Study design and statistical power](https://doi.org/10.1037/xge0000014) · [FeatureArc (preprint)](https://arxiv.org/abs/2610.37434) · [Coding evaluation report](https://openai.com/index/separating-signal-from-noise-coding-evaluations/)

### Go benchmark

The [benchmark handbook](bench/README.md) includes a runnable public Go practice task, a worked score, and the proposed benchmark architecture. The [first revision pilot](bench/pilot/README.md) replays two changes on a fixed `robfig/cron` release. Use these examples to check the workflow before choosing the main-study tasks.

Choose a small, maintained Go repository with a license that permits sharing the benchmark. Start with a few realistic sequences of changes and a second-agent handover. For example, a booking sequence can add a waiting list, change cancellation, and then handle a retry without creating a duplicate offer. Choose the first sequence with the repository or task owner.

Publish practice tasks, fixed starting revisions, replay points, and instructions to run them. Keep the main study tasks and expected results private. Use independent behavior tests that accept different correct solutions. Check the tests with known failures, such as a second offer after a retry. The runner records outcomes, attempts, tool and model versions, time, and tokens. Start with a dry run and confirm that all workflows can complete the tasks. Use repeated pilot runs to estimate variation across tasks and the effort needed for review. Then decide how many distinct tasks, repositories, and model families the main study needs. A first pilot in one repository describes that setting.

### Go experiment on text patches and structured edits

Compare editing interfaces and revision policies separately. Pilot unified diffs and exact-text replacement on the practice tasks. Set the text baseline for each model before using the private tasks. [Research and tools for the Go comparison](research-library.md#research-and-tools-for-the-go-comparison)

- **Text editing.** Submit changes with the chosen text format. Use `gopls` for code facts.
- **Existing structured editing.** Use an existing editor such as Serena to change code by symbol, such as a named function or type.
- **Strict rejection.** Prepare and check the structured edit on its original revision. If the target moves, stop and report a stale edit. The agent can start a new proposal within the shared retry budget.
- **Reapply and recheck.** Use the same structured edit and scope. If it can be reapplied to the new revision, create a fresh candidate and run the same checks on it. If the target moves again after the check, stop. Record conflicts, check failures, and retry cost.

Use the same tasks, model versions, available code facts, contracts, final tests, and time, token, retry, and tuning limits. Document which read and write tools each workflow can use. Route all writes through the assigned editing interface. Give every workflow the same allowed edit scope, including imports or helper declarations where the task needs them. Count unsupported operations and required human help. Start paired runs from the same revision. In some runs, apply a planned change after the agent inspects the code and before it tries to apply its edit. Include cases where the new revision changes a dependency and cases where the change is unrelated. Review the diffs in the same format and hide which tool produced them.

Score the whole sequence, including the second agent's follow-up. Use changing-revision runs for the main estimate. Report unrelated and dependency changes separately. Use stable revisions to check for regressions in acceptance and cost. Acceptance requires independent tests and review against fixed criteria. Measure accepted sequences, unsafe updates, valid edits blocked, review time, and total cost. Count all attempts and report uncertainty across tasks, repos, and models. The revision-policy comparison uses the same [Go contracts](bench/pilot/go-contracts.md) on both sides. Test the effect of early contract feedback separately, with the same independent final checks. [Kjellberg et al. on compiler feedback and its limits](research-library.md#compiler-feedback-for-coding-agents)

## 5. Organization, ownership, and infrastructure

| Role | Owns | How to share the work |
|---|---|---|
| Language design | Semantics, the specification, compatibility, and open language questions. | Can be combined with compiler work at the start. |
| Compiler and tools | Interpreter, IR, Go generator, edit protocol, and migration effort. | One lead builder and another reviewer for publication and target conformance. |
| Evaluation | Study plans, fair comparisons, private test cases, and independent scoring. | Can stop a weak research claim. The person optimizing an approach should not decide its result alone. |
| Pilot | Real tasks, requirements, and owners of business and operational decisions. | Let requirement and operations owners decide their parts. Ask someone else to check alternative valid solutions. |
| Open-source maintenance | Contributions, releases, examples, maintenance, and handover. | Practice making and withdrawing a release with a second maintainer before promising support. [Programming language adoption](https://doi.org/10.1145/2509136.2509515) · [Open-source project survival](https://doi.org/10.1109/ESEM.2019.8870181) |

Three people can cover these five jobs. Record responsibilities and decisions in the project change log and public design proposals where possible. A change to language meaning needs an example, a compatibility assessment, and a conformance case. The repository uses [MPL-2.0](LICENSE) and has a [contribution guide](CONTRIBUTING.md). Before any Go export ships, state the terms for generated files and identify any Gergo code they include. Someone other than the founder should be able to build or withdraw a release from the written guide.

Start with `bench/` for the public tasks and runner. Add `tools/edit/` if the Go comparison needs new code. Add `spec/`, `core/`, `targets/go/`, and `conformance/` if the corresponding milestones proceed. Store private tasks, expected answers, future requests, and sensitive logs in a separate space with restricted access.

A fresh clone should build and run public test cases without a model key. Continuous integration (CI) runs specification, conflict, and Go conformance tests in a fixed environment. Model runs have a separate spending limit. Record the run ID, code and data hashes, model and date, tool versions, budget, outcome, and measurement log. Label failed runs and configuration changes. Collect approved data and publish a reviewable package where possible. A saved replay can demonstrate the evaluation even if a model changes or disappears. It cannot reproduce every new model output. [Coding evaluation report](https://openai.com/index/separating-signal-from-noise-coding-evaluations/) · [ACM SIGSOFT empirical standards](https://www2.sigsoft.org/EmpiricalStandards/)

## 6. Milestones and decisions

| Milestone | Deliverable | Acceptance |
|---|---|---|
| **M0. Common foundation** | Decision owners, chosen Go repository, research library, task briefs, and pilot plan. | Someone outside the project can assess the first task. Record ownership, resource limits, and quality requirements. |
| **M1a. First deliverable: Go benchmark** | Public practice tasks, reproducible runner, private main-study tasks, and independent behavior tests. | An outsider can run a practice sequence. Tests accept different correct changes and catch deliberate failures. |
| **M1b. Go comparison** | Text and symbol baselines, separate tests of strict rejection and recheck, and a main-study plan fixed in advance. | Compare complete sequences and handover. Report changing and stable revisions separately. List important failures that still occur. |
| **M2. Study the contribution of the language** | A reference interpreter, shared typed core, and experimental text for one remaining problem from M1. | The remaining problem is a testable hypothesis. At least two alternatives can express the same accepted cases. Keep the interpreter separate from the evaluator. |
| **M3. First Go export** | Readable, buildable Go, an export manifest, and conformance cases. | Built Go agrees with the interpreter and external expected results. An outsider changes the export in a clean Go setup. A serious mismatch puts support on hold. |
| **M4. Follow-up studies** | Repeat the useful comparisons in more settings. Run a separate data test and any language experiment that passed the M2 decision. | Freeze tasks and model conditions. Report coverage, uncertainty, and real review and host work. Say where the evidence applies. |
| **M5. Open release and next decision** | Reproducible artifacts, a conformance profile, a guide, and a decision. | An outsider reproduces the demo. A second maintainer builds and withdraws a test release. Any new target, wider effect model, or multi-agent editing gets a separate case and acceptance test. |

### Decision rules for Gergo Core

Set the smallest worthwhile gain, cost ceiling, and acceptable regression limits after the pilot and before the main study. Keep the editing tool if the evidence supports a worthwhile gain within those limits. If the results rule out a worthwhile gain, stop that line of tool work and publish the findings. If the range of plausible results still includes both decisions, report the result as inconclusive. A serious flaw stops the guarantee it affects.

Start Gergo Core only when the Go study finds a recurring, important failure that existing tools and a practical Go checker leave open. Name the language rule that could address it and agree on a test before building the core. If Go tools solve the problem, continue with the benchmark and the useful Go work. If the core proceeds, test its rules separately from its syntax and require a successful handover to Go before making a language release.

## 7. First project decisions

| Decision | What is needed |
|---|---|
| Which existing repository and first task? | A repository owner, a real follow-up, one deliberate failure case, and an independent acceptance case. |
| What result would justify a new language? | Cost of the current Go workflow, at least one recurring class of error, and expected implementation and maintenance costs. Set the threshold before the main study. |
| What is the boundary of the first contract? | Public outcomes, an owner, permitted changes, and a counterexample. Decide how a failed precondition is reported before coding the core. |
| Who reviews, publishes, and takes over? | Named responsibilities across maintainers, evaluators, and pilot owners. Plan private test access and handover. |
