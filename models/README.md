# Model Fixture Catalog

This document lists every SSP and FMU fixture in the repository: 33 SSP
fixture directories in four architectural classes, plus the reusable FMU
building blocks they are assembled from. 30 models / 38 cases are registered
for simulation; three SSP fixtures are not. SysML authoring conventions are in
[`docs/reference/sysml-naming.md`](../docs/reference/sysml-naming.md).

First-time readers should follow the root [Quick start](../README.md#quick-start)
to install and run one model end to end; this page is for choosing the next
fixture.

## Choose a model

- **`FIXTURE.md`** is the model's contract: provenance, architecture, analyses,
  expected behavior, and the failures the model is meant to catch. Read it
  before calling a failed run a regression.
- **`STATUS.md`** (generated) is observed: the last build, each engine's run,
  and the gate verdict for every case. The `Backends` column in the tables below
  is registration intent; STATUS reports observed state.
- **Run one model:** the commands are in
  [Work with one model](../README.md#work-with-one-model); add `--case` to
  narrow a multi-case model. Artifacts land
  under `artifacts/{models,simulation,comparisons}/<model>/`; see
  [Results Interpretation](../docs/breakdown/05-operation/results-interpretation.md).
- **Multi-case models:** `VanDerPol` (baseline/fast/slow),
  `variation_source_swap`, `variation_attribute_set`,
  `variation_conditional_requires`, `variation_conditional_excludes`.

## SSP Fixtures

The 33 SSP fixtures are organized into four architectural classes per the
[fixture hierarchy](../docs/breakdown/02-architecture/architecture.md#2-fixture-hierarchy).

### Simple Reference Models

Single-FMU SSPs for basic behavioral checks and smoke testing.

| Model | Purpose | Backends | Test Level | FIXTURE.md |
|-------|---------|----------|------------|------------|
| BouncingBall | Classic bouncing-ball simulation; simple continuous dynamics | ssp4sim, OMSimulator | Smoke | [link](./ssp/BouncingBall/FIXTURE.md) |
| VanDerPol | Van der Pol oscillator; self-excited limit-cycle dynamics | ssp4sim, OMSimulator, FMPy | Smoke | [link](./ssp/VanDerPol/FIXTURE.md) |
| Dahlquist | Dahlquist test equation; numerical stability baseline | ssp4sim, OMSimulator, FMPy | Smoke | [link](./ssp/Dahlquist/FIXTURE.md) |
| Stair | Stair-step function; discrete-time output behavior | ssp4sim, OMSimulator | Smoke | [link](./ssp/Stair/FIXTURE.md) |
| Resource | Resource consumption and memory management baseline | ssp4sim, OMSimulator | Smoke | [link](./ssp/Resource/FIXTURE.md) |
| GainOffset | Minimal SysML-authored FMU (C source) through FMI emission, packaging, simulation | OMSimulator | Regression | [link](./ssp/GainOffset/FIXTURE.md) |

### Deterministic Signal-Propagation Fixtures

SSPs with algebraically predictable output, including closed algebraic loops
used as loop-resolution diagnostics, suitable for cross-engine comparison.

| Model | Purpose | Expected Behavior | Backends | Test Level | FIXTURE.md |
|-------|---------|-------------------|----------|------------|------------|
| signal_step_gain | Step signal through a gain block | Output = gain × step amplitude | ssp4sim, OMSimulator, FMPy | Behavioral | [link](./ssp/signal_step_gain/FIXTURE.md) |
| signal_algebraic_loop | Single closed algebraic loop around a gain/add pair driven by a sine wave | `add = 2 * sine`, `gain = sine` | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_algebraic_loop/FIXTURE.md) |
| signal_nested_algebraic_loop | Nested algebraic loop inside a larger loop driven by a biased sine wave | Outer and inner loop solutions resolve simultaneously | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_nested_algebraic_loop/FIXTURE.md) |
| signal_nested_parameter_bindings | Nested system with external root binding and inline inner binding | Root step is summed with nested sine/gain output | Not registered | Behavioral | [link](./ssp/signal_nested_parameter_bindings/FIXTURE.md) |
| signal_step_add | Two step signals summed | Output = sum of both source signals | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_step_add/FIXTURE.md) |
| signal_fanout_gain | One source fanned out to two gain blocks | Branch outputs track the same source with different gains | ssp4sim, OMSimulator, FMPy | Behavioral | [link](./ssp/signal_fanout_gain/FIXTURE.md) |
| signal_sine_gain_add | Sine source through gain, then summed with a step source | Output = gain × sine + step | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_sine_gain_add/FIXTURE.md) |
| signal_step_product | Step and sine sources multiplied | Output = step × sine | ssp4sim, OMSimulator, FMPy | Behavioral | [link](./ssp/signal_step_product/FIXTURE.md) |
| signal_delay_detector | Step signal compared across direct and transformed paths | Direct and transformed paths stay time-aligned | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_delay_detector/FIXTURE.md) |
| signal_parameter_inline_with_mapping | Step with inline SSV and external SSM mapping | Output tracks step configuration | ssp4sim | Behavioral | [link](./ssp/signal_parameter_inline_with_mapping/FIXTURE.md) |
| signal_nested_pass_through | Step signal routed through a nested gain subsystem | Nested boundary output matches the source path | ssp4sim | Behavioral | [link](./ssp/signal_nested_pass_through/FIXTURE.md) |
| signal_nested_external_bindings | Nested system with external SSV+SSM bindings | Root step output routed to system connector | ssp4sim | Behavioral | [link](./ssp/signal_nested_external_bindings/FIXTURE.md) |
| signal_init_chain | Three-FMU strict chain with connected inputs | Start-time frontier matches each component's committed values | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_init_chain/FIXTURE.md) |
| signal_init_chain_guard | Strict chain with a guard that rejects a zero connected input at init | Initialization aborts loudly rather than committing a default | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_init_chain_guard/FIXTURE.md) |
| signal_init_loop | Two pass-through gains wired in a cycle | Loop fixed point reached by iteration, not ordering | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_init_loop/FIXTURE.md) |
| signal_init_loop_guard | Cyclic loop whose second component divides by its input | Division by zero during initialization aborts at startup | ssp4sim, OMSimulator | Behavioral | [link](./ssp/signal_init_loop_guard/FIXTURE.md) |

