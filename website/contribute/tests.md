# Tests

One command runs every regression suite, with no modelling server, credentials or third-party packages.

| Suite | What it covers |
|---|---|
| `tests/codex` | The shared core and the Codex runtime: state records and stage gates, capture and recovery, handoff validation, evidence contracts, the validators, the dispatcher, and the strings that instructions and skills must contain |
| `.claude/scripts` | The Claude Code guards (data, literature files, recorder writes), the modelling-tool access of each agent, and the model lifecycle in a disposable repository |
| `tests/setup` | Setup modes, the plugin launch, the isolation guard, the pinned release versions, the PubMed probe |
| `tests/data` | The data scripts (approvals, fetch, handoff, mapping), the calibration jobs (build, launch, import, hold-out), ODE mappings, and the PhysiCell design, projection and verification |
| `tests/site` | The generator of this site, including that the committed generated regions are current |

```text
python scripts/run_tests.py
```

- The runner first runs `scripts/check_isolation.py --repository-only`, then each suite
  with `python -m unittest discover`.
- It needs Python 3.11 or newer. A suite that passes its time limit is stopped and
  reported as failed, with "test completion was not verified".
- Contract tests that need the backend skip without it. Install the pinned release
  (`pip install mcp-biomodelling-servers==2.7.1 nekomata==1.11.0`) to run them too.
- One suite alone: `python -m unittest discover -s tests/data -v`.

## Real-backend smoke tests

These are not part of the runner. Each one works in a temporary copy or folder and
changes no model, session or environment of yours.

| Test | Needs | Proves |
|---|---|---|
| `tests/integration/biomass_smoke.py` | The released backend with BioMASS, through the pinned `uvx` launch | Eight checks on the real BioMASS backend with the server's shipped example, among them generation, simulation, bundle reproduction and verified capture. It is step 1 of the ODE readiness check |
| `tests/integration/ode_calibration_smoke.py` | `uv` and network access; skips otherwise | Data to ODE calibration end to end on a tiny model: mapping, portable job, local run, verified import, the `DATA_INPUT` gate, one hold-out score |
| `tests/integration/physicell_smoke.py` | GitHub access and an OpenMP toolchain for the build step; the real PhysiCell and MaBoSS servers through `uv` for the server step; each step skips otherwise | Approved data into PhysiCell settings: design, projection, the dispatch hook, export verification, and a compiled project that was not run |
| `tests/integration/data_smoke.py` | An installed `.venv-data`; skips otherwise | The data-analyst workflow offline, end to end |

Each file's docstring gives its exact command.

## Continuous integration

`.github/workflows/tests.yml` runs on every push and pull request.

| Job | Where | What it runs |
|---|---|---|
| `test` | Ubuntu and macOS, Python 3.11 and 3.13 | The suites, without any backend |
| `dispatcher-sdk` | Ubuntu, Python 3.11 and 3.13 | The suites with the dispatcher's requirements installed |
| `released-backends` | Ubuntu, Python 3.11 and 3.13 | The suites with the pinned release installed from `setup/dependencies.toml`, so the backend contract tests run |
| `plugin-launch` | Ubuntu, Python 3.13 | Resolves the `uvx` launch, lists each server's tools without calling them, then runs the BioMASS smoke test through the same launch |

## Live orchestration tests

Unit tests check scripts. They cannot show whether an orchestrator reads an instruction as
intended, so a framework change is also run live before it is merged.

```mermaid
flowchart LR
    M[Scripted researcher message] --> O[Headless orchestrator session<br/>trusted test checkout]
    O --> S[Specialists, reviewers,<br/>hooks and gates run for real]
    S --> R[Records written by the run]
    R --> T[Every reported problem<br/>checked against code and records]
    T -->|fix, then run again| M
```

| Element | How it is done |
|---|---|
| Model | A toy fixture (TP53, MDM2, CDKN1A) with synthetic tables. The runs test the software |
| Session | A headless Claude Code session acts as the orchestrator, one call per researcher turn |
| Single dispatches | One prompt each, for hooks, gates, guards and questions, before and after a change |
| Pipeline A | Data, NeKo, MaBoSS, PhysiCell, in ten researcher turns |
| Pipeline B | NeKo, BioMASS, calibration job, in five or six researcher turns |
| Triage | Each problem an orchestrator, specialist or reviewer reports is verified before any fix |

### What they found (December 2026)

| Area | Result |
|---|---|
| Totals | 214 orchestrator calls from 2026-12-21 to 2026-12-28; all ended with status `success` |
| Stop hook | Recorded every agent that ended normally (13 of 13 in one batch); it never fires for an agent cut off at its turn limit (0 of 3), which `recover.py` covers |
| Dispatch gate | All 8 malformed or unapproved briefs were refused with a specific message |
| Guards | Refused what they should; one gap (the orchestrator could write under `evidence/reports/`) was found and fixed |
| Reviewers | A reviewer cut off at 30 turns left an empty review; with the limit at 100 the same brief finished in 47 turns |
| Pipelines | Both completed with every approval, review and gate recorded |
| Problems | About 90 reported; each was checked against the code and the records |
| Release candidate | One blocker: the launch pinned only the server package, and a new BioMASS release replaced the old one inside a running pipeline. Launches now pin every modelling package |
| Server 2.7.0 | Four handoff tools returned an error for a network created from a SIF; 2.7.1 fixes it and is the pinned version |

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

!!! note "Where the records are"
    The harness, the transcripts and the triage tables are kept outside the repository.
    The fixes they led to are in the
    [changelog](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/CHANGELOG.md).

Not covered by the live tests so far: the Codex runtime, the edge-only delta route, MaBoSS
rule refinement and readout edits, the checkpoint and lifecycle skills, ssh and slurm
launches, and `tests/integration/data_smoke.py`.

See also: [Join the project](index.md), [Hooks](hooks.md), [Scripts](scripts.md).
