---
id: EVAL-007
type: eval
title: Simulation Registry Coverage Review
summary: Audit of active model, analysis, and backend combinations.
date: 2026-10-22
status: current
pb_exempt: true
---

# Simulation Registry Coverage Review

**Date:** 2026-05-20  
**Review ID:** IMP-CAND-G  
**Scope:** `artifacts/simulation_registry.json` — audit every model/case/backend combination for documented rationale.  
**Method:** Manual review of registry entries against on-disk SSP fixtures, FIXTURE.md content, and architecture decisions.

## Current Coverage (2026-12-17)

The registry holds 33 models and 45 cases. OMSimulator 3.0.0.post254 runs
`signal_nested_pass_through`, `signal_nested_external_bindings`,
`signal_nested_parameter_bindings`, `variation_nested` (`direct`, `nested_gain`),
`variation_body_gain` (`one_stage`, `two_stages`), `scenario`, and
`signal_parameter_inline_with_mapping`, so those cases list it alongside ssp4sim
(DD-022). OMSimulator now handles inline `ParameterValues` with a
`ParameterMapping`, closing the earlier DD-014 gap. `pyfmi_csv_source_sink`
remains ssp4sim-only because OMSimulator fails at initialization on the CSV
source FMU's real value reference. `signal_init_loop_guard` keeps its declared
OMSimulator initialization abort. `ravs_v2` and `GainOffset` also list ssp4sim
(DD-023). The audit table below is the 2026-05-20 snapshot.

## Audit Summary

| # | Model | On Disk | In Registry | Backends | Cases |
|---|-------|---------|-------------|----------|-------|
| 1 | BouncingBall | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 2 | Dahlquist | ✅ | ✅ | ssp4sim, OMSimulator, FMPy | 1 (baseline) |
| 3 | Stair | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 4 | Resource | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 5 | VanDerPol | ✅ | ✅ | ssp4sim, OMSimulator, FMPy | 3 (baseline, fast, slow) |
| 6 | signal_delay_detector | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 7 | signal_fanout_gain | ✅ | ✅ | ssp4sim, OMSimulator, FMPy | 1 (baseline) |
| 8 | signal_sine_gain_add | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 9 | signal_step_add | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 10 | signal_step_gain | ✅ | ✅ | ssp4sim, OMSimulator, FMPy | 1 (baseline) |
| 11 | signal_step_product | ✅ | ✅ | ssp4sim, OMSimulator, FMPy | 1 (baseline) |
| 12 | signal_algebraic_loop | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 13 | signal_nested_algebraic_loop | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 14 | signal_init_chain | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 15 | signal_init_chain_guard | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 16 | signal_init_loop | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 17 | signal_init_loop_guard | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 18 | signal_parameter_inline_with_mapping | ✅ | ✅ | ssp4sim | 1 (baseline) |
| 19 | signal_nested_pass_through | ✅ | ✅ | ssp4sim | 1 (baseline) |
| 20 | signal_nested_external_bindings | ✅ | ✅ | ssp4sim | 1 (baseline) |
| 21 | variation_source_swap | ✅ | ✅ | ssp4sim, OMSimulator | 2 (step, sine) |
| 22 | variation_attribute_set | ✅ | ✅ | ssp4sim, OMSimulator | 2 (nominal_k3, boosted_k9) |
| 23 | variation_conditional_requires | ✅ | ✅ | ssp4sim, OMSimulator | 3 (step_single, step_two, sine_single) |
| 24 | variation_conditional_excludes | ✅ | ✅ | ssp4sim, OMSimulator | 3 (step_baseline, step_high, sine_baseline) |
| 25 | dcmotor | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 26 | ravs_v1 | ✅ | ✅ | ssp4sim, OMSimulator | 1 (baseline) |
| 27 | ravs_v2 | ✅ | ✅ | OMSimulator | 1 (baseline) |
| 28 | pyfmi_csv_source_sink | ✅ | ✅ | ssp4sim | 1 (baseline) |
| 29 | scenario | ✅ | ✅ | ssp4sim | 1 (baseline) |
| 30 | GainOffset | ✅ | ✅ | OMSimulator | 1 (baseline) |

The registry currently holds 30 models and 38 cases. Backend sets are 18 models with ssp4sim + OMSimulator, 5 with ssp4sim + OMSimulator + FMPy, 2 with OMSimulator only, and 5 with ssp4sim only.

## Per-Model Rationale

### Simple Reference Models

