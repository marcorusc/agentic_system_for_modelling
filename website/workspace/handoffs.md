# Handoffs

A handoff is the set of files one stage passes to the next, in a fixed format, so that the receiving agent can check it got exactly what was reviewed and what you approved.

```mermaid
flowchart LR
    DA["Data<br/>proposals you approved,<br/>or your own sources"]
    NK["NeKo<br/>network"]
    MB["MaBoSS<br/>Boolean dynamics"]
    BM["BioMASS<br/>ODE model"]
    PC["PhysiCell<br/>multicellular configuration"]
    JOB["Calibration job<br/>local, SSH or SLURM"]
    DA -->|seed genes| NK
    DA -->|mapping.json| MB
    NK ==>|"NeKo → MaBoSS<br/>BNET + curation history"| MB
    NK ==>|"NeKo → BioMASS<br/>network graph + curation history"| BM
    MB ==>|"MaBoSS → PhysiCell<br/>BND + CFG"| PC
    DA -->|"design, then projection"| PC
    BM -.->|exported model| JOB
    DA -.->|"measurements, ode_mapping.json"| JOB
    JOB -->|calibration_proposal.json| BM
```

Thick arrows are model handoffs: the modelling server writes them with a *manifest*, a JSON file that lists
every file with its sha256 hash and the session it came from. Thin arrows are data handoffs: one approved
file, named on a `DATA_INPUT` line of the task, never values pasted into it. Dotted arrows feed the
calibration job, which runs outside the specialists.

Capture
:   The copy of a server export under `runs/`, made and hashed by a script. Reviews, approvals and the gate refer to the capture.

Gate
:   The check that refuses a dispatch (the start of a specialist run) unless the files show a finished review and your approval.

Model revision
:   A hash MaBoSS computes from the model files and readout definitions. It changes with rules, numerical settings, initial states and output selection.

## NeKo to MaBoSS

```mermaid
sequenceDiagram
    actor R as You
    participant O as Orchestrator
    participant S as network-curator<br/>with the NeKo server
    participant V as Two reviewers
    participant D as boolean-dynamics-modeler
    R->>O: authorize the export,<br/>name the output nodes
    O->>S: task to export the handoff
    S-->>O: report: BNET and manifest exported
    O->>O: recover.py, then<br/>record_neko_boolean_handoff.py:<br/>capture with hashes,<br/>row in runs/index.json
    O->>V: capture path and sha256
    V-->>O: scientific review and<br/>reproducibility audit
    O->>O: state.py record stage_review
    R->>O: approve this session,<br/>state and outputs
    O->>O: state.py record stage_approval,<br/>registry-handoff
    O->>O: gate.py check boolean-dynamics<br/>SESSION --outputs A B: passed
    O->>O: verify_import_manifest.py
    O->>D: task with STAGE_GATE as first line
    Note over O,D: the dispatch hook checks the records again before the run starts
```

## MaBoSS to PhysiCell

```mermaid
sequenceDiagram
    actor R as You
    participant O as Orchestrator
    participant S as boolean-dynamics-modeler<br/>with the MaBoSS server
    participant V as Two reviewers
    participant D as multicellular-configurator
    R->>O: sign off the results,<br/>authorize the export
    O->>S: new run, same approved<br/>NeKo handoff and edits
    S-->>O: report with the same model revision:<br/>BND, CFG and manifest exported
    O->>O: recover.py, then<br/>record_maboss_physicell_handoff.py
    O->>V: capture path and sha256
    V-->>O: scientific review and<br/>reproducibility audit
    O->>O: state.py record stage_review
    R->>O: approve this session,<br/>model revision and outputs
    O->>O: state.py record stage_approval,<br/>registry-handoff
    O->>O: gate.py check multicellular<br/>SESSION --outputs A B: passed
    O->>D: task with STAGE_GATE as first line
    Note over O,D: its exported configuration is captured and reviewed in the same way
```

## What the gate checks before a dispatch

