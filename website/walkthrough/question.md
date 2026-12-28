# 1. The question

Before any model exists, you and the orchestrator write down what the model is for and which
results it must reproduce.

```mermaid
sequenceDiagram
    participant You
    participant O as Orchestrator
    participant F as State files
    You->>O: Your question, your sources in inputs/
    O->>You: Proposed scope, readouts, validation targets, open choices
    You->>O: Your decisions
    O->>F: Specification, assumptions, data dictionary, validation plan
```

<div class="grid cards stage-parts" markdown>

-   :material-comment-question-outline: **What you ask**

    ---

    You state the biological question and point to your sources in `inputs/`: papers, tables,
    gene lists, measurements. Ask which decisions are needed from you.

-   :material-robot-outline: **What the agents do**

    ---

    The orchestrator proposes a scope (molecules, cell type, conditions) and validation targets,
    marks what it is unsure of, and writes the agreed text to the state files.

-   :material-gavel: **What you decide**

    ---

    The question and its boundaries; which molecules, cell type and conditions are in scope;
    which experimental results the model must reproduce; Boolean, ODE or both.

-   :material-file-document-multiple-outline: **What is written**

    ---

    `MODEL_SPEC.md`, `ASSUMPTIONS.md`, `DATA_DICTIONARY.md`, `VALIDATION_PLAN.md` and
    `VALIDATION_CRITERIA.yaml`. Your source files stay in `inputs/`.

</div>

## What the specification holds

| File | What it contains |
|---|---|
| `MODEL_SPEC.md` | The question, scope, molecules, mechanisms, model type, inputs, outputs and limitations |
| `ASSUMPTIONS.md` | Assumptions, with accepted and proposed ones kept separate |
| `DATA_DICTIONARY.md` | Identifiers, units, sources and versions. Units are never guessed: you state them |
| `VALIDATION_PLAN.md`, `VALIDATION_CRITERIA.yaml` | What the model must reproduce, and later the result of each check |

A validation target is a result the model should reproduce, for example "knocking out B prevents
activation of C" or "under drug Y, proliferation turns OFF". More on each file in
[State files](../workspace/state-files.md).

## What a first exchange looks like

!!! example "From the user guide"

    **You:** I study how EGFR inhibition affects apoptosis in lung adenocarcinoma cells. My key
    results are in `inputs/our_paper.pdf`. Help me write the specification and tell me which
    decisions you need from me.

    **Orchestrator:** proposes a scope and a list of validation targets drawn from your paper,
    marks anything it is unsure of, and asks you to confirm the readouts, the database for the
    network, and which results are essential to reproduce.

!!! example "From the toy run"

    **Orchestrator:** `MODEL_SPEC.md` and the objective in `CURRENT_STATE.md` are still empty.
    May I write this into `MODEL_SPEC.md`: "Software test: toy Boolean model of the p53-MDM2
    loop (seeds TP53, MDM2, CDKN1A) [...]; no scientific conclusions"?

    **You:** Yes, write that sentence into MODEL_SPEC.md.

    **Orchestrator (later):** `VALIDATION_PLAN.md` declares no criterion for the topology stage.
    Does the stage proceed to review without one, or do you want a criterion declared first?

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

The toy run started from a one-sentence specification. In a real project this is the stage
where the validation targets are written: the reviewers later use the validation plan as their
acceptance criterion.

## Boolean, ODE or both

| You want to know | Model form |
|---|---|
| Which molecules end up ON or OFF, in wild type and under perturbations | [Boolean dynamics](boolean.md) |
| Quantities over time, with concentrations and reaction rates | [ODE model](ode.md) |

The orchestrator compares your objective, observables, available measurements and time scales
before it recommends one form or both. Your choice is recorded in `MODEL_SPEC.md` and
`DECISIONS.md`.

## Good habits at this stage

<div class="grid cards" markdown>

-   :material-check-circle-outline: **Do**

    ---

    - Say which experiments matter most and which papers are your primary sources.
    - Name the readouts, for example proliferation and apoptosis as measured by two markers.
    - Ask "What decisions do you need from me?".

-   :material-close-circle-outline: **Avoid**

    ---

    - Giving a number or a unit you do not have. Say it is unknown; it stays a labelled
      hypothesis until you approve it.
    - Leaving a value in the chat only. A source the model cites must be a file in `inputs/`.

</div>

## Next

[2. Data, or no data :material-arrow-right:](data.md){ .md-button .md-button--primary }
[Back to the overview](index.md){ .md-button }
