<!-- GENERATED FILE — do not edit. Regenerate with `bdf registers`. -->

# Decision Stream

Flat, dated history of every committed design choice. Current state lives
in the layer leaves named by each record's `state:` field.

Records live in the cold-storage archive; extract one with `bdf archive read <ID>`.

## By Layer

### Product

- **ADR-017** — FMI 2.0 Co-Simulation Only, Linux x86-64 Only · accepted · 2026-11-05 · `ADR-017`
  The FMI implementer emits FMI 2.0 co-simulation artifacts for 64-bit Linux; Model Exchange and FMI 3.0 stay out of scope.
- **DD-024** — Engine Comparison Is Agreement; Only a Reference Is a Gate · accepted · 2026-12-11 · `DD-024`
  Engine pairs record match/mismatch (equality), while a trusted reference alone records a pass/fail correctness gate.
- **PD-001** — Comparison Methodology — Engine-to-Engine Only · accepted · 2026-10-22 · `PD-001`
  Comparison is pairwise engine-to-engine; no engine is the golden reference.
- **PD-002** — Simulation Registry Is the Single Source of Truth · accepted · 2026-10-22 · `PD-002`
  `artifacts/simulation_registry.json` is the sole source of active model, study, and backend combinations.
- **PD-003** — Supported Simulation Backends · accepted · 2026-10-22 · `PD-003`
  The repository commits to ssp4sim, OMSimulator, and FMPy as the supported backend set.
- **PD-004** — SysML `SspModel` Definitions and Parameter Sets Are the Authoring Source · accepted · 2026-10-22 · `PD-004`
  SysML `SspModel` definitions are the authored source; exported SSPs are build artifacts.
- **PD-005** — The Reference Repository Owns Fixtures and Policy Data, Not Pipeline Implementations · accepted · 2026-10-22 · `PD-005`
  Generic build, run, compare, and verify behavior belongs to `pyssp_workflow` and capability repos.
- **PD-006** — Studies Consume Exported SSPs and Are Never Exported · accepted · 2026-10-22 · `PD-006`
  Studies consume exported SSPs with scenario and experiment data and are never exported.
- **PD-007** — Fixture Suite Preserves Parameter-Application Forms · accepted · 2026-10-23 · `PD-007`
  Reference fixtures keep the SSP parameter-application forms they exercise; authoring must not flatten them.

### Architecture

- **AD-011** — Adopt the product-breakdown skill state and archive split · accepted · 2026-10-22 · `AD-011`
  Layer leaves hold current state; dated decisions live in the cold archive; registers are generated.
- **AD-012** — Legacy Model Bodies May Carry SysML-Authored Experiments · superseded · 2026-10-23 · `AD-012`
  A legacy SSD may stay the model body while its study and experiment are authored in SysML.
- **AD-013** — SspModel Declares Its Checked-In SSP Source · accepted · 2026-10-23 · `AD-013`
  An SspModel selects a checked-in SSP body with ssp_meta.source; the study records it as model_source.
- **AD-014** — No LS-REF Artifacts or Parsing · accepted · 2026-10-23 · `AD-014`
  The study descriptor is the experiment contract; the build writes no experiments.xml and no stage parses LS-REF.
- **ADR-001** — Three-Stage Pipeline Architecture · accepted · 2026-10-22 · `ADR-001`
  The pipeline has three file-based stages: Build, Simulate, Compare.
- **ADR-002** — Fixture Hierarchy · accepted · 2026-10-22 · `ADR-002`
  Fixtures are organized in four classes: FMU blocks, simple SSPs, deterministic signal fixtures, and composite SSPs.
- **ADR-003** — Runtime Configuration Belongs to the Simulation Registry · accepted · 2026-10-22 · `ADR-003`
  The registry is the runtime configuration source; `setup.json` freezes the selected window, tolerance, and policy.
- **ADR-004** — Use-Case Coverage Taxonomy as the Primary Coverage Lens · accepted · 2026-10-22 · `ADR-004`
  The use-case taxonomy is the primary coverage lens for the fixture suite.
- **ADR-005** — Adopt the pyssp Ecosystem Behind Existing Stage Boundaries · accepted · 2026-10-22 · `ADR-005`
  The repository adopts the pyssp ecosystem behind existing stage boundaries.
- **ADR-006** — Exchange Standardized Artifacts at Tool Boundaries · accepted · 2026-10-22 · `ADR-006`
  Tool boundaries exchange standardized artifacts, never Python model objects.
- **ADR-007** — Authoring SysML at the Build Boundary · accepted · 2026-10-22 · `ADR-007`
  `pyssp_workflow.authoring` derives SSP artifacts through the `pyssp` CLI at the build boundary.
- **ADR-008** — Workflow Capability Ownership and Node Boundaries · accepted · 2026-10-22 · `ADR-008`
  `pyssp_workflow` owns generic pipeline behavior; `ssp_references` owns fixtures and policy data.
- **ADR-009** — `SspModel` and `Study` Marker Specialization · accepted · 2026-10-22 · `ADR-009`
  `SspModel` definitions are exportable; `Study` definitions supply scenario data and are never exported.
