# Tips for biologists

<div class="draft-note" markdown>
Draft written from the live tests of December 2026, to be rewritten by the maintainers.
</div>

You bring the question and make the scientific decisions; the framework does the modelling work and writes everything down.

<div class="grid cards" markdown>

-   :material-check-circle-outline: **Do: state the question and the evidence you trust**

    ---

    Say which experiments matter most and which papers are your primary sources.

-   :material-check-circle-outline: **Do: name the readouts**

    ---

    For example "proliferation and apoptosis, as measured by Ki-67 and cleaved caspase-3".

-   :material-check-circle-outline: **Do: ask for the choices**

    ---

    "What decisions do you need from me?" is always a good prompt. See the [prompt examples](prompts.md).

-   :material-close-circle-outline: **Avoid: reading a run as proof**

    ---

    A model that runs, or reproduces a result, is a hypothesis consistent with that result.

-   :material-close-circle-outline: **Avoid: numbers without a source**

    ---

    Give units and values only when you have them. An unknown number stays a labelled hypothesis.

-   :material-close-circle-outline: **Avoid: values given only in chat**

    ---

    A value stated only in conversation cannot be cited. Save it as a file under `inputs/` first.

</div>

## What to prepare before the first session

| Prepare | Example | Where it is recorded |
|---|---|---|
| The question and its boundaries | "Why do cells carrying mutation X stop responding to drug Y?" | `MODEL_SPEC.md` |
| The readouts | Proliferation and apoptosis, with the measurement behind each | `MODEL_SPEC.md` |
| The results the model must reproduce | "Knocking out B prevents activation of C" | `VALIDATION_PLAN.md` |
| The papers and tables you trust | PDFs, gene lists, measurements, placed in `inputs/` | cited by path |
| The units of every measurement | The framework never guesses a unit | `DATA_DICTIONARY.md` |

Create a model branch once, for example `git switch -c model/my-project`.
What each file holds is on the [state files](../workspace/state-files.md) page.
If your data or manuscript are unpublished, never push the repository to a public remote.

## How to answer the orchestrator's questions

The orchestrator is the assistant you talk to. It lists the choices that need you, often
several at once and numbered. In the live tests the researcher answered by number:

```text
1. Yes, I approve the three proposals as they stand.
2. No. Remove that interaction: it was shown only in another cell type.
3. I do not know this value. Keep it as a labelled hypothesis.
```

- Answer every number: anything that changes the model waits for your explicit approval.
- Say exactly what you accept: which network, which nodes, which file.
- "I do not know" is a valid answer. The item stays a labelled hypothesis.
- Disagree freely: you can reject an interaction, a rule or a readout, and the reason is recorded.
- Ask for everything at once: "tell me everything you will need from me for the next stage".

## What an approval means

An approval is tied to the exact version of the network or model you reviewed. It is
written to `DECISIONS.md` in your own words.

| After your approval | What happens |
|---|---|
| Nothing changes | The approved version can be handed to the next stage |
| An interaction, a rule, a readout or a rate changes | The old approval no longer applies, and you are asked again |
| The next stage is ready to start | Two independent reviews run first, then you approve that transition |

!!! note "Why you are asked again"
    Any later change creates a new version. Asking again keeps every result traceable to
    the precise model that produced it.

## How to read the results

=== "Evidence report"

    | Part | What it tells you |
    |---|---|
    | Verdict | *supported*, *contradicted*, *context-dependent* or *insufficient evidence* |
    | Interaction type and confidence | The kind of interaction reviewed and a confidence level |
    | Supporting studies | PubMed IDs with organism, cell type and study type |
    | Conflicting and excluded references | What disagrees, and what was left out with the reason |
    | Open questions | What only you can decide |

    A report never overwrites an earlier one. Acting on it (changing the network) still
    needs your approval.

=== "Simulation summary"

    | Part | What it tells you |
    |---|---|
    | Run ID | The stored run, with the exact model, settings, initial state and mutations |
    | Output nodes | Which end up ON, and with what probability |
    | Wild type and mutants | Always compared under matched settings |
    | Validation | Each target is *passed*, *failed* or *incomplete*; incomplete never counts as a pass |

    Even a full pass means the model is consistent with those observations. It does not
    prove the mechanism.

## What the framework will not do

- **Invent biology.** No made-up interactions, parameter values, units or references.
- **Treat a running simulation as proof.**
- **Run tissue simulations.** It prepares PhysiCell configuration files and can compile a
  project with them; you run the simulation.
- **Judge ODE identifiability.** It fits parameters to your measurements, but runs no
  sensitivity analysis and does not couple ODE models to PhysiCell.
- **Let data enter a model on their own.** Every dataset, mapping and fitted value is
  shown to you first.

??? info "A specialist reported blocked or failed"
    The orchestrator explains why, for example a missing input or an unavailable service.
    Nothing is silently retried or replaced; you decide how to proceed.

The authority for this page is the
[user guide](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/user-guide.md).
For a whole project step by step, see the [walkthrough](../walkthrough/index.md).
