# Documentation site, first version: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A first complete version of the human-facing documentation site, previewable locally, on branch `docs/site`.

**Architecture:** Plain Markdown pages under `website/`, one `mkdocs.yml` at the repository root, MkDocs with the Material theme and no third-party plugin. Pages that describe repository files carry marked regions that `scripts/site/generate.py` fills from those files; a `--check` mode and a unit test fail when a region is stale.

**Tech Stack:** `mkdocs` 1.6.1, `mkdocs-material` 9.8.3 (run with `uvx`, nothing installed in the repository), Mermaid diagrams (built into Material), Python 3.11+ standard library for the generator, `unittest` for its test.

**Spec:** `website/DESIGN.md`

## Global Constraints

- Nothing under `docs/` is edited. Site pages link to `docs/` files on GitHub for exact rules.
- No third-party MkDocs plugin. Markdown extensions bundled with Material are allowed.
- Colours: white page, teal-blue primary `#0E7490`, dark `#155E75`, light tint `#E6F4F7`, accent `#0891B2`.
- Every page opens with a diagram, figure, card grid or table. Prose paragraphs are at most four lines. No page is prose only.
- Facts come from the repository at this commit. A page states nothing the repository does not say; where the exact rule matters it links to the source file.
- The toy p53 model is always labelled "software test on synthetic tables, not a scientific result".
- The Codex pages say the Codex runtime was not tested live in December 2026.
- Build command: `uvx --from mkdocs-material==9.8.3 mkdocs build --strict`. It must end without warnings.
- The generator ignores `mcpServers` in agent frontmatter (setup rewrites it), so a configured checkout does not make the check fail.
- Local commits only, one topic each. Nothing is pushed.
- Deviation from the design: the tool snapshot lives in `scripts/site/data/`, not `website/_data/`, so it is not copied into the built site.

## Review Focus

- A configured checkout (setup has rewritten agent launch lines): `generate.py --check` still passes.
- An agent definition body containing a fenced code block: the collapsed definition block renders whole (four-backtick fence).
- A page whose region markers are missing or misspelled: the generator names the file and key and exits non-zero instead of writing nothing.
- A script without a module docstring: it is listed with an empty description, not dropped and not a crash.
- A relative link to a file outside `website/`: `--strict` fails on it, so such links are absolute GitHub URLs.

## Files

```
mkdocs.yml
website/index.md, roadmap.md
website/start/{install.md, first-session.md}
website/walkthrough/{index.md, question.md, data.md, network.md, literature.md, boolean.md, ode.md, multicellular.md, reviews.md}
website/agents/{index.md, orchestrator.md, <eight agent names>.md}
website/workspace/{structure.md, state-files.md, handoffs.md}
website/guides/{biologists.md, modellers.md, prompts.md}
website/contribute/{index.md, skills.md, hooks.md, scripts.md, tests.md}
website/assets/figures/*.svg, website/stylesheets/extra.css
scripts/site/generate.py, scripts/site/snapshot_tools.py, scripts/site/data/tools-2.7.1.json
tests/site/test_generate.py            (suite added to scripts/run_tests.py SUITES)
.gitignore                             (adds /site/)
```

## Tasks

### Task 1: Scaffold and theme

- [ ] `mkdocs.yml`: `site_name: Agentic system for biological modelling`, `docs_dir: website`, `exclude_docs` listing `DESIGN.md` and `PLAN.md`, theme `material` with features `navigation.tabs`, `navigation.sections`, `navigation.top`, `content.code.copy`, `content.tabs.link`; extensions `admonition`, `attr_list`, `md_in_html`, `tables`, `pymdownx.details`, `pymdownx.superfences` (Mermaid custom fence), `pymdownx.tabbed` (`alternate_style: true`), `pymdownx.emoji`, `toc` with permalinks; `extra_css: stylesheets/extra.css`; full `nav`.
- [ ] `website/stylesheets/extra.css`: the palette above through Material's CSS variables; card grids with a teal top border; a `.test-note` style for the toy-model label.
- [ ] `.gitignore`: add `/site/`.
- [ ] Verify: the build command ends without warnings once every page in `nav` exists (stubs allowed inside this task only).
- [ ] Commit: `docs(site): scaffold and theme`.

### Task 2: Generator

**Interfaces (produced):** in `scripts/site/generate.py`
- `parse_frontmatter(text: str) -> dict[str, str | list[str]]` (top-level scalars and lists; nested keys skipped)
- `replace_region(text: str, key: str, body: str) -> str` (markers `<!-- BEGIN GENERATED: key -->` and `<!-- END GENERATED: key -->`; `KeyError` naming the key when absent)
- `agent_card(root, name) -> str`, `agent_tools(root, name) -> str`, `agent_definition(root, name) -> str`
- `skills_table(root) -> str`, `hooks_table(root) -> str`, `scripts_table(root) -> str`
- `render_all(root: Path) -> dict[Path, str]` (page path to new text), `main(argv) -> int` with `--check`

