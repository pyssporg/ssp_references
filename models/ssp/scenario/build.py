#!/usr/bin/env python3
"""Build the exported scenario model and its baseline analysis.

The FMU definitions and system composition live in
``architecture/scenario.sysml``; the ``scenario.txt`` producer input lives
beside that file. The build runs ``pyfmi_sysml.ScenarioBuilder`` on the
generated FMU from ``scenario.txt`` and packages it in the SSP. This directory
authors the model-owned ScenarioSet.
The exported model already carries the SSV and the inline mapping, so the
build applies no analysis scenario.
"""

from __future__ import annotations

import sys
from pathlib import Path

from pyssp_workflow.authoring import create_builder_registry, report_builds

MODEL_DIR = Path(__file__).resolve().parent
REPO_ROOT = Path(__file__).resolve().parents[3]
SCENARIO_FILE = MODEL_DIR / "architecture" / "scenario.txt"
SCENARIO_GUID = "9524b75e-dc71-47cd-a02f-e22b95a3f76d"
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from graph_fixture import build_graph_fixture

if __name__ == "__main__":
    registry = create_builder_registry()
    builds = build_graph_fixture(
        model_dir=MODEL_DIR,
        repo_root=REPO_ROOT,
        registry=registry,
        analyses=("baseline",),
        builder_options={
            "Scenario": {
                "scenario_path": str(SCENARIO_FILE),
                "guid": SCENARIO_GUID,
            }
        },
    )
    raise SystemExit(report_builds(builds))
