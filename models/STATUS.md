<!-- GENERATED FILE — do not edit. Regenerate after build/simulate/compare:
     python3 scripts/model_status.py --markdown > models/STATUS.md -->

# Model status and engine compatibility

Part of the [model catalog](README.md) and the [documentation index](../docs/README.md).

Observed from the last recorded artifacts under `artifacts/`; it is a
snapshot, not a certification. `ok` is a recorded completed run, `abort` a
declared expected abort, `failed` a recorded error, `missing` an absent
artifact, and `-` means the engine is not
registered for that case. A run can be `ok` on two engines and still
disagree: engine-to-engine agreement is the gate tables below. Gate verdicts
are evidence to read against the fixture's `FIXTURE.md`, not pass/fail marks
for the model.

## Engine runs

| Model / case | Build | ssp4sim | omsimulator | fmpy |
|---|---|---|---|---|
| BouncingBall / baseline | ok | ok | ok | - |
| Dahlquist / baseline | ok | ok | ok | ok |
| ravs_v1 / baseline | ok | ok | ok | - |
| ravs_v2 / baseline | ok | - | ok | - |
| Resource / baseline | ok | ok | ok | - |
| signal_delay_detector / baseline | ok | ok | ok | - |
| signal_delay_detector / seidel | ok | ok | ok | - |
| signal_algebraic_loop / baseline | ok | ok | ok | - |
| signal_nested_algebraic_loop / baseline | ok | ok | ok | - |
| signal_nested_algebraic_loop / la2 | ok | ok | ok | - |
| signal_fanout_gain / baseline | ok | ok | ok | ok |
| signal_sine_gain_add / baseline | ok | ok | ok | - |
| signal_step_add / baseline | ok | ok | ok | - |
| signal_step_gain / baseline | ok | ok | ok | ok |
| signal_init_chain_guard / baseline | ok | ok | ok | - |
| signal_init_loop / baseline | ok | ok | ok | - |
| signal_init_loop_guard / baseline | ok | ok | abort | - |
| signal_step_product / baseline | ok | ok | ok | ok |
| signal_init_chain / baseline | ok | ok | ok | - |
| Stair / baseline | ok | ok | ok | - |
| VanDerPol / baseline | ok | ok | ok | ok |
| VanDerPol / fast | ok | ok | ok | ok |
| VanDerPol / slow | ok | ok | ok | ok |
| dcmotor / baseline | ok | ok | ok | - |
| pyfmi_csv_source_sink / baseline | ok | ok | - | - |
| scenario / baseline | ok | ok | - | - |
| signal_parameter_inline_with_mapping / baseline | ok | ok | - | - |
| signal_nested_pass_through / baseline | ok | ok | ok | - |
| signal_nested_external_bindings / baseline | ok | ok | ok | - |
| variation_source_swap / step | ok | ok | ok | - |
| variation_source_swap / sine | ok | ok | ok | - |
| variation_attribute_set / nominal_k3 | ok | ok | ok | - |
| variation_attribute_set / boosted_k9 | ok | ok | ok | - |
| variation_conditional_requires / step_single | ok | ok | ok | - |
| variation_conditional_requires / step_two | ok | ok | ok | - |
| variation_conditional_requires / sine_single | ok | ok | ok | - |
| variation_conditional_excludes / step_baseline | ok | ok | ok | - |
| variation_conditional_excludes / step_high | ok | ok | ok | - |
| variation_conditional_excludes / sine_baseline | ok | ok | ok | - |
| GainOffset / baseline | ok | - | ok | - |
| variation_nested / direct | ok | ok | ok | - |
| variation_nested / nested_gain | ok | ok | ok | - |
| variation_body_gain / one_stage | ok | ok | ok | - |
| variation_body_gain / two_stages | ok | ok | ok | - |
| signal_nested_parameter_bindings / baseline | ok | ok | ok | - |

## Gate verdicts

Engine-pair verdicts; `-` marks a case with no engine pair to compare.

