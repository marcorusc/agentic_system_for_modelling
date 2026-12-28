# Your first session

A session is a conversation with the orchestrator. It proposes, you decide, a specialist does the work, and the result is recorded.

```mermaid
sequenceDiagram
    actor You
    participant O as Orchestrator
    participant S as Specialist
    participant F as Project files
    You->>O: Describe your goal, or answer a question
    O->>You: Proposes the next step and lists the choices that need you
    You->>O: Decide
    O->>S: One bounded task
    S-->>O: Summary and the exact files produced
    O->>F: Checks and records the result
    O->>You: What was found, and which decision comes next
```

## Before you start

<div class="grid cards" markdown>

-   :material-help-circle-outline: **Your question**

    ---

    One or two sentences. For example: why do cells with mutation X stop responding to drug Y?

-   :material-target: **Your readouts**

    ---

    What you measure, and the results the model must reproduce.

-   :material-file-pdf-box: **Your sources**

    ---

    Put papers, tables and gene lists in `inputs/`. They are kept when you restart or restore a model.

-   :material-ruler: **Units**

    ---

    Give units and values only when you have them. The framework never guesses a unit.

</div>

## Create a branch for your model

```text
git switch -c model/my-project
```

Checkpoints are saved on this local branch. Nothing is pushed for you.

## The first message

```text
I want to model how EGFR inhibition changes apoptosis in this cell type. My key
results are in inputs/our_paper.pdf. Help me complete the specification and tell
me which decisions need my approval.
```

The orchestrator proposes a scope (molecules, cell type, conditions) and a list of results to reproduce, marks what it is unsure of, and asks you to confirm the readouts and the database for the network.

!!! tip "A prompt that always works"

    "What decisions do you need from me?"

## What you will be asked

| Stage | Typical decisions |
|---|---|
| Specification | The question and its limits; molecules, cell type and conditions; the results to reproduce |
| Network | Which database; how far to search for connecting molecules; signed interactions only or not; what to keep, remove or add |
| Evidence | What to do with a contested or unsupported interaction |
| Boolean dynamics | Output molecules; what is ON at the start; mutations and perturbations; summary readouts such as "proliferation" |
| Numbers | Any parameter value or unit. A proposed number stays a labelled hypothesis until you approve it |
| Each transition | Whether the stage is ready for the next one, after two independent reviews |

!!! note "What an approval covers"

    An approval is tied to the exact version of the network or model you reviewed. If anything
    changes afterwards, you are asked again.

## Commands you type

| Command | What it does |
|---|---|
| `/validate-stage` | Runs the two independent reviews before a stage transition |
| `/checkpoint-model` | Saves the current state as a local Git checkpoint, after checking the records |
| `/model-list` | Shows the current model and saved archives |
| `/model-archive <name>` | Saves the current direction under a name |
| `/model-restart` | Saves a recovery point, then starts again from empty templates |
| `/model-restore <name>` | Brings back a saved direction |
| `/agents`, `/mcp` | Show the agents and the configured servers |

After a restart or a restore, type `/clear` so the assistant starts from the files and not from the earlier conversation.

## When something stops

| You see | It means | What to do |
|---|---|---|
| A value labelled "hypothesis" | It has no direct support yet | Approve it, change it, or leave it labelled |
| A repeated request for approval | The model changed since your last approval | Review the new version |
| A specialist returns `blocked` or `failed` | An input is missing or a service is unavailable | The orchestrator explains why; you decide how to continue |

Next: [the walkthrough](../walkthrough/index.md), or the full [user guide](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/user-guide.md).
