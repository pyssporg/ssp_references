---
id: IMP-118
type: imp
title: Scenario fixture folds the FMU-side source into the SSP root
summary: Scenario definitions and producer input live in one architecture root; the FMU-side directory is gone
date: 2026-12-22
status: implemented
---

# Scenario fixture folds the FMU-side source into the SSP root

## Purpose

Fixture maintainers need one scenario fixture root and no vestigial two-root build path, and the failure to avoid is a marker shared in name but duplicated by an included-definition special case.

---

The item moved the FMU-side declarations to `architecture/01-scenario-fmu.sysml:1` and the producer input to `architecture/scenario.txt:1`. The `models/fmu/scenario/` directory and its FIXTURE note were removed, with the durable facts folded into the SSP fixture note. The `Scenario` part is now an ordinary model-root producer node, so the graph helper no longer carries the included-producer promotion.

Evidence: `python scripts/build_models.py run scenario` built the baseline through the SSP route; `pytest tests/test_graph_fixture.py tests/test_sysml_fixtures.py tests/test_sysml_standard.py tests/test_model_status.py tests/test_artifact_corpus.py tests/test_markers.py tests/test_suite_policy.py -q` passed with 160 passed and 3 skipped; `ruff check tests scripts` passed.

The decision is recorded as `DD-029`; `PyfmiProducers::ScenarioComponent` remains the shared builder marker.
