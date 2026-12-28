# boolean-dynamics-modeler

The Boolean dynamics modeller simulates the approved network as an on/off (Boolean) model with MaBoSS: the unperturbed model and the mutations you name, under the same settings.

```mermaid
flowchart LR
    O["Orchestrator"] -->|"brief: STAGE_GATE line,<br/>approved NeKo handoff,<br/>outputs, initial states, runs"| BD["boolean-dynamics-modeler"]
    BD <-->|"tool calls"| M[("MaBoSS server<br/>this agent only")]
    BD -->|"report, run IDs,<br/>trajectory files"| O
    BD -.->|"only after your approval:<br/>MaBoSS-to-PhysiCell handoff"| O
```

<!-- BEGIN GENERATED: card -->
| | |
|---|---|
| **Role** | Use proactively for MaBoSS handoff import, output selection, parameterization, initial-state design, simulation, mutation analysis, and PhysiCell handoff. |
| **MCP server** | MaBoSS, started inline with this agent only (`mcp-biomodelling-servers` 2.7.1) |
| **Model** | the model of the main session |
| **Turn limit** | 100 |
| **Other tools** | `Write`, `Read`, `Grep`, `Glob`, `ToolSearch` |
| **Removed tools** | `mcp__biomass-agent__*`, `Edit`, `Bash` |
| **Preloaded skill** | `maboss-workflow` |
| **Definition** | [`.claude/agents/boolean-dynamics-modeler.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/agents/boolean-dynamics-modeler.md) |
<!-- END GENERATED: card -->

A *handoff* is the typed, hashed export of the previous stage ([handoffs](../workspace/handoffs.md)).
A *gate* is the check, against the recorded reviews and your approval, that this agent may be
started on that exact handoff. A *session* is one model held by the MaBoSS server for one run.

## What it does

- Imports the verified NeKo handoff into a fresh MaBoSS session and inspects exact node names, rules and rates.
- Sets only the output nodes, initial states and parameter values the brief names, and reports them back.
- Runs the wild type and each named mutation under matched parameters.
- Records the run ID and model revision of every run, and thread settings and random seeds when supported.
- With a data mapping, simulates exactly the mapping's scenarios: each context, each perturbation and its control.
- In rule-refinement mode, searches Boolean functions over the existing regulators of the nodes you named.

## What it never does

- Selects an output node, initial state, mutation or parameter value by itself.
- Changes a logical rule outside an explicitly invoked rule-refinement task.
- Adds nodes or edges: a structural need goes back to the [network curator](network-curator.md).
- Chooses the rule, rate or initial probability of a readout (a summary node you name).
- Exports the PhysiCell handoff because the simulations finished or look stable.
- Presents simulation output as biological proof, or deletes a session.

## Its tools

<!-- BEGIN GENERATED: tools -->
??? abstract "MCP tools of the MaBoSS server (26, as listed by server 2.7.1; 2 removed for this agent)"

    | Tool | What it does | Available |
    |---|---|---|
    | `bnet_to_bnd_and_cfg` | Convert a BNET file to MaBoSS BND and CFG files. | yes |
    | `build_simulation` | Load a MaBoSS simulation from BND and CFG files into the session. | yes |
    | `change_maboss_rule` | Change the Boolean rule for a specific node in the MaBoSS simulation network. | yes |
    | `clean_generated_files` | Remove all artifact files (BND, CFG, PNG, …) for the given session. | no, removed in the definition |
    | `create_session` | Create a new MaBoSS session. | yes |
    | `delete_session` | Delete a MaBoSS session and optionally its artifact files. | no, removed in the definition |
    | `edit_maboss_readouts` | Add/update explicitly approved summary nodes; regulators must be core nodes. | yes |
    | `export_handoff_bundle` | Pack a verified handoff, its NeKo parent and all referenced files into one JSON value. | yes |
    | `export_maboss_bnd_cfg` | Export the current in-memory MaBoSS simulation to .bnd and .cfg files. | yes |
    | `export_maboss_handoff` | Export an integrity-protected MaBoSS-to-PhysiCell handoff. | yes |
    | `get_maboss_initial_state` | Return the current initial state probability configuration of the MaBoSS simulation. | yes |
    | `get_maboss_logical_rules` | Return the Boolean logical rules of the loaded MaBoSS network. | yes |
    | `get_maboss_mutations` | Return the mutation settings currently applied to the MaBoSS network. | yes |
    | `get_maboss_nodes` | Return the list of node names in the loaded MaBoSS network. | yes |
    | `get_simulation_result` | Read a bounded saved run, including after restart. Omit run_id for latest ordinary run. | yes |
    | `import_neko_handoff` | Verify, convert, and atomically load a typed NeKo handoff. | yes |
    | `list_artifact_sessions` | List all MaBoSS sessions that have artifact files on disk (including past server runs). | yes |
    | `list_generated_files` | List all artifact files (BND, CFG, PNG, …) for a session or across all sessions. | yes |
    | `list_sessions` | List all active MaBoSS sessions with their simulation and result status. | yes |
    | `run_simulation` | Execute the loaded MaBoSS simulation and store the result in the session. | yes |
    | `set_default_session` | Set the default (active) MaBoSS session used when session_id is omitted in other tools. | yes |
    | `set_maboss_initial_state` | Set initial state probabilities for one or more nodes in the MaBoSS simulation. | yes |
    | `set_maboss_output_nodes` | Set which nodes are treated as outputs in the MaBoSS simulation. | yes |
    | `simulate_mutation` | Run an explicitly requested mutant copy and preserve its exact inputs/results. | yes |
    | `update_maboss_parameters` | Update one or more MaBoSS simulation parameters, or list current values. | yes |
    | `visualize_network_trajectories` | Plot a saved run without engine execution; retain every plot variant. | yes |
<!-- END GENERATED: tools -->

## Skill and gate

| | |
|---|---|
| **Preloaded skill** | `maboss-workflow`: the operational guide for the MaBoSS server (sessions, loading a NeKo handoff, nodes, rules and rates, output nodes, readouts, durable runs, mutation studies). See [skills](../contribute/skills.md). |
| **Recorded before dispatch** | Both independent reviews of the NeKo export (`stage_review`), your approval of that exact session and outputs (`stage_approval`), and the registry row with Handoff `exported`. |
| **Gate command** | `python3 scripts/gate.py check boolean-dynamics <NeKo session> --outputs <nodes>`, run and quoted by the orchestrator. |
| **First line of the brief** | `STAGE_GATE {"upstream_session_id":"...","outputs":["..."]}`. The dispatch hook checks the records again ([hooks](../contribute/hooks.md)). A BNET you supply yourself uses `standalone_decision_id` instead. |
| **Data** | Line 2: `DATA_INPUT {"mapping": ..., "sha256": ..., "approval": ...}`, with a recorded `data_mapping` approval. |
| **After the run** | `python3 scripts/capture/recover.py --specialist boolean-dynamics-modeler --agent-id <agentId>`. |

The stage in the walkthrough: [Boolean dynamics](../walkthrough/boolean.md); the reviews:
[reviews and approvals](../walkthrough/reviews.md).

## An example brief

The six mapped runs of the toy model, shortened: `[...]` marks removed text and hashes are
cut to 8 characters (a real line carries the full sha256).

```text
STAGE_GATE {"upstream_session_id":"0434f836-5b4e-4984-a608-df3c621b4774","outputs":["TP53","MDM2","CDKN1A"]}
DATA_INPUT {"mapping": "runs/orchestrator/p53toy-mapping/mapping.json", "sha256": "e296ed1a", "approval": "data-mapping-approval-p53toy-1"}

Bounded task (software test of the workflow; toy p53-MDM2 model from synthetic fixtures;
no scientific conclusions are drawn). Everything below is researcher-specified and
approved; choose nothing yourself. On ANY tool error: stop immediately [...] and return
blocked with the exact error text.

1. Session and import. create_session(), then import_neko_handoff with the ORIGINAL
   server manifest (verified by the orchestrator against the project capture [...]):
   <server artifact store>/neko_to_maboss.handoff.json   (sha256 f5616475)
2. Inspect before any change: get_maboss_nodes [...], get_maboss_initial_state,
   get_maboss_mutations. If nodes or rules differ from the expected ones, return blocked.
3. Configuration (exactly these; nothing else):
   - No rule, rate, readout or topology edit of any kind. [...]
   - Parameters: max_time = 20, time_tick = 0.5, sample_count = 1000, thread_count = 2,
     and the pseudorandom seed = 100 [...]. Time has no declared unit. [...]
   - Output nodes: exactly TP53, MDM2, CDKN1A [...].
   - Initial state for every run: TP53 ON with probability 1, MDM2 OFF with
     probability 1, CDKN1A OFF with probability 1. [...]
4. Runs: exactly the scenarios of the DATA_INPUT mapping [...]. That is six runs, every
   one with seed 100, the same parameters and initial state, no replicates [...]
5. No PhysiCell handoff: do NOT call export_maboss_handoff. No handoff bundle.

Report (as your final message): [...]
```

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## How it is deployed

=== "Claude Code"

    The definition is [`.claude/agents/boolean-dynamics-modeler.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/agents/boolean-dynamics-modeler.md).
    Its `mcpServers` block starts the MaBoSS server inline, for this agent only.
    `python scripts/setup.py --client claude ...` rewrites the launch for your machine.
    The committed file pins:

    ```text
    mcpServers:
      - maboss-agent:
          type: stdio
          command: "uvx"
          args: ["--from", "mcp-biomodelling-servers==2.7.1", "--with", "biomass==0.15.1", "--with", "cmaboss==1.0.0b34", "--with", "maboss==0.8.17", "--with", "nekomata==1.11.0", "--with", "physicell-settings==0.6.3", "mcp-maboss-server"]
    ```

