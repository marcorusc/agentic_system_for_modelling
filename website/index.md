# Agentic system for biological modelling

You bring a biological question. A team of AI agents builds the model with you, stage by stage, and writes down every decision you make.

```mermaid
flowchart LR
    Q([Your question]) --> S[Specification]
    S --> N[Signalling network<br/><small>NeKo</small>]
    N --> L[Literature review<br/><small>PubMed</small>]
    L --> B[Boolean dynamics<br/><small>MaBoSS</small>]
    L -. optional .-> O[ODE model<br/><small>BioMASS</small>]
    B --> P[Multicellular configuration<br/><small>PhysiCell</small>]
    D[(Your data<br/><small>optional</small>)] -.-> N
    D -.-> B
    D -.-> O
    D -.-> P
    classDef you fill:#e6f4f7,stroke:#0e7490,color:#155e75;
    class Q,D you;
```

<div class="grid cards" markdown>

-   :material-flask-outline: **I am a biologist**

    ---

    You describe your system, review what is proposed and make the scientific decisions. No programming is needed.

    [See a whole project, step by step](walkthrough/index.md)

-   :material-chart-bell-curve-cumulative: **I am a computational biologist**

    ---

    You want to know which tools run underneath, what is recorded and how a model moves from one tool to the next.

    [Agents](agents/index.md) · [Handoffs](workspace/handoffs.md)

-   :material-rocket-launch-outline: **I want to try it**

    ---

    Clone the repository, run the setup once and describe your question. Claude Code and Codex are supported.

    [Install](start/install.md) · [Your first session](start/first-session.md)

-   :material-source-branch: **I want to contribute**

    ---

    You want to extend the framework: a skill, a guard, a script, a new backend version.

    [Join the project](contribute/index.md)

</div>

## What you get, stage by stage

| Stage | What you get | Tool behind it |
|---|---|---|
| **Specification** | Your question, scope, molecules, readouts and the results the model must reproduce, in writing | none |
| **Signalling network** | A network of interactions between your molecules, built from curated databases, with the record of how it was assembled | NeKo |
| **Literature evidence** | One report per interaction, checked against PubMed for existence, direction and context | PubMed |
| **Boolean dynamics** | A model where each molecule is ON or OFF; wild type, knockouts and drug-like perturbations compared under matched settings | MaBoSS |
| **ODE model** (optional) | Continuous concentrations and reaction rates, with parameters fitted to your measurements | BioMASS |
| **Your data** (optional) | Analyses of public datasets or your own tables, returned as proposals you approve | data analyst |
| **Multicellular configuration** | A tissue-level set-up in which each cell runs the Boolean model to decide its behaviour | PhysiCell, PhysiBoSS |

## How it works, in one picture

```mermaid
flowchart LR
    R([You]) <--> O[Orchestrator<br/>plans, asks, records<br/>has no modelling tools]
    O <--> F[(State files,<br/>runs, evidence)]
    subgraph Specialists
        direction TB
        NC[network-curator · NeKo]
        LR[literature-reviewer · PubMed]
        BD[boolean-dynamics-modeler · MaBoSS]
        OD[ode-modeler · BioMASS]
        MC[multicellular-configurator · PhysiCell]
        DA[data-analyst · guarded scripts]
    end
    subgraph Reviewers
        direction TB
        SR[scientific-reviewer · read-only]
        RA[reproducibility-auditor · read-only]
    end
    O --> Specialists
    O --> Reviewers
    classDef you fill:#e6f4f7,stroke:#0e7490,color:#155e75;
    class R you;
```

<div class="grid cards" markdown>

-   :material-account-voice: **You talk to one assistant**

    ---

    The orchestrator plans the work with you and sends each technical task to a specialist. It cannot change a model itself.

-   :material-lock-outline: **Each specialist has one tool**

    ---

    The network curator sees only NeKo, the Boolean modeller only MaBoSS, and so on. A specialist cannot move the project to the next stage.

-   :material-check-decagram-outline: **Nothing moves without you**

    ---

    Exploring is free. Changing the model or passing it to the next stage waits for your approval, recorded in your own words.

-   :material-file-document-multiple-outline: **Everything is written down**

    ---

    Decisions, sessions, evidence and results live in plain files in the project folder, not in the chat. See [State files](workspace/state-files.md).

</div>

## What it will not do

!!! warning "Limits to keep in mind"

    - **It does not invent biology.** No made-up interactions, parameter values, units or references. When something is unknown, it says so and asks you.
    - **A simulation that runs is not proof.** A model that reproduces a result is a hypothesis consistent with that result.
    - **It does not run tissue simulations.** It prepares PhysiCell configuration files and can compile a PhysiCell project with them; you run the simulation.
    - **ODE models have limits.** Parameters can be fitted to measurements, but the framework does not prove they are identifiable, and ODE models are not coupled to PhysiCell.
    - **Data never enter a model on their own.** Every dataset, mapping and fitted value is shown to you first.

## Where to go next

| You want to | Go to |
|---|---|
| Install it and start | [Install](start/install.md), then [Your first session](start/first-session.md) |
| See a complete project | [Walkthrough](walkthrough/index.md) |
| Know what to type | [Prompt examples](guides/prompts.md) |
| Understand the files in your project folder | [Folder structure](workspace/structure.md) and [State files](workspace/state-files.md) |
| Know what is planned | [Roadmap](roadmap.md) |

The current release is **1.3.1**, tested with `mcp-biomodelling-servers` 2.7.1. Changes are listed in the [changelog](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/CHANGELOG.md).
