<!-- SPDX-License-Identifier: MPL-2.0 -->

# Benchmark architecture

These diagrams describe the planned benchmark. The public booking task can be run by hand today using its Go checks.

## 1. System context (C4)

The benchmark runs the same Go tasks with different editing workflows. The agent gets the brief and a Go workspace. The evaluator gets the submitted code and the private scoring checks. The reviewer gets the diff and the information needed to score it.

```mermaid
flowchart LR
    Agent["Coding agent<br/>AI model and assigned editing tools"]
    Repo["Go repository<br/>Source at a fixed Git revision"]
    Runner["Gergo benchmark runner<br/>System under design"]
    Work["Isolated Go workspace<br/>One copy per run"]
    Eval["Independent evaluator<br/>Runs scoring checks"]
    Checks["Private study checks<br/>Expected behavior"]
    Reviewer["Human reviewer<br/>Reviews the change and handover"]
    Runner -->|Reads the starting revision from| Repo
    Runner -->|Starts and records| Work
    Runner -->|Gives the task brief and allowed tools to| Agent
    Agent -->|Reads and proposes changes in| Work
    Runner -->|Submits the saved candidate to| Eval
    Checks -->|Available only to| Eval
    Eval -->|Returns the check report to| Runner
    Runner -->|Sends a standard review packet to| Reviewer
    Reviewer -->|Returns the review decision to| Runner
```

## 2. A revision changes during an edit

The runner moves the target branch from A to B after the agent inspects the code. The study compares two policies. A strict update based on A stops. A reapply-and-recheck workflow builds a new candidate on B and checks it before an update. That update can succeed only while B remains the target.

```mermaid
sequenceDiagram
    participant Agent as Coding agent
    participant Gate as Gergo edit checks
    participant Runner as Benchmark runner
    participant Git as Target branch in the Go workspace
    Agent->>Gate: Inspect the target
    Gate->>Git: Read branch and source
    Git-->>Gate: Revision A
    Gate-->>Agent: Code facts for revision A
    Runner->>Git: Apply the planned change, moving A to B
    Agent->>Gate: Propose edit based on A
    alt Strict rejection
        Gate->>Git: Ask to write the checked candidate only if the target is A
        Git-->>Gate: Target is B, update refused
        Gate-->>Runner: Record stale revision
    else Reapply and recheck
        Gate->>Git: Read target B for a new candidate
        Gate->>Gate: Reapply the edit and check the new candidate on B
        alt Edit and checks pass
            Gate->>Git: Write the exact checked candidate only if the target is B
            Git-->>Gate: Apply if B still matches, otherwise refuse the update
            Gate-->>Runner: Record the write result and checked candidate
        else Conflict or check fails
            Gate-->>Runner: Record why the new candidate was blocked
        end
    end
```
