---
id: INFO-002
type: info
title: System Architecture
summary: Stable stages, fixture hierarchy, runtime contract, and stage boundaries.
date: 2026-10-22
status: current
pb_exempt: true
---

# System Architecture

This document is the architecture contract for `ssp_references`: the stable
guarantees, component boundaries, and interface contracts of the Build →
Simulate → Compare pipeline. It sits at the **System Architecture** layer in
the documentation chain, between the intent leaf `INFO-001` (Intent and
Product Commitments) and any future Technical Decisions records.

The canonical artifact-level contract for the pipeline and external tools is
`INFO-003`. This document describes the full architecture; that file is the
single reference for what each boundary reads and writes.

## Library Boundary Rule

Library borders follow one rule:

1. Carry a standardized artifact first: SSP, SSD, SSV, SSM, LS-REF, or result
   CSV.
2. When no standard covers the need, carry only a type that is explicitly part
   of the producer's public API.
3. Never carry internal modules, private objects, or adapter-only structures
   across a library border.
4. Treat a new public type as a deliberate API decision, not an accidental
   export.

This applies to Python imports as well as files. A consumer imports the
producer's public surface; it does not reach into an internal module because
that module happens to be importable today. See `ADR-011`.

---

## 1. Three-Stage Pipeline

The repository's core workflow is a three-stage pipeline. Each stage is
independently invocable — it consumes only its own inputs, produces only its
own outputs, and has no side effects on the data of any other stage. The three
stages are connected by file-based interface contracts, not by shared memory,
inter-process calls, or hidden state.

### Stage 1: Build

**Purpose:** Transform authored model and analysis definitions into a reproducible,
runtime-ready exported SSP and the analysis data that exercises it.

**Input:** A model directory under `models/ssp/<model_name>/` containing at
minimum a `build.py` script and a `FIXTURE.md` fixture note. A SysML-authored
system carries its composition under `architecture/` — `<fixture>.sysml` or
the `01-interfaces`–`05-analyses` split; only `GainOffset` uses
`architecture/System.sysml` — with `part def ... :> SspModel` and, where
analyses are defined, `part def ... :> Analysis` compositions. A SysML-authored
FMU has a directory under `models/fmu/<model_name>/` that owns its complete
definition (`architecture/*.sysml`: ports, metadata, and the component
declared directly as `part def <name> :> FmuModel`) and `src/`; there is no
composition root and no copy or link of the file in the system directory.
Every part definition that names an FMU (`attribute fmu_meta`) specializes
`FmuModel`; the marker is
authored on each component, never inferred from the metadata attribute. The
system build passes that directory to `build_fixture(includes=...)` (`DD-021`). A large architecture
splits along its sections (`01-interfaces`, `02-parameters`, `03-components`,
`04-structure`, `05-analyses`); every file repeats the package and the loader
merges the directory in file-name order. Included definition roots load beside
the model: the first root is the model, later roots contribute vocabulary under
any package name. Storage is package scoped — a definition of the model's own
package keeps its bare name, one from another package is stored as
`<package>::<name>` — so only a repeated stored key is a duplicate. Some model
directories still carry checked-in resource files (FMUs, legacy SSV/SSM) as
their body. A fixture may
keep its legacy SSD and resources as the model body and author only the analysis
in SysML; the `SspModel` composition is then a boundary marker, selects the
body with `ssp_meta.source`, and is never exported. The markers themselves are
not authored in the fixture: the build passes the packaged core
(`pycps_sysml.core_definitions()` or
`pyssp_sysml_definitions.core_definitions()`) as one include, so their stored
keys are `PysspCore::<name>` while `Definition.name` stays bare. The fixture
check rejects a local redeclaration (`ADR-019`), and included names are
excluded from export.

**Output:** Two artifact classes:

- a runnable build SSP at
  `artifacts/models/<model_name>/<analysis_name>/<build_name>/` containing
  `SystemStructure.ssd`, `resources/`, and the analysis scenario already packaged
  in the fixture's parameter-application form;
