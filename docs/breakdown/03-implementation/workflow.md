---
id: INFO-008
type: info
title: Build, analysis, and runtime workflow
summary: Build produces the analysis and model SSP; an explicit packaging step applies the scenario. Simulation runs the built SSP as-is.
date: 2026-12-22
status: current
---

# Build, analysis, and runtime workflow

- **Authoring**: `pyssp_workflow.authoring.derive_ssp_from_sysml` and
  `derive_analysis_from_sysml` invoke the `pyssp` CLI; no `pyssp_sysml` import.
- **Layout**: a runnable SSP lives at
  `artifacts/models/<model>/<analysis>/<build>/`; analysis artifacts at
  `artifacts/analyses/<model>/<analysis>/`; generated headers, compiled
  binaries, and packaged FMU outputs at `artifacts/build/<model>/`.
  - A SysML-authored FMU keeps its complete definition under
    `models/fmu/<model>/architecture/`, declared directly as
    `part def <name> :> FmuModel`; the system fixture owns `System`/`Analysis`
    under `models/ssp/<model>/architecture/` (`System.sysml` only for
    `GainOffset`, which passes that FMU architecture directory as an include).
  - The FMU *definition* (`modelDescription.xml` and C headers) is a build
    output under `artifacts/build/<model>/`, and the committed `.fmu` archive
    carries it for consumers (`DD-019`).
- **Model build**: FMU source fixtures run an FMU build before the SSP build.
  - `models/fmu/<model>/build.py` loads the architecture once through the
    `pyfmi_sysml` composition layer (`load_architecture`, then the
    source-taking wrappers onto `pyfmi_interfaces`), exports the `FmuModel`
    definition (definition name is the exported `modelName`), compiles the
    binary, and packages the archive through `pyssp_standard.FMU.package`.
  - `models/ssp/GainOffset/build.py` passes the FMU architecture directory to
    `build_fixture(includes=...)`; the other SSP build scripts are thin
    runners over a prebuilt body.
  - `pyssp_workflow.authoring.build_fixture` derives one model SSP per
    analysis from the system architecture (`System`) and returns their
    records; `report_builds` prints them.
  - Simple non-variation SSP fixtures instead build through
    `scripts/graph_fixture.py`: each fixture entry point creates a registry with
    `pyssp_workflow.authoring.create_builder_registry()` and passes it to the
    helper, which delegates the SSP step to `pycps_build` without builder
    discovery. With core definitions enabled, one
    `pyfmi_sysml.load_architecture` call merges caller includes with eagerly
    deduplicated standard vocabularies; disabling them selects one direct
    `pycps_sysml.load` with caller includes only. The graph and `SspBuilder`
    consume that same `BuildContext.architecture` without reloading. After a
    successful build, the single SSP receipt feeds
    `pyssp_workflow.authoring.unpack_ssp_archive`, which resets the model output,
    recursively unpacks the temporary SSP and its FMUs, and strips
    model-exchange metadata before the temporary archive is removed. The helper
    keeps direct post-build binding outside itself and returns the same
    build-record shape (`DD-025`). Producer parts in the model root are ordinary
    graph nodes; included roots remain structural (`DD-029`).
  - `build_legacy_fixture` copies a checked-in SSP body instead.
  - Neither packages the scenario; binding does (`DD-011`).
- **Pinned fixture toolchain**: the `GainOffset` FMU build is reproducible with
  `gcc (Ubuntu 13.4.0-6ubuntu1~22~ppa2) 13.4.0`, `pyfmi_interfaces 0.5.1`,
  `pyfmi_sysml 0.2.0`, `pycps_sysml 0.3.0`, and
  `pyssp_standard 0.9.4.dev0`; the fixture note pins the resulting hashes.
- **Analysis build**: `pyssp generate analysis` writes the scenario SSV, the
  SSM, and `analysis.json` under `artifacts/analyses/<model>/<analysis>/`; a
  model may build several analyses.
- **Analysis descriptor**: `analysis.json` records model, composition, sut
  name, target SSD, the authored `Analysis` description, the experiment window
  (start, stop, step), and scenario paths. It carries no tolerance.