### Composite SSPs

Multi-component SSPs exercising realistic coupling and scheduling.

| Model | Purpose | Backends | Test Level | FIXTURE.md |
|-------|---------|----------|------------|------------|
| dcmotor | DC motor model with electrical and mechanical subsystems | ssp4sim, OMSimulator | Regression | [link](./ssp/dcmotor/FIXTURE.md) |
| ravs_v1 | Reference Aircraft Vehicle Systems (RAVS) v1; EMBRACE-derived multi-FMU coupling | ssp4sim, OMSimulator | Regression | [link](./ssp/ravs_v1/FIXTURE.md) |
| ravs_v2 | Reference Aircraft Vehicle Systems (RAVS) v2; D16 aerospace hydraulic/thermal demo with a nested valve subsystem | OMSimulator | Regression | [link](./ssp/ravs_v2/FIXTURE.md) |

### Special-Purpose SSPs

SSPs that test specific packaging or runtime features.

| Model | Purpose | Backends | Test Level | FIXTURE.md |
|-------|---------|----------|------------|------------|
| pyfmi_csv_source_sink | CSV-backed source and sink FMUs inside an SSP | ssp4sim | Behavioral | [link](./ssp/pyfmi_csv_source_sink/FIXTURE.md) |
| scenario | SSV/SSM parameter injection and structured scenario handling | ssp4sim | Behavioral | [link](./ssp/scenario/FIXTURE.md) |
| variation_source_swap | Definition-level source swap: the `source` part selects Step or Sine | ssp4sim, OMSimulator | Behavioral | [link](./ssp/variation_source_swap/FIXTURE.md) |
| variation_body_gain | Variant-body path: one Gain vs Product-then-Gain driven by Sine | Not registered | Build-level | [link](./ssp/variation_body_gain/FIXTURE.md) |
| variation_attribute_set | Attribute variation over two parameter sets (k=3 vs k=9) on a fixed Step-to-Gain topology | ssp4sim, OMSimulator | Behavioral | [link](./ssp/variation_attribute_set/FIXTURE.md) |
| variation_nested | Nested variation: outer direct/nested path with an inner Gain stage | Not registered | Build-level | [link](./ssp/variation_nested/FIXTURE.md) |
| variation_conditional_requires | Conditional branch over two structural points: sine source requires the single gain stage; the illegal sine/two-stage branch is pruned | ssp4sim, OMSimulator | Behavioral | [link](./ssp/variation_conditional_requires/FIXTURE.md) |
| variation_conditional_excludes | Conditional branch across a structural and an attribute point: sine source excludes the high-gain scenario; the illegal sine/high-gain branch is pruned | ssp4sim, OMSimulator | Behavioral | [link](./ssp/variation_conditional_excludes/FIXTURE.md) |

