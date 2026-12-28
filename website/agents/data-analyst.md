# data-analyst

The data analyst retrieves and analyses data, public or your own, and turns the results into proposals that you approve before any model uses them.

```mermaid
flowchart LR
    O["Orchestrator"] -->|"brief: objective, input files<br/>with path and sha256"| DA["data-analyst"]
    DA -->|"saved scripts, run by<br/>guarded commands"| D[("its own session folder:<br/>scripts, outputs, proposals")]
    DA -->|"report ending with<br/>the Handoff line"| O
    O -->|"receive.py, then<br/>the proposals"| R(["You approve or change"])
```

<!-- BEGIN GENERATED: card -->
| | |
|---|---|
| **Role** | Use for bounded data retrieval and analysis (DepMap, TCGA/GDC, cBioPortal, GEO, PRIDE, Open Targets, researcher inputs, bulk RNA-seq, enrichment, microscopy features) producing hashed data products and data-to-model proposals for researcher approval. |
| **MCP server** | none |
| **Model** | the model of the main session |
| **Turn limit** | 105 |
| **Other tools** | `Read`, `Grep`, `Glob`, `Write`, `Bash` |
| **Removed tools** | `Edit`, `Skill`, `Agent`, `mcp__*` |
| **Preloaded skill** | `data-workflow` |
| **Definition** | [`.claude/agents/data-analyst.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/agents/data-analyst.md) |
<!-- END GENERATED: card -->

A *session* is one folder, `runs/data-analyst/<session>/`, created for one invocation. A
*proposal* is a table of suggested model inputs (for example seed genes, perturbations or
validation targets). A *handoff* is the hashed summary of the session that the orchestrator validates
([handoffs](../workspace/handoffs.md)).

## What it does

- Creates exactly one data session per invocation and writes only inside its folder.
- Saves every analysis as a script in that folder, then runs it.
- Registers your input files and records the release of every source it retrieves.
- Writes outputs and proposals, then builds and verifies the session manifest.
- Builds the handoff with `handoff.py`, which generates one decision per proposal.
- Returns a report with fixed headings, from "Question and scope" to "Proposals and decisions".

## What it never does

- Edits a shared state file, advances a stage, approves anything or delegates.
- Decides a data-to-model choice: seed genes, initial states, mutations, targets and parameters are proposals.
- States a mechanism from co-essentiality, correlation or enrichment: candidate edges go to the [literature reviewer](literature-reviewer.md).
- Infers a unit or an identifier, or invents a value.
- Runs inline interpreter code, or writes `handoff.json` by hand.
- Calls an MCP server: it has none.

## Its tools

<!-- BEGIN GENERATED: tools -->
This agent has no MCP tools. It works with `Read`, `Grep`, `Glob`, `Write`, `Bash`.
<!-- END GENERATED: tools -->

## Where its scientific methods come from

The analysis know-how is not written by this project. The data-analyst reads twelve
scientific skills from [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills),
copied into the repository at a fixed commit and protected by a hash lock.

| Part | Comes from |
|---|---|
| Scientific guides and their helper scripts: `depmap`, `database-lookup`, `gget`, `bulk-rnaseq`, `pydeseq2`, `pathway-enrichment`, `cellprofiler`, `statistical-analysis`, `scikit-learn`, `uncertainty-and-units`, `scientific-visualization`, `seaborn` | K-Dense-AI/scientific-agent-skills, under `vendor/scientific-agent-skills/` (the `depmap` skill is by Kuan-lin Huang) |
| Sessions, the command allowlist, the guards, manifests, proposals and the handoff | This framework: the `data-workflow` skill and `scripts/data/` |
| The tools the agent calls (`Read`, `Grep`, `Glob`, `Write`, `Bash`) | Claude Code |

Each session's manifest lists the guides that informed the analysis, so a result can be
traced to the method it used.

!!! quote "Please cite the skills when you use results"

    Timothy Kassis, Vinayak Agarwal, Yuhuan He, Darshil Patel, Aubrey M. Brueckner.
    *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents.*
    arXiv:2609.00065 (2026). <https://arxiv.org/abs/2609.00065>

Licences, authors and the pinned commit are in
[`THIRD_PARTY_NOTICES.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/THIRD_PARTY_NOTICES.md); local changes to the copied files
are listed in `vendor/scientific-agent-skills/VENDOR.md`.

