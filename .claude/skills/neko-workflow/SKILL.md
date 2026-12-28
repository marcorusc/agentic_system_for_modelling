---
name: neko-workflow
description: "Operational guide for the NeKo MCP server — session/network creation, connectivity auditing, connection strategies (connect_targeted_nodes, bridge_components, apply_global_connection), history navigation, export, and debugging exploded or disconnected networks. Preloaded into the network-curator subagent; in the main session, delegate NeKo work to network-curator instead of loading this skill."
---

# NeKo Signalling Network Workflow

Operational snapshot for `mcp-biomodelling-servers` 2.7.1. Tool names and
parameters were checked against the live 2.7.1 schemas (released package with
NeKo `nekomata` 1.11.0); the tool arguments are identical to 2.6.0. Behaviour the
schemas do not describe follows the 2.6.0 server documentation and the 2.7.0
changelog. Recheck this skill when the server package is upgraded.

`create_session` returns the session ID and one `Versions:` line (server package
and `nekomata`): quote both in the report. Pass `session_id` on every call: once
the default session is closed or evicted, a call without it fails (2.7.0) instead
of using another session's network.

NeKo builds and curates molecular signalling networks (OmniPath and similar
databases). It's a complete tool on its own — most tasks end at network
construction, curation, and inspection or export. If the task continues into
Boolean-model simulation, `export_neko_handoff` hands off to
`maboss-workflow`; that step is optional, not a requirement.

## Recommended execution order

1. **Initialize:** `create_session()`. Always create a session before
   creating a network; pass `session_id` explicitly with multiple networks.
   The five policies (`max_len`, `path_policy`, `reuse_policy`, `only_signed`,
   `consensus`) and the database are the ones the brief names; one the brief
   does not state is a `clarification_required`, never a default picked here.
   `set_default_params(...)` may record them for the session, but it does not
   reach every tool (see "Pass policies explicitly").
2. **Build:** `create_network(list_of_initial_genes=[...], database=...,
   max_len=..., path_policy=..., reuse_policy=..., only_signed=...,
   consensus=...)` with the brief's values,
   or `create_network(sif_file=...)` with the path the orchestrator names. Pass
   `database` explicitly (since 2.6.0 it is unset by default, which still means
   OmniPath). `universe_id` replaces `database` only for a Universe the brief
   authorizes (section "Prepared Universes"); never pass both.
   A build from seeds is never "no completion": the `create_network` call
   itself runs `complete_connection` among the seeds with those values, and
   the history records it as its own state. Only a SIF import runs none.
   When the brief asks for a build without completion, open the report with
   this: the build call ran the built-in completion, and no separate
   connection call was made.
   Seeds missing from the database are dropped without appearing in the
   tool result; check coverage with `analyze_gene_set(genes=[...])` and
   report every requested gene that is absent.
3. **Curate (only as the invocation authorizes):** bimodal edges block BNET
   export. Resolving one to a sign is `edit_interactions(operation='set_effect')`
   under manual-literature authorization (section below);
   `remove_bimodal_interactions()` deletes every bimodal edge with its
   references and can disconnect the network. Then
   `remove_undefined_interactions()`. Without authorization, report the
   bimodal and undefined edges instead.
4. **Audit connectivity:** `analyze_connectivity()` — isolated (0-edge) nodes
   + full connected-component partition, in one call.
   - Disconnected → `preview_connection_impact()` → apply a connection tool
     (see cost guide below).
   - Validating a requested gene set (not general connectivity) →
     `analyze_gene_set(genes=[...])` instead — separates connectivity from
     the requested genes from connectivity added by intermediates.
5. **Inspect history** after topology changes: `list_network_history(offset=0,
   limit=25)` (pages of at most 100 states) → `compare_network_states(state_a,
   state_b, limit=25)` → `navigate_network_history(action='checkout',
   state_id=...)` only once the diff confirms it's the right state.
6. **Inspect network:** `list_genes_and_interactions(verbosity='preview')`
7. **Authorized interaction edits — only when explicitly requested:**
   `status()` → `edit_interactions(...)`; see the section below.
