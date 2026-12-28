# Prompt examples

Messages you can copy and adapt, with what each one sets in motion.

| What you want | What to type | What happens |
|---|---|---|
| Start a project | Your question, your sources, and "tell me which decisions need my approval" | The orchestrator drafts the specification and lists your choices |
| Build or change a model | The exact settings, and "I authorize ..." | One specialist run, reported with its full session ID |
| Approve a result | The session, the file and the outputs you accept | A record in `DECISIONS.md` bound to that exact version |
| Check a stage | `/validate-stage` | Two independent reviews before the next stage |
| Save your work | `/checkpoint-model` | A local Git checkpoint on your `model/*` branch |

## Prompts by stage

Gene names and numbers come from a toy run: replace them. Bracketed words such as `<session id>` are placeholders.

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

### Start a project

```text
I want to model how EGFR inhibition changes apoptosis in this cell type. Help me
complete the specification and tell me which decisions need my approval.
```

**What this triggers:** a proposed scope, readouts and validation targets, written to the state files once you confirm. No specialist runs.

### Ask for the decisions needed

```text
Whenever my decision or approval is needed, stop and end your message with the question.
Ask everything that is open at once.
```

**What this triggers:** numbered questions at the end of each message; anything that changes the model waits for your answers.

### Build a network with explicit policies

```text
Seed genes: TP53, MDM2, CDKN1A. Database omnipath; policies max_len=1,
path_policy=one_shortest, reuse_policy=discovered_paths, only_signed=true, consensus=false.
Build only, no repair. Report the network to me. No BNET/handoff export until I say so.
```

**What this triggers:** the network-curator opens a new NeKo session, builds with exactly these policies and reports nodes, edges and bimodal edges.

### Ask for a literature review of named edges

```text
Review on PubMed, without changing the network: TP53 stimulation MDM2; MDM2 inhibition CDKN1A.
```

**What this triggers:** literature-reviewer runs, one report per edge under `evidence/reports/<session id>/`. The network stays as it is.

### Approve with the exact session and outputs

```text
I approve NeKo session <session id>, history state <state>, artifact <handoff file>
sha256 <hash>, outputs TP53, MDM2, CDKN1A in that order, for the boolean-dynamics stage.
```

**What this triggers:** an approval record tied to that session and state. The gate for the next stage checks it.

### Ask for the reviews

```text
/validate-stage
Run both reviewers on the captured handoff, then come back with their reports.
```

**What this triggers:** the scientific-reviewer and the reproducibility-auditor each review the captured file. No downstream work runs meanwhile.

### Boolean runs with named mutations

```text
Runs: unperturbed, MDM2 held off, TP53 held off. Output nodes TP53, MDM2, CDKN1A.
Initial state: TP53 on with probability 1, MDM2 off, CDKN1A off. max_time=20, time_tick=0.5,
sample_count=1000, thread_count=2, seed 100. On any tool error the modeler returns blocked.
```

**What this triggers:** the gate check, then the boolean-dynamics-modeler imports the approved handoff and returns one run ID per scenario with the model revision.

### The ODE branch

```text
Hand the approved network to BioMASS as the ODE graph and build an ODE model from it.
I will give the kinetics and every value myself; do not propose values silently.
```

**What this triggers:** the ODE readiness check, the reviewed NeKo-to-BioMASS export, then a list of what the ode-modeler needs: species, reactions, values with units.

### Data analysis and approving proposals

```text
Analyse inputs/genes.csv (columns gene, score; no unit). I want the three highest-scoring
genes as a seed_genes proposal. No downloads, no external database.
```

**What this triggers:** a data-analyst session that returns numbered proposals (P1, P2, ...). Nothing reaches a model yet.

```text
I approve P1 and P2 of data session <data session id> as they stand.
```

**What this triggers:** an approval record for the data stage and an entry per product in `DATA_DICTIONARY.md`. Only approved proposals are passed on.

### PhysiCell design

```text
A small 2D domain; one cell type, tumor, carrying this Boolean model; one substrate, oxygen,
with values and units from inputs/microenvironment.csv. Oxygen feeds one Boolean node; one
Boolean output drives one cell behaviour. Show me the design draft before any run.
```

**What this triggers:** a discovery run that lists the cycle models, then a design file for your approval. The configuration is built and exported only after that.

### Checkpoint

```text
/checkpoint-model
```

**What this triggers:** the records are validated and a checkpoint is saved on the local `model/*` branch. Nothing is pushed.

## Slash commands

| Command | Effect | Changes files or Git? |
|---|---|---|
| `/checkpoint-model` | Validate provenance and save a stage checkpoint (local `model/*` branch only) | Yes |
| `/validate-stage` | Independent scientific review and reproducibility audit before a transition | Review reports, then the review and approval records in `DECISIONS.md` and the handoff status in the registry |
| `/review-literature-evidence` | Structured evidence-review procedure | Through the reviewer's reports |
| `/model-list [--all]` | Show the current attempt, named archives and (with `--all`) recovery points | No |
| `/model-archive <name>` | Commit and tag the current model state | Yes |
| `/model-restart` | Preview, confirm, archive and reset model state to templates | Yes |
| `/model-restore <name>` | Preview, confirm, verify and restore an archived state | Yes |
| `/agents`, `/mcp` | Inspect agents and configured MCP servers | No |

After `/model-restart` or `/model-restore`, type `/clear`. See also the [tips for biologists](biologists.md) and the [walkthrough](../walkthrough/index.md).
