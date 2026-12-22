#!/usr/bin/env python3
"""Build pyfmi_csv_source_sink and its baseline analysis.

The SysML authors the composition, the ``System`` scenario, and the baseline
experiment. The CsvSource FMU is generated from ``input/signals.csv`` at the
explicit ``CsvSourceFmu.source`` location and packaged by the export.
"""

from __future__ import annotations

import sys
from pathlib import Path

from pyssp_workflow.authoring import create_builder_registry, report_builds

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from graph_fixture import build_graph_fixture

SOURCE_CSV = Path(__file__).resolve().parent / "input" / "signals.csv"


if __name__ == "__main__":
    registry = create_builder_registry()
    builds = build_graph_fixture(
        model_dir=Path(__file__).resolve().parent,
        repo_root=REPO_ROOT,
        registry=registry,
        analyses=("baseline",),
        builder_options={"CsvSource": {"csv_path": str(SOURCE_CSV)}},
    )
    raise SystemExit(report_builds(builds))
