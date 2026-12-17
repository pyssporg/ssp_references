# FMI compatibility

Compatibility information for the pyssporg tooling, provided by pyssporg.
It is not provided or endorsed by the Modelica Association or the FMI Project.

Our FMI support is limited to **FMI 2**. We do not target FMI 3 or Scheduled
Execution. Imported FMUs are consumed as Co-Simulation; export is Co-Simulation
only. Target platform: Linux `x86_64`.

Compatibility is reported at **engine** level, not per vendor model. The corpus
is input, not a certification: it bundles FMI 2 FMUs from several exporters, and
what we stand behind is whether our tooling builds, simulates, and compares that
corpus on a given engine.

## Engine compatibility

<!-- BEGIN GENERATED ENGINE COMPATIBILITY
     (regenerate: python3 scripts/model_status.py --compatibility) -->

| Engine | Models | Cases | Ok | Missing | Abort | Ref ok | Ref fail | Ref N/E |
|---|---|---|---|---|---|---|---|---|
| ssp4sim | 33 | 45 | 45 | 0 | 0 | 4 | 0 | 3 |
| omsimulator | 32 | 44 | 43 | 0 | 1 | 3 | 1 | 3 |
| fmpy | 5 | 7 | 7 | 0 | 0 | 2 | 0 | 2 |

Engine-to-engine agreement, only where a comparison was recorded
(reference ~ candidate; match/mismatch is equality, not correctness):

| Pair | Match | Mismatch | Invalid |
|---|---|---|---|
| ssp4sim ~ omsimulator | 33 | 10 | 0 |
| ssp4sim ~ fmpy | 7 | 0 | 0 |
| omsimulator ~ fmpy | 7 | 0 | 0 |

<!-- END GENERATED ENGINE COMPATIBILITY -->

`Ok` counts simulations with a completed manifest; `Abort` counts a declared
expected abort recorded as evidence; `Missing` counts registered cases with no
artifact yet, and is zero here — every cell is executed, a declared abort, or
not registered. In the per-model table, `-` means the engine is not registered
for that case. `Ref ok` and `Ref fail` count comparisons against the fixture's
reference baselines; `Ref N/E` counts diagnostic baselines that are recorded but
not gated. A run being `ok` does not mean two engines agree — the second table
counts that.

A pair `Mismatch` means a judged signal or invariant missed its criterion: the
engines do not agree. It is an equality result, not a correctness claim. An
`Invalid` pair means the comparison criteria could not judge it — for example a
degenerate reference range leaves no variation to measure. `Invalid` is not a
`mismatch`. `Ref ok`/`Ref fail` are the trusted-reference gates; only those
judge correctness. The latest runs behind this snapshot used pyssp4sim 0.4.1 and
OMSimulator 3.0.0.post254; the run manifests do not record engine versions, so a
cell cannot be traced to an engine build from the artifact alone.

Per-model detail, including every verdict and the responsible fixture, is in
[`models/STATUS.md`](models/STATUS.md).

## Importing FMUs

The corpus contains FMI 2 FMUs from exporters we do not maintain — the
[Reference FMUs](https://github.com/modelica/Reference-FMUs), OpenModelica,
Dymola, Simulink with FMI Kit, Hopsan, and Parker Hannifin — alongside FMUs we
generate ourselves. Each fixture records where its FMUs came from in
`models/ssp/<model>/FIXTURE.md`; the engine table above is the aggregate record
of how far that input was exercised. We claim no support for a vendor's FMU
beyond the fixture that includes it.

## Exporting FMUs

These are our own outputs, so the importing tool is named explicitly.

| Producer | Example FMU | Imported and simulated by | Evidence |
|---|---|---|---|
| `pyfmi_sysml` with `pyfmi_interfaces` | GainOffset | OMSimulator | `GainOffset` fixture, recorded run |
| `pyfmi_scenario` | scenario | ssp4sim; FMPy | `scenario` fixture, recorded run; FMPy end-to-end test in the `pyfmi_scenario` repository |
| `pyfmi_csv` | CsvSource | ssp4sim; FMPy | `pyfmi_csv_source_sink` fixture, recorded run; FMPy load-and-simulate test in the `pyfmi_csv` repository, with an explicit input path (the packaged-`csv_path` default is a known FMPy-side xfail) |
| `pyfmi_sysml` | Scale | FMPy; OpenModelica | FMPy load-and-step test and OpenModelica package load in the `pyfmi_sysml` repository |
| `pyfmi_me_to_cs` | Co-Simulation package built from ModelExchange FMUs | FMPy | End-to-end test against an OpenModelica Co-Simulation reference in the `pyfmi_me_to_cs` repository |
| `pyfmi_rpr` | frame FMU | FMPy | FMPy instantiation and step test in the `pyfmi_rpr` repository |
| `pyssp_sysml` (SSP assembly) | packaged SSP | none recorded | Archive and metadata tests only |

## Validation tooling

- `pyssp_standard` validates the FMI 2 model description during the build; it is
  enabled for `GainOffset`.
- The FMI validation tools listed at <https://fmi-standard.org/validation/> are
  not yet used on exported FMUs. Running at least one checker on every released
  FMU is a known gap.

## Not covered

- FMI 3 and Scheduled Execution, in either direction.
- Model Exchange export. Model Exchange FMUs are imported and consumed as
  Co-Simulation.
- Windows and macOS.
- Commercial importers (Dymola, SimulationX, …) loading pyssporg FMUs: no such
  run is recorded.
- Version-pinned engine runs: the engine versions behind each recorded manifest
  are not captured yet.

## Reproduce

From the repository root:

```bash
python3 scripts/build_models.py run-all
python3 scripts/run_simulations.py
python3 scripts/run_comparisons.py
python3 scripts/model_status.py
```

One model and one engine:

```bash
python3 scripts/build_models.py run GainOffset
python3 scripts/run_simulations.py --model GainOffset --backend omsimulator
python3 scripts/run_comparisons.py --model GainOffset
```

Refresh the engine table after a run:

```bash
python3 scripts/model_status.py --compatibility
```

The per-case engine matrix is in [`models/STATUS.md`](models/STATUS.md); the
fixture contracts are in each `models/ssp/<model>/FIXTURE.md`. The exported-FMU
evidence lives in the test suites of the pyssporg repositories named above, not
in this repository.