- **ADR-010** — Runtime Scenario and Experiment Application to Exported SSPs · superseded · 2026-10-22 · `ADR-010`
  Studies apply SSV, SSM, and experiment data to a runtime copy of an exported SSP.
- **ADR-011** — Library Boundaries Use Standard Artifacts or Public API · accepted · 2026-10-22 · `ADR-011`
  Library borders prefer standard artifacts; non-standard crossings use only documented public API types.
- **ADR-012** — pyssp_standard Comes From the Organization Experimental Fork · accepted · 2026-10-22 · `ADR-012`
  The pinned `pyssp_standard` checkout is the organization's experimental fork, not the release line.
- **ADR-013** — SysML Authors Structure and Experiment; pyssp_standard Applies Parameter Form · accepted · 2026-10-23 · `ADR-013`
  SysML defines wiring and the experiment; the fixture build applies the parameter form with pyssp_standard, including nested boundary wiring.
- **ADR-014** — Experimental Fork Is Named experimental_pyssp_standard Everywhere a Name Is Visible · accepted · 2026-11-04 · `ADR-014`
  Checkout path and distribution name carry the `experimental_` marker; only the import package stays `pyssp_standard`.
- **ADR-015** — SysML Stack Splits Into Dialect, SSP, and FMI Libraries · accepted · 2026-11-05 · `ADR-015`
  One dialect library serves two artifact libraries; pyssp_sysml2 and pyfmi_sysml2 are siblings and never import each other.
- **ADR-016** — pycps_sysml2 Owns the SysML Dialect for Both Artifact Libraries · accepted · 2026-11-05 · `ADR-016`
  Variation, constraint, and parameter semantics for the SSP and FMI dialects live in pycps_sysml2, whose only runtime dependency is sysmlpy.
- **ADR-018** — Nest the SysML Siblings Under the Workflow Install Bundle · accepted · 2026-11-05 · `ADR-018`
  One submodule and one install bundle pin the stack; pyssp_workflow nests all seven checkouts and imports none of them.
- **ADR-019** — Dialect Core Definitions Are Packaged by pycps_sysml2 · accepted · 2026-11-05 · `ADR-019`
  The dialect markers and metadata schemas are declared once in pycps_sysml2's packaged core; a model loads it as one include root beside its own architecture roots.
- **DD-021** — FMU Marker Replaces the Composition Root; the System Includes the FMU Architecture · accepted · 2026-11-05 · `DD-021`
  An FMU declares its component with the `FmuModel` marker, its definition name is the exported identity, and the system build includes the FMU architecture.
- **DEC-001** — Versioned RefECS Family — `embrace` Becomes `refecs_v1` · accepted · 2026-11-19 · `DEC-001`
  The SSP fixture `models/ssp/embrace` is `models/ssp/refecs_v1`, the first version in a family where each version registers as a separate model and test.
- **DEC-002** — Reference Aircraft Vehicle Systems (RAVS) — `refecs` Becomes `ravs` · accepted · 2026-11-19 · `DEC-002`
  The fixture family `refecs_v1`/`refecs_v2` becomes `ravs_v1`/`ravs_v2`, "Reference Aircraft Vehicle Systems", because the modelled system is no longer ECS-specific.

### Implementation

- **AD-015** — Per-Fixture Build Scripts Are Thin Runners · accepted · 2026-10-23 · `AD-015`
  build.py declares one fixture's inputs; shared authoring helpers own the build steps.
- **DD-001** — Simulation Settings Belong to the Runtime Layer · accepted · 2026-10-22 · `DD-001`
  The simulation window and tolerance are frozen into `setup.json`; runtime reads `setup.json`, not `experiments.xml`.
- **DD-002** — Runtime Artifacts Stay Under `artifacts/` · accepted · 2026-10-22 · `DD-002`
  Runtime artifacts live under `artifacts/simulation/` and `artifacts/comparisons/`, separate from build outputs.
- **DD-003** — `build.py` Remains Build-Only · accepted · 2026-10-22 · `DD-003`
  `build.py` builds SSPs and never runs simulations.
- **DD-004** — Signal-Propagation Fixtures Use Deterministic Algebraic FMU Blocks · accepted · 2026-10-22 · `DD-004`
  Signal-propagation fixtures use deterministic algebraic FMU blocks.
- **DD-005** — Simulation Registry Technical Mechanism · accepted · 2026-10-22 · `DD-005`
  `artifacts/simulation_registry.json` is a hand-maintained JSON schema with model, study, backend, and signal fields.
- **DD-006** — Time-Shift-Tolerant VV Metrics · accepted · 2026-10-22 · `DD-006`
  VV metrics keep pointwise error and time-shift-tolerant error per signal.
- **DD-007** — `signal_step_gain` Model Export · accepted · 2026-10-22 · `DD-007`
  `signal_step_gain` exports a `System :> SspModel` SSP with parameter interfaces and no study bindings.
- **DD-008** — Study Scenario Generation and SSM Prefix Stripping · accepted · 2026-10-22 · `DD-008`
  A study generates SSV, SSM, and an experiment descriptor; SSM targets strip the `sut.` prefix.
