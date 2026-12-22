# pyfmi_csv_source_sink

## Origin

Assembled locally from `input/signals.csv`, a generated `CsvSource` FMU, and
the shared `models/fmu/Modelica.Blocks.Math.Gain` fixture. The `CsvSource` FMU
is built by the `pyfmi_csv` graph builder during the fixture build and is not
checked in under `models/`.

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
- `CsvSource :> CsvComponent`; the shared `PyfmiProducers` definition
  specializes `FmuModel` and owns `CsvSourceParameters` plus the `parameters`
  port. Specialization selects the producer; inherited `FmuModel` supplies
  `fmu_meta`. `CsvSourceFmu.source` names the explicit build location
  `artifacts/build/pyfmi_csv_source_sink/CsvSource.fmu`, so the export packages
  the generated FMU as `resources/CsvSource.fmu`. The `sink` component's
  `GainFmu.source` is filled at export, so its SSD entry names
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

- `build.py` runs `scripts/graph_fixture.py`, which generates `CsvSource.fmu`
  from `input/signals.csv` at the explicit `CsvSourceFmu.source` location,
  exports the SSP through `pycps_build`, then unpacks and strips it; the
  export packages the source FMU (no post-build attach step).
- This pilot build route expects the cross-repo workspace dependencies used by
  the fixture (`pycps_build`, `pyfmi_sysml`, `pyssp_sysml`) to be installed
  editable; the release-only `requirements.txt` does not yet provide them.
- The graph route packages `ScenarioSet` as
  `resources/parameter_sets/ScenarioSet.ssv` with an inline parameter mapping.
  The build adds no parameter set.
- No `experiments.xml` is packaged; the analysis descriptor supplies the window
  source.
- Exported model: `artifacts/models/pyfmi_csv_source_sink/baseline/model/`
- Analysis artifacts: `artifacts/analyses/pyfmi_csv_source_sink/baseline/`
- Build: `python3 scripts/build_models.py run pyfmi_csv_source_sink`
