---
id: IMP-117
type: imp
title: Scenario fixture drops the pinned producer reference
summary: The generated scenario FMU is the only fixture body; no checked-in reference remains
date: 2026-12-22
status: implemented
---

# Scenario fixture drops the pinned producer reference

## Purpose

Fixture maintainers need one scenario producer path and no stale checked-in FMU body, and the failure to avoid is comparing new builds against a legacy artifact the fixture no longer ships.

---

The item deleted the legacy pinned FMU tree and its verify-only build wrapper. At that point the fixture kept `scenario.txt` and `architecture/Scenario.sysml:1` as the inputs to `pyfmi_sysml.ScenarioBuilder`, and the SSP build packaged the generated archive. The verify-only trajectory comparison against the legacy body is gone with the wrapper. `IMP-118` later folded those inputs into the SSP fixture and removed the included-producer promotion.

Evidence: `python scripts/build_models.py run scenario` built the baseline through the SSP route; `pytest tests/test_graph_fixture.py tests/test_sysml_fixtures.py tests/test_sysml_standard.py tests/test_model_status.py tests/test_artifact_corpus.py tests/test_markers.py tests/test_suite_policy.py -q` passed with 162 passed and 3 skipped; `repos/pyfmi_scenario/tests/unit/test_model_description.py:37` passed with 6 passed and 1 skipped; `ruff check tests scripts` passed.

The decision is recorded as `DD-028`; it closes the caveat in `DD-026` while keeping the generated-body route.
