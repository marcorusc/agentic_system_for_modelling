# 4. Literature review

Each interaction of the network can be checked against PubMed. The review produces one report
per interaction; acting on a report stays your decision.

```mermaid
flowchart LR
    N["Network interactions"] --> O["Orchestrator<br/>cuts small batches"]
    O --> R1["literature-reviewer"]
    O --> R2["literature-reviewer"]
    R1 --> E[("One report<br/>per interaction")]
    R2 --> E
    E --> D{"Your decision"}
    D -- "keep" --> K["Unchanged network"]
    D -- "remove, re-sign, add" --> C["Network curator"]
    D -- "flag" --> A["Recorded assumption"]
```

<div class="grid cards stage-parts" markdown>

-   :material-comment-question-outline: **What you ask**

    ---

    Which interactions to review, and any PubMed IDs you already know. The orchestrator may
    also start a review on its own after reading the curator's report.

-   :material-robot-outline: **What the agents do**

    ---

    The [literature-reviewer](../agents/literature-reviewer.md) searches PubMed and judges
    existence, direction, sign, directness and context separately. Conflicting evidence is
    recorded too.

-   :material-gavel: **What you decide**

    ---

    For a contested or unsupported interaction: keep it, remove it, or flag it as an
    assumption. Gathering evidence needs no approval; changing the network does.

-   :material-file-document-multiple-outline: **What is written**

    ---

    `evidence/reports/<neko session>/<source>__<target>.md`, one file per interaction, never
    overwritten. Decisions that change the network cite these reports in `DECISIONS.md`.

</div>

## How to read a report

| Part | What it tells you |
|---|---|
| Verdict | *supported*, *contradicted*, *context-dependent* or *insufficient evidence* |
| Interaction type and confidence | *activation*, *inhibition*, *binding*, *transcriptional* or *unclear*, with a confidence level |
| Supporting studies | PubMed IDs with organism, cell type and study type |
| Conflicting or context-specific evidence | What does not fit, and where it was observed |
| Excluded references | References set aside, each with the reason |
| Access | Whether only the abstract was read |
| Open questions | What the reviewer could not settle and leaves to you |

Only the supporting PubMed IDs of a report may be cited to justify a decision. A reference that
merely appears in a report is not evidence.

## What it looked like in the toy run

The ODE branch of the test reviewed the five interactions of the network as built. The searches
were real PubMed searches, read almost entirely from abstracts.

| Interaction as built | Verdict | Type | Confidence |
|---|---|---|---|
| MDM2, bimodal, TP53 | context-dependent | inhibition | high |
| TP53 stimulates MDM2 | supported | activation | high |
| CDKN1A stimulates TP53 | insufficient evidence | unclear | low |
| TP53, bimodal, CDKN1A | context-dependent | activation | high |
| MDM2 inhibits CDKN1A | supported | inhibition | high |

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

!!! example "From the toy run: evidence beside the decision"

    **Orchestrator:** I ran a PubMed review of the five edges (abstracts only, with one
    exception) so you have evidence beside the decision [...]. Setting a sign on a bimodal edge
    is a manual-literature edit. It needs its own candidate report for the exact signed edge
    before I apply it. Removal needs only your instruction.

    **You:** Keep edge 3 (CDKN1A stimulation TP53) as built, as a database-default edge with no
    literature claim; I have read that its review found insufficient evidence and I accept
    that for this software test.

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

The other test run skipped this stage: the researcher waived the review in writing, and the
waiver was recorded as an accepted assumption.

## Rules the review follows

| Rule | What it means for you |
|---|---|
| Small batches | At most 13 related interactions per reviewer run and two reviewers at a time. After an interruption only the missing reports are requested again |
| Reports are permanent | A report is written once. A second look is a new file (`.r2.md`, `.r3.md`); the earlier one stays |
| Adding an interaction | An interaction the database lacks gets its own candidate report, supporting PubMed IDs and your approval, and the label `manual-literature` |
| PubMed by default | Web search is used only when you authorize it. If PubMed cannot be reached, the review stops as blocked; no finding is made up |

ODE models have their own review of mechanism, kinetic-law and quantity claims; see
[5b. ODE model](ode.md). The exact procedure is in the
[review skill](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/skills/review-literature-evidence/SKILL.md).

## Next

[5a. Boolean dynamics :material-arrow-right:](boolean.md){ .md-button .md-button--primary }
[5b. ODE model :material-arrow-right:](ode.md){ .md-button .md-button--primary }
[Back: the network](network.md){ .md-button }
