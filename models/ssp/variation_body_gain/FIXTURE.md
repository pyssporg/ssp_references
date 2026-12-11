# variation_body_gain

## Origin

Authored in this repository under `architecture/`, adapted from the variant-body shape in `docs/breakdown/06-evolution/selected/examples/variation-points/10_nested_variation.sysml`. The Sine, Gain, and Product FMUs are shared fixtures under `models/fmu/`; first added 2026-10-29 with the variation-point batch.

## Overview

One definition-level variation point, `PathChoice`, whose variants are bodies rather than types. `PathChoice` declares boundary ports `u` and `y`; the `oneStage` body holds one Gain, and the `twoStages` body holds a Product feeding a Gain. `System` is `source : Sine` plus `path : PathChoice`, with `source.y -> path.u`. Each analysis selects one body and declares its own `ScenarioSet`, binding it through the variation-resolved usages `sut.source.parameters.*` and `sut.path.gain.parameters.k`, so the build packages an external SSV plus an external SSM that targets `path.gain.k`. The selection is authored as a configuration: `one_stage` composes `OneStageSystem` and `two_stages` composes `TwoStagesSystem`, and `build.py` builds the adapter's legal plans. Parameter form: external SSV + external SSM.

## Architecture Source

- `architecture/` split by section: `01-interfaces.sysml`,
  `02-parameters.sysml`, `03-components.sysml`, `04-structure.sysml`,
  `05-analyses.sysml`
- Exportable composition: `System :> SspModel`
- Variation point: `variation part def PathChoice` with `variant part oneStage { part gain : Gain; ... }` and `variant part twoStages { part product : Product; part gain : Gain; ... }`
- `ScenarioSet` (amplitude, f, offset, startTime, k) is declared on each analysis; `bind` connects it to the source parameters and to `path.gain`.
- Analysis compositions: `one_stage :> Analysis`, `two_stages :> Analysis`
- No legacy SSD, SSV, or SSM is checked into the model directory.

## Analyses

- `one_stage :> Analysis` composes `OneStageSystem`, which binds `path` to `PathChoice::oneStage`; the body's `gain` resolves to the `path.gain` binding.
- `two_stages :> Analysis` composes `TwoStagesSystem`, which binds `path` to `PathChoice::twoStages`; its `gain` is also the `path.gain` binding target.
- Both analyses bind `sut.source.parameters.amplitude/f/offset/startTime` and `sut.path.gain.parameters.k`; the packaged SSM targets `source.amplitude`, `source.f`, `source.offset`, `source.startTime`, and `path.gain.k`.
- The adapter derives the selection from each composed configuration and returns a plan; `build.py` builds the `legal` plans.
- Experiment: `startTime=0.0`, `stopTime=1.0`, `stepSize=0.001`.
- Each analysis directory carries `ScenarioSet.ssv` and `<analysis>.ssm`; the build binds them into the exported SSP after `build_fixture`.
- Artifacts: `artifacts/analyses/variation_body_gain/<analysis>/`; analyses are never exported as SSPs.
- Registry: registered on ssp4sim and OMSimulator for `one_stage` and `two_stages`. OMSimulator now instantiates the synthesized `path` body. The engines still disagree on the `path.gain.k` mapping: `one_stage` fails on `gain.y`, and `two_stages` is `invalid` because ssp4sim's `gain.y` is degenerate.

## Strategy Role

- Structural variation fixture: the selection replaces the usage type with a synthesized definition built from the selected body.
- Build-level contract test: `tests/test_variation_cases.py` asserts per-analysis element trees, the packaged external SSV+SSM, and the `path.gain.k` mapping target.
- Catches a body whose inner parts leak into another selection, lost boundary wiring, a stale packaged FMU, and a scenario packaged as an inline mapping.
- Registered; the packaging and the engine disagreement are both recorded.

## Structure

- `source : Sine -> path : PathChoice`; there is no root output port.
- `oneStage`: `path` contains `gain : Gain`; `u -> gain.u`, `gain.y -> y`.
- `twoStages`: `path` contains `product : Product` and `gain : Gain`; `u -> product.u1` and `u -> product.u2`, `product.y -> gain.u`, `gain.y -> y`.

## Intent

- Prove that selecting a variant body changes the SSD element tree and the packaged FMU set while the `System` boundary wiring stays fixed, and that a scenario applied through the body is packaged as an external SSV+SSM.

## Expected Behavior

- Packaged set: `amplitude=1`, `f=1`, `offset=0`, `startTime=0.5`, `k=3`; `source.y = sin(2*pi*(t-0.5))` for `t >= 0.5`.
- `one_stage` gives `path.y = 3*source.y`; `two_stages` gives `path.y = 3*source.y^2`.
- There is no root output; the signals are `path.y` and the nested `gain.y`.
- These are algebraic expectations; the registered agreements mismatch or are invalid because the engines disagree on the mapping.

## Simulation Notes

- Registered on ssp4sim and OMSimulator. The engines disagree: ssp4sim does not apply the nested `path.gain.k` target, while OMSimulator now instantiates the synthesized `path` subsystem and applies `k`. `one_stage` mismatches on `gain.y`; `two_stages` is `invalid` because ssp4sim's `gain.y` is degenerate.
- The packaged `path.gain.k` mapping is not read the same way by both engines, so neither selection's trajectories may be read as a pass; the fixture records the engine behavior, not a working scenario.

## Limitations

- The selection is authored by each analysis's configuration and the adapter returns `legal`, `violated`, or `invalid`; a `violated` analysis is expected only where the fixture documents a pruned branch.

## Packaging Notes

- Exported model: `artifacts/models/variation_body_gain/<analysis>/model/`
- Analysis artifacts: `artifacts/analyses/variation_body_gain/<analysis>/`
- Packaged scenario: `resources/ScenarioSet.ssv` with `resources/<analysis>.ssm` (external SSV + external SSM)
- FMU sources: `models/fmu/Modelica.Blocks.Sources.Sine/fmu`, `models/fmu/Modelica.Blocks.Math.Gain/fmu`, and `models/fmu/Modelica.Blocks.Math.Product/fmu` (only in `two_stages`)
- Selection record: `extra/org.pyssp/selection.json` records the composed configuration and its derived selection.
- Build: `python3 scripts/build_models.py run variation_body_gain`
