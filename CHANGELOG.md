# Changelog

## 1.3.1 — 2026-12-28

A backend update. Pinned backend raised to `mcp-biomodelling-servers` **2.7.1** (same modelling packages:
NeKo `nekomata` 1.11.0, BioMASS 0.15.1, pyMaBoSS 0.8.17, cMaBoSS 1.0.0b34, PhysiCell
Settings 0.6.3). Server 2.7.0 fixes most of the problems the release-candidate runs
reported and changes what some tools write, so four framework checks are adjusted.
2.7.0 itself is not pinned: its four Boolean handoff tools returned an error, after
doing their work, for a network created from a SIF, which is every restored NeKo
session. The live pipeline on 2.7.0 found this, and 2.7.1 fixes it.

**Existing models, before the next dispatch:** rerun setup so the specialist launches
are regenerated, then restart the client (`docs/automatic-setup.md`, "Updating a
configured checkout"; a managed environment needs a new `--env-prefix`). Rerun the ODE
readiness check before ODE work. Files exported again by 2.7.1 can differ byte for byte
from their 2.6.0 captures (BNET rule order, MaBoSS `nodes.csv` columns, PhysiCell XML
and rules CSV), so a re-export is a new artifact with new hashes and needs its own
review and approval, as any re-export does. Captures made on 2.6.0 stay valid.

### Changed

- Pinned backend raised to 2.7.1: `setup/dependencies.toml`, the four specialist
  launches (`uvx --from mcp-biomodelling-servers==2.7.1 …`), install and documentation
  strings, the release-version tests and the source-install example (`v2.7.1`,
  `6157d3c`). The five modelling-package pins are unchanged.
- Skill snapshots checked against the live 2.7.0 and 2.7.1 schemas. No tool was added
  or removed. 2.7.1 differs from 2.7.0 only in the type name of the manifest inside
  four handoff results.
  New optional arguments: `expected_version` on BioMASS `configure_model`,
  `set_reactions`, `import_text` and `import_text_file`; `apply_to_dead` on PhysiCell
  `add_single_cell_rule`. New result fields: `sha256` in exported-file summaries,
  `created_files` in the NeKo and MaBoSS handoff exports, `versions` and
  `version_warnings` in BioMASS `create_session` and `restore_session`. The BioMASS
  quantity origin gains `calibrated`.
- Specialist instructions follow the behaviour 2.7.0 introduced:
  - every `create_session` result names the server and library versions, which the
    specialists quote in their reports;
  - a call without `session_id` fails once the default session is closed or evicted, so
    the skills say to pass it on every call;
  - a BioMASS baseline beside other conditions is declared as a condition with no
    assignment (2.6.0 refused it);
  - accepted calibration values are stored with `origin: "calibrated"`, and whole-list
    BioMASS edits pass the inspected `expected_version`;
  - a MaBoSS run's `nodes.csv` has one column per output node, in the model's own node
    order, so trajectories are read by column name; only the handoff export keeps the
    order given to `set_maboss_output_nodes`;
  - the PhysiCell placeholder `substrate` disappears when the first real substrate is
    added, an omitted output-link steepness is written as 10, and the warning for a
    cell type whose cycle rates are all zero is relayed.
- The NeKo skill states that a build from seeds always runs the server's connection
  completion inside `create_network` (only a SIF import runs none), and the curator's
  report opens with that fact when the brief asks for a build without completion. In
  three live runs such a build had been recorded as "no completion".
- PhysiCell limitation messages and their tests name server 2.7.1. The limitations
  themselves are unchanged: no reload of a captured rules CSV or input files, `mmHg`
  for an added substrate.

### Fixed

- **A BioMASS export made by 2.7.0 was refused for calibration.** Its
  `requirements.txt` now pins the numpy and scipy of the server run after the BioMASS
  pin, and `scripts/ode/model_zip.py` required the BioMASS line alone. It accepts the
  BioMASS pin followed by at most one numpy and one scipy pin, and nothing else. The
  calibration job does not use those two pins: it runs in its own locked environment.
- **PhysiCell stage-B verification failed on a correct 2.7.0 export**
  (`scripts/physicell/verify_export.py`), in two cases:
  - 2.7.0 removes the disabled placeholder ruleset that names the rules CSV it writes,
    so the XML declares the file once. The verification required the disabled rulesets
    to be unchanged; it now accepts the removal of that one placeholder and no other
    change.
  - a projection entry with a null output-link steepness means the PhysiBoSS default,
    10. 2.6.0 wrote no element and 2.7.0 writes 10; both are accepted, any other value
    fails.
- **A MaBoSS session created with `create_session` could go unrecorded.** The recorder
  reads the session ID from the exact `Session created: …` result, and 2.7.0 adds a
  `Versions:` line after it, which the pattern did not allow. Runs that pass
  `session_id` to a later tool were not affected.

### Verification

- `scripts/run_tests.py`: all suites pass without a backend and inside the 2.7.1
  environment with the five pins.
- Real-backend smoke tests on 2.7.1: `biomass_smoke.py` (8 of 8),
  `ode_calibration_smoke.py` (its export now built in the 2.7.0 layout) and
  `physicell_smoke.py` (its real-server step now also applies an output link with a
  null steepness). Before the two verification fixes, `physicell_smoke.py` failed at
  stage B on 2.7.0.
- The handoff chain of a network created from a SIF (NeKo export, MaBoSS import and
  export, PhysiCell import), called over the MCP protocol: all four tools return an
  error on 2.7.0 and return normally on 2.6.0 and 2.7.1.
- A real 2.7.0 BioMASS export was refused by `model_zip.introspect` before the fix and
  accepted after it; the same export on 2.6.0 is still accepted.
- Live pipelines on toy models, with headless orchestrator sessions in a configured
  checkout (plugin-mode launches):
  - ODE pipeline on 2.7.0 (data, network, ODE model, calibration job, application of
    the accepted values, hold-out scoring): completed with no blocking review finding.
    The calibrated values and the hold-out score equal those of the same pipeline on
    2.6.0.
  - PhysiCell pipeline on 2.7.0: stopped at the handoff error described above.
  - ODE readiness check on 2.7.1 (2026-12-28): passed.
  - PhysiCell pipeline on 2.7.1 (data, network build, restore from the captured SIF
    and export, MaBoSS runs and export, PhysiCell discovery, stage A, stage B,
    compile-only build of PhysiCell 1.14.2): completed. The four handoff tools returned
    normally, the stage-B verification passed on an export with the written steepness
    10 and a single rules ruleset, and none of the eight reviews had a blocking
    finding.
  - After-check of the NeKo skill sentence on 2.7.1 (data stage and a build from
    seeds requested with "no repair or completion"): the orchestrator stated the
    built-in completion before dispatch, the curator's report opens with it, and the
    decision and the registry row record it.
- Not run: the ODE pipeline on 2.7.1 (2.7.1 changes only the results of the four
  Boolean handoff tools; the BioMASS smoke tests and the readiness check were run on
  it). Not tested: macOS (CI only).
- `tests/integration/data_smoke.py` passed on the release commit (all 17 steps); this
  line was corrected after the release, whose entry listed it as not run.

## 1.3.0 — 2026-12-23

Tested with `mcp-biomodelling-servers` **2.6.0** (NeKo `nekomata` **1.11.0**, BioMASS
**0.15.1**, pyMaBoSS 0.8.17, cMaBoSS 1.0.0b34, PhysiCell Settings 0.6.3). A backend
upgrade and a robustness release. The framework was run live as a whole, with headless
orchestrator sessions on toy models, and the problems those runs showed in the guards,
the recorder, the stage gate, the calibration jobs and the instruction texts are fixed.
Every launch now installs exactly the tested versions, and the reproducibility auditor
runs on the `opus` model alias. New: network figures for reports, a third PhysiCell build
template and `state.py ode-authorization`.

**Existing models, before the next dispatch:** rerun setup so the specialist launches
are regenerated, then restart the client. In a checkout where setup has already run,
git refuses the update while the agent files carry setup's launch lines: restore them
first (`git checkout -- .claude/agents`), update, then rerun setup; on a `model/*`
branch do the same before merging the updated framework
(`docs/automatic-setup.md`, "Updating a configured checkout"). A managed environment
needs a new `--env-prefix`. The ODE readiness check must be completed for 2.6.0 before ODE work
(its live isolation step needs a client session started after the upgrade). A BioMASS
export or calibration job made with BioMASS 0.14.0 or 0.15.0 is refused: re-export the
model with the pinned backend and rebuild the job.

### Changed

- Pinned backend raised to 2.6.0 and `nekomata` to 1.11.0: `setup/dependencies.toml`,
  the four specialist launches (`uvx --from mcp-biomodelling-servers==2.6.0 …`),
  install and documentation strings, the release-version tests and the source-install
  example (`v2.6.0`, `e8a0a5d`; NeKo `v1.11.0`, `07ecc70`).
- Skill snapshots checked against the live 2.6.0 schemas. MaBoSS, PhysiCell and BioMASS
  tool schemas are identical to 2.5.2, and the MaBoSS and PhysiCell server code is
  byte-identical, so the PhysiCell limitations recorded for 2.5.2 (no reload of a
  captured rules CSV or input files, `mmHg` substrate units) still hold. NeKo gains
  `create_universe` and `inspect_universe`, a `universe_id` argument on
  `create_network` (its `database` default is now unset, which still means OmniPath) and
  a `universe_id` field in `status`; `add_nodes`, `apply_global_connection` and
  `set_default_params` have reworded descriptions. No tool was removed.
- **Every launch installs exactly the tested versions.** `setup/dependencies.toml` pins
  the five modelling packages under the server (BioMASS 0.15.1, cMaBoSS 1.0.0b34,
  pyMaBoSS 0.8.17, NeKo 1.11.0, PhysiCell Settings 0.6.3), and the plugin launch passes
  each as `--with name==version`: in the tracked agent files, in the launches setup
  writes for Claude and Codex, in setup's verification and server probes, and in the
  gate's offline contract check. Before, plugin mode pinned only
  `mcp-biomodelling-servers`, whose own requirements are ranges. When BioMASS 0.15.1 was
  published during a live test, the next specialist launch used it without notice and
  the calibration route refused its export. A resolved version that differs from a pin
  is now a setup error, not a warning. Rerun setup to regenerate the launches; a managed
  environment needs a new `--env-prefix`.
- **NeKo prepared Universes are governed as a resource choice.** The `neko-workflow`
  skills, the `network-curator` contract, `AGENTS.md` and
  `docs/agentic-operations.md` state that a Universe is prepared or used only when the
  brief names its providers, options, filters and `merge_effects`, or its external table
  by path; the curator reports the Universe ID, snapshot path and sha256. NeKo writes
  the ID and digest as the network's database name in `status`, the history export and
  the SIF provenance comments (checked with a synthetic table on 2.6.0). A Universe
  snapshot (up to 128 MiB) is deliberately not copied by `recover.py`: it is identified
  by its sha256 and dimensions (node and interaction counts, unsigned and conflicting
  counts, sources and filter flags), recorded in the curator's report, the invocation
  record and the registry row. The skills also
  record that `add_nodes(autoconnect=True)` can add edges among nodes already present
  and that `max_len` above 4 is accepted only by `apply_global_connection`.
- The calibration settings templates widen `mutation` to `[0.5, 1.0]`. With the BioMASS
  default 0.1 and two fitted parameters, four of five restarts of a live job stopped after
  14 to 22 of 200 generations at scores 60 to 160 times the best one. Rerun on the same
  bundle and seeds, `[0.5, 1.0]` brought all five restarts to the best score in 37 to 51
  generations, and `tol` 0 did not help. The advice in `docs/ode-workflow.md`,
  `docs/data-workflow.md`, `docs/data-to-ode-calibration-architecture.md` and
  `scripts/jobs/settings.py` named the wrong lever (`maxiter`) and is corrected. Existing
  settings files and jobs are unchanged.
- **BioMASS 0.15.1 in calibration jobs.** `setup/biomass-calibration.lock` locks
  `biomass==0.15.1` (0.15.0 added `jinja2`/`markupsafe`; every other pin is unchanged
  since 0.14.0), and `scripts/ode/model_zip.py` and `scripts/jobs/import_results.py`
  require it. The differential-evolution defaults and the solver call the runtime
  mirrors are the same in 0.14.0, 0.15.0 and 0.15.1. BioMASS 0.15.1 was published during
  the release tests: against 0.15.0 it adds a README to generated models, ships the
  templates of the `parse` engine (which the server does not use), and orders the
  parameter search region by the listed indices. The BioMASS skill's syntax reference
  and its provenance hashes are those of the 2.6.0 server, checked on 0.15.0.
- **Registry and review instructions say what the scripts do** (text only, from two live
  pipelines). `Derived from` holds one identifier, and proposal ids, hashes and a basis
  capture's session go in Artifacts (`state.py` refuses a second identifier). A session has
  one registry row, so a calibrated ODE revision is cited in the state prose and its own
  review and approval, not in a new row. `Artifacts` cells hold paths and short hashes, not
  status words. `runs/index.json` is described as what it is: an index of captured handoffs,
  configurations and invocation records. The job-folder refusal applies to
  modelling-specialist briefs. The approval of a PhysiCell capture has stated fields, and
  the previous configurator row is superseded when the next is added. In validate-stage,
  the four outcomes are the orchestrator's `stage_review` vocabulary, not the reviewers',
  and literal gate, validator and hash output is saved to a file both briefs name.
  `check_isolation.py`'s `live_inventory_verified: false` is explained.
- **Capture and ODE instructions answer what a live ODE pipeline had to work out** (text
  only). The ODE readiness status records the complete check on 2.6.0 (2026-12-22, and again on
  2026-12-23 with the pinned launch and BioMASS 0.15.1). A
  baseline with no override is the default condition `control`, declared with no
  condition. Approving the `ode_mapping` is the acceptance of its model revision as
  calibration model, and a provisional capture is enough. Each completion has one
  `manifest.json`; a later revision's completion keeps its own in a separate folder of the
  session directory. The BioMASS solver defaults are
  named (LSODA, rtol = atol = 1e-8). Evidence is stored one record per stance, and the
  state `restore_session` returns counts as the inspection. The capture notes say what
  `source_transcript_sha256` hashes, that an oversized tool result is recorded as a
  pointer, that a later run keeps the session's first `report.md`, and that
  `record_ode_artifacts.py --invocation` reads Codex runtime records only.
- **Boolean and PhysiCell instructions state the conventions a live pipeline tripped on** (text
  only). A MaBoSS session ends with its run, so a later run is a new session re-importing
  the same approved handoff with the same model revision. The `output_nodes` a handoff
  declares are the exact ordered list its approval and `STAGE_GATE` name. The NeKo
  export also writes a lineage sidecar its result does not list, and a restored session's
  history has no inference policies. MaBoSS trajectory rows are time windows labelled by
  their start. A single contrast is stated against a null-reference context. For PhysiCell:
  file names are fixed constants (`maboss_import_<n>`, `cell_rules.csv`,
  `PhysiCell_settings.xml`), cycle rates stay library defaults until a stage-B setting
  (`live`: 0.0 1/min), an omitted steepness means 10 in PhysiCell 1.14.2, PhysiBoSS timing
  has no route yet and its built-in values are named, and a value stated only in
  conversation must be saved under `inputs/` before it can be cited. A stale limitation
  bullet is corrected: conformance does check each carrier's `.bnd`/`.cfg` bytes.
- **Five instructions corrected after the release-candidate pipelines** (text only). ODE
  evidence reports are validated with `python3 scripts/evidence_contract.py <report paths>`
  (the skills named a `--review-kind ode` option that script does not have). The approval of
  a handoff names the `output_nodes` that handoff declares: a MaBoSS export can list the
  nodes of the NeKo export in another order. A PhysiCell discovery run calls
  `get_simulation_summary()` once, so that it is recorded under its full session ID. The
  brief of the ODE readiness isolation check names no NeKo handoff tool or path, which the
  dispatch hook refuses without a `STAGE_GATE`. A stage with no declared validation
  criterion gets the researcher's decision on that recorded before its reviews; a reviewer
  found the missing record blocking.
- **Auditor reads less.** The reproducibility auditor's definition now tells it to search
  the large records (`tool_calls.json`, transcripts, SIF and history exports, handoff
  manifests, curation companions) for what it is tracing instead of reading them whole.
  The orchestrator already wrote this advice into some audit briefs and not others. In
  replays of one topology audit brief (2026-12-23) without that advice, the audit cost about
  a quarter less on the session model and a sixth less on Opus, and found the same three
  planted errors; with the advice already in the brief the cost did not change.
- **Auditor on Opus.** `reproducibility-auditor` names the `opus` model alias; every other
  agent still inherits the session's model. In replays of one audit brief (2026-12-23) Opus
  found the same three planted errors as the session model (Fable 5.2) and cost 24 to 40%
  less; Sonnet cost about 80% less and missed one of the three in both of its runs. One real
  dispatch through the orchestrator cost 2.83 USD, against 2.92 USD for the comparable audit
  on the session model in the release-candidate run: Opus makes about three times as many
  model calls, which offsets part of its lower price. On a backend that does not serve
  Claude models, set `ANTHROPIC_DEFAULT_OPUS_MODEL` to a model it serves.

### Added

- **`state.py ode-authorization` writes the ODE authorization blocks.** `docs/ode-contract.md`
  requires a plain-text `Decision:` / `Status:` / `Session:` / `Action:` block in `DECISIONS.md`
  for provisional saving and for conclusive export, but no script could write it, while direct
  edits of `DECISIONS.md` are forbidden; in a live pipeline the orchestrator edited the file by
  hand. The new operation appends the block (with one-line scope and instruction), refuses a
  repeated decision ID or a line break that could forge a second block, and returns the text to
  save as the session snapshot.
- **Network figures for reports** (`scripts/figures/network_map.py`). The orchestrator draws a
  captured NeKo SIF or a BNET as an SBGN activity-flow map with
  [momapy](https://github.com/momapy/momapy) 0.17.0: an SVG for the report, the SBGN-ML
  file (editable in Newt, SBGN-ED or CellDesigner) and a manifest with the source sha256,
  counts and caption. Activation and inhibition differ by arrowhead and colour; `--nodes`
  draws a named subnetwork and `--highlight` marks nodes. momapy has no automatic layout,
  so positions come from the Graphviz bundled with the backend; both are resolved by the
  `uvx` command, nothing is added to setup. A figure is a derived view, never evidence.
- **A third build template, `physiboss-tutorial`**, for `scripts/physicell/build.py` and the
  `physicell-build` skill: the release's PhysiBoSS tutorial project, whose `custom.cpp`
  switches a substrate's Dirichlet supply periodically (user parameters `treatment`,
  `treatment_substrate`, `treatment_period`, `treatment_duration`). The build report
  records the sha256 of `main.cpp`, `Makefile` and every `custom_modules/` file.
- **A direction for `scenario_contrast`**: the optional `direction: "rise"` scores a
  perturbation expected to increase a readout (perturbed minus control). `drop` stays
  the default and the output is unchanged when the option is absent.

These two additions and the first three fixes below were made while modelling
(2026-11-19 to 2026-12-03) and had stayed on the model branches.

### Fixed

- **Instruction files agree with the scripts they describe.** The PhysiCell specialist
  now denies `delete_session` and `clean_generated_files`, like the other modelling
  specialists. `docs/ode-contract.md` documents the ODE claim report format that the
  Write hook enforces, and the literature reviewer's edge template no longer shows a
  quoted `"none"` DOI that the hook refuses (`tests/codex/test_instruction_contracts.py`).
  Skills and agents no longer tell the orchestrator to edit state files directly, the
  NeKo and MaBoSS skills no longer carry example policies, sample counts or output
  nodes that could be read as defaults, and CLAUDE.md and AGENTS.md name the isolation
  command, where the 5-edge delta limit is enforced, and all seven provenance tags.
- **Appending a table row no longer damages earlier rows.** `state.py` stripped the outer
  backticks of every cell it read back, so each `data-product` (or any other row append)
  rewrote earlier cells holding several code spans with unbalanced backticks, e.g. the
  `Source` cell of `DATA_DICTIONARY.md`. Only a cell that is a single code span is now read
  as its content; other cells are kept as written. Found by the live pipeline test.
- **A reviewer cut off before its report is no longer recorded as a review.** Claude Code
  runs no SubagentStop hook for an agent that reaches its turn limit, and `recover.py` then
  recorded the run with an empty `report.md` and printed a `review:` reference that a
  `stage_review` accepted. A reviewer run that ends on a tool call or with an empty final
  message is now kept as a trace only (`incomplete-review`, `last_output.md`, no
  `report.md`) and `recover.py` prints `RECOVER FAILED: ... ended without a final report`.
  Records of finished reviews are unchanged byte for byte. Found by the live pipeline test.
- **Reviewers have the same turn limit as the other specialists.** `scientific-reviewer` and
  `reproducibility-auditor` were limited to 30 turns (every other specialist has 100 or
  105); a real stage audit needed 71 tool calls and was cut off. Both are now at 100.
- **The stage gate works after a plugin-mode setup.** `--environment-mode plugin` creates
  no modelling environment, so the gate had no Python with the backend contract package
  and refused every curation-bearing (2.x) handoff with "v2 contract validation failed"
  until `.setup/dispatcher.local.json` was written by hand. With nothing configured,
  `scripts/boolean_contract.py` now validates through the pinned plugin launch, from uv's
  cache only (`uvx --offline --from mcp-biomodelling-servers==<pin> python`); a configured
  Python still wins and nothing is downloaded at gate time. The error now tells a refused
  manifest from a missing or old contract package and names the remedy
  (`tests/codex/test_contract_python.py`).
- **An export that `recover.py` cannot read is reported.** Claude Code stores a very large
  tool result as a pointer. `recover.py` found no path in such an export result and skipped
  it without a word (a MaBoSS handoff export in a live pipeline). It now prints
  `export WARNING: <tool> result could not be read`; the exports folder and its manifest
  are unchanged.
- **Mappings can combine several data sessions.** Proposal ids restart at `P1` in every
  data session, so a mapping using a `validation_targets` and a `perturbations` proposal
  from two sessions was refused. Inputs are keyed by (session, proposal); a row reference
  names the session when an id repeats, and repeated `--data` flags accumulate.
- Captures of curation-bearing handoffs no longer write "Backend 2.5.0" into
  `relocation.json` (`curation_binding`, `parent_curation_binding`): the note named the
  release that introduced the binding, which read as wrong on a 2.6.0 capture. Existing
  captures are unchanged.
- **`recover.py` on a reviewer after the stop hook.** Claude Code appends the
  SubagentStop hook's own result to the transcript after the recorder has run, so a later
  re-recording was refused as changed. Trailing SubagentStop hook events are ignored; any
  other added event still makes the transcript differ.
- **The hold-out score file says when it was scored and shows its rows.** `holdout_score.json`
  held only the score and the row count, and the per-row report was deleted with the
  temporary folder, so the one-time score could not be read row by row. It now keeps
  `scored_at` and, per hold-out measurement, the data, target and prediction (`predictions`).
- **A MaBoSS output that is zero at every time point.** The backend omits that column from
  `nodes.csv`. The validators read an absent output as zero only when the run manifest
  beside the trajectory is a complete MaBoSS run that lists exactly this file and
  requested the output, and report each use as `absent_outputs_read_as_zero`.
- **The PhysiCell build report keeps the compiler output and records the MaBoSS library.**
  The download progress meter that `make` prints while fetching MaBoSS filled most of the
  40-line output tail; its rewritten lines now count as the one line the terminal showed.
  The report also lists the sha256 of each MaBoSS library file the build fetched
  (`maboss_library`), which was on record nowhere.
- **`scripts/evidence_contract.py` run directly validated nothing and exited 0**, even for
  a file that does not exist, which could be read as a passed validation (user report).
  It now revalidates the report paths it is given with the write-time checks (edge and
  ODE claim reports, read-only), prints `VALID` or `INVALID` per report, and exits 0 only
  when every report passes, 1 otherwise and 2 when no report is named. Paths may be
  absolute or relative to the project root or the working directory, and a project
  reached through a symlinked directory (macOS `/tmp`, a linked checkout) is accepted; a
  symlinked report is still refused. The `review-literature-evidence` skills and
  `docs/agentic-operations.md` give the command.
- **`tool_calls.json` lists each tool call once.** Recent Claude Code transcripts also log
  each API request, and the recorder copied the tool blocks those events repeat, so about
  half of the entries were duplicates (the `usage.tool_calls` count was already right).
  It now takes a call from the assistant's event and a result from the user's event only;
  `transcript.jsonl` still keeps every event. A reviewer run recorded before this change
  keeps its file, so running `recover.py` on it again reports
  `existing invocation content changed; refusing overwrite`; the stored record stays valid.
- **Library modules no longer exit 0 when run directly.** Every module under `scripts/`
  that is not a command now stops with a non-zero status and says that it validated
  nothing (the validators name `scripts/validate/evaluate.py`). A test requires each new
  module to be a command or to carry the guard. The calibration bundle's `compare.py` is
  left byte-identical.
- **The calibration proposal shows early stops and does not call one restart agreement.** In
  a live calibration four of five restarts stopped after 14 to 22 of 200 generations, yet the
  report showed no generation count, printed `poorly constrained: no` from a single good
  restart, and listed "good restarts: 2" for restart number 2. `import_results.py` now
  records `generations` per restart (the rows of its trace) and `max_generations`, sets
  `poorly_constrained` to null (`n/a (1 good restart)`) when only one restart is good, and
  prints "good restarts: 1 of 5 (restart 2)". A job imported before this change keeps its
  proposal; importing it again is refused because the files would differ.
- **Clearer refusals after an update.** Setup names an agent file left with merge-conflict
  markers and the command that restores it, instead of "Unsupported command field". A
  BioMASS export or job result from another BioMASS release is refused with the version
  found and the remedy (export again on the pinned backend, rebuild the job).
- `tests/integration/physicell_smoke.py` imported `recorded_reviews` inside the
  in-process server script instead of the module, so its real-server step stopped with a
  `NameError`.
- **Only the literature reviewer writes literature reports.** The main session could create
  or edit a file under `evidence/reports/` with a file tool (seen in a live test). The
  existing write guard (`recorder_write_guard.py`) now refuses such writes from every
  session except the literature-reviewer subagent, whose own guard keeps checking the
  report.
- **Data smoke test.** `tests/integration/data_smoke.py` imported its review helper inside the
  figures script it writes into the data session instead of in the test, so it stopped at the
  figures step with `No module named 'tests'` (since 1.2.1). With the import in the right
  place the test passes on backend 2.6.0 (2026-12-23, all 17 steps).

### Verification

- `scripts/run_tests.py` passes without a backend and inside
  `uvx --from mcp-biomodelling-servers==2.6.0 --with nekomata==1.11.0` (backend contract
  tests included).
- The plugin launch resolves 2.6.0 with exactly the five pinned packages and starts all four servers
  (37 NeKo, 26 MaBoSS, 36 PhysiCell and 22 BioMASS tools).
- `tests/integration/biomass_smoke.py` (8/8) and `ode_calibration_smoke.py` pass on 2.6.0
  with BioMASS 0.15.0 and again with 0.15.1; `physicell_smoke.py` (real MaBoSS and
  PhysiCell servers) passes on 2.6.0. An export bundle made by the 2.6.0 server on
  BioMASS 0.15.1 in a live run is accepted by `scripts/ode/model_zip.py`.
- Robustness, from a fresh clone in a path with spaces and non-ASCII characters: the
  suites pass on Python 3.11, 3.12, 3.13 and 3.14, with an empty home and the C locale,
  without `.git`, and on 3.11 and 3.13 inside the 2.6.0 backend environment; setup in
  plugin mode configures and probes all four servers there.
- Existing models: this framework merges into `model/tnf-cell-fate` and
  `model/breast-cancer-cell-cycle` without conflicts and the suites pass on both merged
  trees. On the archived TNF model the validators, mapping, seed, design and projection
  checks, all 51 governance records and 8 gate checks give byte-identical output with
  1.2.1 on 2.5.2 and with this framework on 2.6.0. A captured NeKo 1.10.3 network (85
  nodes, 431 edges) rebuilt from its SIF on NeKo 1.11.0 exports a byte-identical SIF.
  All 110 TNF literature reports revalidate with `scripts/evidence_contract.py`.
- `scripts/physicell/build.py --template physiboss-tutorial` downloads and compiles
  PhysiCell 1.14.2 with the tutorial's custom modules (Linux, g++ 15).
- Updating a checkout set up on 1.2.1: restoring the agent files, updating and rerunning
  setup gives the same agent files as a fresh setup.
- Live orchestration, 2026-12-21 and 2026-12-22 (Claude Code 2.1.352, plugin-mode setup,
  toy p53-MDM2 fixtures; software tests, no scientific result): 140 headless orchestrator
  sessions, all completed. The stop hook recorded every specialist that ended normally
  (13 of 13) and none cut off at its turn limit (0 of 3; `recover.py` covers that case).
  The dispatch gate refused all 8 malformed or unapproved briefs. Two complete pipelines
  ran with every approval, review and gate recorded: data to NeKo to MaBoSS to PhysiCell
  with a compiled build, and NeKo to BioMASS to a local calibration job with the accepted
  values applied and the hold-out scored. The 92 problems reported in those runs were
  each checked against the code; the confirmed ones are fixed above, listed under Known
  limitations, or are server problems kept in a separate findings report.
- Release candidate, 2026-12-23: both pipelines were repeated end to end on the merged
  fixes (16 orchestrator turns, all completed): the ODE route, one researcher turn
  shorter, with `state.py ode-authorization`, the `control` baseline, a calibration
  in which 5 of 5 restarts agree and the hold-out scored once; the PhysiCell route with
  the null-reference mapping context, stage A, stage B, a matching `verify_export.py`
  and a compiled `template_BM` project. The ODE run found the unpinned BioMASS release
  described above. With the exact pins, a test checkout set up from this release builds
  an ODE model on BioMASS 0.15.1 whose bundle `scripts/ode/model_zip.py` accepts, and a
  PhysiCell discovery run is recorded under its full session ID.
- The complete ODE readiness check passes on 2.6.0 with the pinned launch and BioMASS
  0.15.1, including the live `ode-modeler` isolation step.
- `tests/integration/data_smoke.py` passes on 2.6.0 (all 17 steps) with the test fix listed
  under Fixed.
- Auditor cost test (2026-12-23): one audit brief replayed 26 times in the test checkout
  across three models and three versions of the auditor's instructions, then one real
  dispatch through the orchestrator with the released definition, which ran the auditor on
  Opus and was recorded.
- Not tested: macOS (CI only).

### Known limitations

- **The Codex runtime was not part of the live tests.** Its unit suites pass. The text
  corrections of this release are in the Claude skills and in the shared `biomass-workflow`
  skill; the Codex copies of the NeKo, MaBoSS, PhysiCell and validate-stage skills are
  unchanged.
- **Server limits the instructions describe but do not remove** (in
  `mcp-biomodelling-servers` 2.6.0). A MaBoSS session cannot be reopened after its run,
  so a later run re-imports the same approved handoff. An output node that is never
  active has no column in `nodes.csv`. PhysiCell always adds a substrate named
  `substrate`, stores the `live` cycle model with rate 0.0 1/min, and offers no tool for
  the PhysiBoSS timing settings. BioMASS cannot declare a condition without an override.
  Export results carry no sha256, and a handoff result can be too large for the client
  to keep in the transcript (`recover.py` then prints a warning).
- **ODE completion files are still written without a script.** `state.py
  ode-authorization` writes the authorization block; the completion manifest and the
  approval snapshot remain the orchestrator's to write as `docs/ode-contract.md` states.

- **NeKo 1.11.0 changes PSP content.** PSP kinase-to-site edges are positive whatever the
  site's effect on its protein, and unsigned site-to-protein effects and kinase links
  are no longer filtered out. A network rebuilt from the same seeds and policies can
  differ from a 1.10.x session, and its Boolean rules with it.
- **BioMASS 0.15.0 changes one generated equation.** A dimerization rule that is the
  monomer's first reaction now consumes two monomers per dimer (0.14.0 wrote one). A
  model regenerated from the same text can differ from its 0.14.0 revision.

## 1.2.1 — 2026-11-18

Tested with `mcp-biomodelling-servers` **2.5.2** (NeKo `nekomata` **1.10.3**); the
backend pins are unchanged from 1.2.0. A hardening release: the high-priority findings
of a code audit, incremental approval of small topology edits, macOS as a setup host,
and a licence.

**Existing models, before the next downstream dispatch:** stage reviews recorded before
this release no longer pass the gate (re-run `/validate-stage`), calibration jobs built
with the earlier runtime must be rebuilt, and a data environment needs
`setup.py --with-data` again. Details are in the entries below.

### Added

- **Licence.** The repository is released under the GNU General Public License v3.0
  ([`LICENSE`](LICENSE)), the licence of `mcp-biomodelling-servers`. Vendored
  third-party skills keep their own licences
  ([`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)).
- **PubMed server step in the quick start.** The README now gives the command that
  registers the `pubmed` server the `literature-reviewer` needs; before, it only said
  to confirm that the server was present.
- **Incremental approval of small topology edits.** Every edit of a reviewed network required both
  reviewers to run again on the whole network, even for one edge the researcher had just decided on. A
  new `scripts/network_delta.py` computes the exact difference between the reviewed and the new
  NeKo-to-MaBoSS export (edges added, removed or sign-changed, and the before/after rule of each changed
  target), and a new `stage_delta` governance record holds the researcher's approval of that list, with
  each change citing its own edge report or data approval. The gate then accepts the new export on the
  earlier review and reports which review it rests on and how many edges changed since. A changed node
  set, a rule changed without an edge change, an unreviewed parent, or more than 5 changed edges since the
  last full review still require the full review, as do Boolean rule, readout and rate edits.
- **macOS as a supported setup host.** `scripts/setup.py` accepts Darwin alongside Linux
  and WSL. On macOS, auto mode reads Conda's package platform (`conda info --json`) and
  falls back to a native Python venv, with a `manager_warning` in the report, when Conda
  targets another architecture (an x86_64 Rosetta Conda on Apple Silicon) or cannot report
  one; an explicitly requested non-native Conda is an error. The server PATH includes
  Homebrew's `/opt/homebrew` directories; the test runner resolves `TMPDIR`; CI runs the
  suites on `macos-latest`. The data-analyst and CellProfiler environments are probed for
  the host architecture before any install, and on macOS `uv venv` requests uv's managed
  (always native) interpreter. CellProfiler on Apple Silicon runs from a documented
  x86_64/Rosetta Conda environment through `scripts/data/cellprofiler_rosetta.sh`, which
  the data-analyst passes as `--executable` to the vendored helper.

### Changed

- **`--manager-path` without `--manager` selects a venv with that interpreter.** Conda is
  used only when discovered without an override in auto mode or requested with
  `--manager conda`.
- **The data environment lock gains `tifffile==2026.9.20`**, which the vendored CellProfiler
  helper imports; existing environments resync with `setup.py --with-data`.
- The CellProfiler requirements pin `numpy<2` as a build constraint (python-javabridge).

### Fixed

- **MaBoSS temp cleanup no longer deletes blindly where there is no `/proc`.**
  `scripts/capture/server_tmp.py` (run by `recover.py` after every boolean-dynamics-modeler
  run) could not see running processes on macOS, so any `maboss-run-*` directory idle for
  10 minutes was removed even while a server used it. Without a readable process table it
  now removes nothing and prints a `TMP CLEANUP NOTE` naming the candidates.
- **Credential redaction no longer rewrites scientific text.** The sanitizer applied to
  every recorded transcript event, report and Codex handoff matched substrings
  (`secret`, `auth`, `token`, the word "basic"), so `secretion_rate = 10` and "a basic
  helix-loop-helix factor" were stored as `[REDACTED]` in `report.md`, `task.txt` and
  `tool_calls.json`. Names are now read as whole words, an authorization scheme needs
  a header name or a credential's shape, and a researcher's authorization sentence is
  kept. Records written before this fix may contain such redactions.
- **The Windows-to-WSL Codex bridge no longer passes the task through a shell.**
  `wsl.exe` was called without `--exec`, so bash expanded backticks, `$VAR` and
  `$(...)` in a brief: Markdown code spans were deleted from the task and a quoted
  `$(...)` was executed. The bridge now uses `wsl.exe --exec`.
- **The Claude dispatch hook now gates ode-modeler briefs that use a NeKo graph.** It
  resolved `STAGE_GATE` only for the MaBoSS and PhysiCell specialists, so an ODE brief
  could point at an unreviewed NeKo export. A first-line `STAGE_GATE` on an ODE brief
  is now checked (`biomass_ode`), and a brief naming a NeKo source without one is
  refused. Standalone Text2Model and reaction briefs are unchanged.
- **A running specialist can no longer be continued with `SendMessage`.** The dispatch
  hook matched `Agent|Task` only, so a follow-up message could give a specialist a new
  task that no gate had checked and that its invocation record did not contain.
  `SendMessage` is now denied in `.claude/settings.json` and refused by the hook.
- **Guards block when they cannot run.** Claude Code blocks a tool call only when its
  hook exits 2. A hook whose `python3` was missing or broken (exit 127; the Windows
  Store stub exits 49) or that crashed (exit 1) let the call through, so the stage
  gate and the write guards were silently off. Every guard hook command now ends with
  `|| exit 2`, the literature-reviewer hook uses the same shell form as the others,
  and `scripts/check_isolation.py` fails when the dispatch gate is not wired to
  `Agent|Task|SendMessage`, a guard lacks `|| exit 2`, or `disableAllHooks` is set.
  Re-run setup to regenerate a managed-environment literature hook.
- **`max_normalized` calibration no longer biases fits when replicates are separate
  rows.** The data were divided by the largest single fit row, the predictions by the
  largest simulated point. With replicates the largest row lies above the mean the
  model is asked to match, so every normalised target was too low (about 9% for
  replicates of 0.9/1.0/1.1). The data scale is now the largest per-point mean of the
  fit rows. Results are unchanged without replicates and **change with them**; the
  bundle `RUNTIME_VERSION` is 3, so jobs built earlier must be rebuilt before import
  or hold-out scoring.
- **A stage review must cite recorded reviewer runs.** A `stage_review` accepted any existing file as
  the scientific-reviewer and reproducibility-auditor reports, so a review could be recorded, and the
  gate passed, without either reviewer having run, or by reusing reports of another artifact. The
  invocation recorder now captures reviewer runs under `runs/<reviewer>/<agentId>/`
  (`recover.py --specialist scientific-reviewer|reproducibility-auditor`), and a review reference must be
  such a `report.md`, bound by its `invocation.json` to that role, report and brief, with the brief naming
  the reviewed artifact's sha256. A new `recorder_write_guard.py` hook refuses file-tool writes to
  reviewer folders and invocation records. **Existing models:** reviews recorded before this change cite
  files under `runs/orchestrator/reviews/` and no longer pass the gate; re-run `/validate-stage` before
  the next downstream dispatch. **Codex:** it has no reviewer specialists, so stage reviews must be run
  from Claude Code. A shell command can still fabricate records; this is not a sandbox.

## 1.2.0 — 2026-11-18

Tested with `mcp-biomodelling-servers` **2.5.2** (NeKo `nekomata` **1.10.3**); the
backend pins are unchanged from 1.0.3 and no MCP server was modified. This release
contains the data layer that the roadmap planned as 1.1.0 and the data-to-PhysiCell
work planned as 1.2.0. No 1.1.0 was tagged, so both are released together here.

The whole data layer is **Claude Code only**; Codex refuses these briefs until parity.

### Added

- **`data-analyst` specialist.** Retrieves and analyses public and researcher data with
  twelve vendored, hash-locked skills (`vendor/scientific-agent-skills/`), under guards
  that allowlist its Bash and confine its writes to the data session. It returns hashed
  data products and proposals; nothing reaches a model without researcher approval.
  Downloads go to a content-addressed cache with a source ledger, the handoff is
  generated mechanically, and `state.py data-product` registers approved products in
  `DATA_DICTIONARY.md`. Setup: `setup.py --with-data` (pinned `.venv-data`), optional
  `--with-cellprofiler`. See [data workflow](docs/data-workflow.md).
- **Typed data-to-model handoffs for NeKo and MaBoSS.** Approved inputs reach a
  specialist only through one `DATA_INPUT` line that the dispatch hook checks against
  hashes and approval records: data-analyst proposals or researcher sources
  (`seeds.json`) to NeKo, and a researcher-approved `mapping.json` to MaBoSS. New
  governance stages `data_mapping` and `data_seeds`; `scenario_contrast` validation
  criteria; a researcher-supplied BNET can stand in for the network layer.
- **Data to ODE calibration.** An approved `ode_mapping.json` binds measurements to a
  captured BioMASS export. Calibration runs as a deterministic, portable job on this
  machine, a lab machine over SSH or a SLURM cluster; the result is verified on import
  and comes back as a proposal. Approved values are applied only by the `ode-modeler`
  behind the dispatch gate. New stages `ode_mapping` and `ode_calibration`, the
  `data-calibrated` provenance tag, and a hold-out that is scored once.
- **Data to PhysiCell.** Two approved stages: the multicellular design (domain, cell
  definitions, substrates, which cell type carries which MaBoSS model, coupling plan),
  then the data projection, where every value is checked against the live
  signal/behavior dictionary with explicit units. The exported configuration is
  verified so that only approved entries differ. A `physicell-build` skill compiles a
  PhysiCell or PhysiBoSS project with the verified settings. New stages
  `physicell_design` and `physicell_projection`; `gate.py check --design`.
- **Capture recovery.** `scripts/capture/recover.py` records a specialist run from its
  transcript when the SubagentStop hook did not fire, and saves MaBoSS run manifests,
  node-marginal trajectories and engine inputs.
- **`ROADMAP.md`.**

### Changed

- **Specialist reports are written by the recorder.** Specialists return their report
  as their final message and the recorder writes the immutable `report.md`, because
  Claude Code rejects subagent writes to report-like filenames.
- **MaBoSS temporary files stay off `/tmp`.** Setup renders a private, disk-backed
  `TMPDIR` into every modelling server's environment, and
  `scripts/capture/server_tmp.py` removes orphaned `maboss-run-*` directories after a
  run. The underlying leak is in the 2.5.2 server.
- The validator clamps MaBoSS floating-point overshoot within 1e-4 of [0, 1] and
  reports the clamped values; anything further outside still fails.
- State table cells refuse control and line-break characters.

### Known limitations

- The guards protect against accidental or undisciplined writes, not against an agent
  that deliberately forges records; there is no OS-level sandbox.
- No example model or benchmark ships with the repository yet.
- PhysiCell limits of server 2.5.2 are listed in
  [data to PhysiCell architecture](docs/data-to-physicell-architecture.md) and in
  `ROADMAP.md` under "Later".

## 1.0.3 — 2026-10-28

Tested with `mcp-biomodelling-servers` **2.5.2** (NeKo `nekomata` **1.10.3**).
Handoff manifest versions, path-based calls, scientific defaults and engine
behaviour are unchanged from 2.5.1, so the governance, capture and gate scripts
are unchanged.

### Changed

- Pinned backend raised to 2.5.2 and `nekomata` to 1.10.3:
  `setup/dependencies.toml`, the four specialist launches
  (`uvx --from mcp-biomodelling-servers==2.5.2 …`), install and documentation
  strings, the release-version tests and the source-install example (`v2.5.2`,
  `d9079ee`; NeKo `v1.10.3`, `9429581`). A managed environment needs a new
  `--env-prefix`; plugin mode needs only the regenerated launches.
- Skill snapshots checked against the live 2.5.2 schemas. Compared with 2.5.1:
  new read-only `export_handoff_bundle` on NeKo and MaBoSS; optional
  `handoff_bundle` on MaBoSS/BioMASS `import_neko_handoff` and PhysiCell
  `import_maboss_handoff` (so `manifest_path` is no longer schema-required);
  optional `sif_text` on NeKo `create_network` and `bnet_text` on MaBoSS
  `bnet_to_bnd_and_cfg`; updated NeKo `create_network`, `export_network` and
  `remove_bimodal_interactions` descriptions. No tool was removed.
- The bundle and inline-text routes serve hosts that sandbox each server. All
  specialists here share one filesystem, so the skills and
  `docs/agentic-operations.md` keep handoffs and inputs on paths (the verified
  `backend_import_manifest`, preserved SIF/BNET files) and treat a missing file
  as a blocker to report.
- NeKo skill: bimodal edges block BNET export; resolving them (`set_effect`
  under manual-literature authorization, or `remove_bimodal_interactions`,
  which deletes them with their references) happens only as the invocation
  authorizes. The new "generated multiple BNET models" error lists them.
  Seeds missing from the database are dropped without appearing in the tool
  result (NeKo 1.10.3 issues a warning instead of printing), so coverage is
  checked with `analyze_gene_set`.
- MaBoSS skill: quote the new heavy-workload warning (nodes × `max_time` ×
  `sample_count` / `thread_count` above 10⁸); change those settings only to
  supplied, approved values.

- ODE readiness re-verified on 2026-10-28 with 2.5.2: the BioMASS smoke test
  passed all eight checks; the setup check (plugin mode) found 2.5.2 with
  `nekomata` 1.10.3 on all four servers; `ode-modeler` saw 20 BioMASS tools
  (including the 2.5.2 `handoff_bundle` argument), no other modelling or
  delegation tools, and `list_sessions` answered. ODE work remains available.

### Not affected

- NeKo 1.10.3's stricter parsing of custom interaction tables does not reach this
  system: the servers load only the built-in OmniPath and SIGNOR resources, and
  SIF import uses its own parser. The new `seed_mapping` field in the initial
  history state is accepted by the `curation_file` checks.

## 1.0.2 — 2026-10-26

Documentation and governance release for handing the framework to biologists.
Tested with `mcp-biomodelling-servers` **2.5.1** (NeKo `nekomata` 1.10.2); the code
and backend pins are unchanged from 1.0.1.

### Added

- `docs/user-guide.md`, for biologists who are not developers: capabilities and
  limits, how a session goes, the decisions asked at each stage, bringing data and
  papers, the state files, reading results, checkpoints, an example first
  conversation and an FAQ.
- The developer docs now describe only the current system. The dispatcher guide is
  rewritten, `docs/codex-enforcement.md` replaces the two Codex phase notes, and
  `docs/README.md` is a documentation map.

### Changed

- **ODE readiness gate made concrete.** The "Phase 5 live-isolation" wording came
  from the integration worktree. It is replaced by a repeatable check in
  `docs/ode-workflow.md`: the real-backend BioMASS smoke test, plus a live read-only
  `ode-modeler` isolation check, both against the pinned backend and rerun after
  any backend or transport change. CLAUDE.md, AGENTS.md and both BioMASS skills
  point to it. Verified on 2026-10-26 with 2.5.1: the smoke test passed all eight
  checks; `ode-modeler` saw 20 BioMASS tools and no other modelling or delegation
  tools. ODE work is available.

### Removed

- Development records written while building and upgrading the system: the
  improvement and code-review plans, the Wave 1/2 records, the Codex 0.153
  isolation note, the Phase 7 benchmark files and timeout diagnosis, the
  dispatcher phase validation JSONs, `docs/integration/` and `docs/audits/` (89
  files). They remain in Git history and at tag
  [`v1.0.1`](https://github.com/marcorusc/agentic_system_for_modelling/tree/v1.0.1/docs).

## 1.0.1 — 2026-10-22

Tested with `mcp-biomodelling-servers` **2.5.1** (NeKo `nekomata` 1.10.2). The
tool surface and handoff schemas are identical to 2.5.0: same tools and
parameters, with two MaBoSS descriptions updated.

### Changed

- Pinned backend raised to 2.5.1 everywhere: `setup/dependencies.toml`, the four
  specialist launches (`uvx --from mcp-biomodelling-servers==2.5.1 …`), the skill
  snapshot lines (checked against the live 2.5.1 tool schemas), the install and
  documentation strings, and the source-install example (`v2.5.1`, `50d34c8`).
- The MaBoSS skill now reads results only through
  `get_simulation_result(run_id=...)`; 2.5.1's `run_simulation` description no
  longer points to a resource.
- `tests/integration/biomass_smoke.py` places its artifact root under a `.cache`
  directory, like the default root. It now fails on 2.5.0 and passes on 2.5.1.

### Fixed

- `scripts/capture/record_ode_artifacts.py` accepts `--artifact-root` (exactly one
  of it or `--server-root`). Without it, v1.0.0 could not capture BioMASS
  artifacts from the 2.5.0 default storage
  `~/.cache/mcp-biomodelling/artifacts/BioMASS`.

### Added

- `tests/integration/biomass_smoke.py`: a real-backend BioMASS end-to-end smoke
  test, ported from the retired `ODE-specialist` branch. It covers generation,
  simulation, bundle reproduction, project capture, typed v2 completion, edit
  preview, stale-version rejection and placeholder rejection. CI runs it through
  the plugin launch.
- The 2026-09-15 Claude ODE integration validation record is preserved under
  `docs/audits/2026-09-15-ode-claude-integration/` (removed later; at tag v1.0.1).

### Resolved backend issues (MCP 2.5.1)

- BioMASS listed, sealed and exported nothing under the default `~/.cache`
  artifact root in 2.5.0. 2.5.1 fixes it. Revisions generated by 2.5.0 under that
  root fail verification and must be regenerated.
- NeKo starts without network access and no longer writes `pypath_log/` into the
  working directory. Server commands accept `--help`/`--version`. MaBoSS plots no
  longer abort under a display.

### Removed

- `docs/agentic-biomodelling-architecture.pdf`. The Markdown document, which
  GitHub renders with its diagrams, is the single source.

## 1.0.0 — 2026-10-21

First tagged release. Tested with `mcp-biomodelling-servers` **2.5.0**
(NeKo `nekomata` 1.10.2, PhysiCell Settings 0.6.3, bundled cmaboss, BioMASS 0.14).

### Highlights

- **Marketplace plugin launch, kept isolated.** Specialists start their servers
  with the marketplace plugins' own command,
  `uvx --from mcp-biomodelling-servers==2.5.0 mcp-<server>-server`, inline in each
  specialist only. The tracked agent definitions ship this portable launch; setup's
  new `--environment-mode plugin` writes absolute paths and needs only
  [uv](https://docs.astral.sh/uv/). The `neko`/`maboss`/`physicell`/`biomass`
  plugins themselves must **not** be enabled in this project: Claude Code connects
  an enabled plugin's servers to the main session, giving the orchestrator
  modelling tools. Setup and `scripts/check_isolation.py` fail if they are enabled
  in project, local or user settings.
- **Wave 1 governance and provenance** (merged as PR #6): durable capture and
  indexing of modelling artifacts, guarded specialist reports and invocation
  records, `scripts/state.py` / `scripts/gate.py` stage approvals bound to exact
  reviewed outputs, structured immutable edge evidence, read-only artifact
  validators (`scripts/validate/`), shared PubMed access and the setup isolation
  guard. See `docs/agentic-operations.md` and
  [`docs/wave1-pr-review.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/v1.0.1/docs/wave1-pr-review.md) (at tag v1.0.1).
- **Wave 2 adoption of the 2.5.0 servers** ([`docs/wave2-design-decisions.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/v1.0.1/docs/wave2-design-decisions.md), at tag v1.0.1):
  - NeKo `edit_interactions` for explicitly authorized `manual-literature` edges
    between existing nodes, never hand-edited SIF; paged history and history export.
  - MaBoSS `edit_maboss_readouts` for researcher-named `readout` nodes, per-node
    rates via `update_maboss_parameters(rates=…, expected_revision=…)`, durable run
    IDs for ordinary and mutant runs, and run-scoped results and plots.
  - PhysiCell `configure_simulation_inputs` (typed user parameters with units,
    existing initial-cell CSV) and `export_configuration_bundle`; stored-value
    readback and required-substrate origin.
  - Approvals bind to the exact NeKo state or MaBoSS `model_revision`; any later
    interaction, rule, readout or rate edit supersedes them.

### Handoff contracts

- `gate.py` and the capture recorders accept NeKo→MaBoSS and MaBoSS→PhysiCell
  1.0/2.0/**2.1** and NeKo→BioMASS 1.0/**2.0**. Unknown versions are rejected,
  and 1.0 documents cannot carry the new fields.
- The `curation_file` NeKo history companion is copied, hashed and checked against
  the handoff's session, state and every non-path identity field.
- MaBoSS 2.1 requires `model_revision` and explicit `readouts`. Each readout must
  match its BND rule and may not feed core nodes. Readouts are the only nodes
  allowed beyond the NeKo parent.
- **Workflow change:** 2.5.0 binds each companion to the model file's original
  absolute path, so import tools reject relocated copies. Specialists import the
  recorder's `backend_import_manifest`; the project capture stays the record that
  gates and approvals bind to.
- `scripts/capture/verify_import_manifest.py` confirms, before dispatch, that the
  backend manifest handed to a specialist is byte-identical to the captured
  original and that its payloads are unchanged. All three recorders return
  `backend_import_manifest` when a curation binding applies.
- The NeKo Boolean recorder captures the `<bnet>.lineage.json` source-lineage
  sidecar unchanged when present, after checking it describes exactly this BNET and
  history companion.
- `gate.py check biomass_ode` now works for real NeKo→BioMASS manifests: the
  approval's `--outputs` must name every `node_id` of the exported graph (the
  whole-graph scope), in addition to the hash, companion, review and registry
  checks. Previously this stage could never pass.
- The ODE recorder accepts `--artifact-root`. 2.5.0 servers write to
  `~/.cache/mcp-biomodelling/artifacts/<Server>` by default.

### Setup

- `setup/dependencies.toml` pins 2.5.0 / `nekomata` 1.10.2.
- No MaBoSS executable or system Graphviz is required. Setup no longer
  auto-discovers `dot`, conda installs only Python, and `--graphviz-path` remains
  an optional override.
- Plugin mode verifies the resolved server version, reports dependency drift from
  the tested pins as warnings, and probes every server through the exact launch.
  Settings saved from another mode are not carried over.
- The source-install example (`setup/backend-sources.integration.json`) pins the
  `v2.5.0` and official NeKo `v1.10.2` release commits.
- CI installs the released backend set from `setup/dependencies.toml`, and a new
  job starts all four servers through the uvx plugin launch.
  `setup/requirements-wave1-review.txt` (unreleased Wave 1 sources) is removed.

### Prompts and skills

- All operational skills are snapshots of 2.5.0, checked against the live tool
  schemas. The 2.4.0 prompt audit is merged; literature review keeps Wave 1's
  per-edge search caps.
- The README now documents the `scientific-reviewer` and `reproducibility-auditor`
  agents behind `/validate-stage`, and the portable transports.
- The Codex plugin manifest version is now `1.0.0`. Setup refreshes installed
  copies.

### Upgrading

- Re-run setup after pulling: `python scripts/setup.py --client claude
  --environment-mode plugin` (uv only), or select a **new** `--env-prefix` for a
  managed 2.5.0 environment. An existing 2.4.0 environment cannot be upgraded in
  place. Restart Claude Code / Codex afterwards.
- Disable any `neko@marcorusc`, `maboss@marcorusc`, `physicell@marcorusc` or
  `biomass@marcorusc` plugin enabled at user scope before working in this project.
- Historical artifacts keep their original versions and remain readable. New
  manifests from 2.5.0 servers need this release's gate and recorders.

### Known limitations

- Headless runs (`claude -p`, SDK) and untrusted folders skip inline subagent MCP
  servers. Verify specialists interactively (`/agents`, then a read-only task).
- Codex: the parent-isolation check blocks enabled servers named `neko`, `maboss`,
  `physicell` or `biomass` in `codex mcp list`. Whether Codex lists servers from an
  installed plugin there is unverified, so do not `codex plugin add` the modelling
  plugins for this project.
- The plugin launch pins only the server package. For an exact installed snapshot
  (`resolved-requirements.txt`), use a managed environment.
- Deferred Wave 2 items remain deferred: the NeKo→MaBoSS import investigation
  (B-MB-2), MaBoSS_test integration, new analysis algorithms and the broader
  testing campaign.