**1. BouncingBall**
- **Test level:** Smoke
- **Backend rationale:** Two backends (ssp4sim, OMSimulator) are sufficient for basic event-handling smoke tests. FMPy excluded because this fixture exercises event handling (bouncing-ball discontinuities) and FMPy does not support events in standalone co-simulation. OMSimulator provides a complementary event-handling engine.
- **Registry verification:** Present with `baseline` case and backends `ssp4sim`, `omsimulator`.

**2. Dahlquist**
- **Test level:** Smoke
- **Backend rationale:** Three backends (ssp4sim, OMSimulator, FMPy) cover numerical stability testing. Dahlquist is primarily a numerical-stability regression anchor, and the full backend set provides cross-engine coverage for its solver sensitivity.
- **Registry verification:** Present with `baseline` case and backends `ssp4sim`, `omsimulator`, `fmpy`.

**3. Stair**
- **Test level:** Smoke
- **Backend rationale:** Two backends (ssp4sim, OMSimulator) suffice for time-event testing. FMPy excluded because step-transition timing verification is adequately covered by two engines, and adding FMPy would add cost without new signal coverage.
- **Registry verification:** Present with `baseline` case and backends `ssp4sim`, `omsimulator`.

**4. Resource**
- **Test level:** Smoke
- **Backend rationale:** Two backends (ssp4sim, OMSimulator) validate resource-loading behavior. Resource-dependent FMU execution is a common failure mode that benefits from cross-engine coverage.
- **Registry verification:** Present with `baseline` case and backends `ssp4sim`, `omsimulator`.

**5. VanDerPol**
- **Test level:** Smoke
- **Backend rationale:** Three backends provide broad coverage for continuous nonlinear dynamics. Three cases (`baseline`, `fast`, `slow`) exercise different parameter regimes (mu = 1.0, mu = 2.0, mu = 0.5) to validate solver adaptability across engines and the multi-analysis build.
- **Registry verification:** Present with `baseline`, `fast`, and `slow` cases, backends `ssp4sim`, `omsimulator`, `fmpy`.

### Deterministic Signal-Propagation Fixtures

**6-11. signal_step_gain, signal_step_add, signal_fanout_gain, signal_sine_gain_add, signal_step_product, signal_delay_detector**
- **Test level:** Behavioral
- **Backend rationale:** Deterministic signal-propagation tests are the primary cross-engine comparison vehicles. Tight-tolerance algebraic comparison uses every available backend where registered: `signal_step_gain`, `signal_fanout_gain`, and `signal_step_product` run on ssp4sim, OMSimulator, and FMPy; `signal_step_add`, `signal_sine_gain_add`, and `signal_delay_detector` run on ssp4sim and OMSimulator. Each fixture targets a specific propagation pattern (direct feedthrough, fan-in, fan-out, chained transform, multiplication, delay detection).
- **Registry verification:** All six present with `baseline` cases; the three FMPy fixtures use `ssp4sim`, `omsimulator`, `fmpy`, and the other three use `ssp4sim`, `omsimulator`.

### Composite SSPs

**12. dcmotor**
- **Test level:** Regression
- **Backend rationale:** Two backends (ssp4sim, OMSimulator) validate coupled-execution behavior. Composite SSPs with multiple interacting FMUs are the most common failure surface and benefit from cross-engine coverage. This entry was missing from the registry and has been added.
- **Registry verification:** ❌ Missing before review → ✅ Added during IMP-CAND-G with backends `ssp4sim`, `omsimulator`.

**13. ravs_v1**
- **Test level:** Regression
- **Backend rationale:** Two backends (ssp4sim, OMSimulator) for the same reason as dcmotor. RAVS v1 is a larger, resource-heavy orchestration case. OMSimulator requires special flags (`--ignoreInitialUnknowns=true`, `--wallTime=true`, etc.) noted in the FIXTURE.md.
- **Registry verification:** Present with `baseline` case and backends `ssp4sim`, `omsimulator`.

### Special-Purpose SSPs

**14. pyfmi_csv_source_sink**
- **Test level:** Behavioral
- **Backend rationale:** Registered with ssp4sim only. This fixture tests a specific packaging feature (bundling CSV data in an SSP); CSV-backed source FMU packaging is validated on the current registered backend.
- **Registry verification:** ❌ Missing before review → ✅ Added during IMP-CAND-G with backend `ssp4sim`.

**15. scenario**
- **Test level:** Behavioral
- **Backend rationale:** Registered with ssp4sim only. Parameter handling is an SSP-specific feature; SSV/SSM handling is validated on the current registered backend.
- **Registry verification:** ❌ Missing before review → ✅ Added during IMP-CAND-G with backend `ssp4sim`.