- analysis artifacts at `artifacts/analyses/<model_name>/<analysis_name>/` containing
  the analysis descriptor and, when the analysis applies one, the scenario SSV and
  SSM mapping. An analysis may author only an experiment. Analyses are not SSPs;
  they are build inputs that supply the window and, optionally, the scenario.

**Entry point:** `scripts/build_models.py` discovers and dispatches to each
model's own `build.py` in two phases: every `models/fmu/<model_name>/build.py`
first, then every `models/ssp/<model_name>/build.py`. One model name may appear
in both phases; a duplicate within a phase is an error. The FMU build exports
the `FmuModel` definition; that definition's name is the exported `modelName`
and the guid derives from it. For a SysML-authored FMU the SSP build exports
`System` with the canonical FMU architecture directory as an include; other
SSP fixtures declare their components against a prebuilt FMU body. The
model-level build script is the source of truth for how that particular fixture
is exported and which analyses it generates.
SSP build scripts call `pyssp_workflow.authoring` for SysML derivation, and
then apply the fixture's parameter-application form with `pyssp_standard`;
variation scripts read the dialect through `pycps_sysml`. The FMI build
loads the architecture once through `pyfmi_sysml.load_architecture` and
drives the `pyfmi_interfaces` emitters from that one parse (`ADR-013`,
`DD-011`).

**Invariant:** The build stage does not execute simulations, does not write to
`artifacts/simulation/` or `artifacts/comparisons/`, and does not modify
`artifacts/simulation_registry.json`. Its build SSP is the complete engine
input.

### Stage 2: Simulate

**Purpose:** Run registered analyses against one or more simulation backends and
record raw result trajectories.

**Input:** A runnable build SSP and its analysis descriptor (from Stage 1) plus the
simulation registry at `artifacts/simulation_registry.json`, which maps each
model build to named analyses, backends, compare signals, references, and gate
policy. The analysis descriptor supplies the simulation window (start time, stop
time, step size). The scenario is already packaged in the SSP, so the simulate
stage does not inject one. The setup manifest records no solver tolerance; each
engine applies its own default.

**Output:** Per-backend simulation result files (CSV, and optionally `.mat`
for some backends) under
`artifacts/simulation/<model_name>/<analysis_name>/<backend>/`. Each run also
produces a `simulation.json` run manifest at the same location.

**Entry point:** `scripts/run_simulations.py` reads the registry, expands the
model/analysis/backend matrix, prepares setup manifests, and calls
`workflow.simulate.simulate_backend` per backend. Engine execution is a
`pyssp_simulate` responsibility: the local wrapper builds a `SimulationSpec`
and records the run manifest. This repository owns no engine workaround; the
step mode, SSD validation, and engine options travel as spec fields
(`DD-013`).

**Invariant:** The simulate stage does not rebuild SSPs, does not inject a
scenario, does not mutate build artifacts or model source directories, and does
not run comparisons.

### Stage 3: Compare

**Purpose:** Compare simulation results across different backends and produce
pairwise metrics.

**Input:** Simulation run manifests (from Stage 2) referencing result CSV files,
plus the compare-signal list from the setup manifest. Comparison is always
engine-to-engine — at least two distinct backend runs are required.

**Output:** Per-pairwise-comparison metrics CSV files and comparison manifests
under
`artifacts/comparisons/<model_name>/<analysis_name>/<backend_a>_vs_<backend_b>/`.
Reference comparisons are written under
`artifacts/comparisons/<model_name>/<analysis_name>/references/<backend>_vs_<reference_label>/`.
A batch-level comparison manifest is also written at
`artifacts/comparisons/<model_name>/<analysis_name>/comparisons.json`. Every
engine comparison manifest records an `agreement` verdict (`match`, `mismatch`,
or `invalid`) and its reasons; an `invalid` comparison was not fit to judge.
Reference comparisons record a `gate` verdict (`pass`, `fail`, or `invalid`),
and only that gate judges correctness.

