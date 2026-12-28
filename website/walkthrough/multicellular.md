# 6. Multicellular configuration

The last stage prepares a tissue-level PhysiCell set-up in which each cell carries the Boolean
model. It is built in two approved steps: first the structure, then the couplings and values.

```mermaid
flowchart TB
    subgraph SA["Stage A: the structure"]
        direction LR
        D0["Discovery<br/>cycle models on offer"] --> DS["Design file<br/>your approval"]
        DS --> A["Build<br/>the structure"]
        A --> RA(["Two reviews,<br/>your approval"])
    end
    subgraph SB["Stage B: couplings and values"]
        direction LR
        PJ["Projection file<br/>your approval"] --> B["Replay, apply<br/>the entries"]
        B --> VE["Export<br/>verification"]
        VE --> RB(["Two reviews,<br/>your approval"])
        RB --> BU["Compile-only build<br/>optional"]
    end
    SA --> SB
```

<div class="grid cards stage-parts" markdown>

-   :material-comment-question-outline: **What you ask**

    ---

    The domain, the cell types, the substrates, which signal feeds which Boolean node, and
    which node drives which cell behaviour. Every value comes with its unit and its source file.

-   :material-robot-outline: **What the agents do**

    ---

    The orchestrator drafts and checks the design and projection files. The
    [multicellular-configurator](../agents/multicellular-configurator.md) builds exactly what
    they say in a new PhysiCell session and exports the configuration.

-   :material-gavel: **What you decide**

    ---

    Four approvals: the design file, the reviewed stage-A capture, the projection file, and
    the reviewed and verified stage-B capture. Unit conversions are yours too.

-   :material-file-document-multiple-outline: **What is written**

    ---

    Design, dictionary, projection and verification files under `runs/orchestrator/<purpose>/`;
    the captured configuration under `runs/multicellular-configurator/<session>/configs/`.

</div>

## The steps, with the toy run

| Step | What it fixes | In the toy run |
|---|---|---|
| Discovery | The cycle models the server offers; the design copies that list | `live` chosen by the researcher |
| Design, stage A | Domain, cell definitions, substrates with every value, the Boolean model of each cell type, the coupling plan | A small 2D domain, one cell type `tumor`, one substrate `oxygen` |
| Dictionary | The exact names of signals and behaviours in the built configuration | Recorded after the stage-A build conformed to the design |
| Projection, stage B | Input links, output links, rules and settings, each with its value | Oxygen to TP53, CDKN1A to cycle entry, pressure increases apoptosis |
| Verification | Stage A and stage B exports are compared; only the approved entries may differ | Passed, with no unexpected change |
| Build | The pinned PhysiCell release is downloaded, the verified files are copied in, the project is compiled | Compiled; no simulation run |

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

!!! example "From the toy run: values and units"

    **Orchestrator:** Every design and projection value must cite a file under `inputs/` with a
    locator; a value given only in chat cannot be cited. [...] The table's 0.6 1/h would need
    your approved conversion to the XML's 1/min.

    **You:** I approve the conversion of 0.6 1/h by the factor 1/60 to the target unit 1/min.

    **Orchestrator (after stage B):** Two written values are in no approved file; both are
    server defaults [...]. Do you approve the verified stage-B capture [...], including the
    server-written steepness 10 and `apply_to_dead` 0?

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## What the configuration gives when it is run

The framework prepares and compiles the configuration; it never starts a simulation and only
prints the run command. For the test report the compiled toy project was run afterwards, by
hand, outside the framework; the two figures come from that run.

<figure markdown>
  ![PhysiCell cells on the oxygen field](../assets/figures/physicell_field.svg)
  <figcaption>Five cells on the oxygen field at the start and after 60 min: oxygen is uniform at
  the start and slightly lower towards the centre of the domain at the end.</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

<figure markdown>
  ![Boolean state of each cell over time](../assets/figures/physicell_states.svg)
  <figcaption>The Boolean state of each of the five cells over the 60 min: a coloured box means
  the node (TP53, MDM2 or CDKN1A) is ON in that cell at that time.</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## Rules of this stage

| Rule | What it means for you |
|---|---|
| Every value has a source | A row of a file in `inputs/`, or an approved data proposal. No value travels in the text of a request to the configurator |
| Units are never inferred | A conversion needs the factor and the target unit, approved by you. The configurator applies the resulting number as it is |
| One writer per behaviour | A cell behaviour is driven by one rule or by one Boolean output link, never both |
| Defaults stay unless you set them | The design fixes the cycle model, not its rates. In the toy run the `live` cycle kept its default rate of zero, so cells never divide |

!!! warning "A configuration is not a run"

    Exporting a configuration is neither a simulation nor an approval, and a valid file is not
    a validated tissue model. In the toy run the scientific reviewer noted that a compile-only
    build tests nothing in the configuration, because its files are read only at run time.

??? info "Current limits"

    - PhysiBoSS timing has no route yet, so PhysiCell uses its built-in values. In the toy
      run initial cell positions had no route either.
    - A design takes its Boolean models from one MaBoSS session.
    - A configuration with a Boolean model needs the `template_BM` or `physiboss-tutorial`
      build template.
    - Details: [data workflow, "Data to PhysiCell"](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/data-workflow.md#data-to-physicell).

## Next

[Reviews and approvals :material-arrow-right:](reviews.md){ .md-button .md-button--primary }
[Back: Boolean dynamics](boolean.md){ .md-button }
[Back to the overview](index.md){ .md-button }