8. **Export:**
   - `export_neko_handoff(biological_context=..., output_nodes=[...])` —
     typed MaBoSS transfer, default choice. Records sanitized Boolean
     nodes, declared outputs, package versions, history state, artifact
     digests and a typed history companion (`curation_file`). It also writes
     `<bnet>.lineage.json` beside the BNET; `created_files` lists every file the
     export wrote (2.7.0), and the capture collects them. The BNET lists its rules
     sorted by target (2.7.0), so the same network gives the same file; its bytes
     and sha256 differ from a 2.6.0 export of that network. `output_nodes` is the exact ordered list the approval of
     this export and its `STAGE_GATE` must name (a later MaBoSS handoff declares its own order); another
     selection needs a new export.
   - `export_network(format='bnet')` — standalone BNET only, no provenance.
     Fails unless the network is fully connected and has no bimodal
     interactions; run `analyze_connectivity()` first. `format='sif'` has no
     such requirement.
   - `export_network(format='history')` — all retained snapshots, structured
     explanations and branch relationships for reproducibility review. It is
     not a handoff and approves nothing.
9. **Always finish with SIF + history exports:** the server and its sessions
   end with this run; only exported files survive (`recover.py` copies them to
   `runs/network-curator/<session>/exports/<invocation>/`). Every run that created
   or changed a network, and every run that touches an existing session, ends with
   `export_network(format='sif')` then `export_network(format='history')`,
   whatever the brief says; report both paths. "No export" in a brief only ever
   means no BNET/handoff. The BNET/handoff gate is unchanged.

## Unknown session and authorized restore

There is no session restore from JSON or history; a network can only be rebuilt
from a SIF with `create_network(sif_file=...)`. If a requested session is unknown
to the server, stop and return `blocked`, naming the newest captured SIF under
`runs/network-curator/<old session>/exports/<invocation>/`. Only when the brief
explicitly authorizes a restore:

0. Never pass the old session ID to any NeKo tool in the restore run (not even
   `status`): a run naming two sessions cannot be recorded and its exports are lost.
   The old ID appears only in the report and the registry's `Derived from`.
1. `create_session()` → `create_network(list_of_initial_genes=[],
   sif_file=<absolute path of the captured repository SIF>, database=...,
   max_len=..., only_signed=..., consensus=..., path_policy=...,
   reuse_policy=...)` with the policies recorded in the old report. The import
   runs no connection completion; do not repair or extend it.
2. `status(session_id=<new session>)` and compare node/edge counts with the counts
   recorded in the old report when present; otherwise count edges as SIF lines not
   starting with `#` (skip the `# Reference PMID:` / `# NeKo provenance:` comment
   lines; Grep count mode, pattern `^[^#\s]`). A mismatch is a blocker.
3. Report the new full session ID as derived from the old session, the SIF path and
   its `exports.json` sha256, and the counts compared. The pre-import history exists
   only in the captured history export, and so do the inference policies: the server
   records them only on a connection operation, so cite the old export for them.
4. Finish with the SIF + history exports (step 9).

## Tool categories

