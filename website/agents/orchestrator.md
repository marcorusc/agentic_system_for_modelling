# Orchestrator

The orchestrator is the main session you talk to: it plans the work with you, sends each bounded task to the right agent, checks what comes back and records what you decide.

```mermaid
flowchart TB
    subgraph RUN["1. Dispatch and run"]
        direction LR
        B["Brief<br/>bounded task,<br/>STAGE_GATE line"] --> H{"Dispatch hook<br/>re-checks<br/>the records"}
        H -- refused --> B
        H -- allowed --> S["Specialist run<br/>its own server only"]
        S --> C["Recover and capture<br/>report, hashed exports"]
    end
    subgraph DECIDE["2. Review and decide"]
        direction LR
        V["Two reviews<br/>scientific,<br/>reproducibility"] --> A{"Your approval<br/>exact session<br/>and outputs"}
        A -- revise --> NB["A new brief<br/>back to 1"]
        A -- approved --> G["Gate<br/>gate.py check"]
        G --> N["Brief of the<br/>next stage"]
    end
    RUN --> DECIDE
```

The loop above is one stage. A *brief* is the task text sent to one agent; a *gate* is the
check of the recorded reviews and of your approval before the next agent may start. The
other agents are on [the team](index.md) page.

## What it does

| Task | How |
|---|---|
| Clarifies the objective | Completes the specification with you: question, scope, observables, units, assumptions, validation criteria |
| Delegates bounded tasks | One brief per run; every specialist run is a new dispatch, never a follow-up message |
| Validates what comes back | Recovers the recorded run, then validates, relocates, hashes and indexes the exports with the capture scripts |
| Obtains your decisions | Topology and rule changes, readouts and rates, conclusive exports and stage transitions are recorded in `DECISIONS.md` with your words |
| Controls every stage transition | Both independent reviews, your approval of the exact session and outputs, then the gate |
| Writes the shared state | It is the only writer of the state files: records, registry and validation results through `scripts/state.py`, the specification files by direct edit ([state files](../workspace/state-files.md)) |

## What it never does

- Calls a modelling tool: it must see no NeKo, MaBoSS, PhysiCell or BioMASS tool, and stops if one is visible.
- Runs data scripts: the vendored scientific scripts and `.venv-data` belong to the [data-analyst](data-analyst.md).
- Continues a running specialist with a message: that would bypass the gate and the invocation record.
- Writes, copies or summarises a review, or describes a network difference itself.
- Infers a unit, invents a parameter value, or silently selects output nodes, mutations, initial states or mappings.
- Treats a successful execution as evidence of scientific validity.

## One stage, step by step

| Step | What happens | Checked by |
|---|---|---|
| Brief | The orchestrator resolves the active session from the registry and writes the bounded task | `CURRENT_STATE.md` |
| Dispatch hook | Before the agent starts, a hook checks the `STAGE_GATE` and `DATA_INPUT` lines against the durable records | `stage_gate_guard.py` ([hooks](../contribute/hooks.md)) |
| Specialist run | The agent works with its own server and returns its report as its final message | the agent's definition |
| Recover and capture | The run is recorded and its server exports are copied, hashed and indexed | `scripts/capture/recover.py`, capture scripts |
| Reviews | The scientific reviewer and the reproducibility auditor each read the exact artifact | `validate-stage` skill ([skills](../contribute/skills.md)) |
| Approval | You approve the exact session, revision and outputs; the review and the approval are recorded | `scripts/state.py record` |
| Gate | The orchestrator runs the gate and quotes its output before the next dispatch | `scripts/gate.py check` |

More on this loop: [reviews and approvals](../walkthrough/reviews.md) and [handoffs](../workspace/handoffs.md).

## The scripts it runs

| Script | What it is for |
|---|---|
| `scripts/state.py` | Checked, atomic edits of decisions, registry, validation and checkpoints, from JSON input files |
| `scripts/gate.py check <stage> <session> --outputs ...` | Fails closed on an unreviewed, unapproved or stale downstream request |
| `scripts/capture/recover.py` | After each modelling-specialist or reviewer run: recovers the recorded invocation and copies the server exports |
| `scripts/capture/*.py` | Validate, relocate, hash and index server exports; `verify_import_manifest.py` confirms the manifest given to the next agent is the captured original |
| `scripts/data/receive.py` | After a data-analyst run: validates the handoff before any proposal is shown |
| `scripts/validate/*.py` | Read-only analyses of captured artifacts: declared criteria, fixed points, bounded attractors, readout exclusivity |
| `scripts/network_delta.py` | The exact difference between two NeKo-to-MaBoSS exports of one session |
| `scripts/check_isolation.py` | Confirms that no modelling server or plugin reaches the orchestrator |

Every script is listed on the [scripts](../contribute/scripts.md) page; the procedures are in
[agentic operations](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/agentic-operations.md).

## How it is set up

=== "Claude Code"

    The policy is [`CLAUDE.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/CLAUDE.md),
    read by the main session. Hooks in `.claude/settings.json` check every dispatch, guard
    the recorded runs against writes, keep data commands out of the main session and record
    each specialist run.

    ```text
    python scripts/setup.py --client claude --environment-mode plugin --with-biomass
    python scripts/check_isolation.py
    claude
    ```

=== "Codex"

    The policy is [`AGENTS.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/AGENTS.md),
    with the `biomodelling-orchestrator` skill under `skills/`. The main thread delegates
    through the `start_*` tools of the [specialist dispatcher](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/specialist-dispatcher.md),
    which starts each specialist as a separate isolated process.

    ```text
    python scripts/setup.py --client codex --environment-mode plugin
    python scripts/codex/check_environment.py
    codex plugin list
    ```

    `.codex/config.toml` keeps the modelling servers disabled for the orchestrator. Stage
    reviews and the data-analyst are Claude Code only.
    The Codex runtime was not tested live in December 2026.
