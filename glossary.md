<!-- SPDX-License-Identifier: MPL-2.0 -->

# Gergo glossary

**Version 0.1 · Working definitions · 4 December 2026**

This glossary defines how Gergo uses technical terms. The [project plan](project-plan.md) proposes the rules for the first language profile. The [research library](research-library.md) gives sources and explains their limits.

## Language and program structure

| Term | Meaning in Gergo |
|---|---|
| **Agent-first development** | Design a language and tools so that coding agents can read, change, check, and hand over programs. Measure completed, reviewable changes within a set budget. |
| **Surface language** | The form a person or agent uses to express a program. Examples include text, an edit to a syntax tree, and structured input. Different forms can express the same meaning. |
| **Syntax** | The rules that define well-formed source text or structured input. |
| **Semantics** | The rules that define what a program means. These include values, errors, evaluation order, and interactions with the host. |
| **Canonical text** | A versioned standard form for writing or formatting a program. Programs with the same behavior can still have different canonical text. |
| **Semantic profile** | A named and versioned set of language rules, types, and guarantees for a limited part of the language. |
| **Source of truth** | The authoritative artifact people edit and use to produce other artifacts. After a permanent handover, the Go project can become the source of truth. |
| **Concrete syntax tree (CST)** | A tree that represents the exact form of the source. A lossless CST keeps details such as comments, punctuation, and spacing. |
| **Abstract syntax tree (AST)** | A tree of expressions and declarations. A typed AST also identifies types and symbols where they are known. |
| **Intermediate representation (IR)** | A form between source code and a later compiler stage. A typed IR carries language rules and properties that a checker or code generator can use. |
| **Semantic index** | A list of symbols, types, contracts, references, and known dependencies derived from a snapshot. It can say that some effects of an edit are unknown. |
| **Symbol and symbol ID** | A declared item such as a function or type, and an identifier that refers to it under defined revision rules. Moving or replacing a declaration may require a new lookup. |
| **Algebraic data type (ADT)** | A type made from combinations of fields, such as a record, and choices among cases. With a closed set of cases, the checker can confirm that a match covers them all. |
| **Option and Result** | `Option<T>` says whether a value is present. `Result<T,E>` carries either a successful value or a named error. The profile defines how to encode them across systems. |
| **Pure function** | A calculation that gives the same result for the same explicit input and has no observable side effects. |
| **Effect, port, and host** | An effect is an interaction outside the calculation. A port is the declared way to request it. The host, such as a Go service, performs the action. |
| **Observable behavior** | What a stated contract requires others to observe. Examples include a result, error code, order, compatibility, or a proposed action. |

## Changes, guarantees, and export

| Term | Meaning in Gergo |
|---|---|
| **Intent** | What the task owner wants to achieve and preserve. Some of it can be expressed in rules and examples. Some remains in a plain-language description. |
| **Contract** | Stated duties and guarantees with a named owner. Check that the contract covers what matters before checking whether the code follows it. |
| **Precondition and postcondition** | A condition the caller must meet and a property the implementation promises for a stated outcome. |
| **Invariant** | A property that must hold in every state within a stated boundary. For example, a booking system must have at most one active booking for the same place and time. |
| **Structured edit** | A change addressed to a program element and its conditions, such as a function body, symbol ID, and protected interface. It also produces a normal source diff for review. |
| **Implementation change and contract change** | An implementation change is expected to preserve the contract. A contract change explicitly proposes new terms and needs its own review, version, and possibly a compatibility path. |
| **Base revision, snapshot, and candidate** | The starting revision, the exact content and build inputs checked, and the proposed end state. A commit ID alone may omit build inputs that affect the result. |
| **Build profile** | The build inputs recorded with a revision, such as the Go toolchain, operating system, CPU architecture, build tags, and module files. The first pilot records its fixed inputs and runs with a local toolchain. |
| **Stale edit** | An edit whose expected base has changed. Reject it or rebuild and check it against the current state. |
| **Semantic conflict** | Two edits together break expected behavior even when they are in different files and their text merges cleanly. |
| **Impact analysis** | A check of affected callers, tests, clients, and contracts. Report whether an effect is known, estimated, or unknown. |
| **Validation and verification** | Validation is a broad check against stated requirements and inputs. Verification checks a specific property by a named method. State whether the method was a type check, a test, or a proof. |
| **Claim status** | `PROVEN` means a proof under stated assumptions. `RUNTIME_CHECKED` means a check is installed for execution. `TESTED` refers to named test cases. `UNKNOWN` means there is not enough evidence. `UNSUPPORTED` means the feature is outside the profile. A known violation is reported as a failure. |
| **Reference interpreter** | A small executable model of the language rules. Compare it with the compiled output and test it separately against independent expected results. |
| **Backend, target profile, and emitter** | A backend produces output for a target. Its profile states supported, emulated, and unsupported features and guarantees. The emitter produces a target form, such as readable Go source. |
| **Lowering and source export** | Lowering turns a program representation into a more concrete form under stated rules. Source export writes a target program. The target compiler can then build it. |
| **Conformance and differential testing** | Conformance means meeting a stated profile. Differential testing compares results from different implementations. Shared errors can pass such a comparison. |
| **Handover and permanent takeover** | Handover lets another agent or person continue the work. Permanent takeover moves ownership and the source of truth to the exported artifact. |

## Research and decisions

| Term | Meaning in Gergo |
|---|---|
| **Change sequence** | A series of related tasks in which earlier code and decisions affect later changes. |
| **Baseline and comparison type** | A baseline is the comparison setup, such as ordinary Go with a language server and the same tests. A product comparison measures complete setups. A component comparison isolates one choice. |
| **Test oracle and expected result** | The oracle decides if an outcome meets a requirement. The expected result is the accepted property, data, or reference it checks. A good oracle can accept different correct implementations. |
| **Test mutant** | A deliberately wrong variant, such as a reversed waiting-list priority. It shows whether the test recognizes that error. |
| **Holdout** | Tasks or repositories kept out of development until the evaluation. Report tests on a model held out from tuning separately. |
| **Replay from a fixed revision** | Run a later task from a documented working revision. This shows how the task performs from the same base, alongside the sequence that inherits the agent's own code. |
| **Preregistration** | A public or dated plan for the main question, comparison, tasks, analysis, budget, and decision. Record and explain changes made after registration. |
| **Coverage and unsupported cases** | Coverage is the share of planned tasks or features a setup can handle. Report unsupported cases and count them by the rule set before the product comparison. |
| **Smallest worthwhile effect** | The smallest improvement judged in advance to justify the extra cost. Set it from the pilot economics and use it to interpret uncertainty. |
| **Practical equivalence** | Evidence that the difference is smaller than a margin chosen in advance. A wide interval or a result that is not statistically significant does not establish equivalence. |
| **Stopping rule** | A decision set in advance for stopping, rolling back, or pausing a test, release, or claim. A safe refusal may be the right result for an ambiguous task. |
| **Replay, outside reproduction, and new test** | A replay uses saved artifacts. Outside reproduction means another person obtains the result with the documented setup. A new test asks the question in a different environment or sample. Say which one actually happened. |

A policy that worked in three test cases is **tested in those three cases**. A translation can be **proven under stated assumptions** within a defined fragment. A property outside that fragment may **remain unknown**. Keep those claims separate.

Change definitions through a versioned decision. Update examples, profiles, and benchmarks when a definition changes the expected behavior.
