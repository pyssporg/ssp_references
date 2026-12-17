# pyfmi_csv_source_sink

## Origin

Assembled locally from `input/signals.csv`, a generated `CsvSource` FMU, and
the shared `models/fmu/Modelica.Blocks.Math.Gain` fixture. The `CsvSource` FMU
is built by `pyfmi_csv` during the fixture build and is not checked in under
`models/`.

## Overview

`pyfmi_csv_source_sink` is a minimal SSP assembled from a `pyfmi_csv` source
FMU and a shared Modelica block sink FMU. Parameter form: external SSV with an
inline mapping.

## Architecture Source

- `architecture/pyfmi_csv_source_sink.sysml`
- Exportable composition: `System :> SspModel`
- Analysis composition: `baseline :> Analysis`
- No legacy SSD, SSV, SSM, or `experiments.xml` is checked into the model
  directory.
- `CsvSourceFmu` deliberately has no `fmu_meta.source`: the SysML leaves the
  inherited `source` slot unfilled, so the export emits the `source` component
  with an empty `source` instead of a path. After export the build attaches the
  generated FMU there as `resources/CsvSource.fmu`. The `sink` component's
  `GainFmu.source` is filled at export, so its SSD entry already names
  `resources/Gain.fmu`.

## Analyses

- `baseline :> Analysis`
- Experiment: `startTime=0.0`, `stopTime=1.0`, `stepSize=0.001`
- `System` owns `ScenarioSet`; `ScenarioSet.k = 1.0` maps to `sink.k`.
- The analysis is experiment-only; it applies no scenario set.
- Tolerance is not part of the experiment; it comes from the composed FMUs.
- Artifacts: `artifacts/analyses/pyfmi_csv_source_sink/baseline/`
- Analyses are never exported as SSPs.

## Backends

This fixture is registered for simulation with the following backends:

- ssp4sim

OMSimulator is not registered for this fixture: on 3.0.0.post254 it fails at
initialization with `source/error: unsupported or unavailable real value
reference` (DD-014). ssp4sim runs it.

## Strategy Role

- Exercise packaging a CSV-backed source FMU into an SSP.
- Provide a small source-to-sink wiring fixture for regression coverage.

## Structure

- `source.y -> sink.u`

## Intent

- Exercise packaging a CSV-backed source FMU into an SSP.
- Provide a small source-to-sink wiring fixture.
- Keep the source CSV in the model directory instead of generating it in code.

## Simulation Notes

The sink is `Modelica.Blocks.Math.Gain` configured with `sink.k = 1.0`. Its
output is intentionally not mapped to a system connector in this fixture.

The source signal is defined by `input/signals.csv` in the model directory.
The analysis descriptor supplies the simulation window; the runtime runs the built
SSP as-is.

## Packaging Notes

- `build.py` exports the structure (the `source` component has an empty SSD
  `source`), generates `CsvSource.fmu` from `input/signals.csv`, attaches it
  to the `source` component with `SSP.attach_fmu`, then reopens the packaged
  SSP and asserts that the resource exists and that the component's `source`
  points at it.
- `generate ssp` packages `ScenarioSet` as
  `resources/parameter_sets/ScenarioSet.ssv` with an inline parameter mapping.
  The build adds no parameter set.
- `SSP.attach_fmu` checks the SSD connectors and implementation against the FMU.
- The attached FMU stays a `resources/CsvSource.fmu` archive rather than being
  unpacked into `resources/CsvSource/` like the prebuilt FMUs. Engines accept
  it, but the artifact shape is inconsistent; revisit if attached FMUs need the
  same extraction and model-exchange stripping as exported ones.
- No `experiments.xml` is packaged; the analysis descriptor supplies the window
  source.
- Exported model: `artifacts/models/pyfmi_csv_source_sink/baseline/model/`
- Analysis artifacts: `artifacts/analyses/pyfmi_csv_source_sink/baseline/`
- Build: `python3 scripts/build_models.py run pyfmi_csv_source_sink`
