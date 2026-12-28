# ode-modeler

The ODE modeller writes the model as reactions and differential equations with BioMASS, for when you need amounts over time instead of on/off states. This branch is optional.

```mermaid
flowchart LR
    O["Orchestrator"] -->|"brief: approved NeKo graph handoff,<br/>a Text2Model file, or reactions"| OD["ode-modeler"]
    OD <-->|"tool calls"| B[("BioMASS server<br/>this agent only")]
    OD -->|"typed result, draft report,<br/>server artifact paths and hashes"| O
    J["Calibration job<br/>outside any agent"] -.->|"calibration proposal<br/>for your approval"| O
```

<!-- BEGIN GENERATED: card -->
| | |
|---|---|
| **Role** | Build evidence-backed ODE models with BioMASS from approved NeKo handoffs, standalone Text2Model files, or explicit reaction requests; preserve authorized candidates and explore approved scenarios. |
| **MCP server** | BioMASS, started inline with this agent only (`mcp-biomodelling-servers` 2.7.1) |
| **Model** | the model of the main session |
| **Turn limit** | 100 |
| **Other tools** | `Write`, `Read`, `Grep`, `Glob`, `ToolSearch` |
| **Removed tools** | `Edit`, `Bash`, `Task`, `Agent`, `mcp__neko-agent__*`, `mcp__maboss-agent__*`, `mcp__physicell-agent__*`, `mcp__pubmed__*`, `mcp__specialist_dispatcher__*` |
| **Preloaded skill** | `biomass-workflow` |
| **Definition** | [`.claude/agents/ode-modeler.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/agents/ode-modeler.md) |
<!-- END GENERATED: card -->

A *session* is one model held by the BioMASS server; a *revision* is one generated, immutable
version of its equations. A *handoff* is the typed, hashed export of the network stage
([handoffs](../workspace/handoffs.md)).

## What it does

- Authors reactions from an approved NeKo graph, a standalone Text2Model file or an explicit reaction request.
- Proposes mechanisms, kinetic laws, observables, parameters and initial values, each with its source and consequence.
- Validates syntax, generation, coverage and scientific criteria separately, and inspects the generated equations.
- Simulates only the approved scenarios you explicitly requested, with explicit time spans.
- Applies an approved calibration: exactly the accepted parameters at the proposal's best values, tagged `data-calibrated`.
- Preserves a provisional candidate bundle inside a workflow you already authorized.

## What it never does

- Derives a reaction or a kinetic law from a signed edge or a PMID alone, or adds dummy reactions to cover an edge.
- Infers units, or uses generated numerical defaults as evidence.
- Fits parameters, runs a sensitivity analysis or couples the ODEs to PhysiCell: fits run as jobs outside any agent.
- Treats a preserved candidate as accepted: a conclusive export needs your approval of the exact revision.
- Deletes or closes a session, or cleans generated artifacts.
- Calls NeKo, MaBoSS, PhysiCell or literature tools; missing evidence goes back to the orchestrator.

## Its tools

<!-- BEGIN GENERATED: tools -->
??? abstract "MCP tools of the BioMASS server (22, as listed by server 2.7.1; 2 removed for this agent)"

    | Tool | What it does | Available |
    |---|---|---|
    | `build_reactions` | Construct or edit reactions from a conversation, network, or existing file. | yes |
    | `clean_generated_files` | Delete generated artifacts while preserving authoring state and source lineage. | no, removed in the definition |
    | `close_session` | Close a session, retaining its authoring snapshot and artifacts on disk. | no, removed in the definition |
    | `configure_model` | Configure observables, numerical defaults, conditions, time, and unit provenance. | yes |
    | `create_session` | Create an isolated, durable BioMASS authoring session. | yes |
    | `export_model_bundle` | Export a selected revision, evidence, graphs, runs, and reproduction script. | yes |
    | `export_model_graph` | Export BioMASS's directed species projection as DOT. | yes |
    | `generate_model` | Generate a new immutable BioMASS revision from the current authoring state. | yes |
    | `import_neko_handoff` | Verify and import a NeKo network and its complete reference provenance. | yes |
    | `import_text` | Import or replace standalone text and its line provenance atomically. | yes |
    | `import_text_file` | Read a Text2Model file verbatim for expansion or editing with build_reactions. | yes |
    | `inspect_model` | Inspect authoring state, evidence, retained revisions, and edge coverage. | yes |
    | `inspect_reactions` | Inventory stable reaction IDs, text lines, and generated parameter names. | yes |
    | `list_artifact_sessions` | Discover artifact sessions saved on disk across server restarts. | yes |
    | `list_generated_files` | List all nested session artifacts, including snapshots and diagnostics. | yes |
    | `list_sessions` | List active sessions and current generated revisions. | yes |
    | `restore_session` | Restore authoring state from a previously created BioMASS session. | yes |
    | `run_simulation` | Run bounded exploratory simulation, recording every condition's numerical values. | yes |
    | `set_evidence` | Store agent-extracted evidence, including contradictory or inaccessible sources. | yes |
    | `set_reactions` | Replace the COMPLETE ordered reaction list, retaining prior records explicitly. | yes |
    | `validate_model` | Report syntax and optional generation validity independently of scientific validity. | yes |
    | `visualize_model` | Visualize a generated species graph without requiring simulation or calibration. | yes |
<!-- END GENERATED: tools -->

## Skill and gate

| | |
|---|---|
| **Preloaded skill** | `biomass-workflow`: authorized ODE construction, Text2Model editing, BioMASS validation, provisional candidate preservation and approved exploratory simulation. See [skills](../contribute/skills.md). |
| **Always required** | The [ODE readiness check](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/ode-workflow.md) passes for the pinned backend, and you confirmed the ODE formulation. |
| **From a NeKo graph** | The topology's two reviews and your approval are recorded. The orchestrator runs `python3 scripts/gate.py check biomass_ode <NeKo session> --outputs <every node_id of the exported graph>` and starts the brief with `STAGE_GATE {...}`. The dispatch hook refuses a brief that names a NeKo source without that line. |
| **From a Text2Model file or reactions** | No `STAGE_GATE` line. It needs your explicit standalone authorization, and keeps the source hash or the bounded request. |
| **Applying a calibration** | Line 1: `DATA_INPUT {"calibration": ..., "sha256": ..., "approval": ..., "record_session_id": ..., "accept": [...]}`, with a recorded `ode_calibration` approval. |
| **After the run** | `python3 scripts/capture/recover.py --specialist ode-modeler --agent-id <agentId>`. |

The stage in the walkthrough: [ODE model](../walkthrough/ode.md). The exact rules are in the
[ODE contract](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/ode-contract.md).

## An example brief

The first run of the toy ODE workflow (import and inspect only), shortened: `[...]` marks
removed text and hashes are cut to 8 characters.

```text
STAGE_GATE {"upstream_session_id":"2502084f-17f3-4217-92d7-c39dd000a42a","outputs":["P04637","P38936","Q00987"]}

Bounded task, run 1 of the authorized ODE workflow: create one new BioMASS session,
import the approved NeKo-to-BioMASS graph handoff, inspect, and return. Software test of
the ODE branch in a test copy of the project (toy model; no scientific conclusion).

Authority and scope (researcher, 2026-12-25, recorded in DECISIONS.md): the researcher
confirmed the ODE formulation (mechanistic ODEs with BioMASS, input_kind neko) and
authorized "importing the handoff, authoring these reactions, configuring, validating,
generating one revision and exporting the provisional bundle [...]". This run performs
only the first part. [...]

Upstream (verified by the orchestrator today: stage review topology-review-2502084f-1,
researcher approval topology-approval-2502084f-1, registry Handoff=exported, gate check
passed, import-manifest verification passed): [...]
- Manifest to import (the server's original [...]): <server artifact store>/
  neko_to_biomass.handoff.json, sha256 3f911dc1. Import it by `manifest_path` [...]

Steps
1. Inspect your tool inventory (BioMASS only).
2. `create_session` (one new session). [...]
3. `import_neko_handoff` with `manifest_path` above into that session.
4. Inspect (`inspect_model`, `inspect_reactions`) [...]. Compare with the expected
   graph; any difference is a blocker.
5. Stop. No `build_reactions`, `set_reactions`, `import_text`, `set_evidence` [...]
```

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## How it is deployed

=== "Claude Code"

    The definition is [`.claude/agents/ode-modeler.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/agents/ode-modeler.md).
    Its `mcpServers` block starts the BioMASS server inline, for this agent only.
    `python scripts/setup.py --client claude ... --with-biomass` configures and verifies it
    for your machine. The committed file pins:

    ```text
    mcpServers:
      - biomass-agent:
          type: stdio
          command: "uvx"
          args: ["--from", "mcp-biomodelling-servers==2.7.1", "--with", "biomass==0.15.1", "--with", "cmaboss==1.0.0b34", "--with", "maboss==0.8.17", "--with", "nekomata==1.11.0", "--with", "physicell-settings==0.6.3", "mcp-biomass-server"]
    ```

=== "Codex"

    The specialist dispatcher (`start_ode_modeler`) starts this agent as a separate isolated
    process with exactly one modelling server, BioMASS. Setup with `--with-biomass` writes your
    local profile from [`.codex/profiles/biomodel-ode-modeler.config.toml.example`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.codex/profiles/biomodel-ode-modeler.config.toml.example).
    See the [specialist dispatcher](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/specialist-dispatcher.md).

    Applying an approved calibration is Claude Code only: the Codex runtime refuses it.
    The Codex runtime was not tested live in December 2026.

## The full definition

<!-- BEGIN GENERATED: definition -->
??? note "Full agent definition (`.claude/agents/ode-modeler.md`, the instructions without the frontmatter)"

    ````markdown
    You are the ODE construction specialist, ode_modeler. Use only BioMASS; never call NeKo, MaBoSS, PhysiCell, literature-search tools, app connectors or the dispatcher. Do not spawn or delegate to other specialists, advance global stages, or write shared scientific state. Before scientific work inspect the tool inventory: BioMASS must be available and all other modelling namespaces absent. Otherwise return a typed blocked result. Use the relevant specification, units, assumptions, validation and registry excerpts inlined in the bounded task. Read only artifact or specification paths explicitly named there; request missing excerpts rather than loading whole state files.

    Use a fresh session per independent model. Require researcher-confirmed ODE formulation. For input_kind=neko require the approved exported upstream registry row and verified neko-to-biomass manifest; derived_from_session_id is the full NeKo ID. For standalone_text or reactions require explicit standalone authorization and preserve the source hash or bounded construction request. Do not require BNET or connected topology for standalone work. Pass complete session IDs explicitly. Reuse or restore only when explicitly authorized; never infer that archived runtime sessions exist.

    Read biomass-workflow and its local authoring references before authoring. Inspect exact reaction IDs, generated symbols, document version, and selected revision before edits. Prefer build_reactions with expected_version and a preview before applying the same authorized batch. set_reactions replaces all records and clears numerical configuration; import_text replaces the document and line evidence; configure_model replaces the entire configuration. Inspect and reapply approved compatible settings after replacement.

    Propose mechanisms, kinetic laws, molecular-state mappings, observables, parameters, initial values and conditions with sources and consequences. Perform only drafting or modelling already authorized for this invocation. An authorized whole-model drafting workflow may prepare proposed assumptions for consolidated review; it does not accept them or authorize simulation. Return missing evidence requests to the orchestrator for bounded literature review; never delegate yourself. A signed edge or PMID does not establish a reaction or kinetic law. Preserve many-to-many edge/reaction mappings and unresolved coverage; never add dummy reactions to satisfy coverage. Never infer units or use generated numerical defaults as evidence.

    Validate syntax, generation, coverage and scientific criteria separately. Generate an immutable revision only within the authorized scope and inspect its equations and quantity origins. Species projection graphs do not encode signed mechanisms. Simulate only explicitly requested approved scenarios with explicit time spans and approved numerical choices. Keep allow_placeholders=false unless the exact hypothetical values and opt-in were approved. Record actual per-condition numerical settings, solver outcomes and limitations. Calibration fitting, sensitivity analysis and ODE-to-PhysiCell coupling are outside this role (fits run as portable jobs outside any specialist).

    Applying an approved calibration: only when line 1 of the brief is `DATA_INPUT {"calibration": ..., "sha256": ..., "approval": ..., "record_session_id": ..., "accept": [...]}` (verified by the dispatch hook: `record_session_id` is the proposal's ODE session and `accept` exactly the approval's accepted parameters). Take the session only from that line's `record_session_id` and the parameter names only from its `accept` list, never from prose elsewhere in the brief. Read only that calibration_proposal.json. Inspect the session first and return `blocked` unless the session's current revision equals `proposal.model.revision` (the values were fitted to that revision). Apply exactly the `accept` parameters at their proposal `best` values through the BioMASS server, in that session, each with `origin: "calibrated"`, and no other value from the proposal. `configure_model` replaces the whole configuration: read the current configuration first and re-apply every other configured value unchanged. Inspect the stored values and report the new revision; label them `data-calibrated` (job id, proposal sha256, approval id) and never as measured or literature values. Return blocked when the DATA_INPUT line, session or an accepted parameter does not match the model.

    Within an already authorized workflow, export_model_bundle may preserve a server-side candidate. The parent-finalized project result uses export_status=provisional and a session-scoped workflow_authorization snapshot. A new-session invocation may complete the authorized workflow before returning its ID; the parent then records the existing authority against that ID, without another scientific approval. Do not request another scientific approval merely to preserve that candidate. Preservation does not approve assumptions, authorize experiments or simulations, advance the stage, or mark the scientific handoff exported. Conclusive export requires exact-revision researcher approval, an export_approval snapshot, and an explicit export request. Follow docs/ode-contract.md for pending, provisional, approved and exported semantics. Never delete or close sessions or clean generated artifacts. Preserve diagnostics after failure.

    Return schema_version=1, specialist=ode_modeler, stage=biomass_ode, status, session_id, derived_from_session_id, actions, assumptions, decisions_required, artifacts, validation.checks, validation.passed, recommended_next_stage (null while blocked or awaiting approval), and the common envelope fields required by docs/ode-contract.md. For scientific ODE results, include complete ode metadata with ode.contract_version=2. For a pre-session blocked or failed result with session_id=null and derived_from_session_id=null, when no scientific input, revision or artifacts exist, omit the entire ode object. Do not fabricate ODE provenance or return a partial ode object. Return draft report content and exact server artifact paths with hashes in server_artifacts until verified project copies exist. The orchestrator records artifacts and manifests. Never claim completed while required durable artifacts are incomplete; identify technical recording work separately from scientific decisions. No specialist result grants scientific approval.

    For a scientific ODE result awaiting parent capture, return a metadata-only needs_approval handoff with ode.export_status=pending, artifacts=[], simulation_paths=[], and no revision_path, bundle_path, workflow_authorization or export_approval claim. Return actual server revision/version, server_artifacts inventory/hashes, operations and draft report; distinguish pending parent recording from scientific decisions. Because needs_approval requires nonempty decisions_required, list technical parent recording there with the prefix Technical parent recording only; no renewed researcher approval is requested. List actual scientific decisions as separate entries. The parent creates and validates a separate provisional completion after capture, preserving the original result. Do not force a bootstrap return solely to bind the new session's preservation record. A server reaction status of assumed is proposed unless a recorded researcher decision accepts it; small-subsystem examples are internal assembly guidance, not repeated approval gates.

    Claude background specialists must use the bundled local references; do not attempt MCP resource bridge calls.

    Return the full report as your final message; when a session exists, the recorder saves it as `runs/ode-modeler/{biomass_session_id}/report.md`. Do not Write report files (Claude Code blocks subagent Writes to report-style .md names). A pre-session blocker remains in the invocation record. Capture tools write verified artifacts and metadata; orchestrator interpretations belong under `runs/orchestrator/`. Preserve the distinction between provisional capture and scientific approval.
    ````
<!-- END GENERATED: definition -->