- **DD-009** — Runtime Scenario Injection and Registry Build/Case Split · superseded · 2026-10-22 · `DD-009`
  Runtime scenario injection copies the exported SSP, adds a root `ParameterBinding`, and never mutates the build artifact.
- **DD-010** — `pyssp_vv` Owns Comparison Measurement and Judgment · accepted · 2026-10-22 · `DD-010`
  Comparison metrics and verdicts come from pyssp_vv; this repo keeps registry and model policy.
- **DD-011** — Build Packages the Study Scenario into the SSP · accepted · 2026-10-23 · `DD-011`
  The build emits a runnable SSP per model/study/build with the scenario applied; simulation runs it as-is.
- **DD-012** — Scenario Fixture Is Fully SysML-Authored With Its Legacy SSV · accepted · 2026-10-23 · `DD-012`
  The scenario model owns the six-member SSV and its live inline mapping; the study is experiment-only.
- **DD-013** — Generic Engine, Build, Comparison, and Figure Code Lives in the pyssp Dependencies · accepted · 2026-10-23 · `DD-013`
  Engine, packaging, comparison, figure, and authoring code lives upstream; this repository keeps layout, registry, gate, and fixtures.
- **DD-014** — Registry Lists Only Backends That Run the Case · accepted · 2026-10-29 · `DD-014`
  A case's backends name the engines that can simulate it; an engine that cannot run the case is not listed.
- **DD-015** — Registry Application — Pass-Through OMSimulator Drop · accepted · 2026-10-29 · `DD-015`
  Per DD-014, an engine that cannot run the case is not listed for the case.
- **DD-016** — Registry Application — Pass-Through OMSimulator Drop · accepted · 2026-10-29 · `DD-016`
  Per DD-014, an engine that cannot run the case is not listed for the case.
- **DD-017** — Large Fixture Architectures Split Along Section Boundaries · accepted · 2026-10-30 · `DD-017`
  Fixture SysML above roughly 100 lines is split into five section files that share one package; the loader merges them in file-name order.
- **DD-018** — Fixture Layout — Model Definition, System, Build Artifact · superseded · 2026-11-05 · `DD-018`
  A SysML-authored FMU keeps its generated definition in models/fmu/, its system in models/ssp/, and every compiled or packaged output under artifacts/build/.
- **DD-019** — Generated FMI Definitions Are Build Outputs · accepted · 2026-11-05 · `DD-019`
  Generated FMI definitions live under artifacts/build/; models/fmu keeps authored sources and the committed archive carries the definition.
- **DD-020** — SysML-Authored FMU Owns Its Architecture; Build Runs FMU Before SSP · superseded · 2026-11-05 · `DD-020`
  FMU architecture holds only FMU definitions; the system fixture owns System/Analysis and links the FMU file; the build runs FMU before SSP.
- **DD-022** — Re-register OMSimulator for Nested-System and Variation Cases · accepted · 2026-12-11 · `DD-022`
  OMSimulator 3.0.0.post241 instantiates the nested-system and synthesized-body SSP shapes, so their cases list it again while the inline-mapping case stays ssp4sim-only.
- **DD-023** — Register ssp4sim for ravs_v2 and GainOffset · accepted · 2026-12-11 · `DD-023`
  ssp4sim 0.4.1 completes both formerly single-engine fixtures, so they list it; ravs_v2 omits fuel.pmh.p from comparison because ssp4sim exposes it as fuel.pmhn.p.
- **DD-025** — pycps_build Drives Simple Fixture Builds · accepted · 2026-12-22 · `DD-025`
  Simple non-variation SysML fixture builds use the shared graph route; unsupported fixture classes stay on the existing path.
- **DD-026** — Scenario SSP Uses the Generated Producer Body · accepted · 2026-12-22 · `DD-026`
  The scenario fixture promotes its included producer part in the build graph and packages the generated FMU.
- **DD-027** — Producer Markers Ship in `PyfmiProducers` · accepted · 2026-12-22 · `DD-027`
  The CSV and scenario builder markers ship together in a conditionally imported producer vocabulary.
- **DD-028** — Scenario Fixture Drops the Pinned Producer Reference · accepted · 2026-12-22 · `DD-028`
  The scenario fixture keeps only the producer input, its SysML declaration, and the generated body.
- **DD-029** — Scenario Fixture Folds the FMU-Side Source Into the SSP Root · accepted · 2026-12-22 · `DD-029`
  The scenario fixture keeps one architecture root for producer definitions and system composition.

### Operation

- **OD-001** — Default Install Uses the Pinned Wheelhouse · superseded · 2026-11-04 · `OD-001`
  The default install resolves the six pyssp distributions from wheelhouse/ pins; editable checkouts are a development opt-in.
- **OD-002** — Self-Describing Wheels Install From GitHub Release Assets · accepted · 2026-11-04 · `OD-002`
  Each pyssp wheel names sibling release assets as direct URL dependencies, and the default install fetches those URLs.
- **OD-003** — No Local Wheelhouse · accepted · 2026-11-04 · `OD-003`
  Installs resolve the six distributions' GitHub release assets directly; the repository keeps no local wheelhouse.
