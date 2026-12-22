---
id: IMP-116
type: imp
title: Producer markers ship in PyfmiProducers
summary: CsvComponent and ScenarioComponent load through the shared producer vocabulary
date: 2026-12-22
status: implemented
---

# Producer markers ship in PyfmiProducers

## Purpose

Fixture authors and builder maintainers need one shared home for the producer markers used by `pyfmi_sysml`, and the failure to avoid is copied empty marker declarations drifting between fixtures.

---

The item added `producers.sysml` (`package PyfmiProducers`) to `pycps_sysml_definitions`, carrying `CsvComponent` and `ScenarioComponent`. Consumers include the vocabulary only when the model imports `PyfmiProducers`: `pyfmi_sysml` gained a conditional include root and `producers_definitions()`, and `scripts/graph_fixture.py` applies the same policy for direct `pycps_sysml` loads. The two fixture-local marker declarations were removed.

Evidence: `pycps_sysml_definitions` tests passed with 7 passed; `pyfmi_sysml` targeted producer/definition tests passed with 37 passed and the `not slow` suite passed with 352 passed; `ssp_references` targeted suite passed with 72 passed; `ruff check src tests` passed in both owning repos.

The decision is recorded as `DD-027`. Producer markers are intentionally not in `PysspCore`, so artifact-independent consumers do not inherit FMI producer vocabulary.