- **Scenario packaging**: a separate explicit step after `build_fixture`; the
  fixture passes the returned `fixture.BuiltFixture` and the scenario SSV to
  `pyssp_workflow.binding.bind(build, ssv, *, mode=..., ssm=..., mapping=...,
  components=...)`.
  - `mode` is `external` (default) or `inline`; `mapping` is `attach` (default)
    or `flatten`; `ssm` is optional; `components` is valid only for inline
    flatten and writes per-component sets.
  - `set_name` overrides the SSV's name.
  - `bind` mutates through `pyssp_standard`, returns a `BindingResult`, and
    never rewrites the scenario SSV or SSM.
- **Tolerance**: the analysis descriptor carries no solver tolerance.
  Composition names one only where an engine requires it: ssp4sim rejects a
  request without `simulation.tolerance`, so `scripts/workflow/simulate.py`
  supplies `BACKEND_REQUIRED_TOLERANCE` and the value is recorded in
  `simulation.json`. OMSimulator and FMPy apply their own defaults. Gate
  tolerances are not part of the experiment.
- **Runtime**: `run_simulations.py` runs the built SSP as-is. No scenario
  injection.
  - `pyssp_simulate.simulate` executes it with the backend named by the
    registry — there is no automatic engine fallback; the library default
    `omsimulator` is used only when no backend is named.
  - The spec carries `fixed_step=False`, `validate_ssd=False`, and the
    `omsimulator_options` tuple.
- **Canonicalization**: strip all runtime container names from result signals;
  `fmu.h` canonicalizes to `h`.
- **Result layout**: every engine writes the same CSV shape through one
  writer; `time` comes first, then signal names sorted, so a column present in
  two engines' results has the same name and the same relative position.
  Column sets may differ (for example OMSimulator parameter columns).
- **Comparison**: `pyssp_workflow.compare.compare_csvs` composes one pair and
  writes `metrics.csv`; `pyssp_vv.measure` aligns and measures;
  `pyssp_vv.evidence` owns the metric-row and summary schema;
  `pyssp_vv.judge` produces `pass`, `fail`, or `invalid`.
- **Gate policy**: tolerances, `SHIFT_TOLERANCE_SAMPLES`, and the verdict
  mapping live in `workflow/criteria.py`; engine agreement maps the outcome to
  `match`/`mismatch` in `workflow/agreement.py`.
- **Figures**: `pyssp_vv.measure.build_figure_spec` describes a figure;
  `render_figure` draws it and imports matplotlib inside the function.
- **Local code**: artifact layout, registry, comparison criteria, agreement, model policy, reference
  CSVs, and fixture bodies stay in this repository. Generic engine, packaging,
  comparison, figure, and authoring code lives in the pyssp packages, installed
  from the tagged GitHub release wheel URLs in `requirements.txt` by default
  and from those URLs plus editable checkouts for development (`DD-013`,
  `INFO-011`).
- **Model policy**: signal invariants live in `workflow/model_policy.py`;
  registry data carries tolerances and reference applicability.
- **Experiment packaging**: the build writes no `experiments.xml`; the
  analysis descriptor is the only experiment source.
- **Campaign**: one build node per model is submitted once and reused by all
  cases of that model; one prepare node per case runs
  `run_simulations.py --prepare-only` and writes `setup.json`; per-backend
  simulation nodes run without rewriting it, then compare through
  `sequence_extensions` nodes.
- **Status snapshot**: `scripts/model_status.py` reports build, per-backend
  simulation, agreement, and reference-gate state from the registry and artifact
  manifests; it is stdlib-only and writes nothing.
- **Registry**: a case names its `analysis` and `build`; the registry resolves
  `artifacts/models/<model>/<analysis>/<build>/`.
- **Capability ownership**: `pyssp_workflow` composes `pyssp_standard`,
  `pyssp_simulate`, `pyssp_vv`, and `pyssp_sysml`; the FMI fixture
  additionally depends on the `pyfmi_sysml` composition layer and the
  `pyfmi_interfaces` emitters.

## Owns
- Concrete build, analysis, and runtime mechanism.

## Excludes
- Product promise: `CP-001`.
- Stage boundary: `INFO-002`.
- Verification: `EVAL-001`.
