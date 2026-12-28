# Tips for modellers

<div class="draft-note" markdown>
Draft written from the live tests of December 2026, to be rewritten by the maintainers.
</div>

Every setting that shapes a model is named by you; a setting you leave out comes back as a question, never as a default.

| Stage | You name | What the framework refuses to do |
|---|---|---|
| Network (NeKo) | Database, seeds, the five policies, each curation step | Pick a policy, drop a seed silently |
| Boolean dynamics (MaBoSS) | Output nodes, initial state, run settings, mutations | Choose outputs or numeric settings |
| Refinement | The nodes and the validation target | Add nodes or edges, change unnamed rules |
| ODE (BioMASS) | Species, reactions, values with units, what to fit | Propose values silently, judge identifiability |
| Multicellular (PhysiCell) | Every value with its unit and source | Infer a unit, run the simulation |

## Network policies

State all five before any construction or repair. The curator reports the effective values.

| Policy | What to know |
|---|---|
| `max_len` | Limits the paths searched, not the final number of edges. `create_network` accepts 1 to 4 |
| `path_policy` | Passed on every construction call; the tool default is `one_shortest` |
| `reuse_policy` | `discovered_paths` can connect newly added nodes and grow the graph beyond the seeds |
| `only_signed` | Keeps the signed subnetwork (activating or inhibiting interactions) |
| `consensus` | Uses resource-specific sign flags. It never implies several databases or higher confidence |

!!! warning "A build from seeds always runs the built-in completion"
    `create_network` itself runs `complete_connection` among the seeds, and the history
    records it as its own state. Only an import from a SIF file runs none. "Build only"
    therefore means no separate connection call. In three live runs such a build had been
    recorded as "no completion".

- Seeds missing from the database are dropped by the tool; the curator's report lists them.
- Before a heavy connection step ask for `preview_connection_impact`. `complete_connection`
  over every pair is the usual cause of a network that grows to hundreds of edges.
- For the `database` shortcuts no database release or download time is tracked.

## Bimodal edges block the BNET export

A bimodal edge has both signs. The BNET export then yields one model per sign assignment
(2^n) and fails. A standalone BNET export also needs a fully connected network.

<figure markdown>
  ![Toy network as built](../assets/figures/network_built.svg)
  <figcaption>The toy network as NeKo built it: 3 nodes, 5 interactions, 2 of them bimodal.</figcaption>
</figure>

<div class="test-note" markdown>
Software test on synthetic tables (toy p53-MDM2 model, December 2026). Not a scientific result.
</div>

| Option | Tool | Cost |
|---|---|---|
| Resolve the edge to one sign | `edit_interactions` with `set_effect` | Needs a `manual-literature` authorization and its own evidence report |
| Remove the bimodal edges | `remove_bimodal_interactions` | Deletes every bimodal edge with its references and can disconnect the network |

The ODE handoff needs neither a BNET nor Boolean connectivity.

## Boolean runs

| Setting | What to know |
|---|---|
| Output nodes | N nodes give up to 2^N states, so outputs are restricted before any run. You name them |
| Initial state | You name it per node; probabilities must sum to 1 |
| `sample_count`, `max_time`, `time_tick`, `thread_count` | A value you do not give is not chosen for you |
| Mutations | Each mutant runs on a copy under its own run ID, with settings matched to the wild type |
| Replicates | Plan seeds at least `sample_count` apart with `scripts/validate/plan_seeds.py` |
| `model_revision` | A hash of rules, settings, initial states and outputs. An approval covers one revision |

!!! tip "Reading trajectories"
    Read columns by node name: a run's `nodes.csv` follows the model's own node order,
    not the order you gave. Each row is the time window starting at its label, so the
    `0.0` row is an average over the first window, not the initial state.

## Rule refinement and readouts

=== "Refinement"

    - Needs your authorization naming the nodes and a concrete `VALIDATION_PLAN` target.
    - Searches only Boolean functions over those nodes' existing incoming regulators.
    - Never adds nodes or edges; a structural need goes back to topology and evidence review.
    - Every tested variant is recorded. The chosen rule is tagged `fitted-for-dynamics`:
      it carries no independent literature claim.

=== "Readout nodes"

    - A summary node you name, with its rule, both rates and its initial probability.
    - Built from core nodes only; it cannot feed back into the core or use another readout.
    - Adding a readout does not select it as an output.
    - It is a stochastic node with its own update timing. An exclusive Boolean expression
      does not prove exclusive simulated readout states.

## The ODE branch

Choose it for questions that need quantities rather than ON/OFF states. Compare objective,
observables, measurements, time scales and parameter uncertainty first. A signed edge
establishes neither molecular composition nor a kinetic law.

| Limit of calibration | Meaning |
|---|---|
| Restart agreement | A heuristic, not an identifiability proof |
| `poorly_constrained` | The good restarts span more than a decade for that parameter |
| Restarts that stop early and disagree | Raise `popsize`; a higher `maxiter` alone does not help |
| Hold-out | Scored once, after you approve the accepted parameters |
| Not included | Sensitivity analysis, ODE-to-PhysiCell coupling |

Run the ODE readiness check before ODE work and after any backend change. Rules:
[ODE workflow](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/ode-workflow.md).

## PhysiCell values and units

- Values and units come from data, literature or hypotheses you approved. None is inferred.
- A substrate's `units` argument is a label that defaults to "dimensionless": set it.
- A Boolean output link is a Hill function. With steepness 10 and smoothing 0, a share of
  1/1025 of the inhibited range remains: it is not an exact switch.
- After each change, compare the stored value the tool returns and read the exported file.
- Exporting a configuration is not a run and not an approval. You run the simulation.

## What the live tests showed

| Observation | Lesson |
|---|---|
| A package release replaced an engine inside a running pipeline | Every modelling package is now pinned exactly; quote the versions line of each session |
| Files exported by a newer backend differ byte for byte | A re-export is a new artifact with its own review and approval |
| Reviewers caught a steady-state ODE baseline and inert PhysiCell couplings | Check that your baseline moves and that each coupling can act |
| A NeKo session ends with its run | A restore from the captured SIF is a new session and needs fresh approvals |
| A restored network recorded no policies | Cite the policies from the original session's export |

Data reach a model only through approved, typed handoffs: see the
[data workflow](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/docs/data-workflow.md)
and the [handoffs](../workspace/handoffs.md) page. Successful execution is not evidence of scientific validity.
