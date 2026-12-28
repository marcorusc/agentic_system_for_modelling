# Documentation site: design

Status: proposed on 2026-12-28, waiting for the researcher's approval. Nothing is built.
This file is not part of the site.

## Why

The repository documents the framework for the agents that run it: `docs/` holds 16 dense
files that `CLAUDE.md` and the skills point into. A person who wants to understand or use
the framework has the README and the user guide, and no worked example. The site is the
human entry point.

## Readers

1. **Main reader:** a biologist interested in modelling, or a computational biologist, who
   wants to know what the framework does, how a session goes and what they decide.
2. **Second reader:** someone who wants to join the project and extend it. They get their
   own section and never have to be read around by the first reader.

## Goals

- A reader finds out in five minutes what the framework does and whether it fits their
  question.
- One walkthrough shows a whole project, from the biological question to a multicellular
  configuration, with the choices on the way (data or no data, Boolean or ODE).
- Every agent, state file and handoff has one page that says what it is, with a picture.
- The pages that describe files of the repository cannot go out of date silently.

## Not goals

- Replacing `docs/`. Those files stay the agents' instructions and are not edited for the
  site. Site pages link to them for the exact rules.
- Publishing. The site is previewed locally until the researcher decides otherwise.
- New scientific content. The only example available is the toy p53 model of the live
  tests; it is shown as a software test, never as a result.

## Would make it a failure

- A wall of text. Each page opens with a diagram, a figure, a card grid or a table, and
  prose comes after it in short blocks.
- Hand-copied agent definitions, tool lists or script descriptions that drift from the
  repository.
- Anything of the site appearing on main before the researcher merges it.

## Approaches considered

| Approach | For | Against |
|---|---|---|
| **A. MkDocs with the Material theme, sources in a new folder `website/`** (chosen) | What was asked for. Mature, installs today (`mkdocs` 1.6.1, `mkdocs-material` 9.8.3), has cards, tabs, Mermaid diagrams and admonitions built in | Material for MkDocs is in maintenance mode since November 2025 and its latest releases mark the project inactive |
| B. Zensical, the successor by the same team | Actively developed, reads `mkdocs.yml` | Beta (0.1.8 today); features and plugins still moving |
| C. MkDocs pointed at the existing `docs/` | No new folder | `docs/` is agent instruction text: editing it for people changes what the agents read, and the tests pin strings in it |

A is chosen with one rule that keeps B open: the site uses plain Markdown, one
`mkdocs.yml` and no third-party MkDocs plugin. Generated pages come from a standalone
script that writes Markdown, not from a plugin. Zensical reads `mkdocs.yml`, so moving
later means changing the build command.

## Structure

```
mkdocs.yml                    site configuration (repository root)
website/                      page sources (docs_dir)
  index.md                    Overview
  start/                      Install on Claude Code and Codex; first session
  walkthrough/                From question to model, one page per stage
  agents/                     Overview grid and one page per agent (generated header)
  workspace/                  Folder structure; state files; handoffs
  guides/                     Tips for biologists; tips for modellers; prompt examples
  contribute/                 Architecture for developers; skills; hooks; scripts; tests
  roadmap.md
  assets/                     Figures and diagrams
  _data/                      Tool lists of the pinned servers (JSON snapshot)
  DESIGN.md                   this file (excluded from the build)
scripts/site/generate.py      writes the generated pages
```

| Section | Pages | Opens with |
|---|---|---|
| Overview | 1 | Pipeline diagram; three entry cards (biologist, computational biologist, contributor) |
| Start | 2 | Tabs: Claude Code, Codex; a first-session timeline |
| Walkthrough | about 8 | Decision flowchart, then per stage the real artifact: network map, Boolean trajectories, ODE fit, PhysiCell field |
| Agents | 1 + 9 | Card per agent: role, server, tools, skill, gate, what it may write |
| Workspace | 3 | Annotated folder tree; table of state files (who writes, with which command, when); sequence diagrams of the three handoffs |
| Guides | 3 | Do and avoid cards; copyable prompts with what each one triggers |
| Contribute | about 5 | Component diagram; generated tables of skills, hooks and scripts |
| Roadmap | 1 | Timeline: 1.3.1 released, 1.4.0 ODE-informed PhysiCell, 1.5.0 spatial data |

The nine agent pages are the orchestrator (the main session) and the eight specialists and
reviewers in `.claude/agents/`.

### An agent page

1. Card: one-sentence role, modelling server, model, turn limit.
2. Diagram: where it sits in the pipeline, what it receives and what it returns.
3. What it may and may not do (from its definition).
4. Its MCP tools, grouped, in a collapsed block.
5. Its skill and the gate its dispatch needs.
6. An example brief, and how it is deployed on Claude Code and on Codex (tabs).
7. The full agent definition, rendered, in a collapsed block.

Items 1, 4, 5 and 7 are generated; 2, 3 and 6 are written by hand.

### Generated content

`scripts/site/generate.py` reads `.claude/agents/*.md`, `.claude/skills/*/SKILL.md`,
`.claude/settings.json` (hooks), the module docstrings under `scripts/` and
`website/_data/tools-<server version>.json`, and writes Markdown under `website/`. The
tool snapshot is made once per backend version from the servers' own tool listing; the
generator needs no backend. A `--check` mode fails when the committed pages differ from
what the repository would generate now.

This adds one script and one small test. It lives on the documentation branch only until
that branch is merged.

### The walkthrough

It follows the toy p53-MDM2 model through both branches, with the artifacts of the live
runs of December 2026 (the figures of the test report of 2026-12-23, kept outside the repository), each
under a note that it is a software test on synthetic tables. Every stage page has the
same four parts: what you ask, what the agents do, what you decide, what is written.
A real biological case replaces the toy when one exists (roadmap: "a worked example").

## Branch and preview

- Branch `docs/site`, from main at v1.3.1. Every file of the site is new, so the branch
  rebases on main without conflicts.
- Preview: `uvx --from mkdocs-material==9.8.3 mkdocs serve`. Nothing is installed into
  the repository's environments. The build output folder is ignored by git.
- Local commits only; pushed when the researcher says so.

## Order of work

1. Scaffold, theme, overview, roadmap.
2. Walkthrough and the three workspace pages.
3. Agent pages with the generator.
4. Guides and prompt examples (drafts for the researcher to rewrite).
5. Contribute section: skills, hooks, scripts, tests.

Each step ends with a local preview the researcher can open.

## Decided by me, open to correction

- Folder name `website/` (MkDocs writes its output to `site/`, so that name is taken).
- No third-party MkDocs plugin.
- The Codex install page states that the Codex runtime was not tested live in December
  2026.
- The tips pages start as drafts from what the live tests showed.

## Left to the builder

Colours and theme details, the exact page titles, which Mermaid diagram type fits each
page, and the grouping of MCP tools on the agent pages.
