# The team

One orchestrator talks to you; eight agents each do one bounded job with one tool and report back to it.

```mermaid
flowchart LR
    R(["You, the researcher"]) <--> O["Orchestrator<br/>main session, no modelling tools"]
    O --> NC["network-curator<br/>NeKo"]
    O --> LIT["literature-reviewer<br/>PubMed"]
    O --> BD["boolean-dynamics-modeler<br/>MaBoSS"]
    O --> OD["ode-modeler<br/>BioMASS, optional"]
    O --> MC["multicellular-configurator<br/>PhysiCell"]
    O --> DA["data-analyst<br/>guarded scripts, optional"]
    O --> SR["scientific-reviewer<br/>read-only"]
    O --> RA["reproducibility-auditor<br/>read-only"]
    O <--> S[("State files, runs/, evidence/")]
```

<div class="grid cards" markdown>

-   :material-sitemap-outline: **Orchestrator**

    ---

    The main session: plans with you, sends each task to the right agent and records your decisions.

    [Open the page](orchestrator.md)

-   :material-graph-outline: **network-curator**

    ---

    Builds and curates the signalling network with NeKo.

    [Open the page](network-curator.md)

-   :material-book-search-outline: **literature-reviewer**

    ---

    Checks each interaction against PubMed and writes one evidence report per edge.

    [Open the page](literature-reviewer.md)

-   :material-toggle-switch-outline: **boolean-dynamics-modeler**

    ---

    Simulates the approved network as a Boolean model with MaBoSS, wild type against mutations.

    [Open the page](boolean-dynamics-modeler.md)

-   :material-chart-line: **ode-modeler**

    ---

    Writes the model as reactions and differential equations with BioMASS. Optional.

    [Open the page](ode-modeler.md)

-   :material-hexagon-multiple-outline: **multicellular-configurator**

    ---

    Writes the PhysiCell configuration of the tissue and its cells. It never runs the simulation.

    [Open the page](multicellular-configurator.md)

-   :material-table-search: **data-analyst**

    ---

    Retrieves and analyses data with the K-Dense scientific skills, and returns proposals for you to approve. Claude Code only.

    [Open the page](data-analyst.md)

-   :material-flask-outline: **scientific-reviewer**

    ---

    Checks that the conclusions of a stage follow from the specification and the evidence.

    [Open the page](scientific-reviewer.md)

-   :material-check-decagram-outline: **reproducibility-auditor**

    ---

    Checks that a stage can be traced and repeated from the recorded files and hashes.

    [Open the page](reproducibility-auditor.md)

</div>

## Words used on these pages

Brief
:   The bounded task text the orchestrator sends to one agent for one run.

Session
:   One model held by a modelling server, with its own ID. NeKo, MaBoSS and PhysiCell sessions end with
    the run and only exported files survive; a BioMASS session can be used again by a later run.

Handoff
:   The typed, hashed export one stage passes to the next ([handoffs](../workspace/handoffs.md)).

Gate
:   The check of the recorded reviews and of your approval before a downstream agent may start.

## Who may change what

| Agent | Modelling tool | What it may change | What it never does |
|---|---|---|---|
| [Orchestrator](orchestrator.md) | none | The shared state files (records through `scripts/state.py`); its summaries under `runs/orchestrator/` | Call a modelling tool; run data scripts |
| [network-curator](network-curator.md) | NeKo | The network of its NeKo session, only as the brief explicitly requests | Mutate the topology on its own judgement; export a handoff without your approval |
| [literature-reviewer](literature-reviewer.md) | PubMed | Write-once evidence reports under `evidence/reports/` | Change any model; infer support from a title |
| [boolean-dynamics-modeler](boolean-dynamics-modeler.md) | MaBoSS | The configuration of its MaBoSS session: the outputs, initial states, parameters and mutations the brief names | Choose outputs or initial states; change a rule outside rule refinement |
| [ode-modeler](ode-modeler.md) | BioMASS | Reactions, evidence records, configuration and revisions of its BioMASS session, within the authorized scope | Fit parameters; infer units; delete or close a session |
| [multicellular-configurator](multicellular-configurator.md) | PhysiCell | The configuration of its PhysiCell session, from the approved design and projection | Execute PhysiCell; invent a unit or a parameter |
| [data-analyst](data-analyst.md) | none (guarded `Bash` and `Write`) | Scripts, outputs and proposals inside its own `runs/data-analyst/<session>/` | Decide a data-to-model choice; state a mechanism from an association |
| [scientific-reviewer](scientific-reviewer.md) | none (`Read`, `Grep`, `Glob`) | Nothing | Retrieve new literature; approve; choose the next stage |
| [reproducibility-auditor](reproducibility-auditor.md) | none (`Read`, `Grep`, `Glob`) | Nothing | Rerun software or recompute a hash; approve |

## Three rules

!!! note "Each specialist sees only its own server"

    Each modelling specialist starts its own server inline in its definition and sees only
    that server. A missing server returns `blocked`; another one is never substituted.

!!! warning "The orchestrator has no modelling tools"

    The main session must see no NeKo, MaBoSS, PhysiCell or BioMASS tool, and stops if it
    does. `python3 scripts/check_isolation.py` checks the configuration.

!!! note "Specialists cannot delegate, write shared state or advance a stage"

    A specialist returns its report as its final message. Only the orchestrator writes the
    shared state files, and each stage transition needs your recorded approval.

The policy is [`CLAUDE.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/CLAUDE.md) (Claude Code) and [`AGENTS.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/AGENTS.md) (Codex).
