<!-- GENERATED FILE — do not edit. Regenerate after build/simulate/compare:
     python3 scripts/model_status.py --markdown > models/STATUS.md -->

# Model status and engine compatibility

Part of the [model catalog](README.md) and the [documentation index](../docs/README.md).

Observed from the last recorded artifacts under `artifacts/`; it is a
snapshot, not a certification. `ok` is a recorded completed run, `abort` a
declared expected abort, `failed` a recorded error, `missing` an absent
artifact, and `-` means the engine is not
registered for that case. A run can be `ok` on two engines and still
disagree: engine-to-engine `match`/`mismatch` is an equality check, not a
correctness verdict. Only a trusted-reference `gate` pass/fail is evidence
about correctness; read both against the fixture's `FIXTURE.md`.

## Engine runs

| Model / case | Build | ssp4sim | omsimulator | fmpy |
|---|---|---|---|---|
| BouncingBall / baseline | ok | ok | ok | - |
| Dahlquist / baseline | ok | ok | ok | ok |
| ravs_v1 / baseline | ok | ok | ok | - |
| ravs_v2 / baseline | ok | ok | ok | - |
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
| scenario / baseline | ok | ok | ok | - |
| signal_parameter_inline_with_mapping / baseline | ok | ok | ok | - |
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
| GainOffset / baseline | ok | ok | ok | - |
| variation_nested / direct | ok | ok | ok | - |
| variation_nested / nested_gain | ok | ok | ok | - |
| variation_body_gain / one_stage | ok | ok | ok | - |
| variation_body_gain / two_stages | ok | ok | ok | - |
| signal_nested_parameter_bindings / baseline | ok | ok | ok | - |

## Engine agreement

Engine-pair equality; `-` marks a case with no engine pair to compare.
`match`/`mismatch` says only whether the trajectories are equal.

| Model / case | Pair | Verdict |
|---|---|---|
| BouncingBall / baseline | ssp4sim~omsimulator | mismatch |
| Dahlquist / baseline | ssp4sim~omsimulator | match |
| Dahlquist / baseline | ssp4sim~fmpy | match |
| Dahlquist / baseline | omsimulator~fmpy | match |
| ravs_v1 / baseline | ssp4sim~omsimulator | mismatch |
| ravs_v2 / baseline | ssp4sim~omsimulator | mismatch |
| Resource / baseline | ssp4sim~omsimulator | match |
| signal_delay_detector / baseline | ssp4sim~omsimulator | mismatch |
| signal_delay_detector / seidel | ssp4sim~omsimulator | match |
| signal_algebraic_loop / baseline | ssp4sim~omsimulator | match |
| signal_nested_algebraic_loop / baseline | ssp4sim~omsimulator | mismatch |
| signal_nested_algebraic_loop / la2 | ssp4sim~omsimulator | match |
| signal_fanout_gain / baseline | ssp4sim~omsimulator | match |
| signal_fanout_gain / baseline | ssp4sim~fmpy | match |
| signal_fanout_gain / baseline | omsimulator~fmpy | match |
| signal_sine_gain_add / baseline | ssp4sim~omsimulator | match |
| signal_step_add / baseline | ssp4sim~omsimulator | match |
| signal_step_gain / baseline | ssp4sim~omsimulator | match |
| signal_step_gain / baseline | ssp4sim~fmpy | match |
| signal_step_gain / baseline | omsimulator~fmpy | match |
| signal_init_chain_guard / baseline | ssp4sim~omsimulator | match |
| signal_init_loop / baseline | ssp4sim~omsimulator | match |
| signal_init_loop_guard / baseline | - | - |
| signal_step_product / baseline | ssp4sim~omsimulator | match |
| signal_step_product / baseline | ssp4sim~fmpy | match |
| signal_step_product / baseline | omsimulator~fmpy | match |
| signal_init_chain / baseline | ssp4sim~omsimulator | match |
| Stair / baseline | ssp4sim~omsimulator | match |
| VanDerPol / baseline | ssp4sim~omsimulator | match |
| VanDerPol / baseline | ssp4sim~fmpy | match |
| VanDerPol / baseline | omsimulator~fmpy | match |
| VanDerPol / fast | ssp4sim~omsimulator | match |
| VanDerPol / fast | ssp4sim~fmpy | match |
| VanDerPol / fast | omsimulator~fmpy | match |
| VanDerPol / slow | ssp4sim~omsimulator | match |
| VanDerPol / slow | ssp4sim~fmpy | match |
| VanDerPol / slow | omsimulator~fmpy | match |
| dcmotor / baseline | ssp4sim~omsimulator | mismatch |
| pyfmi_csv_source_sink / baseline | - | - |
| scenario / baseline | ssp4sim~omsimulator | match |
| signal_parameter_inline_with_mapping / baseline | ssp4sim~omsimulator | match |
| signal_nested_pass_through / baseline | ssp4sim~omsimulator | match |
| signal_nested_external_bindings / baseline | ssp4sim~omsimulator | match |
| variation_source_swap / step | ssp4sim~omsimulator | match |
| variation_source_swap / sine | ssp4sim~omsimulator | match |
| variation_attribute_set / nominal_k3 | ssp4sim~omsimulator | match |
| variation_attribute_set / boosted_k9 | ssp4sim~omsimulator | match |
| variation_conditional_requires / step_single | ssp4sim~omsimulator | match |
| variation_conditional_requires / step_two | ssp4sim~omsimulator | match |
| variation_conditional_requires / sine_single | ssp4sim~omsimulator | match |
| variation_conditional_excludes / step_baseline | ssp4sim~omsimulator | match |
| variation_conditional_excludes / step_high | ssp4sim~omsimulator | match |
| variation_conditional_excludes / sine_baseline | ssp4sim~omsimulator | match |
| GainOffset / baseline | ssp4sim~omsimulator | match |
| variation_nested / direct | ssp4sim~omsimulator | mismatch |
| variation_nested / nested_gain | ssp4sim~omsimulator | mismatch |
| variation_body_gain / one_stage | ssp4sim~omsimulator | mismatch |
| variation_body_gain / two_stages | ssp4sim~omsimulator | match |
| signal_nested_parameter_bindings / baseline | ssp4sim~omsimulator | mismatch |

## Reference gates

Trusted-reference verdicts; `-` marks a registered reference whose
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
| GainOffset / baseline | ssp4sim~reference-cs | pass |
| GainOffset / baseline | omsimulator~reference-cs | pass |

- 33 models, 45 registered cases
- builds: 45/45 ok
- simulations: 95 ok, 1 abort, 0 failed, 0 missing
- result CSVs: 95/96 present
- agreements: 47 match, 10 mismatch, 0 invalid, 0 not-evaluated, 0 missing
- gates: 9 pass, 1 fail, 0 invalid, 8 not-evaluated, 0 missing
