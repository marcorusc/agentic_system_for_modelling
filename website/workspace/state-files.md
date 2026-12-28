# State files

The scientific state of your model lives in seven plain files at the repository root, plus one index of the runs, never in the chat: you can read them at any time.

| File | What it holds | Who writes it | With which command | When |
|---|---|---|---|---|
| `MODEL_SPEC.md` | Question, scope, entities, hypotheses, model form, inputs, outputs, units, alternatives, limitations | Orchestrator | Direct edit | Specification, before any model is built |
| `DATA_DICTIONARY.md` | Identifiers, meanings, units, sources, versions | Orchestrator | `state.py data-product` for data products | Specification; after you approve a data product |
| `ASSUMPTIONS.md` | Assumptions, proposed and accepted kept apart | Orchestrator | Direct edit | Specification onwards |
| `DECISIONS.md` | Decisions with rationale, and the governance records: reviews, approvals, deltas | Orchestrator | `state.py decision`, `record`, `ode-authorization` | At each decision, review and approval |
| `CURRENT_STATE.md` | Active stage, session registry, warnings, next action, checkpoints | Orchestrator | `state.py registry-add`, `registry-supersede`, `registry-handoff`, `checkpoint`; prose sections by direct edit | After each specialist run; at each checkpoint |
| `VALIDATION_PLAN.md` | Declared criteria, their status and results | Orchestrator | `state.py validation-declare`, `validation` | When a criterion is declared; after a validator ran |
| `VALIDATION_CRITERIA.yaml` | The same criteria in executable form | Orchestrator | Direct edit, or `scripts/data/mapping.py criteria --merge-into` | Started from the empty template with the model |
| `runs/index.json` | Every capture and recorded run, with file hashes and usage | Capture scripts | `scripts/capture/*.py` | At each capture and each recorded run |

The orchestrator (the main session) is the only writer of shared state. Specialists return a report; they
cannot edit these files. A *session* is one working instance of a modelling server, with its own ID.

## How a decision travels

```mermaid
flowchart LR
    R["You<br/>'I approve this<br/>network with<br/>outputs A and B'"] --> O["Orchestrator<br/>writes<br/>request.json"]
    O --> S["state.py record<br/>checks quotation,<br/>file hash, outputs,<br/>unique id"]
    S --> D[("DECISIONS.md<br/>governance<br/>record")]
    D --> G["gate.py<br/>check"]
    G -->|passed| N["Next specialist<br/>is dispatched"]
    G -->|refused| O
    D -.->|read again| H["Dispatch<br/>hook"]
    H -.-> N
```

A *gate* is a check that refuses the next stage unless the files show a finished review and your approval.
A record stores your authorization; it does not grant one. The orchestrator never invents it.

## One block per file

### `MODEL_SPEC.md`

Ten headings, filled in with you before any model is built: biological question, scope and system boundary,
entities and variables, mechanistic hypotheses, mathematical or logical model, inputs, outputs and
observables, units, candidate alternatives, known limitations.

### `ASSUMPTIONS.md` and `DATA_DICTIONARY.md`

```text
| ID        | Assumption          | Evidence                 | Status   | Consequence if false   |
| A-EXAMPLE | <one sentence>      | <report path or PMID>    | proposed | <what would change>    |

| Name      | Type | Biological meaning | Unit | Source | Version | Notes |
| <product> | <type> | <meaning> | <unit, never inferred> | `<data-session-id>` `<path>` sha256 `<12 hex>` | <release> | identifiers: ...; decision <approval-id>; ... |
```

### `DECISIONS.md`

A table (Date, Decision, Alternatives considered, Rationale, Evidence, Approved by), then the governance
records: JSON blocks that `state.py record` appends and never rewrites.

```json
{
  "id": "EXAMPLE-topology-approval-1",
  "kind": "stage_approval",
  "stage": "topology",
  "downstream_stage": "boolean-dynamics",
  "session_id": "<full NeKo session ID>",
  "artifact": {"path": "runs/network-curator/<session-id>/boolean-handoffs/<capture>/import.handoff.json", "sha256": "<64 hex>"},
  "outputs": ["NODE_A", "NODE_B"],
  "approved_by": "researcher",
  "authorization": "<your words, quoted>"
}
```

