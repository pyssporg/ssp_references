# Model Fixture Catalog

This document lists every SSP and FMU fixture in the repository: 33 SSP
fixture directories in four architectural classes, plus the reusable FMU
building blocks they are assembled from. Registration counts, per-model run
state, and the list of fixtures that are not registered for simulation live in
the generated [`STATUS.md`](STATUS.md). SysML authoring conventions are in
[`docs/reference/sysml-naming.md`](../docs/reference/sysml-naming.md).

First-time readers should follow the root [Quick start](../README.md#quick-start)
to install and run one model end to end; this page is for choosing the next
fixture.

## Choose a model

- **`FIXTURE.md`** is the model's contract: provenance, architecture, analyses,
  expected behavior, and the failures the model is meant to catch. Read it
  before calling a failed run a regression.
- **`STATUS.md`** (generated) is observed: the last build, each engine's run
  (`ok`, `abort`, `failed`, `missing`), and the agreement/reference-gate verdict for
  every case. The
  `Backends` column in the tables below is registration intent; STATUS reports
  observed state.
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

| Model | Backends | Fixture tier |
|-------|----------|--------------|
| BouncingBall | ssp4sim, OMSimulator | Smoke |
| VanDerPol | ssp4sim, OMSimulator, FMPy | Smoke |
| Dahlquist | ssp4sim, OMSimulator, FMPy | Smoke |
| Stair | ssp4sim, OMSimulator | Smoke |
| Resource | ssp4sim, OMSimulator | Smoke |
| GainOffset | ssp4sim, OMSimulator | Regression |

- [BouncingBall](./ssp/BouncingBall/FIXTURE.md): Classic bouncing-ball
  simulation; simple continuous dynamics.
- [VanDerPol](./ssp/VanDerPol/FIXTURE.md): Van der Pol oscillator;
  self-excited limit-cycle dynamics.
- [Dahlquist](./ssp/Dahlquist/FIXTURE.md): Dahlquist test equation; numerical
  stability baseline.
- [Stair](./ssp/Stair/FIXTURE.md): Stair-step function; discrete-time output
  behavior.
- [Resource](./ssp/Resource/FIXTURE.md): Resource consumption and memory
  management baseline.
- [GainOffset](./ssp/GainOffset/FIXTURE.md): Minimal SysML-authored FMU
  (C source) through FMI emission, packaging, simulation.

### Deterministic Signal-Propagation Fixtures

SSPs with algebraically predictable output, including closed algebraic loops
used as loop-resolution diagnostics, suitable for cross-engine comparison.

| Model | Backends | Fixture tier |
|-------|----------|--------------|
| signal_step_gain | ssp4sim, OMSimulator, FMPy | Behavioral |
| signal_algebraic_loop | ssp4sim, OMSimulator | Behavioral |
| signal_nested_algebraic_loop | ssp4sim, OMSimulator | Behavioral |
| signal_nested_parameter_bindings | ssp4sim, OMSimulator | Behavioral |
| signal_step_add | ssp4sim, OMSimulator | Behavioral |
| signal_fanout_gain | ssp4sim, OMSimulator, FMPy | Behavioral |
| signal_sine_gain_add | ssp4sim, OMSimulator | Behavioral |
| signal_step_product | ssp4sim, OMSimulator, FMPy | Behavioral |
| signal_delay_detector | ssp4sim, OMSimulator | Behavioral |
| signal_parameter_inline_with_mapping | ssp4sim, OMSimulator | Behavioral |
| signal_nested_pass_through | ssp4sim, OMSimulator | Behavioral |
| signal_nested_external_bindings | ssp4sim, OMSimulator | Behavioral |
| signal_init_chain | ssp4sim, OMSimulator | Behavioral |
| signal_init_chain_guard | ssp4sim, OMSimulator | Behavioral |
| signal_init_loop | ssp4sim, OMSimulator | Behavioral |
| signal_init_loop_guard | ssp4sim, OMSimulator | Behavioral |

- [signal_step_gain](./ssp/signal_step_gain/FIXTURE.md): Step signal through a
  gain block; output = gain × step amplitude.
- [signal_algebraic_loop](./ssp/signal_algebraic_loop/FIXTURE.md): Single
  closed algebraic loop around a gain/add pair driven by a sine wave;
  `add = 2 * sine`, `gain = sine`.
- [signal_nested_algebraic_loop](./ssp/signal_nested_algebraic_loop/FIXTURE.md):
  Nested algebraic loop inside a larger loop driven by a biased sine wave;
  outer and inner loop solutions resolve simultaneously.
- [signal_nested_parameter_bindings](./ssp/signal_nested_parameter_bindings/FIXTURE.md):
  Nested system with external root binding and inline inner binding; root step
  is summed with nested sine/gain output.
- [signal_step_add](./ssp/signal_step_add/FIXTURE.md): Two step signals summed;
  output = sum of both source signals.
- [signal_fanout_gain](./ssp/signal_fanout_gain/FIXTURE.md): One source fanned
  out to two gain blocks; branch outputs track the same source with different
  gains.
- [signal_sine_gain_add](./ssp/signal_sine_gain_add/FIXTURE.md): Sine source
  through gain, then summed with a step source; output = gain × sine + step.
- [signal_step_product](./ssp/signal_step_product/FIXTURE.md): Step and sine
  sources multiplied; output = step × sine.
- [signal_delay_detector](./ssp/signal_delay_detector/FIXTURE.md): Step signal
  compared across direct and transformed paths; both paths stay time-aligned.
- [signal_parameter_inline_with_mapping](./ssp/signal_parameter_inline_with_mapping/FIXTURE.md):
  Step with inline SSV and external SSM mapping; output tracks step
  configuration.
- [signal_nested_pass_through](./ssp/signal_nested_pass_through/FIXTURE.md):
  Step signal routed through a nested gain subsystem; nested boundary output
  matches the source path.
- [signal_nested_external_bindings](./ssp/signal_nested_external_bindings/FIXTURE.md):
  Nested system with external SSV+SSM bindings; root step output routed to
  system connector.
- [signal_init_chain](./ssp/signal_init_chain/FIXTURE.md): Three-FMU strict
  chain with connected inputs; start-time frontier matches each component's
  committed values.
- [signal_init_chain_guard](./ssp/signal_init_chain_guard/FIXTURE.md): Strict
  chain with a guard that rejects a zero connected input at init;
  initialization aborts loudly rather than committing a default.
- [signal_init_loop](./ssp/signal_init_loop/FIXTURE.md): Two pass-through gains
  wired in a cycle; loop fixed point reached by iteration, not ordering.
- [signal_init_loop_guard](./ssp/signal_init_loop_guard/FIXTURE.md): Cyclic
  loop whose second component divides by its input; division by zero during
  initialization aborts at startup.

### Composite SSPs

Multi-component SSPs exercising realistic coupling and scheduling.

| Model | Backends | Fixture tier |
|-------|----------|--------------|
| dcmotor | ssp4sim, OMSimulator | Regression |
| ravs_v1 | ssp4sim, OMSimulator | Regression |
| ravs_v2 | ssp4sim, OMSimulator | Regression |

- [dcmotor](./ssp/dcmotor/FIXTURE.md): DC motor model with electrical and
  mechanical subsystems.
- [ravs_v1](./ssp/ravs_v1/FIXTURE.md): Reference Aircraft Vehicle Systems
  (RAVS) v1; EMBRACE-derived multi-FMU coupling.
- [ravs_v2](./ssp/ravs_v2/FIXTURE.md): Reference Aircraft Vehicle Systems
  (RAVS) v2; D16 aerospace hydraulic/thermal demo with a nested valve
  subsystem.

### Special-Purpose SSPs

SSPs that test specific packaging or runtime features.

| Model | Backends | Fixture tier |
|-------|----------|--------------|
| pyfmi_csv_source_sink | ssp4sim | Behavioral |
| scenario | ssp4sim, OMSimulator | Behavioral |
| variation_source_swap | ssp4sim, OMSimulator | Behavioral |
| variation_body_gain | ssp4sim, OMSimulator | Build-level |
| variation_attribute_set | ssp4sim, OMSimulator | Behavioral |
| variation_nested | ssp4sim, OMSimulator | Build-level |
| variation_conditional_requires | ssp4sim, OMSimulator | Behavioral |
| variation_conditional_excludes | ssp4sim, OMSimulator | Behavioral |

- [pyfmi_csv_source_sink](./ssp/pyfmi_csv_source_sink/FIXTURE.md): CSV-backed
  source and sink FMUs inside an SSP.
- [scenario](./ssp/scenario/FIXTURE.md): SSV/SSM parameter injection and
  structured scenario handling.
- [variation_source_swap](./ssp/variation_source_swap/FIXTURE.md):
  Definition-level source swap: the `source` part selects Step or Sine.
- [variation_body_gain](./ssp/variation_body_gain/FIXTURE.md): Variant-body
  path: one Gain vs Product-then-Gain driven by Sine.
- [variation_attribute_set](./ssp/variation_attribute_set/FIXTURE.md):
  Attribute variation over two parameter sets (k=3 vs k=9) on a fixed
  Step-to-Gain topology.
- [variation_nested](./ssp/variation_nested/FIXTURE.md): Nested variation:
  outer direct/nested path with an inner Gain stage.
- [variation_conditional_requires](./ssp/variation_conditional_requires/FIXTURE.md):
  Conditional branch over two structural points: sine source requires the
  single gain stage; the illegal sine/two-stage branch is pruned.
- [variation_conditional_excludes](./ssp/variation_conditional_excludes/FIXTURE.md):
  Conditional branch across a structural and an attribute point: sine source
  excludes the high-gain scenario; the illegal sine/high-gain branch is pruned.

## FMU Building Blocks

Reusable signal-processing FMUs. These are the base units of the fixture
hierarchy and are referenced by SSP fixtures during the build stage. A prepared
FMU ships `fmu/` only; a Modelica source FMU adds `build.py` and its `.mo`
file; a SysML-authored FMU carries `architecture/` and its source (a `src/`
directory or `scenario.txt`). Each name links to the FMU's `FIXTURE.md`, or to
its directory when the block has no separate note.

| FMU | Source Type | Purpose |
|-----|-------------|---------|
| [BouncingBall](./ssp/BouncingBall/FIXTURE.md) | Modelica | Continuous bouncing-ball dynamics |
| [VanDerPol](./ssp/VanDerPol/FIXTURE.md) | Modelica | Van der Pol oscillator |
| [Dahlquist](./ssp/Dahlquist/FIXTURE.md) | Modelica | Dahlquist test equation |
| [Stair](./ssp/Stair/FIXTURE.md) | Modelica | Stair-step function |
| [Resource](./ssp/Resource/FIXTURE.md) | Modelica | Resource consumption baseline |
| [Modelica.Blocks.Sources.Sine](./fmu/Modelica.Blocks.Sources.Sine/) | Modelica | Sine wave source |
| [Modelica.Blocks.Sources.Step](./fmu/Modelica.Blocks.Sources.Step/) | Modelica | Step function source |
| [Modelica.Blocks.Math.Gain](./fmu/Modelica.Blocks.Math.Gain/) | Modelica | Signal gain multiplier |
| [Modelica.Blocks.Math.Add](./fmu/Modelica.Blocks.Math.Add/) | Modelica | Signal summation |
| [Modelica.Blocks.Math.Product](./fmu/Modelica.Blocks.Math.Product/) | Modelica | Signal multiplication |
| [DivideGuard](./fmu/DivideGuard/) | Modelica | Division-by-zero guard for loop initialization |
| [InitGuard](./fmu/InitGuard/) | Modelica | Rejects a zero connected input at initialization |
| [LoopGain](./fmu/LoopGain/) | Modelica | One hop of a cross-FMU algebraic loop |
| [GainOffset](./fmu/GainOffset/FIXTURE.md) | SysML (C source) | Minimal `FmuModel` exported through the FMI emitter |
| [scenario](./fmu/scenario/FIXTURE.md) | SysML (scenario) | Pinned scenario body regenerated from `scenario.txt` |

## Fixture Tiers

Fixture tiers label what a fixture is authored to prove; they are not the
pytest levels in [`tests/README.md`](../tests/README.md). Per the
[test strategy](../docs/breakdown/04-verification/co_simulation_test_strategy.md):

| Tier | Purpose | Passing Criteria |
|------|---------|-----------------|
| **Smoke** | Pipeline runs without crashing | Simulation completes; CSV output produced |
| **Behavioral** | Output matches algebraic expectation | Max error within tight tolerance (deterministic fixtures) |
| **Regression** | Output matches trusted baseline | Metrics within tolerance against stored reference |

Build-level, as used for the variation fixtures, means the generated SSD element
tree and packaged resources match the selected variant; it is asserted by
`tests/test_variation_cases.py` and is not a simulation tier. The registered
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

*When adding or removing fixtures, follow the
[add-a-model guide](../docs/reference/add-a-model.md), update this catalog, and
regenerate [`STATUS.md`](STATUS.md) with
`python3 scripts/model_status.py --markdown > models/STATUS.md`.*
