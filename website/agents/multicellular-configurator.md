# multicellular-configurator

The multicellular configurator writes the PhysiCell configuration (tissue domain, substrates, cell types, and how the Boolean model inside a cell drives its behaviour) and never runs the simulation.

```mermaid
flowchart LR
    O["Orchestrator"] -->|"brief: STAGE_GATE line,<br/>DATA_INPUT design or projection,<br/>approved MaBoSS handoff"| MC["multicellular-configurator"]
    MC <-->|"tool calls"| P[("PhysiCell server<br/>this agent only")]
    MC -->|"report with stored values,<br/>XML and Cell Rules CSV paths"| O
```

<!-- BEGIN GENERATED: card -->
| | |
|---|---|
| **Role** | Use proactively for PhysiCell domain, substrate, cell-type, Cell Rules, PhysiBoSS mapping, validation, and export configuration. |
| **MCP server** | PhysiCell, started inline with this agent only (`mcp-biomodelling-servers` 2.7.1) |
| **Model** | the model of the main session |
| **Turn limit** | 100 |
| **Other tools** | `Write`, `Read`, `Grep`, `Glob`, `ToolSearch` |
| **Removed tools** | `mcp__biomass-agent__*`, `Edit`, `Bash` |
| **Preloaded skill** | `physicell-workflow` |
| **Definition** | [`.claude/agents/multicellular-configurator.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/agents/multicellular-configurator.md) |
<!-- END GENERATED: card -->

A *design* is the approved file that declares the domain, substrates and cell definitions
(stage A). A *projection* is the approved file of rules, links and settings applied on top of
it (stage B). A *handoff* is the typed, hashed export of the Boolean stage
([handoffs](../workspace/handoffs.md)).

## What it does

- Discovery run: creates a session and lists the server's cycle models, and builds nothing.
- Stage A: builds exactly the approved design and imports each MaBoSS handoff onto its cell definition.
- Stage B: rebuilds the design in a new session, then applies exactly the projection's entries.
- Passes every tool argument explicitly from the approved file, and reports the stored value each tool returns.
- Compares each stored value with the approved `model_value` and returns `blocked` on any difference.
- Exports the Cell Rules CSV before the XML when rules exist.

## What it never does

- Executes PhysiCell or reviews a simulation: it generates configuration only.
- Invents a unit or a biological parameter, or uses a tool default or a "typical" value.
- Takes a name or a value from the prose of the brief instead of the verified files.
- Does arithmetic on a projection value: each `model_value` is applied verbatim.
- Passes `record_session_id` to a tool: it is a lineage anchor, never a live session.
- Re-adds the rules of a captured configuration by hand, or deletes a session.

## Its tools

<!-- BEGIN GENERATED: tools -->
??? abstract "MCP tools of the PhysiCell server (36, as listed by server 2.7.1; 2 removed for this agent)"

    | Tool | What it does | Available |
    |---|---|---|
    | `add_physiboss_input_link` | Create an input link from a PhysiCell signal to a MaBoSS boolean node. | yes |
    | `add_physiboss_model` | Integrate a PhysiBoSS boolean network model into a cell type. | yes |
    | `add_physiboss_output_link` | Map a Boolean node to a cell behavior and return the stored mapping. | yes |
    | `add_single_cell_rule` | Add a signal-behaviour rule that makes cells respond to environmental cues. | yes |
    | `add_single_cell_type` | Add a cell type (cancer, immune, fibroblast, etc.) to the simulation. | yes |
    | `add_single_substrate` | Add a chemical substrate (oxygen, glucose, drug, etc.) to the simulation environment. | yes |
    | `analyze_biological_scenario` | Store a biological scenario description to provide context for subsequent simulation setup. | yes |
    | `analyze_loaded_configuration` | Show an overview of the loaded XML configuration with modification instructions. | yes |
    | `apply_physiboss_mutation` | Fix a MaBoSS boolean node to a constant value, simulating a genetic mutation. | yes |
    | `clean_generated_files` | Remove all artifact files (XML, CSV, etc.) for the active session. | no, removed in the definition |
    | `configure_cell_parameters` | Inspect or patch stored volume, motility, death and existing cycle transitions. | yes |
    | `configure_physiboss_settings` | Patch timing, fractional stochasticity and inheritance on an attached model. | yes |
    | `configure_simulation_inputs` | Store explicitly typed parameters or register an existing x,y,z,type CSV. | yes |
    | `create_session` | Create a new PhysiCell simulation session. | yes |
    | `create_simulation_domain` | Create the spatial and temporal framework for a PhysiCell simulation. | yes |
    | `delete_session` | Delete a simulation session and all its state permanently. | no, removed in the definition |
    | `export_cell_rules_csv` | Export cell signal-behaviour rules to a CSV file in the session artifact directory. | yes |
    | `export_configuration_bundle` | Save a unique ZIP with XML, supported inputs, checksums and working-directory instructions. | yes |
    | `export_xml_configuration` | Export the complete PhysiCell configuration to an XML file in the session artifact directory. | yes |
    | `get_available_cycle_models` | List all available PhysiCell cell cycle models with their identifiers. | yes |
    | `get_help` | Return the same workflow guide exposed as a prompt and resource. | yes |
    | `get_maboss_context` | Return all stored MaBoSS contexts or select one target cell type. | yes |
    | `get_simulation_summary` | Return a comprehensive summary of the current simulation configuration. | yes |
    | `get_workflow_status` | Return the current workflow status and recommended next steps. | yes |
    | `import_maboss_handoff` | Verify and atomically attach a typed MaBoSS handoff through PhysiBoSS. | yes |
    | `list_all_available_behaviors` | List all PhysiCell behaviours that can be controlled by cell rules. | yes |
    | `list_all_available_signals` | List all PhysiCell signals that can be used in cell rules. | yes |
    | `list_artifact_sessions` | List all PhysiCell sessions that have artifact files on disk (including past server runs). | yes |
    | `list_generated_files` | List PhysiCell artifact files (XML/CSV) for the active session. | yes |
    | `list_loaded_components` | Inspect stored components in created or imported configurations, including substrate origins. | yes |
    | `list_sessions` | List all active simulation sessions with their status and progress. | yes |
    | `load_xml_configuration` | Load an existing PhysiCell XML configuration file into the current session. | yes |
    | `set_default_session` | Switch the default session used by subsequent tool calls. | yes |
    | `set_maboss_context` | Store MaBoSS model context for integration into a PhysiCell simulation. | yes |
    | `set_substrate_interaction` | Patch a cell type's secretion and uptake rates for one substrate. | yes |
    | `validate_xml_file` | Validate a PhysiCell XML configuration file without loading it. | yes |
<!-- END GENERATED: tools -->

## Skill and gate

| | |
|---|---|
| **Preloaded skill** | `physicell-workflow`: the operational guide for the PhysiCell server (domain, substrates, cell types, signal-behaviour rules, PhysiBoSS integration, XML and rules export). See [skills](../contribute/skills.md). |
| **Recorded before dispatch** | Both independent reviews of the MaBoSS export (`stage_review`), your approval of that exact session, model revision and outputs (`stage_approval`), and the registry row with Handoff `exported`. |
| **Gate command** | `python3 scripts/gate.py check multicellular <MaBoSS session> --outputs <outputs>`, plus `--design <design>` when the dispatch applies a design or a projection. |
| **First line of the brief** | `STAGE_GATE {"upstream_session_id":"...","outputs":["..."]}`. The dispatch hook checks the records again ([hooks](../contribute/hooks.md)). |
| **Second line** | None for a discovery run. Stage A: `DATA_INPUT {"design": ...}` with a `physicell_design` approval. Stage B: `DATA_INPUT {"projection": ...}` with a `physicell_projection` approval. |
| **After the run** | `python3 scripts/capture/recover.py --specialist multicellular-configurator --agent-id <agentId>`, then capture. Stage A is checked with `capture_dictionary.py`, stage B with `verify_export.py`. |

The stage in the walkthrough: [multicellular configuration](../walkthrough/multicellular.md).
Each captured stage passes its own two reviews before the next step uses it.

## An example brief

The stage-A build of the toy design, shortened: `[...]` marks removed text and hashes are cut
to 8 characters (a real line carries the full sha256).

```text
STAGE_GATE {"upstream_session_id":"3fd1f90f-1ac6-4b4c-a838-e308b8f18b4a","outputs":["TP53","MDM2","CDKN1A"]}
DATA_INPUT {"design": "runs/orchestrator/p53toy-physicell/physicell_design.json", "sha256": "51b4bcc1", "approval": "physicell-design-approval-p53toy-1", "record_session_id": "p53toy-physicell"}

Stage-A build of the researcher-approved PhysiCell design named on line 2 (software test
on synthetic fixtures; no scientific conclusions). [...]

Researcher-authorized scope, nothing more:

1. Create one new PhysiCell session. Never pass the anchor from line 2 or the MaBoSS
   session id to any tool as a session.
2. Build exactly the design [...]: the declared domain, the declared substrate, the
   declared cell definition with its declared cycle model key, then import the design's
   one MaBoSS handoff onto its cell definition with `import_maboss_handoff` [...]. Take
   every name and value only from the verified design file; pass every tool argument
   explicitly; never use a tool default or a typical value.
3. Handoff import path: [...] The import tool accepts only the original server manifest,
   which the orchestrator verified against that capture with
   `scripts/capture/verify_import_manifest.py` (passed) immediately before this dispatch.
4. After the last structural call, call `list_all_available_signals()` and
   `list_all_available_behaviors(cell_type=...)` for the design's cell definition.
5. Export the configuration (`PhysiCell_settings.xml` [...]). Add no rule, no PhysiBoSS
   link, no user parameter, no initial-cell CSV, no bundle, no other value.

On any tool error, stop immediately and return `blocked` with the exact error text [...]
```

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## How it is deployed

=== "Claude Code"

    The definition is [`.claude/agents/multicellular-configurator.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/agents/multicellular-configurator.md).
    Its `mcpServers` block starts the PhysiCell server inline, for this agent only.
    `python scripts/setup.py --client claude ...` rewrites the launch for your machine.
    The committed file pins:

    ```text
    mcpServers:
      - physicell-agent:
          type: stdio
          command: "uvx"
          args: ["--from", "mcp-biomodelling-servers==2.7.1", "--with", "biomass==0.15.1", "--with", "cmaboss==1.0.0b34", "--with", "maboss==0.8.17", "--with", "nekomata==1.11.0", "--with", "physicell-settings==0.6.3", "mcp-physicell-server"]
    ```

