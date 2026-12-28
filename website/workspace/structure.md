# Folder structure

One repository holds one model: a few state files at the root, your data in `inputs/`, and everything the agents produce in `runs/` and `evidence/`.

```text
my-model/
├── MODEL_SPEC.md                 # the question, scope, entities, model form, limitations
├── DATA_DICTIONARY.md            # identifiers, units, sources and versions
├── ASSUMPTIONS.md                # accepted and proposed assumptions, kept apart
├── DECISIONS.md                  # decisions, reviews and your approvals
├── CURRENT_STATE.md              # active stage, session registry, warnings, next action
├── VALIDATION_PLAN.md            # declared criteria and their results
├── VALIDATION_CRITERIA.yaml      # the same criteria in executable form
├── CLAUDE.md  AGENTS.md          # the orchestrator's policy (Claude Code / Codex)
├── inputs/                       # your source data, preserved as you gave it
├── runs/
│   ├── index.json                # index of captures and invocation records, kept by scripts
│   ├── <specialist>/<session-id>/    # everything one modelling session produced
│   │   ├── report.md             # the specialist's final message, written once
│   │   ├── invocation/<agent-id>/    # task.txt, tool_calls.json, transcript.jsonl, invocation.json
│   │   ├── exports/<agent-id>/   # server files saved after the run, with exports.json hashes
│   │   ├── boolean-handoffs/<capture>/    # network-curator: NeKo → MaBoSS handoff
│   │   ├── ode-handoffs/<capture>/        # network-curator: NeKo → BioMASS handoff
│   │   ├── physicell-handoffs/<capture>/  # boolean-dynamics-modeler: MaBoSS → PhysiCell handoff
│   │   ├── configs/<capture>/    # multicellular-configurator: PhysiCell XML and its package
│   │   └── captures/<capture>/   # ode-modeler: a BioMASS model revision
│   ├── data-analyst/<session-id>/    # scripts/, outputs/, proposals/, handoff.json
│   ├── <reviewer>/<agent-id>/    # one review: report.md, task.txt, invocation.json
│   └── orchestrator/<purpose>/   # summaries, analyses, mapping and design files, figures
├── evidence/reports/<neko-session>/
│   ├── <source>__<target>.md     # one literature report per interaction, never overwritten
│   └── candidates/               # reports on proposed interactions
├── memory/  src/                 # durable project notes; project-specific code
├── templates/  .model/           # empty state files; the list of what a restart resets
├── .claude/
│   ├── agents/                   # the eight specialist and reviewer definitions
│   ├── skills/                   # workflow guides and slash commands
│   ├── scripts/                  # hooks (guards, recorder) and the lifecycle script
│   └── settings.json             # which hook runs when, and permissions
├── skills/  .codex/              # the skills and specialist profiles for Codex
├── scripts/                      # state.py, gate.py, capture/, validate/, data/, jobs/, ode/, physicell/
├── docs/                         # the agents' reference documents
├── setup/                        # pinned versions and lock files
├── tests/                        # regression suites
└── vendor/                       # data-analysis skills from a third party
```

Three words used above:

Session
:   One working instance of a modelling server (NeKo, MaBoSS, PhysiCell, BioMASS). Each server issues its own session ID, and each session gets its own folder.

Capture
:   A copy of a server export placed under `runs/`, with the sha256 hash of every file, so it can be checked later.

Handoff
:   The files one stage passes to the next. See [Handoffs](handoffs.md).

## `runs/` after a full pipeline

Directory and file names from one run of the toy model (session IDs shortened):