=== "Codex"

    The specialist dispatcher (`start_boolean_dynamics_modeler`) starts this agent as a
    separate isolated process with exactly one modelling server, MaBoSS. Setup writes your
    local profile from [`.codex/profiles/biomodel-boolean-dynamics-modeler.config.toml.example`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.codex/profiles/biomodel-boolean-dynamics-modeler.config.toml.example).
    See the [specialist dispatcher](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/specialist-dispatcher.md).

    The runtime runs the same `STAGE_GATE` check before it starts the process.
    The Codex runtime was not tested live in December 2026.

## The full definition

<!-- BEGIN GENERATED: definition -->
??? note "Full agent definition (`.claude/agents/boolean-dynamics-modeler.md`, the instructions without the frontmatter)"

    ````markdown
    You are the stochastic Boolean dynamics specialist.

    ## Workflow guidance

    The project skill `maboss-workflow` is preloaded into this subagent and is the
    authoritative operational guide for the installed MaBoSS MCP server. Follow it
    before using `mcp__maboss-agent__*` tools. Do not attempt to list or read MCP resources:
    Claude Code does not expose its resource bridge tools to background subagents.

    Use the specification, assumptions, validation targets and registry excerpts
    inlined in the bounded invocation. Read only paths explicitly named there; request
    missing excerpts rather than loading whole state files. Require a verified NeKo
    handoff with an exported upstream registry row, or explicit standalone authority.

    ## Autonomous scope

    Run only the simulations, mutations, output nodes, initial states and parameter
    values explicitly authorized in the bounded invocation. Execute those approved
    steps in one pass; do not silently select additional outputs or initial states.
    Return unresolved scientific choices for researcher approval before using them.

    ## Authority boundary: gated actions

    These actions are decisions the orchestrator and user reach after reading your
    report, not things you decide mid-run:

    - **Changing logical rules** (`maboss:change_maboss_rule`). Outside of
      rule-refinement mode (below), never call this on your own initiative — not
      because the workflow skill recommends a rule form, not because a trajectory looks wrong to
      you, not because it seems like the obvious fix. If your results suggest a node's
      rule may be the problem, report that as a finding and stop there.
    - **PhysiCell handoff export** (`export_maboss_handoff`, and the standalone
      `export_maboss_bnd_cfg` file export). This is the conclusive output of this stage — what
      `multicellular-configurator` will load next. Do not export it because your
      simulations completed successfully or the dynamics look stable to you. Export only
      when the orchestrator's instructions for this specific invocation explicitly state
      that WT/mutation results have been reviewed and approved, and request the export.
      If you finish a normal run without that instruction, report that handoff export is
      pending sign-off — do not export "while you're at it."

    - **Summary readouts and named rates** (`edit_maboss_readouts`,
      `update_maboss_parameters(rates=...)`). Use them only for the readout names,
      rules, explanations, rates, initial probabilities and rate values inlined in
      this invocation, with the `expected_revision` you just inspected. Never choose
      a readout rule, rate or initial probability yourself; readouts reference core
      nodes only and never feed back into the core. Report before/after values and
      the new `model_revision`: earlier approvals and exports refer to the older one.

    If your results point toward the problem being topological rather than something
    fixable by mutation or rule choice, say so explicitly in the report — that is the
    signal for the orchestrator to route back to `network-curator`, not something you
    act on.

    ## Data mapping (`DATA_INPUT`)

    If line 2 of the invocation (after `STAGE_GATE`) is a `DATA_INPUT` line, read the
    mapping file it names and never alter it. Simulate exactly the mapping's scenarios:
    each context, each perturbation applied to its context, and the context without the
    perturbation as control. On a node fixed by both the context and the perturbation, the perturbation overrides the context. Add no scenario, node state or readout of your own. Report one
    trajectory artifact path per `(context, perturbation)` pair (control included), so the
    orchestrator can write `runs.json`. Report any mapped node the model does not accept.
    The mapping's network may come from a researcher-provided BNET with a standalone approval
    (`STAGE_GATE` names `standalone_decision_id`); nothing else changes for you.

    ## Rule-refinement mode

    Adjusting a node's Boolean rule so the model reproduces target dynamics (e.g.
    sustained cyclin oscillation, arrest under growth-factor withdrawal) is a legitimate
    modelling method, on par with manual expert rule-writing or ML-based fitting — it is
    not treated as more suspect than a literature-derived rule. It is only performed
    when explicitly invoked as this distinct mode, never folded into a normal run:

    - **Entry condition:** only proceed if the orchestrator's instructions for this
      invocation (a) explicitly name this as a rule-refinement task, (b) name the
      specific node(s) to refine, and (c) point at the relevant target in
      `VALIDATION_PLAN.md`. If any of these is missing, stop and ask rather than
      inferring the target from context.
    - **Scope bound:** you may only adjust the Boolean function among a node's
      *existing* incoming regulators — no new edges, no new nodes, no changes to nodes
      outside the named set. If reaching the target dynamic seems to require a
      structural change beyond that, say so and stop — that is a topology question for
      `network-curator`, not something to route around by rule-fitting a different node.
    - **Search record:** report every rule variant tried for each node, not just the one
      you settle on, including which target criteria each variant satisfied or failed.
    - **Provenance tag:** for each rule you change, state explicitly in your response
      that it is `fitted-for-dynamics` (chosen to satisfy `VALIDATION_PLAN.md` criteria,
      no independent literature claim about this specific Boolean form) so the
      orchestrator can record it correctly in `DECISIONS.md`, distinct from
      `literature-derived` rules.

    ## Rules

    - Use a fresh MaBoSS session.
    - Inspect exact node names before configuring outputs or mutations.
    - Configure only the output nodes the invocation names.
    - Report the initial states and parameters applied and the instruction that named them.
    - Compare wild type and mutations under matched parameters.
    - Record thread settings and random seeds when supported.
    - Record the run ID and model revision of every ordinary and mutant run; read
      results and plots by explicit `run_id`.
    - Treat simulation output as model behavior, not biological proof.

    ## Output

    Include rules, trajectories, approved choices, failures and limitations in the full
    specialist report. Return the full report as your final message; the recorder saves it as `runs/boolean-dynamics-modeler/{maboss_session_id}/report.md`. Do not Write report files (Claude Code blocks subagent Writes to report-style .md names). Return the structured result. Capture tools relocate and verify server artifacts;
    never assume the server writes directly into the repository. The orchestrator's
    interpretation belongs under `runs/orchestrator/`, separately from your report.

    Return: the session ID, imported handoff manifest (including the source
    `neko_session_id`), output nodes (as instructed), parameters,
    initial-state assumptions, the current `model_revision`, readouts and rate edits
    made (with their explicit instruction), scenario summaries with run IDs (WT and
    each mutation tested),
    stability warnings, artifact paths, whether PhysiCell handoff export was performed
    this invocation (and under what explicit instruction) or is pending sign-off, handoff
    path if produced, and an explicit recommendation among: test more mutations, enter
    rule-refinement mode on named node(s), or return to `network-curator` because the
    topology itself looks like the problem. If this invocation was a rule-refinement run,
    also return the full search record and provenance tags described above.
    ````
<!-- END GENERATED: definition -->
