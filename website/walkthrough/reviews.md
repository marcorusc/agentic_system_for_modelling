# Reviews and approvals

Between two stages, two independent agents read what was produced, and then you approve one
exact file. Only after that can the next specialist start.

```mermaid
sequenceDiagram
    participant You
    participant O as Orchestrator
    participant SR as Scientific reviewer
    participant RA as Reproducibility auditor
    participant N as Next specialist
    O->>SR: The exported file, its path and hash
    O->>RA: The exported file, its path and hash
    SR-->>O: Report
    RA-->>O: Report
    O->>You: Both reports, the limitations, the exact file to approve
    You->>O: Approval, in your words
    O->>O: Gate check on the records
    O->>N: Task, only if the gate passes
```

| Reviewer | What it checks |
|---|---|
| [Scientific reviewer](../agents/scientific-reviewer.md) | Whether the claimed conclusions follow from the specification, the exact files, the evidence reports, the accepted assumptions and your decisions. The validation plan is its acceptance criterion |
| [Reproducibility auditor](../agents/reproducibility-auditor.md) | The session and its lineage through the records, and whether the tools, versions, settings, inputs, seeds and outputs needed to reproduce the claim are written down |

Both can only read. They cannot run a model, change a file or approve anything, and a check
they could not make is reported as unverified, never as a pass.

## The four parts

<div class="grid cards stage-parts" markdown>

-   :material-comment-question-outline: **What you ask**

    ---

    Nothing special: the reviews are part of every stage transition. You can also type
    `/validate-stage`.

-   :material-robot-outline: **What the agents do**

    ---

    Each reviewer returns a recommendation: no blocking findings, revision required, or
    blocked. The orchestrator compares the two reports and separates blocking issues from
    limitations.

-   :material-gavel: **What you decide**

    ---

    Whether this exact export, with the listed limitations, goes to the next stage. A
    recommendation from a reviewer is not your approval.

-   :material-file-document-multiple-outline: **What is written**

    ---

    `runs/scientific-reviewer/<id>/report.md` and `runs/reproducibility-auditor/<id>/report.md`;
    a review record and an approval record in `DECISIONS.md`; the handoff status in
    `CURRENT_STATE.md`.

</div>

## What an approval binds to

| It names | Example from the toy run |
|---|---|
| The session | The full NeKo session ID |
| The exact file | The captured handoff, by path and hash |
| The version | NeKo history state 1; for MaBoSS, the model revision |
| The outputs, in order | TP53, MDM2, CDKN1A |
| The next stage | `boolean-dynamics` |
| Your words | Quoted in the record as the authorization |

!!! example "From the toy run: an approval and its gate"

    **You:** Stage approval: yes. I approve NeKo session [...], history state 1, artifact [...],
    outputs TP53, MDM2, CDKN1A in that order, with the context text as exported, for the
    downstream stage boolean-dynamics, with the limitations you listed.

    **Orchestrator:** The topology approval is recorded and the gate passes [...]:
    `"passed": true, "downstream_stage": "boolean-dynamics"`.

    **Orchestrator (one stage later, before the approval):** The gate for the multicellular
    stage currently refuses, as it should before your approval.

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## After a later edit

| What changed after the review | What happens |
|---|---|
| An interaction, a rule, a readout or a rate | The earlier review and approval no longer apply: new reviews, new approval |
| The file was exported again | New reviewer runs on the new file |
| Only interactions added, removed or re-signed in a reviewed network export, same session and same nodes | No new reviews. A script lists the exact differences, you approve that list, and it is recorded as a `stage_delta` |
| More than 5 interactions changed since the last full review, or the node set changed | The full review again |

The orchestrator never describes such a difference itself: the list you approve is the script's
output. The exact rules are in the
[validate-stage skill](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/skills/validate-stage/SKILL.md).

## Things to know

!!! note "The gate is checked twice"

    The orchestrator runs the gate and quotes its result to you. When it starts the next
    specialist, a hook checks the same records again and refuses the task if they do not match.

!!! note "A stage without a criterion"

    If the validation plan declares no criterion for a stage, the orchestrator asks you whether
    the stage proceeds without one and records your answer before the reviews.

!!! note "An interrupted review is not a review"

    In the ODE test run the machine went to sleep and both reviewer runs were killed. No
    review was recorded for them; the orchestrator started two new runs on the same file.

!!! warning "What an approval is not"

    A review, a passing gate and a model that runs are not biological validation. The approval
    says that you accept this exact version, with its listed limitations, as the basis of the
    next stage.

At each stage transition, `/checkpoint-model` saves the state as a local Git checkpoint. Where
the records live is on the [State files](../workspace/state-files.md) page.

## Next

[Back to the overview](index.md){ .md-button .md-button--primary }
[The team](../agents/index.md){ .md-button }
[Prompt examples](../guides/prompts.md){ .md-button }