**Entry point:** `scripts/run_comparisons.py` reads the registry, loads the
setup and run manifests, and drives the comparison.
`pyssp_workflow.compare.compare_csvs` composes each pair,
`pyssp_vv.measure` produces the metrics, `pyssp_vv.judge` produces the verdict,
the comparison criteria live in `workflow/criteria.py`, engine agreement maps
them to `match`/`mismatch` in `workflow/agreement.py`, and model-specific
signal invariants live in `workflow/model_policy.py`.

**Invariant:** The compare stage does not re-run simulations, does not rebuild
SSPs, and does not modify model sources or simulation outputs.

---

## 2. Fixture Hierarchy

The repository organizes fixture models into four architectural classes. Each
class represents a different level of compositional complexity and serves a
distinct purpose in the pipeline.

```
  FMU Building Blocks
        |
        v
  Simple Reference SSPs     Deterministic Signal-Propagation Fixtures
        |                              |
        +--------------+---------------+
                       |
                       v
              Composite SSPs
```

### FMU Building Blocks
Reusable signal-processing FMUs (e.g., sources, gains, combiners). These are
the base units of the fixture hierarchy. They live as exported FMUs under
`models/fmu/` and are referenced by SSP fixtures during the build stage.

### Simple Reference SSPs
Single-FMU SSPs that wrap one building block or a self-contained physical model
into a runnable SSP. These are the fastest-running fixtures and serve as
basic behavioral checks.

### Deterministic Signal-Propagation Fixtures
SSPs composed from two or more FMU building blocks wired together to exercise a
specific signal-propagation scenario (fan-out, fan-in, algebraic combination,
delayed detection, etc.). The expected output of these fixtures is
algebraically predictable, making them suitable for tight-tolerance
cross-engine comparison.

### Composite SSPs
Multi-component SSPs that couple several subsystems into a single co-simulation
scenario. These exercise realistic coupling behavior, signal routing across
components, and multi-FMU scheduling.

**Architectural relationship:** FMU building blocks are the leaf dependencies.
Simple reference SSPs and signal-propagation fixtures compose building blocks
into runnable SSPs. Composite SSPs may contain any combination of the above
as internal components.

---

## 3. Key Architectural Boundaries

Each script entry point in `scripts/` has a single clear responsibility.
The following list states what each entry point owns and what it is explicitly
forbidden from doing.

- **`build_models.py`** — owns:
  - Model discovery and dispatch to per-model `build.py` in two phases (FMU,
    then SSP). FMU builds generate FMI artifacts and package the archive; SSP
    builds export `SspModel` SSPs and generate analysis artifacts.
  - Forbidden from running simulations, writing to `artifacts/simulation/` or
    `artifacts/comparisons/`, and modifying the simulation registry.
- **`run_simulations.py`** — owns:
  - Registry expansion, analysis setup, backend dispatch, result recording.
  - Forbidden from rebuilding SSPs, mutating exported model artifacts, and
    running comparisons.
- **`run_comparisons.py`** — owns:
  - Pairwise engine-to-engine comparison, reference comparison, verdict
    recording.
  - Forbidden from re-running simulations, modifying model sources, and
    rebuilding SSPs.
- **`run_campaign.py`** — owns:
  - Submitting build, analysis, simulate, and compare nodes through
    `sequence_extensions`.
  - Forbidden from implementing domain logic and bypassing the stage entry
    points.

These boundaries ensure that each stage can be invoked, debugged, and tested
independently. A build script failure does not corrupt simulation results; a
simulation failure does not block comparison of already-valid runs.

