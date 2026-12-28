# 2. Data, or no data

Data are optional. When you bring them, they reach a model only as a proposal or a mapping that
you have seen and approved.

```mermaid
flowchart LR
    Q{"What do you have?"}
    Q -- "raw omics, microscopy,<br/>public datasets" --> DA["data-analyst<br/>hashed proposals"]
    Q -- "papers, small tables" --> OR["Orchestrator<br/>seeds or mapping file"]
    Q -- "nothing" --> NO["You name the seeds<br/>and settings yourself"]
    DA --> AP{{"Your approval"}}
    OR --> AP
    AP --> NK["NeKo: seed genes"]
    AP --> MB["MaBoSS: perturbations,<br/>expected results"]
    AP --> OD["BioMASS: measurements<br/>for calibration"]
    AP --> PC["PhysiCell: values<br/>with units"]
    NO --> NK
```

<div class="grid cards stage-parts" markdown>

-   :material-comment-question-outline: **What you ask**

    ---

    An analysis of public data (for example DepMap, GEO or TCGA) or of files in `inputs/`,
    and what you want back: seed genes, perturbations, expected results or a measurement table.

-   :material-robot-outline: **What the agents do**

    ---

    The [data-analyst](../agents/data-analyst.md) works in its own guarded folder and returns
    tables, figures and proposals, each with source and units. Its analysis methods come
    from the K-Dense scientific skills. It never changes a model.

-   :material-gavel: **What you decide**

    ---

    Which proposals are used, and what to do with values the source does not state. The
    model receives exactly the proposals you approve.

-   :material-file-document-multiple-outline: **What is written**

    ---

    `runs/data-analyst/<session>/` with outputs, `manifest.json`, `proposals/` and
    `handoff.json`; your approval in `DECISIONS.md`; one row per product in `DATA_DICTIONARY.md`.

</div>

## Which route your material takes

| You have | Who reads it | How it reaches a model |
|---|---|---|
| Raw omics, microscopy, public datasets | data-analyst | An approved proposal, cited by session, proposal ID and hash |
| Small tables, stated observations | Orchestrator | A seeds or mapping file in which every row cites your file and a locator such as "Fig. 3B" |
| Papers | Orchestrator, or the literature reviewer for interaction evidence | The same seeds or mapping file, or [evidence reports](literature.md) |
| Your own Boolean rules file (BNET) | Boolean modeller | A recorded standalone approval of that file, then MaBoSS |
| Nothing | Nobody | You name the seeds and settings yourself; they are recorded as your decisions |

A measurement or observation stated only in the conversation cannot be cited as a source: save
it as a file under `inputs/` first. The exact formats are in the
[data workflow](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/data-workflow.md).

## The proposals that reach a model

| Proposal | Goes to | Used for |
|---|---|---|
| `seed_genes` | NeKo | The starting genes of the [network](network.md) |
| `perturbations` | MaBoSS | Conditions to simulate in the [Boolean model](boolean.md) |
| `validation_targets` | MaBoSS | Results the Boolean model is expected to reproduce |
| `ode_measurements` | BioMASS | Measurements to fit [ODE parameters](ode.md), each row marked `fit` or `holdout` |

The analyst can also return `initial_states`, `parameters` and `time_course` proposals. They are
shown to you like the others, but no route carries them into a model on their own.

Values for the [multicellular configuration](multicellular.md) are cited the same way, from a
file in `inputs/` or an approved proposal, in the design and projection files of that stage.

## What a real exchange looks like

!!! example "From the toy run: asking"

    **You:** `inputs/live_test/genes.csv` [...] columns gene, score; five rows; scores have no
    unit. I want the three highest-scoring genes as a seed_genes proposal. [...] No downloads,
    no external database.

    **Orchestrator:** Stage 1 is done and received [...]. Nothing has been written to shared
    state yet. P1, seed_genes: TP53, MDM2, CDKN1A. EGFR and MAPK1 were not selected. [...]
    The analyst filled these required columns with the most literal allowed value and raised
    each as a decision item [...]. Do you approve P1, P2 and P3 exactly as hashed above?

!!! example "From the toy run: approving"

    **You:** I approve P1, P2 and P3 [...] as they stand, accepting D1 to D5 as filled. How the
    perturbations and the readout map to model nodes stays open until the mapping step.

    **Orchestrator:** Your data approval is recorded [...], the three products are in
    `DATA_DICTIONARY.md`.

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## Things to know

!!! note "An approved proposal is fixed"

    Your approval names the handoff file and its hash. To change or withdraw a proposal, the
    analysis is run again as a new data session with a new handoff.

!!! note "The receive check comes first"

    After the analyst finishes, the orchestrator runs a receive check on the session. It shows
    you proposals only after that check prints `RECEIVED <session> OK`. If the check fails, it
    relays the reason to you and repairs nothing.

!!! warning "Availability and privacy"

    The data-analyst runs on Claude Code only and is installed with `--with-data`. Some sources
    need you: DepMap release files are downloaded by you into `inputs/`. If your data are
    unpublished, never push the repository to a public remote; the framework never pushes.

## The no-data route

In the ODE branch of the toy run there was no data session for the network: the researcher
named the three seed genes in the first message. The request to the network curator then carries
no data line, and the rest of the workflow is unchanged.

## Next

[3. The network :material-arrow-right:](network.md){ .md-button .md-button--primary }
[Back: the question](question.md){ .md-button }
