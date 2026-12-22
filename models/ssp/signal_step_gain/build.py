#!/usr/bin/env python3
"""Build the exported signal_step_gain model and its baseline analysis.

Parameter form: one root external SSV+SSM binding bound after the model build.
"""

from __future__ import annotations

import sys
from pathlib import Path

from pyssp_workflow.authoring import create_builder_registry, report_builds
from pyssp_workflow.binding import bind
from pyssp_workflow.analysis import read_scenario

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from graph_fixture import build_graph_fixture

if __name__ == "__main__":
    registry = create_builder_registry()
    builds = build_graph_fixture(
        model_dir=Path(__file__).resolve().parent,
        repo_root=REPO_ROOT,
        registry=registry,
        analyses=("baseline",),
    )
    scenario = read_scenario(builds["baseline"].descriptor)
    bind(builds["baseline"], scenario.ssv_path, ssm=scenario.ssm_path)
    raise SystemExit(report_builds(builds))
