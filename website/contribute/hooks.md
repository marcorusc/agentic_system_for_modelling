# Hooks

A hook is a command that Claude Code runs before a tool call or when an agent stops; here hooks refuse what the rules forbid and record what ran.

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant G as Stage gate
    participant S as Specialist
    participant W as Write guards
    participant R as Recorder
    O->>G: PreToolUse on Agent, with the brief
    G-->>O: refused, with the reason
    G->>S: accepted, the specialist starts
    S->>W: PreToolUse on Write
    W-->>S: refused outside its own report path
    S->>R: SubagentStop when the run ends
    R-->>O: invocation record and report.md under runs/
    O->>W: PreToolUse on Write or Edit
    W-->>O: refused for recorded runs and evidence reports
```

| Step of a dispatch | Hook | Script | Effect |
|---|---|---|---|
| The orchestrator dispatches a modelling specialist | `PreToolUse` on `Agent` | `stage_gate_guard.py` | Checks the `STAGE_GATE` and `DATA_INPUT` lines of the brief against the durable records. A `SendMessage` follow-up is refused: every run is a new dispatch |
| A modelling specialist writes a file | `PreToolUse` on `Write`, in the agent definition | `specialist_report_guard.py` | Only the report of a session seen in this run's own tool calls |
| Anyone writes with a file tool | `PreToolUse` on `Write` and `Edit`, main session | `recorder_write_guard.py` | Reviewer runs and invocation records have the recorder as only writer; `evidence/reports/` has the literature reviewer |
| The literature reviewer reads or writes | `PreToolUse` on `Read` and `Write`, in the agent definition | `literature_file_guard.py` | Writes only under `evidence/reports/`; no full read of the review queue or of SIF files |
| The run ends | `SubagentStop` | `record_specialist_invocation.py` | Saves the task, tool calls and results, final output and usage |
| A shell command touches data tools | `PreToolUse` on `Bash` | `data_orchestrator_guard.py`, `data_guard.py` | Data work belongs to the data-analyst, inside its own session folder |

!!! warning "The recorder can miss a run"
    In the live tests the stop hook never fired for an agent cut off at its turn limit.
    `scripts/capture/recover.py` covers that case. The orchestrator runs it after every
    modelling specialist and reviewer; `scripts/data/receive.py` includes it for the data-analyst.

## Add or change a hook

- A main-session hook is declared in `.claude/settings.json`; a hook for one agent in
  the `hooks:` block of its definition. The script lives in `.claude/scripts/`.
- End a guard's command with `|| exit 2`. If `python3` cannot start, the call is then
  blocked rather than left unchecked.
- Fail closed inside the script too: in the stage gate any exception blocks the dispatch.
- Put a `test_<guard>.py` beside the script (the `.claude/scripts` suite). The gate is
  also tested in `tests/codex/test_data_input_gate.py` and `test_state_gate.py`.
- Then run a live dispatch: one brief that must be refused and one that must pass.
- Run `python3 scripts/site/generate.py`: the last column below is the first line of
  each script's docstring.

## All hooks

<!-- BEGIN GENERATED: table -->
| Applies to | Event | Tool matcher | Script | What the script does |
|---|---|---|---|---|
| the main session | `SubagentStop` | every tool | `record_specialist_invocation.py` | Claude SubagentStop entry point for provider-neutral invocation capture. |
| the main session | `PreToolUse` | `Agent`, `Task`, `SendMessage` | `stage_gate_guard.py` | Claude PreToolUse Agent/Task guard for downstream specialist dispatch. |
| the main session | `PreToolUse` | `Write`, `Edit`, `MultiEdit`, `NotebookEdit` | `recorder_write_guard.py` | Claude PreToolUse Write/Edit guard: recorded runs and literature reviews have one writer each. |
| the main session | `PreToolUse` | `Bash` | `data_orchestrator_guard.py` | Main-session PreToolUse Bash guard: data work belongs to the data-analyst. |
| `boolean-dynamics-modeler` | `PreToolUse` | `Write` | `specialist_report_guard.py` `boolean-dynamics-modeler` | Agent-scoped Write guard for immutable specialist reports. |
| `data-analyst` | `PreToolUse` | `Bash` | `data_guard.py` `bash` | Agent-scoped PreToolUse guard for the data-analyst specialist. |
| `data-analyst` | `PreToolUse` | `Write` | `data_guard.py` `write` | Agent-scoped PreToolUse guard for the data-analyst specialist. |
| `literature-reviewer` | `PreToolUse` | `Read`, `Write` | `literature_file_guard.py` | Validate literature-reviewer Read and Write tool calls. |
| `multicellular-configurator` | `PreToolUse` | `Write` | `specialist_report_guard.py` `multicellular-configurator` | Agent-scoped Write guard for immutable specialist reports. |
| `network-curator` | `PreToolUse` | `Write` | `specialist_report_guard.py` `network-curator` | Agent-scoped Write guard for immutable specialist reports. |
| `ode-modeler` | `PreToolUse` | `Write` | `specialist_report_guard.py` `ode-modeler` | Agent-scoped Write guard for immutable specialist reports. |
<!-- END GENERATED: table -->

See also: [Skills](skills.md), [Scripts](scripts.md), and the
[Codex mapping of each hook](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/codex-enforcement.md).
