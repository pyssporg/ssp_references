# variation_nested

## Origin

Authored in this repository under `architecture/`, adapted from `docs/breakdown/06-evolution/selected/examples/variation-points/10_nested_variation.sysml`; the FMU metadata follows `models/ssp/signal_step_product/` and `models/ssp/signal_step_gain/`. First added 2026-10-29 with the variation-point batch.

## Overview

Two levels of part variation around one fixed outer composition. The outer point `PathChoice` offers `directPath` (one Gain) and `nestedPath` (an inner `StageChoice` feeding `output_gain`). The inner point `StageChoice` offers `gainStage` and `secondStage`; only `gainStage` is exercised by an analysis. The source is `Sine`. Each analysis declares its own `ScenarioSet` and binds it through the variation-resolved usages, so the build packages an external SSV plus an external SSM. The selection is authored as a configuration: `direct` composes `DirectSystem`; `nested_gain` composes `NestedGainSystem`, whose specialized nested usage binds the inner point; `build.py` builds the adapter's legal plans. Parameter form: external SSV + external SSM.

## Architecture Source

- `architecture/` split by section: `01-interfaces.sysml`,
  `02-parameters.sysml`, `03-components.sysml`, `04-structure.sysml`,
  `05-analyses.sysml`
- Exportable composition: `System :> SspModel`
- Outer point: `variation part def PathChoice` with `variant part directPath : DirectPath` and `variant part nestedPath : NestedPath`
- Inner point: `variation part def StageChoice` with `variant part gainStage : GainStage` and `variant part secondStage : SecondStage`
- `GainStage` and `SecondStage` each wrap one Gain (`gain`, `gain2`) between `stage_in` and `stage_out`.
- `NestedPath` declares `variation part inner_stage : StageChoice` and `part output_gain : Gain`.
- `ScenarioSet` (offset, startTime, gainK, stageK) is declared on each analysis; `bind` connects it to the source parameters and to the resolved gain target.
- Analysis compositions: `direct :> Analysis`, `nested_gain :> Analysis`
- No legacy SSD, SSV, or SSM is checked into the model directory.

## Analyses

- `direct :> Analysis` composes `DirectSystem`, which binds `path` to `PathChoice::directPath`, and binds `sut.source.parameters.offset/startTime` plus `sut.path.gain.parameters.k`; its packaged SSM targets `path.gain.k`.
- `nested_gain :> Analysis` composes `NestedGainSystem`, whose `nestedGainPath :> PathChoice::nestedPath` body binds `inner_stage` to `StageChoice::gainStage` (`path` binds to `nestedGainPath`), and binds `sut.source.parameters.offset/startTime`, `sut.path.output_gain.parameters.k`, and `sut.path.inner_stage.gain.parameters.k`; its packaged SSM targets `path.inner_stage.gain.k`.
- The adapter derives the selection from each composed configuration and returns a plan; `build.py` builds the `legal` plans.
- Experiment: `startTime=0.0`, `stopTime=1.0`, `stepSize=0.001`.
- Each analysis directory carries `ScenarioSet.ssv` and `<analysis>.ssm`; the build binds them into the exported SSP after `build_fixture`.
- Artifacts: `artifacts/analyses/variation_nested/<analysis>/`; analyses are never exported as SSPs.
- Registry: registered on ssp4sim and OMSimulator for `direct` and `nested_gain`. OMSimulator failed to instantiate the inner subsystem before 3.0.0 (`KeyError: 'System.path.inner_stage'`); it now runs both analyses on 3.0.0.post241. The engine agreements mismatch on `gain.y` (direct 3.0, nested_gain 5.0) because ssp4sim does not apply the nested `path.gain.k`/`path.inner_stage.gain.k` mapping while OMSimulator does.
- `secondStage` is defined but no analysis selects it.

## Strategy Role

- Proves the dotted key resolves the inner point only after the outer body is selected; selecting only `path=nestedPath` fails naming `path.inner_stage`.
- Build-level contract test: `tests/test_variation_cases.py` asserts `direct` materialises `path.gain`, and `nested_gain` materialises `path.output_gain` plus `path.inner_stage.gain`, with the packaged external SSV+SSM and the `path.inner_stage.gain.k` mapping target.
- Catches an inner point resolved too early, a flattened outer body, a component tree that drifts between selections, and a scenario packaged as an inline mapping.

## Structure

- `System` = `source : Sine` + `path : PathChoice`; `source.y -> path.u`. There is no root output port.
- `directPath`: `path` contains `gain : Gain`.
- `nestedPath`: `path` contains `inner_stage : StageChoice` and `output_gain : Gain`; with `gainStage`, `inner_stage` contains `gain : Gain`. With `secondStage`, it would contain `gain2 : Gain`.
- Signals: `source.y`, `path.y`/`output_gain.y`, and the stage output.

## Intent

- One selection names both levels: `path=nestedPath` plus `path.inner_stage=gainStage`, with the inner point existing only inside the selected outer body, and the scenario resolved to the nested gain.

## Expected Behavior

- Packaged set: `offset=0`, `startTime=0.5`, `gainK=3`, `stageK=5`; `source.y = sin(2*pi*(t-0.5))` for `t >= 0.5`.
- `direct` gives `path.y = 3*source.y`; `nested_gain` gives `output_gain.y = 15*source.y` (inner gain `k=5`, output gain `k=3`).
- The two analyses now differ in signal amplitude as well as structure.
- The registered agreements mismatch on `gain.y`; the algebraic values above are the OMSimulator trajectory, not a cross-engine match.

## Simulation Notes

- Registered on ssp4sim and OMSimulator. OMSimulator now instantiates a synthesized subsystem that itself contains a synthesized subsystem; the earlier `KeyError: 'System.path.inner_stage'` no longer occurs on 3.0.0.post241. The agreements mismatch because the engines disagree on the nested gain parameter mapping, not because a case is missing.

## Limitations

- Inline outer variant bodies that contain a variation usage are rejected when resolution starts at an Analysis (`sut.path` counts as depth two). The outer variants are therefore typed definitions (`DirectPath`, `NestedPath`), with the inner point inside `NestedPath`.
- Only two levels of variation are supported; a third level is rejected.
- The selection is authored by each analysis's configuration and the adapter returns `legal`, `violated`, or `invalid`; a `violated` analysis is expected only where the fixture documents a pruned branch.
- `secondStage` is defined but remains unexercised.

## Packaging Notes

- Exported model: `artifacts/models/variation_nested/<analysis>/model/`
- Analysis artifacts: `artifacts/analyses/variation_nested/<analysis>/`
- Packaged scenario: `resources/ScenarioSet.ssv` with `resources/<analysis>.ssm` (external SSV + external SSM)
- Packaged FMUs: `resources/Sine`, `resources/Gain`. The architecture still defines `Product`/`ProductFmu`, but no current variant uses it, so it is not packaged.
- Selection record: `extra/org.pyssp/selection.json` records the composed configuration and its derived selection.
- Build: `python3 scripts/build_models.py run variation_nested`