Repository code keeps only what is local to this fixture suite: artifact layout
(`workflow/layout.py`), registry data and schema (`workflow/registry.py`,
`artifacts/simulation_registry.json`), gate policy and tolerances
(`workflow/gate.py`), signal invariants (`workflow/model_policy.py`), reference
CSVs, and the fixture SysML and legacy bodies. Generic build, simulate,
compare, and figure code lives in the installed pyssp packages (`DD-013`).

### Tool boundaries

Evaluation tools follow the same rule. The SysML authoring path invokes an
external `pyssp` executable through `pyssp_workflow.authoring` and exchanges
SysML, SSD, SSV, SSM, and SSP artifacts. The round-trip checker remains an
independent artifact-only adapter over SSD files. Build scripts read the
architecture through `pycps_sysml` or the `pyfmi_sysml` composition layer
and never import `pyssp_sysml` internals.
This keeps the `pyssp` CLI runnable in a separate environment with its own
versions, as long as the exchanged artifacts remain standard-conformant.

The exact boundary contract, artifact classes, and tool-environment rules are
maintained in `INFO-003`.

### SysML library map

Four libraries implement one dialect (`INFO-012`):

```
sysmlpy -> pycps_sysml -> pyssp_sysml -> SSD, SSV, SSM, SSP
                        -> pyfmi_sysml -> pyfmi_interfaces -> FMI 2.0 CS artifacts
pyssp_sysml, pyfmi_interfaces -> pyssp_standard (documents, validation, archive)
```

| Library | Owns | Imports |
|---|---|---|
| `pycps_sysml` | the dialect home: parsing, IR, markers, parameters, variation, constraints | `sysmlpy` only |
| `pyssp_sysml` | SSP implementer: SSD/SSV/SSM/SSP emission, SSD→SysML synthesis | `pycps_sysml`, `pyssp_standard` |
| `pyfmi_sysml` | SysML composition: one-parse loading, reduction, source-taking FMI commands | `pycps_sysml`, `pyfmi_interfaces`, `pyfmi_interop`, `pyssp_sysml_definitions` |
| `pyfmi_interfaces` | FMI 2.0 CS implementer: reduction model, modelDescription, C headers, Modelica connectors, FMI headers, FMU emission | `pyssp_standard` |

Only SSD, SSV, SSM, SSP, and result CSV cross a library border; internal
modules never do (`ADR-006`, `ADR-011`). `pyssp_sysml` and
`pyfmi_interfaces` are siblings: neither imports the other; `pyfmi_sysml` is
the composition layer above the FMI emitter.

No tool may add compatibility behavior to a producer's Python model merely to
satisfy a consumer. Adapt the consumer or the artifact boundary instead. See
`ADR-006`.

---

## 4. Data Flow

The following text diagram shows the path from model source to comparison
artifact:

```
  models/fmu/<model>/architecture/*.sysml   (FMU definitions: ports, component :> FmuModel)
  models/fmu/<model>/src/                   (authored FMU source and provenance)
  models/ssp/<model>/architecture/*.sysml         (SspModel + Analysis definitions)
           |
           |  models/fmu/<model>/build.py  (exports the FmuModel definition)
           |  pyfmi_sysml -> pyfmi_interfaces (headers, modelDescription)
           |  + pyssp_standard.FMU.package (archive) + gcc
           v
  artifacts/build/<model>/                  (generated headers, modelDescription.xml,
                                             compiled binary, packaged .fmu)
           |
           |  models/ssp/<model>/build.py  (exports System, includes the FMU architecture)
           |  pyssp_workflow.authoring + pyssp_workflow.binding / pyssp_standard
           |  (SysML -> model SSP; analysis scenario packaged by binding.bind)
           v
  artifacts/models/<model>/<analysis>/<build>/  (runnable SSP:
                                                 SystemStructure.ssd, resources/,
                                                 packaged scenario)
  artifacts/analyses/<model>/<analysis>/         (SSV, SSM, analysis descriptor)
           |
           |  simulation_registry.json maps model -> analysis -> build -> backends
           v
  artifacts/simulation/<model>/<analysis>/setup.json   (analysis setup manifest)
           |
           |  run_simulations.py runs the built SSP as-is per backend
           v
  artifacts/simulation/<model>/<analysis>/<backend>/
      - config.json
      - result.csv (or result.mat + unpacked CSV)
      - simulation.json (run manifest)
      - simulation.log / stdout.log
           |
           |  run_comparisons.py loads run manifests,
           |  compares backend pairs pairwise
           v
  artifacts/comparisons/<model>/<analysis>/<backend_a>_vs_<backend_b>/
      - comparison.json (pairwise comparison manifest)
      - metrics.csv (per-signal metrics)
           |
           v
  artifacts/comparisons/<model>/<analysis>/comparisons.json (batch summary)
```