- [ ] Tests first (`tests/site/test_generate.py`): frontmatter with scalars, a list and a nested `mcpServers` block returns the scalars and the list and no `mcpServers`; `replace_region` replaces only between its markers and raises `KeyError` for a missing key; `agent_definition` wraps the body in a four-backtick fence inside `??? note`; `scripts_table` lists a file without a docstring with an empty description; `render_all` on the repository equals the committed pages (`--check` returns 0); the same after `mcpServers` of one agent is rewritten in a temporary copy.
- [ ] Run: fails (module missing).
- [ ] Implement. `agent_card`: table with role (frontmatter `description`), model, turn limit, tools it may use, tools it may not use, skill, modelling server (from the `mcp__<x>-agent__*` tool entry). `agent_tools`: collapsed block listing each tool of that server from `scripts/site/data/tools-2.7.1.json` with the first sentence of its description, marking tools the agent's `disallowedTools` removes. `hooks_table`: event, matcher, script, first docstring line, for `.claude/settings.json` and for each agent's own hooks.
- [ ] `scripts/site/snapshot_tools.py <out.json>`: lists every tool of the four servers of the installed package (name, description); run once with the pinned backend to write `scripts/site/data/tools-2.7.1.json`.
- [ ] Add `tests/site` to `SUITES` in `scripts/run_tests.py`. Run `python3 scripts/run_tests.py`: all suites pass.
- [ ] Commit: `feat(site): generator for the reference regions`.

### Task 3: Overview, start, roadmap

- [ ] `index.md`: pipeline diagram (from the README flowchart), "what you get" table by stage, three entry cards, what the framework will not do.
- [ ] `start/install.md`: tabs Claude Code and Codex, commands from the README quick start and Codex sections, a requirements table. `start/first-session.md`: timeline of one exchange, the first prompt, the commands table.
- [ ] `roadmap.md`: timeline from `ROADMAP.md`.
- [ ] Verify build; commit: `docs(site): overview, start and roadmap`.

### Task 4: Walkthrough (nine pages)

- [ ] `walkthrough/index.md`: decision flowchart (data or not, Boolean or ODE, multicellular or not) linking to the stage pages.
- [ ] Each stage page has four parts: what you ask, what the agents do, what you decide, what is written; plus the real artifact of the toy run from `website/assets/figures/` (network maps, Boolean trajectories, ODE species and fit, PhysiCell field and states) under the test note.
- [ ] Sources: `README.md` "A worked workflow", `docs/user-guide.md`, `docs/data-workflow.md`, `docs/ode-workflow.md`, the closing summaries of the live runs.
- [ ] Verify build; commit: `docs(site): walkthrough`.

### Task 5: Workspace (three pages)

- [ ] `structure.md`: annotated folder tree. `state-files.md`: one table (file, what it holds, who writes it, with which command, when), then one short block per file. `handoffs.md`: sequence diagrams of NeKo to MaBoSS, MaBoSS to PhysiCell, NeKo to BioMASS and of the data handoffs; what a gate checks; what an approval binds to.
- [ ] Sources: `CLAUDE.md`, `docs/agentic-operations.md`, `docs/handoff-validation.md`, `docs/data-to-model-handoffs-architecture.md`.
- [ ] Verify build; commit: `docs(site): workspace, state files and handoffs`.

### Task 6: Agent pages (ten pages)

- [ ] `agents/index.md`: card grid. Each agent page follows the seven-part template of the design with regions `card`, `tools`, `definition`; the orchestrator page describes the main session from `CLAUDE.md` and has no generated region.
- [ ] Run `python3 scripts/site/generate.py`, then `--check`.
- [ ] Verify build; commit: `docs(site): agent pages`.

### Task 7: Guides and contribute (eight pages)

- [ ] `guides/biologists.md`, `guides/modellers.md`: do and avoid cards, marked as drafts. `guides/prompts.md`: copyable prompts by stage with what each triggers.
- [ ] `contribute/index.md`: component diagram and how to start; `skills.md`, `hooks.md`, `scripts.md` with region `table`; `tests.md`: suites, smoke tests, live orchestration tests.
- [ ] Run the generator and `--check`; verify build; commit: `docs(site): guides and contributor reference`.

### Task 8: Whole-site check

- [ ] Build strict; `generate.py --check`; `python3 scripts/run_tests.py`.
- [ ] Open every built page once (served locally) and check: opening visual present, Mermaid renders, no broken image, tabs work, colours as specified.
- [ ] Fresh review of the branch; fix what it finds; final commit.
