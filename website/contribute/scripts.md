# Scripts

Every change to the durable records goes through a plain Python script, so each step can be checked, tested and repeated.

```mermaid
flowchart LR
    U([You]) --> F1["Setup<br/>setup.py, check_isolation.py, setup_support/"]
    U --> F2["Development<br/>run_tests.py, site/"]
    O[Orchestrator] --> F3["Records and gates<br/>state.py, gate.py, network_delta.py"]
    O --> F4["capture/<br/>recorders, recover.py"]
    O --> F5["validate/<br/>read-only analyses"]
    O --> F6["Data into models<br/>data/ mapping, seeds, receive<br/>ode/, jobs/, physicell/"]
    O --> F7["figures/<br/>network maps for reports"]
    D[data-analyst] --> F8["data/<br/>session, fetch, manifest"]
    H[Hooks] --> F9[".claude/scripts/<br/>guards and the recorder"]
    F9 -->|"the stage gate calls"| F3
    F9 -->|"the recorder calls"| F4
    C[Codex client] --> F10["codex/<br/>dispatcher and runtime"]
```

| Family | Folder | Run by | Writes |
|---|---|---|---|
| Setup and isolation | `scripts/setup.py`, `scripts/check_isolation.py`, `scripts/setup_support/` | You; the orchestrator runs the isolation guard | Agent launch lines, Codex profiles; the guard is read-only by default |
| Records and gates | `scripts/state.py`, `scripts/gate.py`, `scripts/network_delta.py` | Orchestrator, dispatch hook | The state files, through checked edits only |
| Capture | `scripts/capture/` | Orchestrator, `SubagentStop` hook | Hashed copies of server exports under `runs/`, `runs/index.json` |
| Validation | `scripts/validate/` | Orchestrator | Nothing in the model: read-only analyses of captured files |
| Data | `scripts/data/` | data-analyst (sessions, fetch), orchestrator (receive, mapping, seeds) | Data sessions, mappings and seeds for approval |
| ODE calibration | `scripts/ode/`, `scripts/jobs/` | Orchestrator; `jobs/runtime/` runs inside the job | A portable job, then a calibration proposal |
| PhysiCell | `scripts/physicell/` | Orchestrator | Design, projection, verification, a compiled project |
| Figures | `scripts/figures/` | Orchestrator | Network drawings for reports, never evidence |
| Codex | `scripts/codex/` | The Codex client | Isolated specialist processes and their records |
| Site | `scripts/site/` | You | The generated regions of these pages |

## Add or change a script

- Put it in the folder of its family. The first line of its docstring says what it does:
  that line is its entry in the table below.
- A module under `scripts/` is either a command with its own `__main__` block or carries
  the library guard, which exits non-zero when run directly
  (`tests/codex/test_script_entry_points.py`).
- Scripts that edit state take JSON-file inputs and fail on missing or duplicate rows.
- Add a test to the suite of its family ([Tests](tests.md)). If the orchestrator must run
  it, give the exact command in the matching file under `docs/`.
- Run `python3 scripts/site/generate.py` to refresh the table.

## All scripts

<!-- BEGIN GENERATED: table -->
### `.claude/scripts/`

| Script | Purpose |
|---|---|
| `.claude/scripts/data_guard.py` | Agent-scoped PreToolUse guard for the data-analyst specialist. |
| `.claude/scripts/data_orchestrator_guard.py` | Main-session PreToolUse Bash guard: data work belongs to the data-analyst. |
| `.claude/scripts/literature_file_guard.py` | Validate literature-reviewer Read and Write tool calls. |
| `.claude/scripts/model_lifecycle.py` | Git-backed lifecycle operations for a single biological model repository. |
| `.claude/scripts/record_specialist_invocation.py` | Claude SubagentStop entry point for provider-neutral invocation capture. |
| `.claude/scripts/recorder_write_guard.py` | Claude PreToolUse Write/Edit guard: recorded runs and literature reviews have one writer each. |
| `.claude/scripts/specialist_report_guard.py` | Agent-scoped Write guard for immutable specialist reports. |
| `.claude/scripts/stage_gate_guard.py` | Claude PreToolUse Agent/Task guard for downstream specialist dispatch. |

### `scripts/`

