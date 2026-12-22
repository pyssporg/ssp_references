---
id: IMP-115
type: imp
title: Scenario fixture uses the graph builder route
summary: The scenario SSP packages the producer-generated body through the shared graph route
date: 2026-12-22
status: implemented
---

# Scenario fixture uses the graph builder route

## Purpose

Fixture maintainers need the `scenario` fixture to exercise the same `pycps_build` producer path as the other migrated simple fixtures, and the failure to avoid is a second ad hoc packaging path beside the graph route.

---

The item promoted the included `Scenario` FMU part from the FMU-side architecture into the build graph, added the narrow `build_included` escape hatch for included producer definitions, and pointed `ScenarioFmu.source` at the generated archive. The SSP fixture rebuilt `artifacts/build/scenario/scenario.fmu` through `pyfmi_sysml.ScenarioBuilder` and packaged that body; at that point the pinned FMU body remained only as the producer-verification reference. `IMP-117` later removed that reference, and `IMP-118` later folded the FMU-side definitions into the SSP fixture and removed the escape hatch.

Evidence: `python scripts/build_models.py run scenario` rebuilt the tracked baseline through the graph route and changed only the embedded FMU `modelDescription.xml` and `scenario.so`; `pytest -q tests/test_graph_fixture.py tests/test_sysml_fixtures.py tests/test_artifact_corpus.py tests/test_markers.py tests/test_suite_policy.py` passed with 72 passed and 3 skipped; ruff passed for the helper, tests, and scenario build scripts.

The decision is recorded as `DD-026`; `DD-025` remains the adoption record for simple non-variation fixture builds and is refined, not rewritten.
