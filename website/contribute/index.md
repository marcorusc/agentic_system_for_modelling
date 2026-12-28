# Join the project

The framework is instructions, agent definitions, hooks and plain Python scripts around one separately maintained server package.

```mermaid
flowchart TB
    subgraph INS["What the agents read"]
        P["Orchestrator instructions<br/>CLAUDE.md, AGENTS.md"]
        A["Agent definitions<br/>.claude/agents/"]
        K["Skills<br/>.claude/skills/, skills/"]
    end
    subgraph ENF["What checks and records"]
        H["Hooks and guards<br/>.claude/settings.json, .claude/scripts/"]
        S["Scripts<br/>state, gate, capture, validate,<br/>data, ode, jobs, physicell, figures, setup"]
    end
    M["MCP server package<br/>mcp-biomodelling-servers"]
    T["Tests<br/>tests/, .claude/scripts/test_*.py"]
    P -->|delegates to| A
    K -->|preloaded into| A
    A -->|each specialist starts one server| M
    H -->|checks dispatches and writes| A
    H -->|calls| S
    P -->|runs| S
    T -.->|cover| INS
    T -.->|cover| ENF
```

The modelling servers live in their own repository,
[mcp-biomodelling-servers](https://github.com/marcorusc/mcp-biomodelling-servers). This
repository configures agents and workflows around a pinned release of it.

## Set up a development checkout

You need Linux, macOS or WSL, Git and Python 3.11 or newer.

```text
git clone <repository-url> asm-dev && cd asm-dev
python scripts/run_tests.py
```

| You want to | Run |
|---|---|
| Run the regression suites | `python scripts/run_tests.py` (no modelling server, credentials or third-party packages) |
| Also run the backend contract tests | `pip install mcp-biomodelling-servers==2.7.1 nekomata==1.11.0`, then the suites again |
| Run the agents in Claude Code | `python scripts/setup.py --client claude --environment-mode plugin --with-biomass` |
| Check that the orchestrator has no modelling tools | `python scripts/check_isolation.py` |

!!! warning "Setup edits are machine-specific"
    Setup rewrites the launch lines in `.claude/agents/` with paths of your machine.
    Review them before committing; `git checkout -- .claude/agents` drops them.

## Working rules

- **One topic per commit.** A commit changes one thing and says which.
- **Tests with every change.** Add or adjust a test in the matching suite, then run
  `python scripts/run_tests.py`. See [Tests](tests.md).
- **Instructions are code.** `CLAUDE.md`, `AGENTS.md`, the skills and the files under
  `docs/` are what the agents read, and tests pin strings in them.
- **Live test before merging a framework change.** Unit tests cannot show how an
  orchestrator reads a changed instruction; see the live tests on the [Tests](tests.md) page.

## Where things live

| To change | Edit | Test with |
|---|---|---|
| What the orchestrator must do | `CLAUDE.md` (Claude Code), `AGENTS.md` (Codex) | `tests/codex/test_instruction_contracts.py`, `test_static_governance.py` |
| A specialist's role or tools | `.claude/agents/<name>.md` | `.claude/scripts/test_agent_mcp_access.py`, `scripts/check_isolation.py` |
| How a specialist uses its server | `.claude/skills/<name>/SKILL.md` and `skills/<name>/SKILL.md` | [Skills](skills.md) |
| A dispatch or write check | `.claude/scripts/`, `.claude/settings.json` | [Hooks](hooks.md) |
| State records and gates | `scripts/state.py`, `scripts/gate.py` | `tests/codex/test_state_gate.py`, `test_stage_delta.py` |
| Capture of server exports | `scripts/capture/` | `tests/codex/test_*capture*.py`, `test_recover.py` |
| Read-only artifact analyses | `scripts/validate/` | `tests/codex/test_artifact_validation.py`, `test_scenario_contrast.py` |
| Data sessions and mappings | `scripts/data/` | `tests/data/`, `tests/integration/data_smoke.py` |
| ODE calibration jobs | `scripts/ode/`, `scripts/jobs/` | `tests/data/test_jobs_*.py`, `tests/integration/ode_calibration_smoke.py` |
| PhysiCell design and projection | `scripts/physicell/` | `tests/data/test_physicell_*.py`, `tests/integration/physicell_smoke.py` |
| Setup and version pins | `scripts/setup.py`, `scripts/setup_support/`, `setup/dependencies.toml` | `tests/setup/` |
| The Codex runtime | `scripts/codex/`, `.codex/profiles/` | `tests/codex/test_dispatcher*.py` |

Every script is listed with its purpose on the [Scripts](scripts.md) page.

- Design rationale: [architecture document](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/agentic-biomodelling-architecture.md)
- Every guide and contract: [documentation map](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/README.md)

## Adopting a new backend version

1. **Raise the pins** in `setup/dependencies.toml`, the four specialist launch lines, the
   install strings in the documentation and the release-version tests.
2. **Recheck each workflow skill** against the live tool schemas of the new release and
   update the "Operational snapshot" line of the NeKo, MaBoSS and PhysiCell skills. Setup
   checks that those three match the pin.
3. **Run the checks:** the suites, the real-backend smoke tests and the ODE readiness check.
4. **Run a live pipeline.** The handoff regression of server 2.7.0 was found this way,
   which is why 2.7.1 is pinned and 2.7.0 is not.
5. **Write the changelog entry,** including what an existing model must do before its
   next dispatch and which exported files change their hashes.

In a checkout where setup already ran, update with `git checkout -- .claude/agents`,
merge, run setup again and restart the client. The latest example is the top entry of the
[changelog](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/CHANGELOG.md).

## This site

The pages for agents, skills, hooks and scripts carry regions generated from the
repository files, so they cannot go out of date silently.

| Task | Command |
|---|---|
| Rewrite the generated regions | `python3 scripts/site/generate.py` |
| Check them (exit 1 and a list of stale pages) | `python3 scripts/site/generate.py --check` |
| Refresh the tool lists after a backend change | `scripts/site/snapshot_tools.py`, run with the pinned backend, writes `scripts/site/data/tools-<version>.json` |
| Preview the site | `uvx --from mkdocs-material==9.8.3 mkdocs serve` |
| Publish the site to GitHub Pages (the `gh-pages` branch) | `uvx --from mkdocs-material==9.8.3 mkdocs gh-deploy` |

Never edit between the `BEGIN GENERATED` and `END GENERATED` markers: change the source
file and run the generator. `tests/site/test_generate.py` fails when a committed page is stale.
