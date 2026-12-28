# 5a. Boolean dynamics

In a Boolean model each molecule is ON or OFF. MaBoSS simulates many trajectories and reports
how often each node is ON, in wild type and under the perturbations you name.

```mermaid
flowchart TB
    subgraph RUNS["1. Simulate"]
        direction LR
        H["Approved network export<br/>Boolean rules"] --> G{{"Gate"}}
        MP["Data mapping<br/>optional, approved by you"] --> G
        G --> M["boolean-dynamics-modeler<br/>runs MaBoSS"]
        M --> R["Runs: wild type<br/>and perturbations"]
        R --> C["Validation criteria<br/>passed or failed"]
    end
    subgraph READ["2. Read and decide"]
        direction LR
        D{"Your reading"} -- "topology issue" --> N["Back to the network"]
        D -- "refine named rules" --> RF["New run with<br/>the modeller"]
        D -- "sign off" --> E["Export for PhysiCell"]
        E --> V(["Two reviews,<br/>then your approval"])
    end
    RUNS --> READ
```

<div class="grid cards stage-parts" markdown>

-   :material-comment-question-outline: **What you ask**

    ---

    The output nodes, the initial state (what is ON at the start), the perturbations to
    simulate, and the run settings such as duration, number of trajectories and seed.

-   :material-robot-outline: **What the agents do**

    ---

    The orchestrator runs the gate. The
    [boolean-dynamics-modeler](../agents/boolean-dynamics-modeler.md) imports the approved
    export, sets only what you named, and runs wild type and perturbations under matched settings.

-   :material-gavel: **What you decide**

    ---

    Outputs, initial state, perturbations, summary readouts such as "proliferation" and their
    rules; how your data map onto model nodes; whether the results are signed off.

-   :material-file-document-multiple-outline: **What is written**

    ---

    `runs/boolean-dynamics-modeler/<session>/` with trajectories and run records, each run
    under its own run ID; criteria and results in `VALIDATION_PLAN.md`; approvals in `DECISIONS.md`.

</div>

## The toy runs

<figure markdown>
  ![Boolean trajectories of the toy model](../assets/figures/boolean_trajectories.svg)
  <figcaption>Probability that each node is ON over model time in six scenarios: the control and
  the two knockouts (top row), and the same three with CDKN1A held off (bottom row).</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

- **Control:** the three nodes settle near one half.
- **MDM2 held off:** TP53 and CDKN1A rise to 1.
- **TP53 held off:** CDKN1A rises to 1; the other two stay OFF.
- **Bottom row:** with CDKN1A held off, every node ends OFF. These are the reference runs the
  comparison method needs.

The time axis has no unit: none was declared for this model, and units are never inferred.

## From data to runs: the mapping

When perturbations and expected results come from [data](data.md), the orchestrator drafts a
mapping file and discusses every row with you before any run.

| Part of the mapping | Plain meaning | In the toy run |
|---|---|---|
| Context | The background the model runs in | `ctl`: no perturbation; `nullref`: CDKN1A held at 0 |
| Perturbation | What is changed, in model terms | C1: MDM2 held off; C2: TP53 held off |
| Readout | The node that is read | CDKN1A |
| Criterion | The expected direction, with a margin | T_C1: rise; T_C2: drop |

!!! example "From the toy run: specifying and reading the runs"

    **You:** C1 maps to the model node MDM2 held off for the whole run; C2 maps to the model
    node TP53 held off for the whole run. The CDKN1A readout is the model node CDKN1A. [...]
    Initial state for every run: TP53 on with probability 1, MDM2 off, CDKN1A off. [...] Draft
    the mapping, show me its rows and come back for my approval of the exact file.

    **Orchestrator:** The six MaBoSS runs completed without a tool error; criterion T_C1 passed
    and T_C2 failed, the failure you said to expect. Nothing was tuned [...]. T_C2 fails
    because CDKN1A goes up, not down, when TP53 is held off. That is the consequence of
    removing the TP53 → CDKN1A edge that you accepted.

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

A failed criterion stays failed in the records. It is not tuned away, and going on with it is
your decision, stated in your approval.

## Changing the model at this stage

| You want | What it takes | Label in `DECISIONS.md` |
|---|---|---|
| A summary node such as "apoptosis" | You name it with its rule, rates and initial probability | `readout` |
| A better fit to a validation target | You name the nodes and the target; only their existing regulators are recombined; every variant tried is recorded | `fitted-for-dynamics` |
| A new node or interaction | Back to [the network](network.md) and its evidence review | The label of its source, for example `manual-literature` |

Any such edit makes the earlier review and approval out of date: the stage is reviewed and
approved again. See [Reviews and approvals](reviews.md).

## Things to know

!!! note "Results first, export second"

    A MaBoSS session ends with its run. The export for PhysiCell is made in a new session that
    imports the same approved rules, repeats the approved settings and must report the same
    model revision as the runs you saw.

!!! warning "A passing check is not a proof"

    Each target is recorded as passed, failed or incomplete; an incomplete check never counts
    as a pass. Even a full pass means the model is consistent with those observations. It does
    not prove the mechanism.

## Next

[6. Multicellular configuration :material-arrow-right:](multicellular.md){ .md-button .md-button--primary }
[Reviews and approvals](reviews.md){ .md-button }
[Back: literature review](literature.md){ .md-button }