| Model / case | Pair | Verdict |
|---|---|---|
| BouncingBall / baseline | ssp4sim~omsimulator | fail |
| Dahlquist / baseline | ssp4sim~omsimulator | pass |
| Dahlquist / baseline | ssp4sim~fmpy | pass |
| Dahlquist / baseline | omsimulator~fmpy | pass |
| ravs_v1 / baseline | ssp4sim~omsimulator | invalid |
| ravs_v2 / baseline | - | - |
| Resource / baseline | ssp4sim~omsimulator | invalid |
| signal_delay_detector / baseline | ssp4sim~omsimulator | fail |
| signal_delay_detector / seidel | ssp4sim~omsimulator | invalid |
| signal_algebraic_loop / baseline | ssp4sim~omsimulator | pass |
| signal_nested_algebraic_loop / baseline | ssp4sim~omsimulator | fail |
| signal_nested_algebraic_loop / la2 | ssp4sim~omsimulator | pass |
| signal_fanout_gain / baseline | ssp4sim~omsimulator | pass |
| signal_fanout_gain / baseline | ssp4sim~fmpy | pass |
| signal_fanout_gain / baseline | omsimulator~fmpy | pass |
| signal_sine_gain_add / baseline | ssp4sim~omsimulator | pass |
| signal_step_add / baseline | ssp4sim~omsimulator | pass |
| signal_step_gain / baseline | ssp4sim~omsimulator | pass |
| signal_step_gain / baseline | ssp4sim~fmpy | pass |
| signal_step_gain / baseline | omsimulator~fmpy | pass |
| signal_init_chain_guard / baseline | ssp4sim~omsimulator | pass |
| signal_init_loop / baseline | ssp4sim~omsimulator | invalid |
| signal_init_loop_guard / baseline | - | - |
| signal_step_product / baseline | ssp4sim~omsimulator | pass |
| signal_step_product / baseline | ssp4sim~fmpy | pass |
| signal_step_product / baseline | omsimulator~fmpy | pass |
| signal_init_chain / baseline | ssp4sim~omsimulator | pass |
| Stair / baseline | ssp4sim~omsimulator | pass |
| VanDerPol / baseline | ssp4sim~omsimulator | pass |
| VanDerPol / baseline | ssp4sim~fmpy | pass |
| VanDerPol / baseline | omsimulator~fmpy | pass |
| VanDerPol / fast | ssp4sim~omsimulator | pass |
| VanDerPol / fast | ssp4sim~fmpy | pass |
| VanDerPol / fast | omsimulator~fmpy | pass |
| VanDerPol / slow | ssp4sim~omsimulator | pass |
| VanDerPol / slow | ssp4sim~fmpy | pass |
| VanDerPol / slow | omsimulator~fmpy | pass |
| dcmotor / baseline | ssp4sim~omsimulator | fail |
| pyfmi_csv_source_sink / baseline | - | - |
| scenario / baseline | - | - |
| signal_parameter_inline_with_mapping / baseline | - | - |
| signal_nested_pass_through / baseline | ssp4sim~omsimulator | invalid |
| signal_nested_external_bindings / baseline | ssp4sim~omsimulator | pass |
| variation_source_swap / step | ssp4sim~omsimulator | pass |
| variation_source_swap / sine | ssp4sim~omsimulator | pass |
| variation_attribute_set / nominal_k3 | ssp4sim~omsimulator | pass |
| variation_attribute_set / boosted_k9 | ssp4sim~omsimulator | pass |
| variation_conditional_requires / step_single | ssp4sim~omsimulator | pass |
| variation_conditional_requires / step_two | ssp4sim~omsimulator | pass |
| variation_conditional_requires / sine_single | ssp4sim~omsimulator | pass |
| variation_conditional_excludes / step_baseline | ssp4sim~omsimulator | pass |
| variation_conditional_excludes / step_high | ssp4sim~omsimulator | pass |
| variation_conditional_excludes / sine_baseline | ssp4sim~omsimulator | pass |
| GainOffset / baseline | - | - |
| variation_nested / direct | ssp4sim~omsimulator | fail |
| variation_nested / nested_gain | ssp4sim~omsimulator | fail |
| variation_body_gain / one_stage | ssp4sim~omsimulator | fail |
| variation_body_gain / two_stages | ssp4sim~omsimulator | invalid |
| signal_nested_parameter_bindings / baseline | ssp4sim~omsimulator | fail |

Reference-baseline verdicts; `-` marks a registered reference whose
backend did not run. Cases without a registered reference have no row.

| Model / case | Backend~reference | Verdict |
|---|---|---|
| BouncingBall / baseline | ssp4sim~reference-cs | pass |
| BouncingBall / baseline | ssp4sim~reference-me | not_evaluated |
| BouncingBall / baseline | omsimulator~reference-cs | fail |
| BouncingBall / baseline | omsimulator~reference-me | not_evaluated |
| Dahlquist / baseline | ssp4sim~reference-cs | pass |
| Dahlquist / baseline | ssp4sim~reference-me | not_evaluated |
| Dahlquist / baseline | omsimulator~reference-cs | pass |
| Dahlquist / baseline | omsimulator~reference-me | not_evaluated |
| Dahlquist / baseline | fmpy~reference-cs | pass |
| Dahlquist / baseline | fmpy~reference-me | not_evaluated |
| VanDerPol / baseline | ssp4sim~reference-cs | pass |
| VanDerPol / baseline | ssp4sim~reference-me | not_evaluated |
| VanDerPol / baseline | omsimulator~reference-cs | pass |
| VanDerPol / baseline | omsimulator~reference-me | not_evaluated |
| VanDerPol / baseline | fmpy~reference-cs | pass |
| VanDerPol / baseline | fmpy~reference-me | not_evaluated |
| GainOffset / baseline | omsimulator~reference-cs | pass |

- 33 models, 45 registered cases
- builds: 45/45 ok
- simulations: 91 ok, 1 abort, 0 failed, 0 missing
- result CSVs: 91/92 present
- gates: 39 pass, 8 fail, 6 invalid, 0 not-evaluated, 0 missing
- references: 8 pass, 1 fail, 0 invalid, 8 not-evaluated, 0 missing
