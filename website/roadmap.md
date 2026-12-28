# Roadmap

Planned releases, in order. Versions are indicative and may be reordered as work progresses.

```mermaid
timeline
    title Releases
    section Released
        1.2.0 (November 2026) : Data layer : Data to PhysiCell
        1.2.1 (November 2026) : Hardening : macOS support
        1.3.0 (December 2026) : Backend 2.6.0 : Exact version pins : Live orchestration tests
        1.3.1 (December 2026) : Backend 2.7.1
    section Planned
        Before 1.4.0 : A worked example in the repository
        1.4.0 : ODE-informed PhysiCell
        1.5.0 : Spatial data as initial conditions
```

## Released

| Version | Date | What it brought |
|---|---|---|
| **1.3.1** | 2026-12-28 | Backend 2.7.1, with the framework checks adjusted to what the 2.7 servers write |
| **1.3.0** | 2026-12-23 | Backend 2.6.0 (NeKo 1.11.0, BioMASS 0.15.1), exact version pins, live tests of the whole orchestration and the fixes they led to, network figures for reports |
| **1.2.1** | 2026-11-18 | Hardening, incremental approval of edge-only topology edits, macOS, GPL-3.0 licence |
| **1.2.0** | 2026-11-18 | The data layer: data analyst, typed data handoffs to NeKo and MaBoSS, data to ODE calibration, data to PhysiCell |

Every release is described in the [changelog](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/CHANGELOG.md).

## Next

<div class="grid cards" markdown>

-   :material-book-open-page-variant-outline: **A worked example**

    ---

    One end-to-end case study in the repository, from specification to PhysiCell settings, with its decisions, evidence and validation results.

    *Before 1.4.0*

-   :material-function-variant: **ODE-informed PhysiCell**

    ---

    Calibrated ODE responses become proposals for PhysiCell rules and rates.

    *1.4.0*

-   :material-image-filter-center-focus: **Spatial data as initial conditions**

    ---

    Images and spatial transcriptomics define where cells start and which type they are. Existing tools are evaluated first.

    *1.5.0*

</div>

## Later

| Area | Planned |
|---|---|
| Data | Spatial data as a PhysiCell fitting condition |
| ODE | Identifiability analysis for calibration; direct ODE–PhysiCell coupling once BioMASS can export SBML; offline installation of calibration environments |
| Boolean | Incremental approval for rule edits and for the NeKo-to-BioMASS path |
| PhysiCell | Start from an existing project with input files; MaBoSS models from several sessions in one design; substrates in units other than mmHg; rules that also apply to dead cells |
| Codex | The data layer and the reviewers on Codex; the dispatcher on macOS |
| Safety | OS-level sandboxing of specialists; the remaining findings of the November 2026 audit |

Several PhysiCell items wait for the modelling server to support them. The authoritative list is [`ROADMAP.md`](https://github.com/marcorusc/agentic_system_for_modelling/blob/main/ROADMAP.md).
