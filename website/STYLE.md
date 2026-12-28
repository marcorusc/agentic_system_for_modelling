# Page conventions (not part of the site)

Readers: a biologist interested in modelling or a computational biologist. The
"Contribute" section alone is for developers.

## Rules

1. Every page opens, right under its title and one lead sentence, with a visual: a
   Mermaid diagram, a figure, a card grid or a table. No page is prose only.
2. Prose blocks are at most four lines. Prefer tables, cards, tabs, definition lists and
   admonitions to paragraphs. Target length: 60 to 140 lines of Markdown per page.
3. Facts come from this repository. State nothing the repository does not say. Where the
   exact rule matters, link to the source file with an absolute URL:
   `https://github.com/marcorusc/agentic_system_for_modelling/blob/main/<path>`.
   Never use a relative link to a file outside `website/` (the strict build fails).
   Links between site pages are relative paths to the `.md` file.
4. Plain words. Explain a term the first time (handoff, gate, session). Second person
   ("you decide"). No marketing words, no exclamation marks.
5. The toy p53-MDM2 model: every figure or number from it is followed by the test note
   (below). Never present it as biology.
6. No local paths, user names or e-mail addresses. Repository-relative paths only.
7. Do not touch the regions between `<!-- BEGIN GENERATED: ... -->` and
   `<!-- END GENERATED: ... -->`, any file under `docs/`, `mkdocs.yml`, or pages
   outside your assignment. Do not commit.

## Syntax

Card grid:

    <div class="grid cards" markdown>

    -   :material-graph-outline: **Network curator**

        ---

        Builds the signalling network with NeKo.

        [Open the page](network-curator.md)

    -   :material-book-search-outline: **Literature reviewer**

        ---

        Checks each interaction against PubMed.

    </div>

Diagram (flowchart, sequenceDiagram, stateDiagram-v2, timeline and gantt are available):

    ```mermaid
    flowchart LR
        A[Question] --> B[Network]
    ```

A diagram wider than the text column is shrunk to fit, so keep it narrow: at most five
boxes in a row, labels broken with `<br/>`, at most five participants in a sequence
diagram. A longer chain goes in two labelled rows (`flowchart TB` with two subgraphs, each
`direction LR`, linked subgraph to subgraph: an edge between a node inside and a node
outside makes Mermaid ignore the row direction). Four cards are laid out two by two.

Tabs (use the same labels everywhere: "Claude Code", "Codex"):

    === "Claude Code"

        ```text
        claude
        ```

    === "Codex"

        ```text
        codex
        ```

Admonitions: `!!! note "Title"`, `!!! tip`, `!!! warning`, `!!! example`; collapsed:
`??? info "Title"`. Content is indented four spaces.

Figure with caption:

    <figure markdown>
      ![Boolean trajectories](../assets/figures/boolean_trajectories.svg)
      <figcaption>What the figure shows, in one sentence.</figcaption>
    </figure>

Test note (after every toy-model figure or number):

    <div class="test-note" markdown>
    Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
    </div>

Draft note (tips pages):

    <div class="draft-note" markdown>
    Draft written from the live tests of December 2026, to be rewritten by the maintainers.
    </div>

Icons: `:material-<name>:` from Material Design Icons (for example
`:material-dna:`, `:material-flask-outline:`, `:material-check-decagram-outline:`).

## Figures available (`website/assets/figures/`)

| File | Shows |
|---|---|
| `network_built.svg` | Toy network as NeKo built it: 3 nodes, 5 interactions, 2 bimodal |
| `network_curated.svg` | The same network after the two bimodal interactions were removed |
| `network_rules.svg` | The network of the exported Boolean rules |
| `boolean_trajectories.svg` | MaBoSS node probabilities over time, six scenarios |
| `ode_species.svg` | ODE species over time, baseline and calibrated parameters |
| `ode_fit.svg` | ODE observable against the fitted and held-out measurements |
| `physicell_field.svg` | PhysiCell cells on the oxygen field at a few time points |
| `physicell_states.svg` | Boolean state of each cell over time |

## Check your pages

    uvx --from mkdocs-material==9.8.3 mkdocs build --strict -d /tmp/site-<your-name>

Fix every warning that names one of your files. Ignore warnings about other pages.