- **Sessions:** `create_session`, `list_sessions`, `list_artifact_sessions` (sessions with files on disk, including past server runs), `set_default_session`, `status`, `reset_network`. `delete_session` and `clean_generated_files` exist on the server but are blocked for this specialist: deleting sessions or artifacts needs explicit researcher approval and is not done here
- **Construction:** `create_network`, `add_nodes` (batch; `autoconnect=True` adds resource-backed direct edges among all current nodes, not only the new ones; reports refused and already-present nodes), `remove_gene`, `remove_interaction`
- **Prepared resources (2.6.0):** `create_universe`, `inspect_universe` — only as the brief authorizes; see "Prepared Universes"
- **Authorized curation:** `edit_interactions` (atomic `add` / `set_effect` batches between existing nodes)
- **Connectivity diagnostics:** `analyze_connectivity` (isolated nodes + component partition), `analyze_gene_set` (requested-gene resolution, internal/boundary edges), `preview_connection_impact` (non-mutating scout)
- **Connection strategies:** `connect_targeted_nodes`, `bridge_components`, `apply_global_connection` — see the [strategy reference](https://github.com/sysbio-curie/Neko/blob/development/docs_mkdocs/strategies/index.md)
- **Inspection:** `list_genes_and_interactions`, `find_paths`, `get_references`, `filter_interactions`
- **History:** `list_network_history`, `navigate_network_history`, `compare_network_states`, `set_network_history_limit`
- **Export and handoff:** `export_network` (SIF/BNET/history), `list_bnet_files`, `export_neko_handoff`, `export_biomass_handoff`. `export_handoff_bundle` exists for hosts that sandbox each server; it is not used here (see Critical rules)

## Authorized interaction edits (`edit_interactions`)

Use only for edges the orchestrator explicitly names as researcher-authorized,
literature-supported curation (provenance tag `manual-literature`; each edge has
its own candidate report). The tool records the edit; it grants no approval.

1. `status(session_id=...)` → note `network_id` and `state_id`.
2. `edit_interactions(session_id=..., expected_network_id=...,
   expected_state_id=..., edits=[...])` with 1–20 records:
   `{"operation": "add" | "set_effect", "source", "target", "effect",
   "rationale", "evidence": {"summary", "pmids": [...], "citations": [...]}}`.
   `effect` is one of `stimulation`, `inhibition`, `bimodal`, `form complex`,
   `undefined`.
3. Take `rationale`, `summary`, PMIDs and citations from the authorization and
   its evidence report without strengthening them. Never invent or "complete" a
   PMID; an edge without one still needs a citation and stays manually curated.
4. Both endpoints must already exist. The batch is atomic: a missing endpoint,
   conflicting edge or stale `expected_*` identity fails the whole batch with no
   partial edit. Do not add nodes or run connection tools to make an edit fit —
   return that as a topology question.
5. Report the returned canonical endpoints/effects, unchanged count, resulting
   `state_id` and the history URI. Any earlier export or approval refers to the
   older state; the edited topology needs fresh review and export.

## Connection strategy cost guide

Choose the cheapest strategy that could plausibly close the gap; escalate
only if it fails. Costs assume seed/group sizes of a few dozen genes.

| Tool | Strategy | Cardinality | Relative cost | Notes |
|---|---|---|---|---|
| `add_nodes` | `autoconnect=True` | current nodes, including the new ones | Very low | Resource-backed direct edges only (maxlen=1); no multi-step search. Can add edges between nodes that were already present: compare states and report every added edge |
| `connect_targeted_nodes` | `connect_to_upstream_nodes` | specific node(s) | Low, bounded by `max_len` (upstream depth, default 1) | Cascades upstream from given nodes only |
| `connect_targeted_nodes` | `connect_subgroup` | one node list | Moderate, ~O(pairs) | Pairwise search within the group only |
| `bridge_components` | — (`comp_a`, `comp_b`, `mode`) | group A ↔ group B | Moderate-high | Also silently runs `connect_subgroup` on every node outside A/B |
| `apply_global_connection` | `connect_network_radially` | whole network | Moderate-high, bounded by `max_len` | Expands from existing seed nodes, not all pairs |
| `apply_global_connection` | `connect_as_atopo` | whole network, output-anchored | High, open-ended | Runs radial/complete connection then loops upstream until fully connected — **not** bounded by `max_len` alone |
| `apply_global_connection` | `complete_connection` | whole network | **Highest — O(N²) over every pair** | Usual cause of a blown-up network (e.g. `max_len=2`, 20+ seed genes → hundreds of edges) |

**Large-network guard:** check `status()` before `complete_connection` or
`connect_as_atopo`. Above ~50 nodes, prefer `connect_targeted_nodes` or
`bridge_components`, or run `preview_connection_impact()` first.

## Critical rules

- **Session first:** `create_session` before `create_network`.
- **Pass policies explicitly:** `create_network`, `connect_targeted_nodes`,
  and `bridge_components` declare their own fixed defaults (`max_len` 2, 1,
  and 2; `create_network` also defaults to `one_shortest` /
  `discovered_paths`), so `set_default_params` may not reach them. Pass
  `max_len` and the policy values on those calls. `create_network` and
  `set_default_params` accept `max_len` 1-4 only; `apply_global_connection`
  accepts a larger explicit `max_len`. A longer search is a policy change the
  brief must name, never a workaround for the cap.
- **Scout before you shoot:** `preview_connection_impact()` before any
  heavy connection tool — check against the cost guide above.
- **Output names:** `export_neko_handoff` translates original NeKo names
  to sanitized BNET names. Specify `output_nodes` explicitly — if
  omitted, MaBoSS must select outputs itself before it can run.
- **Token frugality:** use `verbosity='summary'` in iterative
  inspection/edit loops.
- **Files by path only:** pass SIF inputs as `sif_file` and external resource
  tables as `resource_file`; never send file content through `sif_text` or
  `resource_text`, which would make the transcribed text the recorded source. All specialists share this host's filesystem, so handoffs
  travel by manifest path: do not call `export_handoff_bundle` (it returns
  every referenced file inline). A missing file or manifest is a blocker to
  report, not a reason to switch to a text or bundle route.

## Prepared Universes (2.6.0)

A Universe is a fixed, reusable snapshot of interaction resources.
`create_universe(session_id=..., sources=[{"provider": ...}], filters=...,
merge_effects=...)` prepares one from `omnipath`, `signor`, `psp`,
`phosphosignor` or `huri`, or from one external TSV/CSV/JSON table
(`resource_file` as an absolute path, `resource_format`, `column_mapping`). It
builds or replaces no network, but it downloads provider data.
`inspect_universe(universe_id=...)` returns dimensions, source/filter flags and
at most three warnings, never rows. `create_network(universe_id=...)` mines that
snapshot instead of a `database`, and every later connection tool in the session
keeps mining it.

- **Authority:** the resource a network is mined from is as consequential as
  `database`. Create or use a Universe only when the brief names it: the
  providers with each option (`representation`, `identifiers`, `effect_scope`,
  `organism`, `normalize_entities`, local paths), the `filters`
  (`only_signed`, `include_nodes`, `exclude_nodes`), `merge_effects`, and for an
  external table its absolute path, format and column mapping. Anything the
  brief leaves open is a `clarification_required`, not a default to pick.
- **Same session:** a Universe ID belongs to the session that created it; create
  it in the session that will hold the network. Another Universe created later
  does not change an existing network.
- **Signs:** with `merge_effects=false`, duplicate source-target rows are kept
  and network construction can take the first row's sign; `true` aggregates
  evidence and keeps opposing signs as bimodal. Report `unsigned_count` and
  `conflicting_count`. One table uses either an `effect` column or the
  `is_stimulation`/`is_inhibition`/`form_complex` flags, never both (rejected).
- **Filters act before path search:** `include_nodes` keeps only interactions
  whose two endpoints are listed, which removes possible intermediates.
- **Consensus:** externally prepared tables may carry no consensus flags; the
  `consensus` value for construction is still the one the brief states.
- **Phosphosites:** site identifiers (`SHC1_Y427`) are nodes distinct from their
  parent proteins (`SHC1`). Which seeds, parents and comparison Universes to use
  is the brief's choice; PSP and PhosphoSIGNOR are compared as separate
  Universes, each with its own network session (one session per hypothesis),
  not merged ad hoc.
- **Report:** `universe_id`, `sha256`, `snapshot_file`, `source_names`, node and
  interaction counts, `unsigned_count`, `conflicting_count`, `filtered`,
  `only_signed`, `merge_effects` and every warning. `status` and the history and
  SIF exports name the Universe and its digest as the network's `database_name`.
  The snapshot (`<session>/universes/<universe_id>.json`) stays in the server
  store by design: the run capture copies SIF and history exports only, and a
  Universe is identified by its sha256 and these dimensions, so never omit them.

## Data seeds

When the invocation starts with a `DATA_INPUT` line, find each proposal file through
`runs/data-analyst/<data_session>/manifest.json` (the `proposals` entry with that `id`:
`path` relative to the session directory, and `sha256`, which must equal the line's hash;
otherwise return `blocked`). Read seeds only from those files (`hgnc_symbol` column, all
tiers unless restricted). When line 1 is the seeds form (`{"seeds": "runs/orchestrator/<p>/seeds.json", ...}`),
read the genes from that `seeds.json` (`hgnc_symbol` entries; the researcher approved it as the
translation of their own sources) and do not open the cited sources. Never edit either. List seeds the database does not contain in the report; do not drop or
substitute them silently.

## Troubleshooting

- **Network exploded to hundreds of edges** → check `list_network_history()`
  for `complete_connection`/`connect_as_atopo`; `navigate_network_history`
  back to before that step and retry with a cheaper strategy.
- **Disconnected, unclear why** → `analyze_connectivity()` for the
  partition, then `analyze_gene_set()` on the originally requested genes.
- **Comparing history states before reverting** → `compare_network_states()`
  first; don't checkout blind.
- **"Generated multiple BNET models"** → bimodal interactions remain (one
  model per sign assignment, 2^n). The error lists them; connectivity is not
  the cause. Report the listed edges as a topology question; resolve them
  only as the orchestrator authorizes (set_effect with evidence, or removal).


## NeKo-to-BioMASS export

When ODE formulation and topology/evidence export are explicitly approved, route
`export_biomass_handoff` through `network-curator`. Preserve references,
biological context and stable edge IDs in the dedicated `neko-to-biomass` handoff.
Follow `docs/ode-workflow.md`, including readiness and verified relocation capture.
This branch does not require BNET or Boolean-specific connectivity criteria.
Only the isolated ODE specialist receives BioMASS; the network specialist retains
NeKo alone. Existing topology policies and conclusive-export gates still apply.

## Semantics and caveats

State all five consequential policies before construction/repair: path_policy,
reuse_policy, max_len, only_signed, consensus. max_len limits the paths searched,
not the final edge count. discovered_paths reuse can introduce connections among
newly added nodes and grow the graph beyond a seed-only picture. Inspect connected
components and evidence, preview connector impact, and compare history alternatives
before any explicitly authorized repair; do not silently change policy to shrink it.

`consensus` uses resource-specific sign flags. For SIGNOR they compare grouped
sign-record totals; tied flags do not establish a sign and missing consensus
fields resolve to undefined. It never implies multiple databases or higher
confidence. A SIF import reports the imported topology separately from any
explicit later construction and runs no connection completion; preserve the
original identifiers/reference columns and inspect imported counts/history before
assuming equivalence. Counts use the canonical node inventory, including
label-only nodes.

`find_paths` separates errors and warnings from paths, reports the requested
length/direction scope and shows at most `max_paths` (default 20, maximum 100).
No path within `maxlen` does not establish disconnected components. BNET export
failures name the offending node IDs/rows: report them, never silently relabel
complexes or other nodes. Relabelling changes topology provenance and needs
explicit approval and renewed review/export.

History states carry structured explanations (operation, effective policies,
inclusion reason, manual evidence). Imported or pruned history reports its gaps;
do not claim a complete history the server does not report. Resource identity is
the database name recorded at construction (W2-D007); for the `database`
shortcuts no database release, download time or dataset fingerprint is tracked.
A network built from a Universe records the Universe ID and snapshot sha256
instead.

NeKo 1.11.0 changes what the resources contain. PSP kinase-to-site edges are
positive whatever the site's effect on its protein, and PSP can now return
unsigned site-to-protein effects and kinase links that 1.10.x filtered out
(`only_signed=True` keeps the signed subnetwork). A network rebuilt from the
same seeds and policies can therefore differ from one built with 1.10.x, and its
Boolean rules with it: report differences from an earlier session as findings,
never reconcile them silently.

Capture approved exports with scripts/capture/record_neko_boolean_handoff.py or
record_neko_ode_handoff.py. NeKo→MaBoSS handoffs are version 2.1 and NeKo→BioMASS
2.0; both name a `curation_file` history companion that must stay with the
manifest. Capture resource version/cache timestamp only if explicitly supplied;
unknown metadata stays null, never inferred from the installed package version.
See scripts/capture/README.md. An SIF review export is not conclusive BNET approval.