| Script | Purpose |
|---|---|
| `scripts/boolean_contract.py` | Read-only v2 metadata validation through the backend's pure contract reader. |
| `scripts/check_isolation.py` | Inspect registrations without starting MCPs; explicitly migrate unsafe globals. |
| `scripts/curation_contract.py` | Dependency-free checks for NeKo history companions and readout isolation. |
| `scripts/evidence_contract.py` | Provider-neutral edge report footer and filename contract. |
| `scripts/gate.py` | Fail closed on unreviewed, unapproved or stale downstream stage requests. |
| `scripts/network_delta.py` | The exact difference between two NeKo-to-MaBoSS exports of one session. |
| `scripts/run_tests.py` | Run all Codex and Claude regression suites without external dependencies. |
| `scripts/setup.py` | Install and configure the local biological-modelling workflow. |
| `scripts/state.py` | Checked, atomic edits of the human-readable scientific sources of truth. |

### `scripts/capture/`

| Script | Purpose |
|---|---|
| `scripts/capture/artifact_capture.py` | Atomic capture publication for cooperating POSIX recorder invocations. |
| `scripts/capture/codex_usage.py` | Usage from recorded Codex execution events; missing measurements remain null. |
| `scripts/capture/exports.py` | Copy a specialist invocation's server exports out of the transient MCP artifact store. |
| `scripts/capture/index.py` | Verified, append-only capture index; unavailable measurements remain null. |
| `scripts/capture/neko_curation.py` | Verify relocated NeKo history companions with the backend's own parser. |
| `scripts/capture/record_invocation.py` | Persist a Claude SubagentStop transcript and measured usage without fabrication. |
| `scripts/capture/record_maboss_physicell_handoff.py` | Capture and verify an existing MaBoSS export, preserving its typed lineage. |
| `scripts/capture/record_neko_boolean_handoff.py` | Capture an existing approved NeKo Boolean export; no export or model execution. |
| `scripts/capture/record_neko_ode_handoff.py` | Preserve an exported NeKo ODE handoff and create a separately tracked import copy. |
| `scripts/capture/record_ode_artifacts.py` | Copy an explicit BioMASS artifact inventory into an immutable project capture. |
| `scripts/capture/record_physicell_config.py` | Capture a PhysiCell XML and enabled input dependencies as a portable package. |
| `scripts/capture/recover.py` | Orchestrator post-run step: recover a specialist's missing SubagentStop capture. |
| `scripts/capture/resource.py` | Preserve explicitly supplied database resource metadata; never infer versions. |
| `scripts/capture/server_tmp.py` | Clean orphaned MaBoSS server temp directories (``maboss-run-*``). |
| `scripts/capture/transcripts.py` | Locate Claude Code subagent transcripts for post-run recovery (shared helpers). |
| `scripts/capture/usage_summary.py` | Generate a benchmark usage table from verified recorded invocation measurements. |
| `scripts/capture/verify_import_manifest.py` | Confirm a backend manifest is the exact original behind a project capture. |

### `scripts/codex/`

| Script | Purpose |
|---|---|
| `scripts/codex/artifact_capture.py` | Compatibility entry point; provider-neutral implementation is in scripts.capture. |
| `scripts/codex/check_environment.py` | Run non-mutating local prerequisites and MCP-inventory checks. |
| `scripts/codex/cleanup_tasks.py` | Preview or remove disposable Codex task prompts after provenance verification. |
| `scripts/codex/launcher_config.py` | Specialist launcher config helpers. |
| `scripts/codex/launcher_process.py` | Specialist launcher process helpers. |
| `scripts/codex/launcher_provenance.py` | Specialist launcher provenance helpers. |
| `scripts/codex/ode_artifacts.py` | Repository ODE completion contract; no modelling tools or generated code execution. |
| `scripts/codex/ode_capture_inventory.py` | Reconcile a recorded specialist inventory with its own successful server call. |
| `scripts/codex/ode_evidence.py` | ODE claim reports: bounded identities, explicit source access, immutable writes. |
| `scripts/codex/ode_simulation_artifacts.py` | Structural validation of preserved BioMASS reports and numerical CSV outputs. |
| `scripts/codex/record_neko_boolean_handoff.py` | Compatibility entry point; provider-neutral implementation is in scripts.capture. |
| `scripts/codex/record_neko_ode_handoff.py` | Compatibility entry point; provider-neutral implementation is in scripts.capture. |
| `scripts/codex/record_ode_artifacts.py` | Compatibility entry point; provider-neutral implementation is in scripts.capture. |
| `scripts/codex/run_specialist.py` | Launch one specialist Codex process with enforced MCP isolation. |
| `scripts/codex/validate_handoff.py` | Validate the provider-neutral typed specialist handoff contract. |
| `scripts/codex/write_literature_report.py` | Validate and immutably write one session-scoped edge or ODE claim report. |