The schematic shows the three source layouts rather than every model: prepared
FMUs (`BouncingBall`, `Dahlquist`, `Resource`, `Stair`, `VanDerPol`) carry only
`fmu/`; Modelica source FMUs (the `Modelica.Blocks.*` set plus `DivideGuard`,
`InitGuard`, `LoopGain`) add `build.py` and the `.mo` source; `architecture/`
and `src/` belong to the SysML-authored `GainOffset`, and `architecture/` with
`scenario.txt` to `scenario`.

The flow is strictly left-to-right and top-to-bottom. No stage writes to a
location owned by a previous or subsequent stage.

---

## 5. Runtime Contract

The runtime contract is a chain of four connected artifacts. Each artifact is a
JSON file that records the state, configuration, and provenance of the pipeline
stage that produced it.

### `simulation_registry.json`
Located at `artifacts/simulation_registry.json`. This is the top-level analysis-
and-backend selection matrix. It lists every model with:
- The signals to compare during post-processing (`compare_signals`).
- One or more named cases, each naming its analysis, its `build` name, the
  backends to run, reference baselines, and gate policy.
- An optional case `expected_aborts` list names backends whose abort at
  initialization is recorded as evidence. Every name must appear in that case's
  `backends`; the loader rejects any other name. On a declared backend an abort
  writes `simulation.json` with `status: aborted`, `expected: true`, and the
  first line of the engine error, writes no `result.csv`, and lets the simulate
  command exit 0 after printing the manifest path and an `expected abort:` line.
  An abort on an undeclared backend propagates as before. A declared backend
  that completes is a failure, as is an aborted manifest the case does not
  declare. The guard fixtures (`signal_init_chain_guard`,
  `signal_init_loop_guard`) are the only current users.

The artifact path is `artifacts/models/<model>/<analysis>/<build>` and the analysis
artifacts are at `artifacts/analyses/<model>/<analysis>`.

The registry is the exclusive source of truth for which model/analysis/backend
combinations are active. It is not derived from the SSP directory tree.

### `setup.json`
Written by `run_simulations.py` before dispatching any backend. Located at
`artifacts/simulation/<model>/<analysis>/setup.json`. It records:
- The runnable SSP path, analysis, and build name.
- The analysis artifact directory.
- The simulation window (start time, stop time, interval) from the analysis
  descriptor. The manifest carries no solver tolerance; each engine applies its
  own default.
- The explicit backend list and compare-signal list for this model/analysis.
- The gate policy (`atol`, `rtol`, invariant tolerance) frozen from the registry.
- The root system name and path to `SystemStructure.ssd`.

The setup manifest is the fixed record of *what was configured*. Later stages
read it without re-parsing the analysis descriptor.

### Simulation artifacts
One directory per backend per analysis at
`artifacts/simulation/<model>/<analysis>/<backend>/`. Each directory contains:
- `simulation.json` — the run manifest recording backend name, result path,
  status, runtime, and error information.
- `result.csv` — the raw simulation trajectory.
- `config.json` — backend configuration payload when the backend produces one
  (currently ssp4sim).
- `simulation.log` / `stdout.log` — diagnostic output when the backend
  produces it.