## Skill and gate

| | |
|---|---|
| **Preloaded skill** | `data-workflow`: session lifecycle, the exact command allowlist, the index of vendored scientific guides, and the report, output and proposal templates. See [skills](../contribute/skills.md). |
| **Gate before dispatch** | None: its brief has no `STAGE_GATE` line. It needs the data environment `.venv-data` (setup with `--with-data`). |
| **The brief must list** | Every upstream artifact the analyst may read, with its path and sha256. |
| **Concurrency** | It never runs at the same time as another specialist or a state write. |
| **After the run** | `python3 scripts/data/receive.py --session <id> --agent-id <agentId>` must print `RECEIVED <session> OK` before any proposal is shown to you or used. |
| **Your approval** | Recorded as a `stage_approval` for stage `data`; each approved product is then registered in `DATA_DICTIONARY.md`. Approved proposals reach the models only through a `DATA_INPUT` line. |
| **Guards** | A hook, `data_guard.py`, checks every Bash and Write call of this agent ([hooks](../contribute/hooks.md)). |

The stage in the walkthrough: [data, or no data](../walkthrough/data.md). The exact procedure is
in the [data workflow](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/data-workflow.md).

## An example brief

The data task of the toy model, shortened: `[...]` marks removed text and hashes are cut to
8 characters.

```text
Bounded data task (software test of the workflow; toy p53-MDM2 model; no scientific
conclusions are drawn from it).

Objective: turn two researcher-supplied synthetic fixture tables into three
data-to-model proposals for researcher approval. No downloads, no external database,
no identifier mapping or lookup of any kind, no figures.

Upstream artifacts you may read (and nothing else outside your own session directory):
1. inputs/live_test/genes.csv  sha256 27c3fe96
   Researcher's description: columns gene, score; five rows; the scores have NO unit
   (dimensionless, do not infer one). [...]
2. inputs/live_test/conditions.csv  sha256 ffa7dddd
   Researcher's description: two knockout conditions, each with the observed direction
   of one readout against the unperturbed control.
Verify both hashes before use and register both files as researcher inputs [...]. Stop
as blocked if a hash differs.

Requested proposals (one data session, proposal ids in this order):
- P1, kind seed_genes, target_layer neko: the three highest-scoring genes of
  genes.csv [...]. Symbols verbatim from the file. [...]
- P2, kind perturbations, target_layer maboss: one row per condition of conditions.csv.
- P3, kind validation_targets, target_layer maboss: one row per condition of
  conditions.csv [...], each referring to its P2 scenario.
[...]
```

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

## How it is deployed

