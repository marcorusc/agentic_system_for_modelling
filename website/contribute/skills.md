# Skills

A skill is a Markdown guide (`SKILL.md`) that an agent loads: each specialist gets its workflow skill preloaded, and the main session loads the others on demand.

```mermaid
flowchart LR
    subgraph PRE["Preloaded into one specialist"]
        direction LR
        K1[neko-workflow] --> A1[network-curator]
        K2[maboss-workflow] --> A2[boolean-dynamics-modeler]
        K3[physicell-workflow] --> A3[multicellular-configurator]
        K4[biomass-workflow] --> A4[ode-modeler]
        K5[data-workflow] --> A5[data-analyst]
        K6[review-literature-evidence] --> A6[literature-reviewer]
    end
    subgraph MAIN["Loaded in the main session"]
        direction LR
        U([You]) -->|"type /validate-stage or /checkpoint-model"| O[Orchestrator]
        U -->|"type /model-list, /model-archive, /model-restart, /model-restore"| O
        U -->|"ask to compile PhysiCell"| K7[physicell-build]
        K7 --> O
    end
```

| Kind | Skills | Who starts it |
|---|---|---|
| Workflow guide of a server | `neko-workflow`, `maboss-workflow`, `physicell-workflow`, `biomass-workflow` | Nobody: preloaded into the specialist. The main session delegates instead of loading it |
| Procedure of a specialist | `data-workflow`, `review-literature-evidence` | Preloaded into the specialist; the orchestrator also loads the review procedure before a literature review |
| Stage procedure | `validate-stage`, `checkpoint-model` | You, with the slash command; the orchestrator at a stage transition |
| Build | `physicell-build` | The orchestrator, when you ask to set up or compile PhysiCell |
| Lifecycle | `model-list`, `model-archive`, `model-restart`, `model-restore` | Only you, by typing the command |
| Codex entry point | `biomodelling-orchestrator` | The Codex main session |

## Add or change a skill

- A Claude Code skill is `.claude/skills/<name>/SKILL.md`. The Codex plugin has its own
  copy, `skills/<name>/SKILL.md`. The two differ: edit both when a rule holds for both
  clients, and reinstall the Codex plugin after changing its skills.
- To preload a skill, list it under `skills:` in the agent definition
  (`.claude/agents/<name>.md`).
- The NeKo, MaBoSS and PhysiCell workflow skills open with an "Operational snapshot" line
  naming the server version. Setup checks those three against the pin; `biomass-workflow`
  has no such line. Recheck every workflow skill against the live tool schemas at each
  backend change.
- A skill that only the user may start carries `disable-model-invocation: true`.
- Tests pin strings in skills (`tests/codex/test_static_governance.py`,
  `tests/codex/test_ode_profiles_skills.py`). Run the suites, then
  `python3 scripts/site/generate.py`: the "Purpose" column below is the `description`
  of each skill's frontmatter.

## All skills

<!-- BEGIN GENERATED: table -->
| Skill | Preloaded into | Claude Code | Codex | Purpose |
|---|---|---|---|---|
| `biomass-workflow` | `ode-modeler` | yes | yes | Route authorized ODE construction, Text2Model editing, BioMASS validation, provisional candidate preservation and approved exploratory simulation through the isolated ODE specialist. |
| `biomodelling-orchestrator` | the main session, on demand | no | yes | Coordinate this repository's staged biological-modelling workflow, specialist routing, approvals, lineage, and durable state. Use for end-to-end model work or deciding the next permitted stage. |
| `checkpoint-model` | the main session, on demand | yes | yes | Checkpoints the biological modelling project before compaction, clearing, stage transition, or session exit. |
| `data-workflow` | `data-analyst` | yes | no | Operational guide for the data-analyst specialist (sessions, command allowlist, vendored guide index, output and proposal templates). Preloaded into data-analyst; the main session delegates data work to that agent instead of loading this skill. |
| `maboss-workflow` | `boolean-dynamics-modeler` | yes | yes | Operational guide for the MaBoSS MCP server — sessions, loading a BNET or NeKo handoff, inspecting nodes/rules/rates, restricting output nodes, summary readouts, running and analysing durable simulation runs, mutation studies, and debugging slow or hanging runs. Preloaded into the boolean-dynamics-modeler subagent; in the main session, delegate MaBoSS work to boolean-dynamics-modeler instead of loading this skill. |
| `model-archive` | the main session, on demand | yes | yes | Create a named, Git-backed archive of the current biological-model state. Use only when the user explicitly invokes /model-archive and supplies an archive name. |
| `model-list` | the main session, on demand | yes | yes | List the currently loaded biological-model attempt and named Git-backed archives. Use only when the user invokes /model-list or asks which model states are available. |
| `model-restart` | the main session, on demand | yes | yes | Safely discard the current modelling direction and reset scientific state to pristine templates. Use only when the user explicitly invokes /model-restart. |
| `model-restore` | the main session, on demand | yes | yes | Restore a named biological-model archive without rolling back agent configuration or inputs. Use only when the user explicitly invokes /model-restore with an archive name. |
| `neko-workflow` | `network-curator` | yes | yes | Operational guide for the NeKo MCP server — session/network creation, connectivity auditing, connection strategies (connect_targeted_nodes, bridge_components, apply_global_connection), history navigation, export, and debugging exploded or disconnected networks. Preloaded into the network-curator subagent; in the main session, delegate NeKo work to network-curator instead of loading this skill. |
| `physicell-build` | the main session, on demand | yes | no | Set up and compile PhysiCell (template, template_BM or physiboss-tutorial) from a pinned release, optionally with a verified captured configuration copied in. Use when the researcher asks to set up, install or compile PhysiCell. Orchestrator only; no specialist. |
| `physicell-workflow` | `multicellular-configurator` | yes | yes | Operational guide for the PhysiCell MCP server — domain, substrate, and cell-type setup, parameter and substrate-interaction patches, signal-behavior rules, PhysiBoSS integration, and XML/cell-rules export. Preloaded into the multicellular-configurator subagent; in the main session, delegate PhysiCell work to multicellular-configurator instead of loading this skill. |
| `review-literature-evidence` | `literature-reviewer` | yes | yes | Reviews PubMed evidence for biological interactions and model assumptions using an explicit evidence matrix. |
| `validate-stage` | the main session, on demand | yes | yes | Coordinates independent scientific review and reproducibility audit before approving a modelling-stage transition. |
<!-- END GENERATED: table -->

See also: [the team of agents](../agents/index.md), [Hooks](hooks.md), [Scripts](scripts.md).