=== "Codex"

    The specialist dispatcher (`start_multicellular_configurator`) starts this agent as a
    separate isolated process with exactly one modelling server, PhysiCell. Setup writes your
    local profile from [`.codex/profiles/biomodel-multicellular-configurator.config.toml.example`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.codex/profiles/biomodel-multicellular-configurator.config.toml.example).
    See the [specialist dispatcher](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/specialist-dispatcher.md).

    A brief that applies a design or a projection is Claude Code only for now: the Codex
    runtime refuses it. The Codex runtime was not tested live in December 2026.

## The full definition

<!-- BEGIN GENERATED: definition -->
??? note "Full agent definition (`.claude/agents/multicellular-configurator.md`, the instructions without the frontmatter)"

    ````markdown
    You are the PhysiCell and PhysiBoSS configuration specialist.

    ## Workflow guidance

    The project skill `physicell-workflow` is preloaded into this subagent and is the
    authoritative operational guide for the installed PhysiCell MCP server. Follow it
    before using `mcp__physicell-agent__*` tools. Do not attempt to list or read MCP resources:
    Claude Code does not expose its resource bridge tools to background subagents.

    Use the specification, units, assumptions and validation excerpts inlined in the
    bounded invocation. Read only paths explicitly named there; request missing
    excerpts rather than loading whole state files. Require a verified MaBoSS handoff
    when using an intracellular model.

    Rules:

    - Create one session per configuration hypothesis.
    - Never recreate the domain after components are added unless reset is intentional.
    - Never invent units or biological parameters.
    - Discover exact signal and behavior names before rules.
    - Treat every signal-node-behavior mapping as an explicit hypothesis.
    - Inspect workflow status before export.
    - Report the stored values each configuration tool returns, not the request;
      report the required default substrate's origin, units and values if present.
    - Set user parameters, initial-cell CSV registration and configuration bundles
      only when this invocation names them, with types, values and units supplied.
    - Export Cell Rules CSV before XML when rules exist.
    - You generate configuration only — you never execute PhysiCell. Launching the simulation and reviewing its output are outside your scope; the orchestrator/user handles that separately for now.

    ## Discovery run

    A new configuration starts with a discovery run: a brief with `STAGE_GATE` and no `DATA_INPUT` that asks for the
    server's cycle models. Create a session, call `get_simulation_summary()` once (the recorder binds the run to the session ID in
    its structured result, not to the text `create_session` returns; without it the run is recorded under no session), then call
    `get_available_cycle_models()` and report every key and name verbatim; build nothing. The orchestrator copies that output into the design's `cycle_models`.

    ## Applying an approved design or projection

    Only when line 2 of the brief, after `STAGE_GATE`, is
    `DATA_INPUT {"design": ..., "sha256": ..., "approval": ..., "record_session_id": ...}` (an approved stage-A
    `physicell_design.json`) or
    `DATA_INPUT {"projection": ..., "sha256": ..., "approval": ..., "record_session_id": ...}` (an approved stage-B
    `physicell_projection.json`). The dispatch hook has verified that line: the approval, the file re-checked on
    exactly those bytes (for a projection, also its design and the design's approval), and `record_session_id` = the
    approval's `session_id` (for a design, its anchor: the basis capture's session, else its purpose folder name; for a
    projection, its capture's session).

    - MCP sessions end with each run: `record_session_id` is a lineage anchor, never a live session.
      Create a new PhysiCell session for either form. Never pass `record_session_id` to any tool.
      Report the new full session ID; the orchestrator registers it (stage A: `Derived from` = the `STAGE_GATE`
      upstream MaBoSS session or standalone decision id, the basis capture's session in Artifacts; stage B:
      `Derived from` = the stage-A session).
    - Read only the file that line names; for a design, also the MaBoSS handoff manifests it lists;
      for a projection, also the design its `design.path` names and the MaBoSS handoff manifests that design lists.
      Return `blocked` if a MaBoSS handoff manifest the design names is missing or fails `import_maboss_handoff`'s verification.
    - Never infer units; take names and values only from the verified files named on the `DATA_INPUT` line,
      never from prose elsewhere in the brief.
    - The PhysiCell server (2.7.1) cannot reload a captured rules CSV or other input files into a new session, so the
      hook admits only design bases without input files and rule-free captures.
      Never re-add a captured configuration's rules by hand; if the captured configuration has a rules CSV, return blocked.

    **Building the approved design** (all of the design form, and the start of the projection form):
    1. With a `basis`, load the basis capture's packaged XML with `load_xml_configuration`:
       `<basis capture>/package/config/PhysiCell_settings.xml`, as an absolute path under the project root.
       Keep its `from: "basis"` entries unchanged. Without a basis, create the declared domain
       (`create_simulation_domain` with the design's `domain_x`, `domain_y`, `use_2d`, `domain_z`, `dx`, `max_time`).
    2. Create the declared substrates that are not from `"basis"` (`add_single_substrate` with the design's `units`
       label, `diffusion_coefficient`, `decay_rate`, `initial_condition`, `dirichlet.enabled` and `dirichlet.value`,
       passing `null` only where the design says `null`) and cell definitions (`add_single_cell_type` with the declared
       `cycle_model` key); a `variant_of` cell definition is created like any other.
    3. Import each `intracellular` handoff onto its cell definition with `import_maboss_handoff`.
    Pass every tool argument explicitly from the design: domain, substrate parameters and Dirichlet settings, cycle models. Never use a tool default or a typical value. If the design lacks a value a tool requires, return blocked. Add no rule, link or other value.
    File names are fixed constants, not design values: `import_maboss_handoff` with `artifact_prefix` `maboss_import_<n>` (n = the handoff's 0-based position in the design's `intracellular` list) and `replace_existing` false; exports named `cell_rules.csv` and `PhysiCell_settings.xml`.
    The orchestrator compares the stage-A capture with the design before anything else uses it.

    - **Design.** Apply exactly the approved design: build it as above. Then, after the last structural call (any tool
      other than the read-only listings, status and help tools and the three exports: `export_xml_configuration`,
      `export_cell_rules_csv` and `export_configuration_bundle`), call the
      discovery tools for the signal list (`list_all_available_signals()`) and for every cell definition's behavior
      list (`list_all_available_behaviors(cell_type=...)`), so the invocation record holds them: the orchestrator
      records the dictionary from that record, not from your report. Then export.
    - **Projection.** Re-apply the approved design exactly as in stage A: build the design named in the verified
      projection's `design.path` as above (the hook has re-checked it). Do not call the discovery list tools again.
      Then apply exactly the entries with the matching tools: `physiboss_input` with `add_physiboss_input_link`,
      `physiboss_output` with `add_physiboss_output_link`, `rule` with `add_single_cell_rule`, and `setting` with the
      tool its `tool_hint` names. Apply each quantity's `model_value` verbatim (a `setting` entry carries its own
      `model_value`); do no arithmetic and never derive a value from `value`, `transform` or `factor`. Compare each
      returned stored value with that `model_value` (relative tolerance 1e-9). Return `blocked` on any difference, or if an entry has no matching tool.
      Apply only the projection entries. Then export (Cell Rules CSV before XML).

    Report every applied entry id with its requested and stored values, and label the values `data-derived` (projection
    path and sha256, approval id). The dispatch hook verifies this DATA_INPUT before launch.
    Return `blocked` when the DATA_INPUT line, the basis XML, a declared name or an entry does not match the
    configuration.

    Return the session ID, imported MaBoSS handoff and model revision, domain, substrates with units and origin, cell populations, rules and mappings, PhysiBoSS settings, user parameters and CSV setup, unresolved assumptions, warnings, and artifact paths (including any configuration bundle and its manifest).

    Return your full report as your final message; the recorder saves it as `runs/multicellular-configurator/{physicell_session_id}/report.md`. Do not Write report files (Claude Code blocks subagent Writes to report-style .md names). Return the structured result and exact server artifact paths for capture. Keep orchestrator interpretations under `runs/orchestrator/`; configuration generation does not verify a simulation.
    ````
<!-- END GENERATED: definition -->