## Cross-Cutting Findings

### Finding 1: Missing Registry Entries
Three on-disk SSP fixtures (dcmotor, pyfmi_csv_source_sink, scenario) had no corresponding registry entry. These were present in `models/ssp/` with valid `build.py` and `SystemStructure.ssd` files but were not included in `simulation_registry.json`. All three have been added: dcmotor with `ssp4sim` and `omsimulator`; pyfmi_csv_source_sink and scenario with `ssp4sim`.

**Action:** Added entries with `baseline` case; dcmotor uses backends `ssp4sim`, `omsimulator`, while pyfmi_csv_source_sink and scenario use `ssp4sim`.

### Finding 2: Inconsistent Backend Sets Across Simple Reference Models
The backend set for simple reference models varies intentionally:
- BouncingBall, Stair, Resource: 2 backends (ssp4sim + OMSimulator; events/time-events and resource loading do not need FMPy)
- Dahlquist, VanDerPol: 3 backends (ssp4sim + OMSimulator + FMPy)

This variation is justified per the per-model rationale above and should be preserved.

**Action:** No change needed; rationale documented in this review.

### Finding 3: FMPy Not Documented in README
The models/README.md Backend Key table and model backend columns did not list FMPy as a supported backend, even though it was already used in the registry (e.g., Dahlquist and signal_step_gain). FMPy has been added to the Backend Key and all applicable model table rows.

**Action:** Updated models/README.md with FMPy in Backend Key and backend columns.

### Finding 4: No Backends Section in FIXTURE.md Files
Not every FIXTURE.md file documents which backends each fixture is registered with. This information was only in the registry JSON and partially in models/README.md. 23 of the 33 `models/ssp/*/FIXTURE.md` files now have a `## Backends` section; 10 do not: GainOffset, ravs_v1, ravs_v2, scenario, variation_attribute_set, variation_body_gain, variation_conditional_excludes, variation_conditional_requires, variation_nested, and variation_source_swap.

**Action:** Added `## Backends` section to 23 of the 33 `models/ssp/*/FIXTURE.md` files; the other 10 remain without one.

### Finding 5: Registry-SSP Fixture Alignment Is Sound
All 30 models currently in the registry have valid on-disk fixtures (`build.py` present; SysML-authored fixtures export their SSD at build time under `artifacts/models/`). No orphaned registry entries were found. The 3 added models were verified to have valid on-disk fixtures before adding.

**Action:** Confirmed alignment; no removals needed.

## Summary of Actions Taken

| Action | Files Affected | Status |
|--------|---------------|--------|
| Backup registry | artifacts/simulation_registry.json.bak | Done |
| Add dcmotor to registry | artifacts/simulation_registry.json | Done |
| Add pyfmi_csv_source_sink to registry | artifacts/simulation_registry.json | Done |
| Add scenario to registry | artifacts/simulation_registry.json | Done |
| Add FMPy to Backend Key in README | models/README.md | Done |
| Update backend columns in README | models/README.md | Done |
| Add Backends section to FIXTURE.md (23 of 33 files) | models/ssp/*/FIXTURE.md | Done |
| Create coverage review document | docs/breakdown/04-verification/simulation_registry_coverage_review.md | Done |
| Move backlog item to complete | docs/breakdown/06-evolution/implemented/IMP-CAND-G-registry-coverage-review.md | Done |
| Update review-plan.md | review plan (retired; recorded by IMP-005) | Done |

## Traceability

### Backward Trace

This review traces to the following product breakdown decisions:

- **PD-002 (Model Fixture Hierarchy):** Defines the four architectural fixture classes (Simple Reference, Signal-Propagation, Composite, Special-Purpose) that organize the 30 models in the registry. The per-model rationale section references each fixture's class to justify backend selection.

- **PD-003 (Supported Backends):** Defines which simulation backends are supported (ssp4sim, OMSimulator, FMPy). The registry audit ensures every backend entry is justified per model, and the FMPy backend (in use but undocumented) is now explicitly listed in the Backend Key.

```
PD-002 (Fixture Hierarchy)
    └── Defines model classes → each model's fixture tier and purpose
              ↓
         IMP-CAND-G (This Review)
              ↓
    └── Audits registry against on-disk fixtures
    └── Documents per-model backend rationale
    └── Adds missing entries
              ↓
PD-003 (Supported Backends)
    └── Defines backend set → each backend's inclusion rationale per model
```

---