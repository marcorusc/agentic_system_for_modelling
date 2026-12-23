---
name: checkpoint-model
description: Checkpoints the biological modelling project before compaction, clearing, stage transition, or session exit.
---

# Checkpoint the model

Coordinate the main session to:

1. Collect the latest specialist summaries.
2. Record every active full MCP session ID.
3. Record current NeKo history, MaBoSS settings, and PhysiCell workflow state when applicable.
4. Record artifact and handoff paths and hashes.
5. Record parameters, output nodes, initial states, mutations, mappings, and warnings.
6. Record registry rows, handoff progress and validation results in
   `CURRENT_STATE.md` with `python3 scripts/state.py <operation> --input <file.json>`
   (`registry-add`, `registry-supersede`, `registry-handoff`, `validation`); never edit
   those tables directly. `state.py` has no operation for the prose sections (objective,
   active stage, completed work, warnings, unresolved questions, next action): update
   those by editing that section only.
7. Record accepted and rejected choices in `DECISIONS.md` with `state.py decision` or
   `state.py record`.
8. Do not edit `runs/index.json`: the capture scripts maintain it. Confirm every
   artifact of this stage has its row; index a complete capture that is missing one
   with `python3 scripts/capture/index.py --recover-capture <capture>`.
9. Run `git branch --show-current` before staging. Report the result. If it is
   empty or does not start with `model/`, do not commit; ask the user to create or
   switch to a dedicated local model branch. Never switch branches in this skill.
10. Inspect `git status` and the relevant diffs. Exclude unrelated pre-existing
   changes, secrets, caches, and generated files.
11. If durable state is complete and validation has passed, stage explicit
    task-relevant paths and create one local commit named
    `checkpoint(<stage>): <scientific state>`.
12. Record the content-checkpoint commit ID in `CURRENT_STATE.md` (`state.py
    checkpoint`) with one follow-up commit named `checkpoint(<stage>): record checkpoint`. Do not try to record that
    metadata commit's own ID inside itself.
13. Report missing provenance, unresolved biological decisions, the files committed,
    and the resulting commit ID or the reason no commit was created.

Do not push, pull, fetch, switch branches, rebase, amend, create tags or remotes,
rewrite history, clean the worktree, or delete sessions or artifacts. Do not create
an empty commit. State whether it is safe to run `/compact`, `/clear`, or end the
session.


## ODE state

Apply `docs/ode-contract.md` to `ode_modeler` / `biomass_ode`. Verify source kind,
lineage, document version, selected revision, complete captured inventory, evidence,
actual numerical settings and scenario results. Validate ODE evidence reports with
`python3 scripts/evidence_contract.py <report paths>`; it recognises an ODE claim report by
its path. Distinguish provisional workflow authorization from exact
session/revision conclusive-export approval; a candidate snapshot keeps the
scientific registry pending. Existing `runs/` and `evidence/` lifecycle scopes
already include ODE artifacts. Successful solves are not biological validation.
Preserve the independent reviewer and auditor requirements.

## Local Git checkpoints

Git provides a local, recoverable history of the project files; it does not replace
the scientific sources of truth (CLAUDE.md "Sources of truth"), MCP history, or
immutable run artifacts. Steps 9 to 12 above are the whole Git procedure; in addition:

- Update and validate the durable scientific state before creating the checkpoint.
- Local checkpoint commits are authorized by this workflow. Pushing, fetching,
  pulling, switching branches, rebasing, amending, force operations, tags, remotes,
  and destructive cleanup remain outside scope unless the user explicitly requests
  them.
- If provenance is incomplete, validation fails, or relevant changes cannot be
  separated safely from unrelated work, do not commit. Report the blocker and leave
  the worktree intact.

## Session registry

The registry in `CURRENT_STATE.md` (columns, statuses, and what `Derived from` holds for
each stage, including standalone sources, ODE sessions and the two PhysiCell stages) is
defined in CLAUDE.md "Session registry". For a checkpoint:

- Write rows only with `state.py registry-add`, `registry-supersede` and
  `registry-handoff`. A superseded session keeps its row, marked `superseded`, and the
  new session gets a new row: the table is an append-only log.
- A row's `Derived from` and `Artifacts` are fixed when it is added: `Artifacts` holds paths and short
  hashes, never status words or a run narrative. What changes later goes in `Handoff`, `Status` and the
  prose sections.
- `Handoff` is `pending` during review, `approved` after the researcher's sign-off and
  `exported` only once the verified handoff artifact exists on disk.
- Resolve the active session ID from this table before any dispatch, never from chat.
  No active row for a specialist the task needs means a fresh session, not a guessed ID.

## Evidence records and executable checks

Follow review-literature-evidence for the required structured YAML footer, candidate
paths and immutable revisions. Read supporting PMIDs only from `supporting_pmids`;
excluded citations never support a decision. Each manual edge needs its own report.
Conditional approvals are structured records, resolved with `scripts/gate.py resolve`
against the exact evidence hash and allowlisted footer values, without mutating a model.

Use `scripts/state.py` JSON-file inputs for decision rows, registry additions and
supersession, handoff progress, validation results and checkpoint IDs. Do not edit
scientific tables by shell heredoc or unchecked string replacement. Missing/duplicate
rows and invalid transitions must fail. Diff state files before checkpointing.
Record timezone-aware ISO-8601 times; helpers use UTC with +00:00, preserving source
zone offsets separately. Never infer a date from a bare local clock or mix dates
across midnight without conversion.

The orchestrator may execute supported read-only artifact analyses in scripts/validate
(fixed points, reachable asynchronous attractors, readout exclusivity, declared
trajectory criteria). This does not authorize direct modelling MCP calls or changes
to a model. Bounded/incomplete analyses cannot pass a criterion. Only supported
validator output updates existing VALIDATION_PLAN rows via `state.py validation`.

## Context rules

- Keep the main context focused on synthesis and decisions.
- Use subagents for large searches, tool output, and specialist exploration.
- Do not paste full datasets, complete logs, or large result tables into chat.
- This applies to subagent delegation prompts as well as main chat: extract and
  inline only the relevant subset of a large source-of-truth file, rather than
  telling a specialist to read the full file itself.
