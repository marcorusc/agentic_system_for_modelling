# 3. The network

The network curator builds a signalling network from interaction databases with NeKo; you decide
what stays in it.

```mermaid
flowchart TB
    subgraph BUILD["1. Build"]
        direction LR
        S["Seeds, database,<br/>search settings"] --> B["network-curator<br/>builds with NeKo"]
        B --> R["Report: nodes,<br/>interactions, signs"]
    end
    subgraph CURATE["2. Curate, export, review"]
        direction LR
        D{"Your curation<br/>decisions"} -- "needs evidence" --> L["Literature review"]
        L --> D
        D -- "remove, set a sign,<br/>add an interaction" --> C["Curated network"]
        C --> E["Export for MaBoSS<br/>or BioMASS"]
        E --> V(["Two reviews,<br/>then your approval"])
    end
    BUILD --> CURATE
```

<div class="grid cards stage-parts" markdown>

-   :material-comment-question-outline: **What you ask**

    ---

    The seed genes, the database, and the search settings: how far to look for connecting
    molecules (`max_len`), signed interactions only (`only_signed`), the path and consensus
    policies.

-   :material-robot-outline: **What the agents do**

    ---

    The [network-curator](../agents/network-curator.md) opens a fresh NeKo session, reports
    the settings in effect, builds, and returns the network. Inspecting is free; changing the
    topology needs your instruction.

-   :material-gavel: **What you decide**

    ---

    Which interactions to keep, remove, or add from the literature; what to do with unsigned
    ones; the output nodes and the context text of the export.

-   :material-file-document-multiple-outline: **What is written**

    ---

    `runs/network-curator/<session>/` with the report, the network file (SIF) and its history;
    a row in the session registry of `CURRENT_STATE.md`; your decisions in `DECISIONS.md`.

</div>

## The toy network, as built

<figure markdown>
  ![Toy network as NeKo built it](../assets/figures/network_built.svg)
  <figcaption>Three nodes and five interactions; two of them came back bimodal, that is, the
  database holds both an activating and an inhibiting sign for them.</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

!!! example "From the toy run: the report and the choice"

    **Orchestrator:** The NeKo build is done and captured: 3 nodes, 5 edges, one component, but
    two of the five edges are bimodal, which blocks any BNET/handoff export until you decide on
    them. [...] Remove them: this needs your authorization and no evidence report. [...]

    **Orchestrator (same message):** Set a sign: this is a `manual-literature` edit, and [...]
    each edge [needs] its own evidence report with supporting PMIDs. [...] Mix the two, edge
    by edge.

    **You:** Remove both bimodal edges [...]. I authorize that removal. No literature review.
    [...] I accept the three remaining signed edges and their rules as database-default.

## After curation, and the exported rules

<figure markdown>
  ![Toy network after curation](../assets/figures/network_curated.svg)
  <figcaption>The same network after the two bimodal interactions were removed: two activations
  and one inhibition remain.</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

<figure markdown>
  ![Network of the exported Boolean rules](../assets/figures/network_rules.svg)
  <figcaption>The Boolean rules exported for MaBoSS, drawn as a network: one arrow per regulator
  of each rule.</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

A figure like these is a derived view of a captured file. It is never evidence and never a model
artifact.

## Where each interaction comes from

Every final rule and every manually changed interaction carries a provenance label in `DECISIONS.md`.

| Label | Meaning |
|---|---|
| `database-default` | Imported from the database. Not a literature claim |
| `manual-literature` | Added or re-signed by you, with its own evidence report, supporting PubMed IDs and your approval |
| `data-derived` | Comes from an approved data proposal or one of your sources. An association, never a mechanism claim |

## Things to know

!!! note "A session ends with its run"

    A NeKo session does not outlive the curator's run. A later edit or export happens in a new
    session, restored from the captured network file only when you authorize it. The new session
    is registered as derived from the old one and needs its own approvals.

!!! note "A build from seeds also connects them"

    Building from seeds always runs NeKo's built-in completion among the seeds. In the toy run
    the reproducibility auditor found that the first record said "no completion"; the
    orchestrator corrected it with a new decision entry.

!!! warning "The export is not yet an approval"

    The export for the next stage (Boolean rules for MaBoSS, or a graph for BioMASS) is made
    only when you ask for it. The [two reviews](reviews.md) read that exported file, and you
    approve it afterwards.

## Next

[4. Literature review :material-arrow-right:](literature.md){ .md-button .md-button--primary }
[5a. Boolean dynamics](boolean.md){ .md-button }
[5b. ODE model](ode.md){ .md-button }