| Record `kind` | What it records |
|---|---|
| `stage_review` | The outcome of the two independent reviews of one file: `approved`, `approved_with_limitations`, `revision_required` or `blocked` |
| `stage_approval` | Your approval of one file and its exact outputs. Stages: `topology`, `boolean-dynamics`, `multicellular`, `biomass_ode`, and the data approvals `data`, `data_seeds`, `data_mapping`, `ode_mapping`, `ode_calibration`, `physicell_design`, `physicell_projection` |
| `stage_delta` | Your approval of an edge-only difference between a reviewed network export and a new one (see [Handoffs](handoffs.md#the-edge-only-exception)) |
| `standalone_approval` | Your authorization of a source with no upstream session, for example your own BNET file |
| `conditional_approval` | Your approval of one interaction that holds only if its evidence report meets the conditions you named |

### `CURRENT_STATE.md`

Sections: scientific objective, active stage, completed work, session registry, current artifacts and
handoffs, accepted conclusions, warnings and failed approaches, unresolved questions, next action.
The registry is append-only: a replaced session keeps its row, marked `superseded`.

```text
| Specialist      | Session ID        | Stage    | Status | Derived from | Handoff | Artifacts |
| network-curator | <full session ID> | topology | active | —            | pending | <path> <12 hex> |
```

`Derived from` holds one identifier (the upstream session or a decision id). `Handoff` moves one way:
`pending` during review, `approved` after your sign-off, `exported` once the verified file exists.

### `VALIDATION_PLAN.md` and `VALIDATION_CRITERIA.yaml`

```text
| Criterion  | Method   | Required evidence      | Status  | Result |
| EXAMPLE_V1 | <method> | <trajectory file>      | pending | —      |
```

```json
{"schema_version": 1, "criteria": [{"criterion_id": "EXAMPLE_V1", "method": "<method>", "inputs": ["runs/<path>.nodes.csv"], "options": {}}]}
```

`Status` becomes `passed`, `failed` or `incomplete` only from the output of a supported validator; the
`Result` cell then holds the metrics and the hashes of the criteria and input files. Methods are listed in the
[validator guide](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/scripts/validate/README.md).

### `runs/index.json`

One record per capture or recorded run: `capture_path`, `specialist`, `session_id`, `artifacts` (path and
sha256), `recorded_at`, `usage` (tokens, tool calls, wall time) and `resource`. A value that was not
measured stays `null`. The file is never edited by hand.

## Provenance tags

Every final rule and every manual interaction carries one tag in `DECISIONS.md`.

| Tag | Meaning |
|---|---|
| `database-default` | Rule or interaction imported from a database; not a literature claim |
| `literature-derived` | Specific mechanism or rule supported by a dedicated, cited review |
| `manual-literature` | Manual interaction you authorized, with its own report, PubMed IDs and sign and direction assessment |
| `data-derived` | From an approved data proposal or one of your sources; an association, never a mechanism claim |
| `data-calibrated` | An ODE parameter value from an approved calibration, set only through the ode-modeler |
| `fitted-for-dynamics` | Boolean function chosen against a named validation target; no independent literature claim |
| `readout` | Summary node you named, added with an explicit rule, rates and initial probability |

## `scripts/state.py` operations

```text
python3 scripts/state.py OPERATION --input request.json
```

| Operation | Writes | Effect |
|---|---|---|
| `decision` | `DECISIONS.md` | Appends a row to the decision table; the date is generated |
| `record` | `DECISIONS.md` | Appends one governance record after checking it |
| `ode-authorization` | `DECISIONS.md` | Appends the plain-text authorization block of the ODE contract |
| `registry-add` | `CURRENT_STATE.md` | Adds a session row: full unique ID, matching specialist and stage |
| `registry-supersede` | `CURRENT_STATE.md` | Marks a row `superseded`; the row stays |
| `registry-handoff` | `CURRENT_STATE.md` | `pending` → `approved` → `exported`; `exported` needs the verified file |
| `checkpoint` | `CURRENT_STATE.md` | Records the full commit ID and a summary of a checkpoint |
| `validation-declare` | `VALIDATION_PLAN.md` | Declares a new criterion as `pending` |
| `validation` | `VALIDATION_PLAN.md` | Records validator output for criteria already declared |
| `data-product` | `DATA_DICTIONARY.md` | Registers a data product you approved |

The input is a JSON file, never text typed into the command. Each update is atomic and refuses missing or
duplicate rows, changed hashes and wrong transitions. Details:
[agentic operations](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/agentic-operations.md).