## FMU Building Blocks

Reusable signal-processing FMUs. These are the base units of the fixture
hierarchy and are referenced by SSP fixtures during the build stage. A prepared
FMU ships `fmu/` only; a Modelica source FMU adds `build.py` and its `.mo`
file; a SysML-authored FMU carries `architecture/` and `src/`.

| FMU | Source Type | Purpose |
|-----|-------------|---------|
| BouncingBall | Modelica | Continuous bouncing-ball dynamics |
| VanDerPol | Modelica | Van der Pol oscillator |
| Dahlquist | Modelica | Dahlquist test equation |
| Stair | Modelica | Stair-step function |
| Resource | Modelica | Resource consumption baseline |
| Modelica.Blocks.Sources.Sine | Modelica | Sine wave source |
| Modelica.Blocks.Sources.Step | Modelica | Step function source |
| Modelica.Blocks.Math.Gain | Modelica | Signal gain multiplier |
| Modelica.Blocks.Math.Add | Modelica | Signal summation |
| Modelica.Blocks.Math.Product | Modelica | Signal multiplication |
| DivideGuard | Modelica | Division-by-zero guard for loop initialization |
| InitGuard | Modelica | Rejects a zero connected input at initialization |
| LoopGain | Modelica | One hop of a cross-FMU algebraic loop |

## Test Level Definitions

Per the [test strategy](../docs/breakdown/04-verification/co_simulation_test_strategy.md):

| Level | Purpose | Passing Criteria |
|-------|---------|-----------------|
| **Smoke** | Pipeline runs without crashing | Simulation completes; CSV output produced |
| **Behavioral** | Output matches algebraic expectation | Max error within tight tolerance (deterministic fixtures) |
| **Regression** | Output matches trusted baseline | Metrics within tolerance against stored reference |

Build-level, as used for the variation fixtures, means the generated SSD element
tree and packaged resources match the selected variant; it is asserted by
`tests/test_variation_cases.py` and is not a simulation level. The registered
simulation comparisons are `variation_source_swap` (both analyses),
`variation_attribute_set` (both analyses), `variation_conditional_requires`
(three legal combinations), and `variation_conditional_excludes` (three legal
combinations); `variation_body_gain` and `variation_nested` are build-level
only. The conditional fixtures also assert their build-time legality guard: the
authored illegal combination is never built.

## Backend Key

| Backend | Description |
|---------|-------------|
| ssp4sim | Simulation adapter for the SSP4Sim engine |
| FMPy | Simulation adapter for the FMPy engine |
| OMSimulator | Simulation adapter for the OMSimulator engine |

---

*When adding or removing fixtures, update this catalog and `STATUS.md`
(regenerate with `python3 scripts/model_status.py --markdown > models/STATUS.md`).*
