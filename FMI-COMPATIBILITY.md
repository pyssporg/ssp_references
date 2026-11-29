# FMI compatibility

Compatibility information for the pyssporg tooling, provided by pyssporg.
It is not provided or endorsed by the Modelica Association or the FMI Project.

Our FMI support is limited to **FMI 2**. We do not target FMI 3 or Scheduled
Execution. Imported FMUs are consumed as Co-Simulation; export is Co-Simulation
only. Target platform: Linux `x86_64`.

Two directions are documented:

1. **Import** — FMUs from other exporters that we have imported and simulated,
   and the engines that ran them.
2. **Export** — FMUs produced by pyssporg that another tool has loaded and
   simulated, and which tool did it.

Evidence rule: "recorded run" means a completed simulation manifest under
`artifacts/simulation/` reported as `ok` in [`models/STATUS.md`](models/STATUS.md).
A fixture that exists but has never been run is marked *none recorded*. Runtime
versions of the engines are not pinned or recorded yet; the exporter versions
below come from each FMU's `modelDescription.xml`.

## Importing FMUs

| Exporter | FMUs used | Exercised by | Recorded engine runs |
|---|---|---|---|
| [Reference FMUs](https://github.com/modelica/Reference-FMUs) v0.0.36 | BouncingBall, Dahlquist, Resource, Stair, VanDerPol | `models/fmu/` and the matching SSP fixtures | ssp4sim, OMSimulator; FMPy for Dahlquist and VanDerPol |
| OpenModelica 1.26.1 | `Modelica.Blocks.Sources.Sine`/`Step`, `Modelica.Blocks.Math.Add`/`Gain`/`Product`, DivideGuard, InitGuard, LoopGain | `signal_*` fixtures | ssp4sim, OMSimulator |
| Dymola 2024x Refresh 1 Beta 1 | dcmotor: `edrive_mass`, `emachine_model`, `stimuli_model` | `dcmotor` | ssp4sim, OMSimulator |
| Dymola 2025x | ravs_v2: `ecs_hw`, `adaption`, `atmos`, `consumer`, `fuel` | `ravs_v2` | OMSimulator |
| Simulink 8.11 (R2016b) with FMI Kit 2.7 | ravs_v2: `ecs_sw` | `ravs_v2` | OMSimulator |
| Hopsan 2.23.0.20250820.1508 | ravs_v2: `interface_model` | `ravs_v2` | OMSimulator |
| Parker Hannifin, Mobile Hydraulic Systems Division Europe | ravs_v2: `valve_model` | `ravs_v2` | OMSimulator |
| Dymola 2020, Simulink 8.11 with FMI Kit 2.7, pyfmi-csv | ravs_v1: six FMUs (`0001_ECS_HW` … `BC`) | `ravs_v1` | none recorded (registered for ssp4sim and OMSimulator) |

## Exporting FMUs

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

The per-case engine matrix is in [`models/STATUS.md`](models/STATUS.md); the
fixture contracts are in each `models/ssp/<model>/FIXTURE.md`. The exported-FMU
evidence lives in the test suites of the pyssporg repositories named above, not
in this repository.
