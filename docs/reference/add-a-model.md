# Add a model

A model is one `models/ssp/<name>/` fixture plus one entry in
[`artifacts/simulation_registry.json`](../../artifacts/simulation_registry.json).
The catalog lists it, the build discovers its `build.py`, simulation selects it
by registry name, and comparison judges its trajectories. This route walks that
path in order. Build-only fixtures can stop before registration.

## 1. Create the fixture directory

Create `models/ssp/<name>/` with the same shape as a sibling fixture:

- `architecture/` for a SysML-authored composition (`<fixture>.sysml` or the
  `01`-`05` section split), or `ssp/` for a checked-in SSP body.
- `build.py` following a sibling. The common form calls
  `pyssp_workflow.authoring.build_fixture(model_dir=..., repo_root=...,
  analyses=(...))` and returns `report_builds(builds)`; see
  [`models/ssp/BouncingBall/build.py`](../../models/ssp/BouncingBall/build.py).
  A scenario fixture binds after the build, as
  [`models/ssp/signal_step_gain/build.py`](../../models/ssp/signal_step_gain/build.py)
  does.
- `FIXTURE.md` written from
  [`FIXTURE-template.md`](../breakdown/03-implementation/FIXTURE-template.md):
  origin, overview, architecture source, analyses, strategy role, expected
  behavior, and the failures it catches.
- `references/*.csv` only when the case registers a baseline.

The directory name is the model name used by the build, registry, and catalog.
Each name in `analyses=(...)` is an analysis directory under
`artifacts/analyses/<model>/<analysis>/`; add a matching registry case for each
one you want simulated.

## 2. Register the model

Add one model object under `models` in
`artifacts/simulation_registry.json`. The schema and artifact contract are in
[`architecture.md` § simulation_registry.json](../breakdown/02-architecture/architecture.md#simulation_registryjson);
the loader is [`scripts/workflow/registry.py`](../../scripts/workflow/registry.py).

```json
{
  "name": "<name>",
  "compare_signals": ["<signal>"],
  "cases": [
    {
      "name": "baseline",
      "analysis": "baseline",
      "backends": ["ssp4sim", "omsimulator"],
      "reference_csvs": [
        {
          "label": "reference-cs",
          "path": "models/ssp/<name>/references/<name>-cs.csv"
        }
      ]
    }
  ],
  "build": "model"
}
```

- `compare_signals` is the non-empty list of result columns to compare, using
  canonical signal names with runtime container names stripped.
- `cases` lists each named case. `backends` must be non-empty and is lowercased
  at load; the names must match the adapters (`ssp4sim`, `omsimulator`, `fmpy`).
- `analysis` selects the built analysis; `build` defaults to `model`. Together
  they resolve `artifacts/models/<model>/<analysis>/<build>/`.
- `reference_csvs` paths are relative to the repository root. `gate` defaults
  to `true`; set it to `false` for a diagnostic baseline that must not affect
  the gate.
- An optional case `criteria` object overrides the default `atol`, `rtol`, and
  `max_invariant_abs_error` policy. The same criteria apply to engine agreement
  and to a reference gate.

The registry is the exclusive source of truth for active model/analysis/backend
combinations; it is not derived from the SSP directory tree.

### Declaring an expected abort

A case declares an expected abort only when the fixture is authored to make
initialization fail on that engine and the abort is the evidence the fixture
pins; the guard fixtures are the working examples. Add the backend name to the
case's `expected_aborts`; the schema, subset validation, and failure rule are in
[`architecture.md` § simulation_registry.json](../breakdown/02-architecture/architecture.md#simulation_registryjson).
The declaration is not a way to silence a failure: it covers an abort at
initialization on the named backend only, and every other outcome remains a
failure to diagnose.

Verify the abort is real before declaring it: the run must print the manifest
path and an `expected abort:` line, write
`artifacts/simulation/<model>/<analysis>/<backend>/simulation.json` with
`status: aborted`, `expected: true`, and the engine's first error line, and
produce no `result.csv`. Read that error against the fixture's documented
behavior; a declaration does not create or explain the abort.

## 3. Update the catalog and status

Add the model to [`models/README.md`](../../models/README.md) under its fixture
class with purpose, backends, fixture tier, and a link to its `FIXTURE.md`. Add an
FMU building-block row there too when the model introduces one.

Regenerate the observed snapshot:

```bash
python3 scripts/model_status.py --markdown > models/STATUS.md
```

[`models/STATUS.md`](../../models/STATUS.md) is generated; do not hand-edit it.
Before the first build it reports the new cases as `missing`.

## 4. Build, simulate, and compare

Run from the repository root:

```bash
python3 scripts/build_models.py run <name>
python3 scripts/run_simulations.py --model <name>
python3 scripts/run_comparisons.py --model <name>
python3 scripts/model_status.py --model <name>
```

`build_models.py` discovers any `models/ssp/*/build.py`; `run` accepts one or
more model names, and `run-all` builds every model. Simulation and comparison
read the registry, so the name must be registered. Add `--case <case>` to
narrow either command and `--backend <backend>` to narrow both; repeat either
flag to select more than one. `run_comparisons.py --fail-on-gate` exits nonzero
when a reference gate is `fail` or `invalid`; `--fail-on-disagreement` exits
nonzero when an engine pair is `mismatch` or `invalid`.

Build output lands in `artifacts/models/<model>/`, simulation in
`artifacts/simulation/<model>/`, and comparisons in
`artifacts/comparisons/<model>/`. Simulation runs the built SSP as-is; rebuild
only after authored SysML, C, or SSP sources change. Regenerate
`models/STATUS.md` again after the run so it records the new evidence. Read the
verdicts against the fixture's `FIXTURE.md` and
[`results-interpretation.md`](../breakdown/05-operation/results-interpretation.md).
