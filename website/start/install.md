# Install

One repository holds one model. You clone it, run the setup once, and start your client inside the folder.

```mermaid
flowchart LR
    A[Clone the repository] --> B[Run setup]
    B --> C[Check isolation]
    C --> D[Add the PubMed server]
    D --> E([Start the client<br/>and describe your question])
    classDef you fill:#e6f4f7,stroke:#0e7490,color:#155e75;
    class E you;
```

## What you need

| Requirement | Detail |
|---|---|
| Operating system | Linux, macOS or WSL |
| Basics | Git, Python 3.11 or newer |
| Client | Claude Code, and/or a local Codex client 0.153.0 or newer |
| Server launcher | [uv](https://docs.astral.sh/uv/) (recommended), or a Conda/venv environment that setup creates or reuses |
| Network | Access to the shared PubMed server `https://pubmed.mcp.claude.com/mcp` |

No MaBoSS executable and no system Graphviz are needed: the modelling servers bundle both.

## Install and start

=== "Claude Code"

    ```text
    git clone <repository-url> my-model && cd my-model
    curl -LsSf https://astral.sh/uv/install.sh | sh          # if uv is not installed
    python scripts/setup.py --client claude --environment-mode plugin --with-biomass
    python scripts/check_isolation.py
    claude mcp add --transport http pubmed https://pubmed.mcp.claude.com/mcp
    claude
    ```

    Inside Claude Code, type `/agents` to see the agents and `/mcp` to see the `pubmed` server.
    The modelling servers do not appear there: each one starts only when its specialist runs.

=== "Codex"

    ```text
    git clone <repository-url> my-model && cd my-model
    python scripts/setup.py --client codex --environment-mode plugin
    python scripts/codex/check_environment.py
    codex plugin list
    ```

    Codex needs a local client (for example the VS Code extension under WSL). A hosted agent
    cannot reach local servers. Then ask: "inspect the durable model state and recommend the
    next permitted stage".

    !!! note "Not tested live"

        The Codex runtime was not tested live in December 2026. The data analyst is available
        on Claude Code only, and a stage review can only be recorded from Claude Code.

## What each step does

| Step | What it does | If you skip it |
|---|---|---|
| `setup.py` | Writes the launch of each specialist's server, pinned to the tested versions | The specialists cannot start their tools |
| `check_isolation.py` | Confirms that no modelling server reaches the orchestrator | A model could be changed outside the recorded workflow |
| `claude mcp add ... pubmed` | Registers the literature server under the exact name `pubmed` | The literature reviewer cannot search PubMed |

## Options

<div class="grid cards" markdown>

-   :material-function-variant: **ODE models**

    ---

    `--with-biomass` configures and verifies the ODE specialist. Leave it out if you only need the Boolean path.

-   :material-database-outline: **Data analysis**

    ---

    `--with-data` creates the data analyst's environment (Claude Code only, needs `uv`). `--with-cellprofiler` adds image analysis.

-   :material-package-variant-closed: **Other environments**

    ---

    Setup can also create or reuse a Conda or venv environment, do a dry run, or only check.

</div>

The full list of options is in [automatic setup](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/automatic-setup.md).

## Updating later

!!! tip "After a new release"

    Rerun setup so the specialist launches are regenerated, then restart the client. In a folder
    where setup has already run, restore the agent files first (`git checkout -- .claude/agents`),
    update, then rerun setup. Details: "Updating to a new backend" in the
    [README](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/README.md).

Next: [Your first session](first-session.md).