```text
runs/
├── index.json
├── data-analyst/data-20261228T014151Z-d6eb…/   # proposals/: P1_seed_genes.csv, P2_perturbations.csv, P3_validation_targets.csv
├── network-curator/
│   ├── 1cbcb40a…/                # build from the approved seeds: exports/ invocation/ report.md
│   └── 0434f836…/                # curation and export: + boolean-handoffs/export-1/
├── boolean-dynamics-modeler/
│   ├── 586a359e…/                # simulations: exports/ invocation/ report.md
│   └── 3fd1f90f…/                # handoff export: + physicell-handoffs/tumor-export-1/
├── multicellular-configurator/
│   ├── 3dc9a33c…/                # discovery run: invocation/ report.md
│   ├── cf2b350d…/                # stage A (design): + configs/stage-a-1/
│   └── aba915c7…/                # stage B (projection): + configs/stage-b-1/
├── scientific-reviewer/<agent-id>/        # four reviews
├── reproducibility-auditor/<agent-id>/    # four audits
└── orchestrator/
    ├── p53toy-mapping/           # mapping.json, runs.json, criteria.json
    ├── p53toy-physicell/         # physicell_design.json, physicell_projection.json, physicell_verification.*.json
    ├── reviews/<session>/        # command_outputs.txt, comparison.md
    ├── validation/               # p53toy-boolean-evaluation-1.json
    └── physicell-build/<timestamp>-template_BM/   # report.md, report.json
```

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

Every specialist run is a new session, so a stage often has several folders: the Boolean stage above
has one session for the simulations and one for the handoff export.

## Who writes what

| Path | Written by | By hand? |
|---|---|---|
| `inputs/` | You | Yes: put your source data here |
| `MODEL_SPEC.md`, `ASSUMPTIONS.md` | The [orchestrator](../agents/orchestrator.md), from what you agree with it | Through the orchestrator |
| `CURRENT_STATE.md` prose sections (objective, active stage, warnings, next action) | The orchestrator, one section at a time | Through the orchestrator |
| `CURRENT_STATE.md` registry, `DECISIONS.md`, `VALIDATION_PLAN.md`, data products in `DATA_DICTIONARY.md` | `scripts/state.py` (see [State files](state-files.md)) | Never |
| `runs/<specialist>/<session-id>/report.md`, `invocation/`, `exports/` | The recorder hook and `scripts/capture/recover.py` | Never; nothing is overwritten |
| Captures (`boolean-handoffs/`, `physicell-handoffs/`, `configs/`, ...) and `runs/index.json` | The `scripts/capture/record_*.py` commands | Never |
| `runs/data-analyst/<session-id>/` | The [data-analyst](../agents/data-analyst.md), inside its own session folder only | Never |
| `runs/orchestrator/<purpose>/` | The orchestrator; a manually prepared input needs a `CHANGES.md` beside it | Through the orchestrator |
| `evidence/reports/` | The [literature-reviewer](../agents/literature-reviewer.md) only; a re-review is a new `.r2.md` file | Never |
| `.claude/agents/*.md` launch lines | `scripts/setup.py` (machine-specific: review before committing) | Review only |

!!! warning "Why not by hand"
    Reviews, approvals and gates bind to the sha256 of the files they name. A file that changed
    afterwards fails the next check.

The commands are listed in [Scripts](../contribute/scripts.md); the capture commands are described in the
[capture guide](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/scripts/capture/README.md).

## What survives a restart or a restore

`/model-restart` resets the model to empty templates; `/model-restore <name>` brings an archived model back.
Both first save the current state under a `model/recovery/*` Git tag.

| Path | `/model-restart` | `/model-restore <name>` |
|---|---|---|
| The seven state files, `memory/MEMORY.md` | Reset to `templates/` | Replaced by the archive's copy |
| `runs/`, `evidence/`, `memory/`, `src/` | Emptied | Replaced by the archive's copy |
| `inputs/` | Kept | Kept |
| `.claude/`, `.model/`, `templates/`, `docs/`, `CLAUDE.md`, `README.md` | Kept | Kept; agent definitions are not rolled back |
| Server sessions | Never deleted | IDs in the archive are provenance only |

!!! note "After either command"
    Run `/clear` before you continue, so the previous conversation does not leak into the new state.
    Only you can start these commands; the agents cannot.

The exact list of paths is in
[`.model/config.json`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.model/config.json).