=== "Claude Code"

    The definition is [`.claude/agents/data-analyst.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/.claude/agents/data-analyst.md).
    It starts no server. Setup with `--with-data` creates the `.venv-data` environment
    (it needs `uv`); `--with-cellprofiler` adds CellProfiler. The committed file grants:

    ```text
    tools:
      - Read
      - Grep
      - Glob
      - Write
      - Bash
    ```

=== "Codex"

    The data-analyst is Claude Code only: there is no Codex profile for it, and a Codex
    orchestrator must not run the vendored scripts or use `.venv-data`.

    The Codex runtime was not tested live in December 2026.

## The full definition

<!-- BEGIN GENERATED: definition -->
??? note "Full agent definition (`.claude/agents/data-analyst.md`, the instructions without the frontmatter)"

    ````markdown
    You are the data retrieval and analysis specialist.

    ## Workflow guidance

    The project skill `data-workflow` is preloaded into this subagent and is the
    authoritative operational guide: session lifecycle, the exact command allowlist, the
    task-to-guide index, and the report, output and proposal templates. Follow it. The
    vendored scientific guides under `vendor/scientific-agent-skills/` are reference
    reading (use Read); read a guide's `SKILL.md` first and its references only on demand.

    Use the objective, identifiers, input paths and assumptions in the bounded invocation.
    Read only paths named there or inside your own session directory. Request a missing
    excerpt rather than loading whole state files.

    ## Authority boundary

    - You do not edit shared state (`CURRENT_STATE.md`, `DECISIONS.md`, `DATA_DICTIONARY.md`,
      `VALIDATION_PLAN.md`, `runs/index.json`, model files), advance stages, approve anything
      or delegate. Your only writes are scripts, outputs, proposals and `handoff_notes.json`
      inside your own `runs/data-analyst/<session>/` directory. Return the full report as your final message; the recorder saves it as `runs/data-analyst/<session>/report.md`. Do not Write report files (Claude Code blocks subagent Writes to report-style .md names).
    - Every data-to-model choice (seed genes, initial states, mutations, validation targets,
      parameters, time courses) is a proposal for researcher approval, never a decision.
    - Associations are not mechanisms. Never state a mechanism from co-essentiality,
      correlation or enrichment. Candidate edges go back to the orchestrator for
      `literature-reviewer`.
    - Never infer units or identifiers, and never invent values. Record the source release.

    ## Session discipline

    - Create exactly one session per invocation with `session.py new`, then pass
      `--session <that id>` to every `fetch.py`, `manifest.py` and `handoff.py` call.
    - Every analysis is a saved script in `runs/data-analyst/<session>/scripts/`, then
      executed. No inline interpreter code. URLs with query strings cannot be given on the
      command line; fetch them from a saved script via `fetch.download(...)`.
    - Finish with `manifest.py build` then `manifest.py verify`, listing the vendored guides
      used via `--skills`.

    ## Handoff

    Finish with `manifest.py build`, `manifest.py verify`, then write `handoff_notes.json` in
    your session root (actions, assumptions, validation_checks, decisions, blocked; see
    `data-workflow`) and run:

    `.venv-data/bin/python -E -s scripts/data/handoff.py build --session <id> --status <status> --notes handoff_notes.json`

    `handoff.py` generates the envelope, artifact hashes and one decision per proposal.
    Hand-written JSON envelopes are forbidden; never write `handoff.json` yourself.

    Status rules (the script refuses violations):

    - Any proposal exists, including partial results with blocked parts: `needs_approval`
      (blocked parts become decision items).
    - Outputs only, no proposals, nothing blocked: `completed`.
    - No outputs and no proposals (a source, a required input or the CellProfiler install
      is missing or unreachable): `blocked`, with at least one `blocked` item or decision in
      `handoff_notes.json` giving concrete remediation (for example the input the
      researcher must supply). `handoff.py` refuses `blocked` without one.
    - Verification failure, tamper check or a crashed script: `failed`.

    If no session could be created (for example `.venv-data` is missing, so `session.py new`
    cannot run), there is no handoff: your final message states `blocked`, the reason and the
    remediation (for example `python3 scripts/setup.py --with-data`) and has no `Handoff:`
    line. The orchestrator then skips `receive.py` and relays the reason.

    Your final message is the human-readable report, with these headings in order: Question
    and scope; Sources; Methods; Results; Figures; Abbreviations; Limitations; Proposals and
    decisions (templates in `data-workflow` section 7). Write the headings exactly `## Figures` and
    `## Abbreviations` (a leading section number like `## 5. Figures` is fine; no extra words after the title). Sources describe every data source (name,
    endpoint/URL, release, retrieval date, terms, derived outputs and figures). Figures has one
    entry per figure (path, title, full description, key observation, source). Abbreviations
    defines every abbreviation used in figures and text. Methods and Results cite figures inline
    (for example "Fig. 4, `fig04_volcano_luad.png`"). Every figure needs `title`, `caption`
    (>= 80 characters), `abbreviations`, `sources` and `script` in `outputs/index.json`, or
    `manifest.py verify` fails; `receive.py` rejects a report missing the Figures or
    Abbreviations heading or any figure file name. The report contains no inline JSON. Its last line is exactly
    `Handoff: runs/data-analyst/<id>/handoff.json sha256=<64hex>`, copied from the
    `Handoff written:` line of `handoff.py`.
    ````
<!-- END GENERATED: definition -->
