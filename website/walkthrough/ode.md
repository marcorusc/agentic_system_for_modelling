# 5b. ODE model

An ODE model follows amounts over time through reactions and rates. This branch is optional, and
it can fit rate constants to your measurements.

```mermaid
flowchart TD
    S["Source: approved network graph,<br/>a Text2Model file, or your reactions"] --> M["ode-modeler<br/>builds with BioMASS"]
    M --> CR["Claim review<br/>on PubMed"]
    CR --> M
    M --> REV["Model revision,<br/>provisional bundle"]
    REV --> MAP["Measurements and mapping<br/>approved by you"]
    MAP --> JOB["Calibration job<br/>local, SSH or SLURM"]
    JOB --> PROP["Calibration proposal"]
    PROP --> ACC{"Which values<br/>do you accept?"}
    ACC --> APPLY["ode-modeler applies<br/>the accepted values"]
    ACC --> HO["Hold-out scored once"]
    APPLY --> V(["Two reviews,<br/>then your approval"])
```

<div class="grid cards stage-parts" markdown>

-   :material-comment-question-outline: **What you ask**

    ---

    The species, one line per reaction, every parameter and initial value with its unit, the
    time and concentration units, and the observable to compare with your data.

-   :material-robot-outline: **What the agents do**

    ---

    The [ode-modeler](../agents/ode-modeler.md) builds the model, reports the equations and
    the generated parameter names, and can preserve a provisional bundle. It never fits and
    never searches the literature.

-   :material-gavel: **What you decide**

    ---

    The mechanisms and values (hypotheses until you approve them), which parameters are fitted
    within which bounds, which fitted values you accept, and whether the model stays provisional.

-   :material-file-document-multiple-outline: **What is written**

    ---

    `runs/ode-modeler/<session>/captures/`; claim reports under
    `evidence/reports/<session>/ode/`; the mapping, job, proposal and hold-out score under
    `runs/orchestrator/<purpose>/`.

</div>

## Building the model

| Source | What it needs |
|---|---|
| A NeKo network | The approved, exported graph of [stage 3](network.md) |
| A Text2Model file | Your explicit authorization of that file |
| Reactions you state | An explicit, bounded request |

A signed interaction does not say which reaction lies behind it. You give the mechanism and the
numbers; a value nobody approved stays a labelled placeholder.

!!! example "From the toy run: values come from you"

    **You:** I will give the kinetic formulation and every value myself when you tell me exactly
    what is needed; do not propose values silently.

    **Orchestrator (after the build):** Simulation is flat: with your values the start (1, 1,
    1) is an exact steady state [...]. The run shows the pipeline executes and nothing about
    dynamics.

<figure markdown>
  ![ODE species over time](../assets/figures/ode_species.svg)
  <figcaption>The three species over time. Left, starting values: all three stay at their
  initial amount. Right, calibrated values: MDM2 rises while TP53 and CDKN1A
  decrease.</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## Calibration to measurements

Calibration runs as a portable job. No agent fits anything, and nothing reaches the model
before you accept it.

| Step | What happens | Your part |
|---|---|---|
| 1. Mapping | The measurement table is tied to one saved model revision: observable, comparison rule, parameters to fit with bounds, rows held out | You approve the mapping |
| 2. Job | The job runs on your machine, over SSH or on a SLURM cluster. Only the bundle leaves the machine | You say where it runs |
| 3. Import | The results are verified and the best score is reproduced locally. A proposal and a report with figures are written; hold-out rows stay unseen | You read the report |
| 4. Acceptance | Nothing has changed in the model yet | You accept all, some or none of the fitted values |
| 5. Apply | The ode-modeler sets exactly the accepted values and produces a new revision, labelled `data-calibrated` | The new revision is reviewed and approved as usual |
| 6. Hold-out | The held-out rows are scored once, with the accepted values | You read the score |

!!! example "From the toy run: the proposal and the acceptance"

    **Orchestrator:** The calibration job ran and was imported: all five restarts succeeded and
    agree on the same two values. Nothing has reached the model, and the hold-out rows are
    still unscored. [...] Restart agreement and the "poorly constrained" flag are heuristics,
    not identifiability proofs.

    **You:** I accept both best values from the proposal [...]. The values are not
    identifiability-proven. [...] Yes, score the hold-out once right after recording my approval.

<figure markdown>
  ![ODE fit against measurements](../assets/figures/ode_fit.svg)
  <figcaption>MDM2 as fold change relative to time 0: the model with starting values (flat
  line) and with calibrated values (curve), the measurements used for the fit, and the two
  hold-out measurements that the fit never saw.</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## Evidence for ODE claims

A claim about a mechanism, a kinetic law or a quantity can go to the
[literature reviewer](literature.md). In the toy run one mechanism claim came back supported: the
reaction was marked supported for the mechanism only; its rate law and value stayed hypotheses.

## Limits

!!! warning "What this branch does not do"

    - It does not tell you whether fitted parameters are identifiable.
    - It runs no sensitivity analysis and does not couple an ODE model to PhysiCell.
    - A simulation that runs with hypothetical numbers shows that the model executes, nothing more.
    - ODE work starts only while the readiness check passes for the pinned backend; see the
      [ODE workflow](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/ode-workflow.md).

## Next

[Reviews and approvals :material-arrow-right:](reviews.md){ .md-button .md-button--primary }
[Back to the overview](index.md){ .md-button }