### `scripts/codex/dispatcher/`

| Script | Purpose |
|---|---|
| `scripts/codex/dispatcher/launch.py` | Start the stdio server using explicit, ignored workstation settings. |
| `scripts/codex/dispatcher/manager.py` | Own bounded workers and cancellation; never select a scientific stage. |
| `scripts/codex/dispatcher/models.py` | Strict public MCP inputs. Callers cannot choose commands, profiles or paths. |
| `scripts/codex/dispatcher/server.py` | Official MCP SDK v2 stdio adapter around the shared task manager. |
| `scripts/codex/dispatcher/store.py` | Atomic file-backed operational records, isolated from scientific state. |

### `scripts/codex/specialist_runtime/`

| Script | Purpose |
|---|---|
| `scripts/codex/specialist_runtime/events.py` | Project raw Codex events into operational observations, without reasoning. |
| `scripts/codex/specialist_runtime/executor.py` | Shared isolated specialist execution; no scientific routing decisions. |
| `scripts/codex/specialist_runtime/lifecycle.py` | Technical lifecycle only; never interprets scientific handoff statuses. |
| `scripts/codex/specialist_runtime/models.py` | Internal invocation contract; scientific handoff status is a separate field. |

### `scripts/data/`

| Script | Purpose |
|---|---|
| `scripts/data/approvals.py` | Resolve researcher approvals recorded in DECISIONS.md for data sessions, mappings and seeds files. |
| `scripts/data/common.py` | Shared helpers for data-analyst sessions. |
| `scripts/data/environment.py` | Pinned Python environments for the data-analyst specialist. |
| `scripts/data/fetch.py` | Download or register source data with provenance. |
| `scripts/data/handoff.py` | Build the handoff.json envelope of a data-analyst session mechanically. |
| `scripts/data/ledger.py` | Source ledger (sources.jsonl) for data-analyst sessions. |
| `scripts/data/manifest.py` | Build and verify the data-product manifest of a data-analyst session. |
| `scripts/data/mapping.py` | Draft, check and turn into criteria the mapping of approved data and user sources onto a MaBoSS model. |
| `scripts/data/receive.py` | Orchestrator post-run step for a data-analyst invocation. |
| `scripts/data/seeds.py` | Check a seeds.json: NeKo seed genes translated from researcher-provided sources. |
| `scripts/data/session.py` | Create data-analyst sessions. |
| `scripts/data/snapshot.py` | Protected-state snapshot: file hashes of the repo outside the session. |
| `scripts/data/sources.py` | Researcher-provided sources cited by a mapping.json or seeds.json. |
| `scripts/data/vendor_lock.py` | Hash lock for the vendored K-Dense scientific-agent-skills tree. |

### `scripts/figures/`

| Script | Purpose |
|---|---|
| `scripts/figures/network_map.py` | Draw a captured network (NeKo SIF) or Boolean model (BNET) as an SBGN activity-flow map. |

### `scripts/jobs/`

| Script | Purpose |
|---|---|
| `scripts/jobs/build.py` | Build a deterministic, portable BioMASS calibration job from an approved ode_mapping. |
| `scripts/jobs/import_results.py` | Verified import of a returned calibration results archive, and the calibration proposal. |
| `scripts/jobs/launch.py` | Launch a built calibration job (local, ssh and slurm modes). |
| `scripts/jobs/score_holdout.py` | One-time hold-out scoring of an approved calibration. |
| `scripts/jobs/settings.py` | Calibration settings: the researcher-approved knobs of a calibration job (stdlib only). |

### `scripts/jobs/runtime/`