### Comparison artifacts
Written by `run_comparisons.py`. Pairwise directories at
`artifacts/comparisons/<model>/<analysis>/<backend_a>_vs_<backend_b>/` containing:
- `comparison.json` — the pairwise comparison manifest.
- `metrics.csv` — per-signal comparison metrics.

A batch summary is written at
`artifacts/comparisons/<model>/<analysis>/comparisons.json`. Reference comparisons
live under `artifacts/comparisons/<model>/<analysis>/references/` and use the same
manifest and metrics shape.

### Connection chain

```
  simulation_registry.json
       |
       |  (expands into individual model/analysis/backend specs)
       v
  artifacts/simulation/<model>/<analysis>/setup.json
       |
       |  (consumed by backend adapters to produce runs)
       v
  artifacts/simulation/<model>/<analysis>/<backend>/simulation.json
       |
       |  (loaded by comparison entry point)
       v
  artifacts/comparisons/<model>/<analysis>/comparisons.json
```

---

## 6. Boundary Rules

The following architectural violations are not allowed:

1. **Build scripts must not run simulations.** The build stage produces
   exported model SSPs and analysis data only. Any simulation logic in a model's
   `build.py` breaks the pipeline's independent-invocability invariant.

2. **Simulation scripts must not modify model sources.** `run_simulations.py`
   and backend adapters read from built SSP roots but must never write to
   `models/` or `artifacts/models/`.

3. **Comparison scripts must not re-run simulations.** `run_comparisons.py`
   compares existing results only. It must not invoke backend simulation
   adapters directly or indirectly.

4. **The analysis descriptor is the experiment contract.** The window and step
   come from `analysis.json` and are frozen into `setup.json`; the gate
   tolerances come from the registry. No pipeline stage parses LS-REF, and the
   build writes no `experiments.xml`.

5. **Simulation artifacts must not be stored in model directories.** Results,
   configs, logs, and manifests live under `artifacts/simulation/` and
   `artifacts/comparisons/`, never under `models/` or `artifacts/models/`.

6. **Backend-specific logic must not leak into model build scripts.**
   A model's `build.py` builds an SSP. It does not configure, invoke, or
   reference any simulation backend. Backend selection and configuration belong
   to the simulation stage (`run_simulations.py` and the adapter modules).

7. **The simulation registry is the single source of truth for analysis/backend
   selection.** No pipeline stage derives the run matrix from directory
   scanning or any other source.

8. **Library borders exchange standard artifacts first.** The SysML authoring
   path invokes the `pyssp` CLI through `pyssp_workflow.authoring` and exchanges
   SysML/SSP artifacts. Build scripts import the public dialect and
   composition surfaces (`pycps_sysml`, `pyfmi_sysml`), never
   `pyssp_sysml` internals. When a Python object must cross, it belongs to the
   producer's public API; internal model objects and compatibility shims do
   not. See `ADR-006`, `ADR-007`, `ADR-011`, and `ADR-015`.

9. **Analyses must not be exported as SSPs.** Only `part def ... :> SspModel`
   definitions are exportable. A `part def ... :> Analysis` produces scenario
   SSV/SSM and experiment data, and is packaged into a build SSP. See
   `ADR-009` and `ADR-013`.

10. **Parameter form is applied where it is known.** Default packaging is a
    root external SSV/SSM binding. A fixture that exercises another form passes
    the matching `pyssp_workflow.binding.bind` options, which mutate through
    `pyssp_standard`. The simulate stage does not inject or
    reshape parameters. See `PD-007` and `ADR-013`.

---

## Document Purpose

This architecture document satisfies the Build → Simulate → Compare pipeline
commitment stated in `INFO-001` by defining the stable
boundaries, interface contracts, and forbidden shortcuts that preserve that
pipeline across changes. Future technical decisions (ADRs) and implementation
work should reference this document as the source of architectural constraints.