| Where | What it checks |
|---|---|
| `python3 scripts/gate.py check <stage> <session> --outputs ...` | The upstream session has one registry row: active, right stage, handoff `exported` |
| | A `stage_approval` in `DECISIONS.md` names this session, the next stage and exactly these outputs, in order |
| | The approved manifest and every file it lists still have their recorded sha256, inside that session's folder |
| | The manifest is the right handoff type and version, from that server and session; its nodes match the BNET or BND file |
| | A passing [review](../walkthrough/reviews.md) of the same file is recorded, it comes before your approval, and no later review blocks it |
| `STAGE_GATE {"upstream_session_id":"...","outputs":["..."]}` | First line of every MaBoSS and PhysiCell task, and of an ODE task built from a NeKo network. A source of your own uses `standalone_decision_id` instead |
| Dispatch hook (`.claude/scripts/stage_gate_guard.py`) | Runs when the orchestrator starts a specialist. It checks the records again instead of trusting the line, checks any `DATA_INPUT` line, and denies the dispatch on any error |

## `DATA_INPUT` lines

| Specialist | Line | Form | Carries | Approval stage |
|---|---|---|---|---|
| [network-curator](../agents/network-curator.md) | 1 | `{"data_session", "proposals": {"P1": "<sha256>"}}` | Approved seed-gene proposals of a data session | `data` |
| network-curator | 1 | `{"seeds", "sha256", "approval"}` | Seed genes from your own sources (`seeds.json`) | `data_seeds` |
| [boolean-dynamics-modeler](../agents/boolean-dynamics-modeler.md) | 2 | `{"mapping", "sha256", "approval"}` | Contexts, perturbations, readouts and validation criteria as exact nodes and states | `data_mapping` |
| [multicellular-configurator](../agents/multicellular-configurator.md) | 2 | `{"design", "sha256", "approval", "record_session_id"}` | Stage A: domain, cell definitions, substrates, the MaBoSS handoff of each cell type, coupling plan | `physicell_design` |
| multicellular-configurator | 2 | `{"projection", "sha256", "approval", "record_session_id"}` | Stage B: the approved entries applied to the stage-A configuration | `physicell_projection` |
| [ode-modeler](../agents/ode-modeler.md) | 1 | `{"calibration", "sha256", "approval", "record_session_id", "accept": [...]}` | The parameter values you accepted from a calibration job | `ode_calibration` |

Line 2 means "after `STAGE_GATE`". Only that line may carry a `DATA_INPUT` payload, and the hook refuses a
`runs/data-analyst` path anywhere else in the task. The data handoffs exist on Claude Code only.

## What an approval binds to

| It binds to | So this supersedes it |
|---|---|
| The exact session | A new session: a NeKo session restored from its saved network needs fresh approvals |
| The exact NeKo state or MaBoSS model revision | Any later interaction, rule, readout or rate edit |
| The exact file and its sha256 | A re-export: a new file needs new reviewer runs and a new approval |
| The exact outputs, in order | Another selection or order of output nodes |

An approval of one stage does not authorize the next one. After anything in the right column, the gate
fails until the review and your approval are repeated.

## The edge-only exception

One case needs no new reviewer runs: a reviewed NeKo → MaBoSS export, exported again from the same session
with the same nodes and only interactions added, removed or sign-changed.

1. `python3 scripts/network_delta.py <reviewed handoff> <new handoff>` prints the exact `changes` and `rules`.
2. You see that output, and each change's own evidence report or data approval, and approve it.
3. The orchestrator records a `stage_delta`, then the `stage_approval` of the new export.

!!! warning "Limits"
    The script refuses when nodes changed or a rule changed without an interaction. More than 5 changed
    interactions since the last full review, or any rule, readout or rate edit, need the full review.

## What survives a run

Each specialist starts its own modelling server for one run. NeKo, MaBoSS and PhysiCell sessions end
with that run: a later run is a new session that starts again from the captured files, not from the
old session ID. A BioMASS session is kept by its server, so a later run can work in it again, for
example to apply an approved calibration.

| `scripts/capture/recover.py` saves | Where |
|---|---|
| The specialist's report, task, tool calls and transcript, if the recorder hook did not fire | `runs/<specialist>/<session-id>/report.md`, `invocation/<agent-id>/` |
| NeKo SIF and history; MaBoSS BND, CFG and run files with trajectories; PhysiCell XML and bundles | `runs/<specialist>/<session-id>/exports/<agent-id>/`, hashes in `exports.json` |

The orchestrator runs it after every modelling-specialist and reviewer run (for the data-analyst,
`receive.py` includes it), before any state write, and continues only on a
`RECOVERED` line. Exact rules:
[agentic operations](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/agentic-operations.md)
and the [capture guide](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/scripts/capture/README.md).