| Script | Purpose |
|---|---|
| `scripts/jobs/runtime/compare.py` | Turn simulated observables into predictions and an objective (stdlib only). |
| `scripts/jobs/runtime/run.py` | Run a BioMASS calibration job from inside its bundle folder. |

### `scripts/ode/`

| Script | Purpose |
|---|---|
| `scripts/ode/measurements.py` | The measurement table of a data to ODE mapping: one row per measured value. |
| `scripts/ode/model_zip.py` | Read the names a BioMASS Text2Model export exposes, without importing it. |
| `scripts/ode/ode_mapping.py` | Draft and check the mapping of measurements onto a BioMASS ODE model. |

### `scripts/physicell/`

| Script | Purpose |
|---|---|
| `scripts/physicell/build.py` | Download a pinned PhysiCell release and compile its `template`, `template_BM` or `physiboss-tutorial` project. |
| `scripts/physicell/capture_dictionary.py` | Record the live PhysiCell signal/behavior dictionary from a multicellular-configurator invocation. |
| `scripts/physicell/lineage.py` | Dispatch lineage of a multicellular-configurator session: which approved file its run was dispatched with. |
| `scripts/physicell/physicell_design.py` | Draft and check the stage-A PhysiCell design: the researcher-approved multicellular structure. |
| `scripts/physicell/physicell_projection.py` | Draft and check the stage-B PhysiCell projection: approved data values mapped onto PhysiCell. |
| `scripts/physicell/settings_xml.py` | Helpers for PhysiCell settings XML and for binding to captured configurations. |
| `scripts/physicell/verify_export.py` | Verify a stage-B PhysiCell export against its approved projection and the stage-A capture. |

### `scripts/setup_support/`

| Script | Purpose |
|---|---|
| `scripts/setup_support/backend_sources.py` | Pinned local backend sources and installed provenance; no modelling imports. |
| `scripts/setup_support/configure_claude.py` | Update only the supported inline YAML transport shape; retain agent policies. |
| `scripts/setup_support/configure_codex.py` | Render isolated profiles while retaining unrelated user settings. |
| `scripts/setup_support/detect.py` | Bounded executable discovery and platform diagnostics. |
| `scripts/setup_support/environment.py` | Dedicated environment installation; never modify the caller's environment. |
| `scripts/setup_support/inspect_backend_install.py` | Read installed distribution metadata and bytes without importing backends. |
| `scripts/setup_support/probe_mcp.py` | Run with the modelling Python: MCP initialize/list_tools only, never call_tool. |
| `scripts/setup_support/probe_pubmed.py` | Read-only remote PubMed initialize/tools-list probe, with a process watchdog. |
| `scripts/setup_support/state.py` | Local setup state and recoverable, atomic configuration updates. |
| `scripts/setup_support/verify.py` | Read-only process diagnostics, with explicit readiness limits. |

### `scripts/site/`

| Script | Purpose |
|---|---|
| `scripts/site/generate.py` | Fill the generated regions of the documentation site from the repository files. |
| `scripts/site/snapshot_tools.py` | Write the tool list of the four modelling servers of the installed package, for the documentation site. |

### `scripts/validate/`

| Script | Purpose |
|---|---|
| `scripts/validate/boolean_structure.py` | Bounded exact Boolean artifact analysis, without eval, imports or simulation. |
| `scripts/validate/calibrate_cycle.py` | Propose time scaling from explicit phase mappings; never approve a parameter. |
| `scripts/validate/common.py` | Read-only artifact validation primitives; all paths are project-relative. |
| `scripts/validate/evaluate.py` | Evaluate declared artifact criteria; print results without changing model state. |
| `scripts/validate/plan_seeds.py` | Plan non-overlapping seed+trajectory-index ranges; does not prove RNG independence. |
| `scripts/validate/scenario_contrast.py` | Cross-scenario readout contrast over saved trajectory artifacts (read-only). |
| `scripts/validate/validate_cycles.py` | Tick-averaged trajectory metrics promoted from the archived benchmark. |
<!-- END GENERATED: table -->

See also: the [capture guide](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/scripts/capture/README.md),
the [validator guide](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/scripts/validate/README.md)
and [agentic operations](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/agentic-operations.md).
