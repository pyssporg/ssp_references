#!/usr/bin/env python3
"""Build pyfmi_csv_source_sink and its baseline analysis.

The SysML authors the composition, the ``System`` scenario, and the baseline
experiment. The CsvSource FMU is generated from ``input/signals.csv`` at the
explicit ``CsvSourceFmu.source`` location and packaged by the export.
"""

from __future__ import annotations

from pathlib import Path

from pyfmi_csv.packaging import package_fmu_from_csv
from pyssp_workflow.authoring import build_fixture, report_builds

REPO_ROOT = Path(__file__).resolve().parents[3]

SOURCE_CSV = Path(__file__).resolve().parent / "input" / "signals.csv"
CSV_SOURCE_FMU = (
    REPO_ROOT / "artifacts" / "build" / "pyfmi_csv_source_sink" / "CsvSource.fmu"
)


if __name__ == "__main__":
    package_fmu_from_csv(SOURCE_CSV, CSV_SOURCE_FMU, "CsvSource")
    builds = build_fixture(
        model_dir=Path(__file__).resolve().parent,
        repo_root=REPO_ROOT,
        analyses=("baseline",),
    )
    raise SystemExit(report_builds(builds))
