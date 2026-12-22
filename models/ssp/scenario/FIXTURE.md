# scenario

## Origin

Migrated from the checked-in SSP fixture that wrapped a prebuilt `scenario`
FMU. The checked-in body and its verify-only wrapper are gone; the SSP
packages the producer output generated from
`architecture/scenario.txt`.

## Overview

`scenario` is a small single-FMU SSP that generates source data from a
structured scenario definition. The FMU exposes five real outputs and one
string parameter, `scenario_input`, whose value contains newline-separated
records.

## Architecture Source

- `architecture/scenario.sysml` declares the complete fixture architecture:
  the fixture-specific interface (`RealSignal`, `ScenarioFmu`, and
  `part def Scenario :> ScenarioComponent`), the exportable composition
  (`System :> SspModel`), the `baseline :> Analysis`, and the model-owned
  `ScenarioSet`. The shared `ScenarioComponent` in
  `pycps_sysml_definitions/producers.sysml` specializes `FmuModel` and owns the
  `ScenarioParameters` port type and `parameters` port. The build loads the
  single architecture root, builds the generated
  `artifacts/build/scenario/scenario.fmu` through the graph route, and packages
  it in the SSP; it does not copy or link a checked-in FMU body.
- Parameter interface: shared `ScenarioParameters :> ParameterInterface` with
  `scenario_input : String`.
- Model-owned parameter set: `ScenarioSet :> ParameterSet` is applied inside
  `System`. The analysis is experiment-only.
- No checked-in SSD, SSV, or SSM remains; the build generates them.
- `ScenarioSet` keeps the legacy SSV members `Alt_start`, `Mach_start`,
  `heat_load_start`, `Wgt_On_Whl_start`, and `Aircraft_state_start` so the
  generated parameter set matches the previous artifact. Only
  `scenario_input` is bound; the other members have no target in this SSP and
  are ignored.

## Analyses

- `baseline :> Analysis`
- Scenario set: none; the model-owned `ScenarioSet` is already applied.
- Experiment: `startTime=0.0`, `stopTime=10.0`, `stepSize=0.001`
- Tolerance is not part of the experiment; it comes from the FMU model
  description.
- Artifacts: `artifacts/analyses/scenario/baseline/`
- Analyses are never exported as SSPs.

## Structure

- Single component `scenario : Scenario` with outputs `Alt`, `Mach`,
  `heat_load`, `Wgt_On_Whl`, and `Aircraft_state`.
- No connections; the component is the whole SSP.

## Backends

This fixture is registered for simulation with the following backends:

- ssp4sim
- omsimulator

OMSimulator 3.0.0.post254 applies the SSV String parameter and runs the case.

## Strategy Role

- Test SSV, SSM, and parameter setting in an SSP context.
- Provides a minimal scenario for validating external-parameter handling.
- Exercises a String parameter whose value contains embedded newlines.

## Intent

- Validate that an engine applies an external SSV/SSM root binding to a string
  parameter containing structured, multi-line data.

## Expected Behavior

- `scenario_input` is applied from the analysis SSV.
- `Alt` and `Mach` ramp from their start values; `heat_load`,
  `Wgt_On_Whl`, and `Aircraft_state` follow the scenario definition.
- The previous build produced 10 001 samples over `0.0..10.0`; the migrated
  build reproduces that result exactly.

## Main Failures This Catches

- SSV and SSM parsing problems.
- Missing or malformed string parameter values.
- Engines that do not apply an external root parameter binding.
- Loss of the scenario definition's newline structure.

## Simulation Notes

- Registered for `ssp4sim` only.
- The runtime runs the built SSP as-is; it does not inject a scenario.

## Packaging Notes

- Exported model: `artifacts/models/scenario/baseline/model/`
- Analysis artifacts: `artifacts/analyses/scenario/baseline/`
- FMU source: `architecture/scenario.txt`, packaged into
  `artifacts/build/scenario/scenario.fmu` by
  `pyfmi_sysml.ScenarioBuilder`; no checked-in FMU body remains.
- Parameter form: one model-owned SSV
  (`resources/parameter_sets/ScenarioSet.ssv`) with an inline
  `ssd:ParameterMapping`, applied as a single root `ParameterBinding`.
- The inline mapping keeps only
  `scenario_input -> scenario.scenario_input`. The previous SSM also mapped
  `Mach_start` and `Alt_start` to `ECS_HW.fd.*` and `Consumer.fd.*`; those
  components do not exist in this SSP, so the entries were inert and are not
  reproduced. Multi-target mapping coverage lives in
  `signal_nested_external_bindings`.
- The build packages no analysis scenario; the model SSP already carries it.
- The build fixes a duplicate root binding that the old `build.py` produced.
- The committed baseline embeds the producer-generated FMU. The FMI interface
  and the trajectory check are the contract; the `.so` bytes are
  toolchain-dependent and are not a cross-toolchain identity check.
- Build: `python3 scripts/build_models.py run scenario`

## Typical Use

- Validating engine behavior on SSV and SSM parameter parsing.
- Regression-checking string parameter handling across builds.
