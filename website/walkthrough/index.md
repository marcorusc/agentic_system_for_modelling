# From question to model

A project goes through the same stages in the same order. At each one the agents do the technical
work, and they stop when a choice needs you.

```mermaid
flowchart TD
    Q["1. The question<br/>specification and validation targets"]
    D{"Do you have data?"}
    DA["2. Data<br/>proposals you approve"]
    N["3. The network<br/>NeKo"]
    L["4. Literature review<br/>PubMed"]
    T{"Is the topology ready?"}
    R1(["Two independent reviews,<br/>then your approval"])
    F{"ON/OFF states<br/>or quantities?"}
    B["5a. Boolean dynamics<br/>MaBoSS"]
    O["5b. ODE model<br/>BioMASS"]
    R2(["Two independent reviews,<br/>then your approval"])
    R4(["Two independent reviews,<br/>then your approval"])
    M{"Do you need a tissue?"}
    P["6. Multicellular configuration<br/>PhysiCell"]
    R3(["Two independent reviews,<br/>then your approval"])
    S(["Stop and checkpoint"])

    Q --> D
    D -- "yes" --> DA --> N
    D -- "no" --> N
    N --> L --> T
    T -- "revise" --> N
    T -- "yes: export" --> R1 --> F
    F -- "ON/OFF" --> B
    F -- "quantities" --> O
    B -- "topology issue" --> N
    B --> R2 --> M
    M -- "yes" --> P --> R3 --> S
    M -- "no" --> S
    O --> R4 --> S

    click Q href "question/" "1. The question"
    click DA href "data/" "2. Data, or no data"
    click N href "network/" "3. The network"
    click L href "literature/" "4. Literature review"
    click B href "boolean/" "5a. Boolean dynamics"
    click O href "ode/" "5b. ODE model"
    click P href "multicellular/" "6. Multicellular configuration"
    click R1 href "reviews/" "Reviews and approvals"
    click R2 href "reviews/" "Reviews and approvals"
    click R3 href "reviews/" "Reviews and approvals"
    click R4 href "reviews/" "Reviews and approvals"
```

Each box opens its stage page; the same links are in the table below. You can also do both
branches: Boolean and ODE models are then built in separate sessions and compared. Only the
Boolean model goes on to the multicellular configuration. An ODE model can also start without a
network, from a Text2Model file or from reactions you state.

## The stages at a glance

| Stage | What you get | Tool behind it | Your main decision |
|---|---|---|---|
| [1. The question](question.md) | A written question, scope, key molecules, readouts and the results the model must reproduce | none | The question, its boundaries, and which results are essential |
| [2. Data, or no data](data.md) | Analyses of public data or your own measurements, returned as proposals with source and units | data analyst | Which proposals are used |
| [3. The network](network.md) | A network of interactions built from curated databases such as SIGNOR or OmniPath, with a record of how it was assembled | NeKo | The database, the search settings, and which interactions to keep, remove or add |
| [4. Literature review](literature.md) | One report per interaction, checked against PubMed for existence, direction and context | PubMed | Keep, remove or flag a contested interaction |
| [5a. Boolean dynamics](boolean.md) | A model in which each molecule is ON or OFF, simulated for wild type and perturbations | MaBoSS | Outputs, initial state, perturbations and readouts |
| [5b. ODE model](ode.md) | A model with continuous concentrations and reaction rates, whose parameters can be fitted to your measurements | BioMASS | The reactions, every value and unit, and which fitted values you accept |
| [6. Multicellular configuration](multicellular.md) | A tissue-level simulation set-up in which cells use the Boolean model to decide behaviours | PhysiCell / PhysiBoSS | Domain, cells, substrates and couplings, each value with its unit |
| [Reviews and approvals](reviews.md) | Two independent reports on each stage, and your recorded approval | scientific reviewer, reproducibility auditor | Whether the stage is ready to hand over |

## Four words used on every page

Session
:   One working copy of a model inside one tool. NeKo, MaBoSS, PhysiCell and BioMASS each issue
    their own session ID, and `CURRENT_STATE.md` links every session to the one it came from.

Handoff
:   The file a stage exports for the next stage, for example the Boolean rules NeKo exports for
    MaBoSS. It is copied into the repository and hashed. See [Handoffs](../workspace/handoffs.md).

Gate
:   A check that must pass before the next stage starts: both reviews are finished and your
    approval of exactly that export is recorded.

Approval
:   Your decision, recorded in `DECISIONS.md` with your own words. It covers one exact version
    of the network or model; a later edit needs a new one.

## How one stage goes

1. You describe your goal or answer a question.
2. The orchestrator proposes the next step and lists the choices that need you.
3. You decide.
4. A specialist does the work and returns a summary with the exact files it produced.
5. The orchestrator checks the result, records it, and tells you what decision comes next.

Every stage page has the same four parts: what you ask, what the agents do, what you decide and
what is written. The agents are described in [The team](../agents/index.md), the files in
[State files](../workspace/state-files.md).

## The example on these pages

The pages follow one small example through both branches: three genes (TP53, MDM2, CDKN1A),
input tables written for the test, and the gates, reviews and records the project rules require
(without Git checkpoints). The quoted exchanges are shortened; session IDs and hashes are cut.
Exchanges and figures come from several test runs of this same example in December 2026.

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## Next

[Start with the question :material-arrow-right:](question.md){ .md-button .md-button--primary }
[Prompt examples](../guides/prompts.md){ .md-button }
