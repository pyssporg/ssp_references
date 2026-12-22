---
id: INFO-012
type: info
title: SysML libraries
summary: pycps_sysml is the dialect home; pyssp_sysml emits SSP-family artifacts, pyfmi_sysml composes SysML for the pyfmi_interfaces FMI emitters.
date: 2026-12-22
status: current
---

# SysML libraries

`pycps_sysml` is the dialect's home; the other libraries implement it.
`pyssp_sysml` emits the SSP family, `pyfmi_interfaces` emits FMI artifacts
from a parser-free reduction, and `pyfmi_sysml` is the composition layer that
owns the SysML reader and the source-taking FMI commands. The FMI emitter is a
base dependency of `pyssp_workflow`, which imports none of them; the dialect
arrives transitively through `pyssp_sysml` and `pyfmi_interfaces`, and the
composition layer is installed when a fixture drives FMI from SysML.

| Concern | Owner |
|---|---|
| Parse SysML v2 and hold the IR | `pycps_sysml` |
| Markers, roles, and named attributes | `pycps_sysml` |
| Parameters: model, paths, resolution, bindings | `pycps_sysml` |
| Variation: selection, configuration, analysis diagnostics | `pycps_sysml` |
| Constraints: capture and evaluation | `pycps_sysml` |
| SSD, SSV, SSM, SSP emission; SSD→SysML synthesis | `pyssp_sysml` |
| SysML ingestion, one-parse reduction, source-taking FMI commands (`pyfmi-sysml`) | `pyfmi_sysml` |
| FMI 2.0 CS: reduction model, modelDescription, C headers, Modelica connectors, FMI headers, FMU emission | `pyfmi_interfaces` |
| FMI 2.0 documents, codec, validator, archive writer | `pyssp_standard` behind both |

- **Import rule:** consumers import `pycps_sysml` for the dialect. Build
  scripts that emit FMI go through `pyfmi_sysml`, which calls
  `pyfmi_interfaces`; they never call the parser and the emitters separately.
  `pyssp_sysml` and `pyfmi_interfaces` never import each other, and
  `pyfmi_sysml` is the only package that composes them.
- **One dialect:** both the SSP and FMI dialects draw markers, parameters, and
  variation from `pycps_sysml`; `sysmlpy==0.96.4` and
  `pycps-sysml-definitions` are its only runtime dependencies.
- **Exercised here:** `models/ssp/variation_*/build.py` and
  `tests/test_variation_cases.py` use the dialect and selection surface;
  `models/fmu/GainOffset/build.py` loads the canonical FMU architecture once
  through `pyfmi_sysml.load_architecture` and drives its generators onto
  `pyfmi_interfaces`; the SSP build passes that architecture directory as an
  include and embeds the archive under `artifacts/build/GainOffset/`.
- **Standard definitions:** `pycps_sysml_definitions` installs `core.sysml`
  (`PysspCore`), `interop.sysml` (`PyfmiInterop`), and `producers.sysml`
  (`PyfmiProducers`); `pycps_sysml.core_definitions()` re-exports the core path.
  Direct `pycps_sysml.load(model, *includes)` loads the model then its includes;
  the core is one include (`load(dir, core_definitions())` or
  `pyssp --core-definitions`). `pyfmi_sysml.load_architecture(source, includes=...)`
  puts caller roots first, then eagerly appends and deduplicates resolved paths
  for all three standard roots in one low-level load, never an import-triggered
  reload. Storage is package scoped: model definitions keep bare names, other
  packages use `<package>::<name>`; thus the core key is `PysspCore::SspModel`
  while `Definition.name` stays bare. Bare references resolve to qualified keys
  only for exactly one candidate. The fixture check rejects local redeclarations,
  and export excludes included names (`ADR-019`).
