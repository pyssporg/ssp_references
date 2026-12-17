"""Component tests for the read-only model status entry point.

The module is exercised against synthetic artifacts under ``tmp_path``; no
engine runs and no pyssp import is involved.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from model_status import _load_registry, main
from utils.config import REPO_ROOT


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload) + "\n", encoding="utf-8")


def _write_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x\n", encoding="utf-8")


def _good_model() -> dict:
    return {
        "name": "Good",
        "build": "model",
        "compare_signals": ["y"],
        "cases": [
            {
                "name": "baseline",
                "analysis": "baseline",
                "backends": ["ssp4sim", "omsimulator"],
                "reference_csvs": [
                    {
                        "label": "reference",
                        "path": "models/ssp/Good/references/reference.csv",
                        "gate": False,
                    }
                ],
            }
        ],
    }


def _unbuilt_model() -> dict:
    return {
        "name": "Unbuilt",
        "build": "model",
        "compare_signals": ["y"],
        "cases": [
            {
                "name": "baseline",
                "analysis": "baseline",
                "backends": ["ssp4sim"],
            }
        ],
    }


def _write_registry(root: Path, models: list[dict]) -> Path:
    registry = root / "artifacts" / "simulation_registry.json"
    _write_json(registry, {"models": models})
    return registry


def _build_good(
    root: Path, *, agreement_status: str = "match", write_results: bool = True
) -> None:
    ssp_root = root / "artifacts" / "models" / "Good" / "baseline" / "model"
    _write_file(ssp_root / "SystemStructure.ssd")
    _write_json(
        root / "artifacts" / "analyses" / "Good" / "baseline" / "analysis.json",
        {"analysis": "baseline"},
    )

    simulation_root = root / "artifacts" / "simulation" / "Good" / "baseline"
    _write_json(
        simulation_root / "setup.json",
        {"backends": ["ssp4sim", "omsimulator"]},
    )
    for backend in ("ssp4sim", "omsimulator"):
        if write_results:
            _write_file(simulation_root / backend / "result.csv")
        _write_json(
            simulation_root / backend / "simulation.json",
            {
                "status": "completed",
                "error": None,
                "runtime_s": 0.5,
                "result": "result.csv",
            },
        )

    comparison_root = root / "artifacts" / "comparisons" / "Good" / "baseline"
    _write_json(
        comparison_root / "ssp4sim_vs_omsimulator" / "comparison.json",
        {"agreement": {"status": agreement_status, "reasons": []}},
    )
    for backend in ("ssp4sim", "omsimulator"):
        _write_json(
            comparison_root
            / "references"
            / f"{backend}_vs_reference"
            / "comparison.json",
            {"gate": {"status": "not_evaluated", "reasons": []}},
        )


def _synthetic_repo(root: Path, *, agreement_status: str = "match") -> Path:
    _build_good(root, agreement_status=agreement_status)
    registry = _write_registry(root, [_good_model(), _unbuilt_model()])
    (root / "models" / "ssp" / "ghost").mkdir(parents=True, exist_ok=True)
    return registry


def _guard_model(
    *,
    backends: tuple[str, ...] = ("ssp4sim",),
    expected_aborts: tuple[str, ...] | None = ("ssp4sim",),
) -> dict:
    case: dict = {
        "name": "baseline",
        "analysis": "baseline",
        "backends": list(backends),
    }
    if expected_aborts is not None:
        case["expected_aborts"] = list(expected_aborts)
    return {
        "name": "Guard",
        "build": "model",
        "compare_signals": ["y"],
        "cases": [case],
    }


def _build_guard(
    root: Path,
    *,
    status: str = "aborted",
    expected: bool = True,
    backends: tuple[str, ...] = ("ssp4sim",),
) -> None:
    ssp_root = root / "artifacts" / "models" / "Guard" / "baseline" / "model"
    _write_file(ssp_root / "SystemStructure.ssd")
    _write_json(
        root / "artifacts" / "analyses" / "Guard" / "baseline" / "analysis.json",
        {"analysis": "baseline"},
    )
    simulation_root = root / "artifacts" / "simulation" / "Guard" / "baseline"
    _write_json(simulation_root / "setup.json", {"backends": list(backends)})
    _write_json(
        simulation_root / "ssp4sim" / "simulation.json",
        {
            "status": status,
            "expected": expected,
            "error": "engine aborted" if status == "aborted" else None,
            "runtime_s": None,
            "result": "result.csv",
        },
    )
    for backend in backends:
        if backend == "ssp4sim":
            continue
        _write_file(simulation_root / backend / "result.csv")
        _write_json(
            simulation_root / backend / "simulation.json",
            {
                "status": "completed",
                "error": None,
                "runtime_s": 0.5,
                "result": "result.csv",
            },
        )


def test_states_summary_and_require_complete(tmp_path, capsys) -> None:
    registry = _synthetic_repo(tmp_path)

    assert main(["--registry", str(registry)]) == 0
    table = capsys.readouterr().out
    assert "Good / baseline" in table
    assert "Unbuilt / baseline" in table
    assert "not registered: ghost" in table
    assert "result CSVs: 2/2 present" in table

    assert main(["--registry", str(registry), "--require-complete"]) == 1
    capsys.readouterr()

    assert main(["--registry", str(registry), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert payload["schema"] == 1
    models = {model["name"]: model for model in payload["models"]}
    good = models["Good"]["cases"][0]
    assert good["analysis"] == "baseline"
    assert good["build"] == {
        "state": "ok",
        "ssp_root": "artifacts/models/Good/baseline/model",
        "analysis_root": "artifacts/analyses/Good/baseline",
    }

    backends = {backend["name"]: backend for backend in good["backends"]}
    assert backends["ssp4sim"]["simulation"] == {
        "state": "ok",
        "status": "completed",
        "runtime_s": 0.5,
        "result_csv": "artifacts/simulation/Good/baseline/ssp4sim/result.csv",
        "result_csv_present": True,
        "error": None,
    }
    assert backends["ssp4sim"]["engine_comparisons"] == [
        {
            "engine_a": "ssp4sim",
            "engine_b": "omsimulator",
            "state": "ok",
            "status": "match",
            "reasons": [],
            "manifest": (
                "artifacts/comparisons/Good/baseline/"
                "ssp4sim_vs_omsimulator/comparison.json"
            ),
        }
    ]
    assert backends["omsimulator"]["engine_comparisons"] == []
    for backend in ("ssp4sim", "omsimulator"):
        assert [
            (
                comparison["backend"],
                comparison["label"],
                comparison["state"],
                comparison["status"],
            )
            for comparison in backends[backend]["reference_comparisons"]
        ] == [(backend, "reference", "ok", "not_evaluated")]

    unbuilt = models["Unbuilt"]["cases"][0]
    assert unbuilt["build"] == {
        "state": "missing",
        "ssp_root": "artifacts/models/Unbuilt/baseline/model",
        "analysis_root": "artifacts/analyses/Unbuilt/baseline",
    }
    assert unbuilt["backends"][0]["simulation"]["state"] == "missing"
    assert unbuilt["backends"][0]["simulation"]["status"] is None
    assert unbuilt["backends"][0]["simulation"]["result_csv_present"] is False

    summary = payload["summary"]
    assert summary["models"] == 2
    assert summary["registered_cases"] == 2
    assert summary["builds"] == {"ok": 1, "total": 2}
    assert summary["simulations"] == {"ok": 2, "abort": 0, "failed": 0, "missing": 1}
    assert summary["result_csvs"] == {"present": 2, "total": 2}
    assert summary["agreements"] == {
        "match": 1,
        "mismatch": 0,
        "invalid": 0,
        "not_evaluated": 0,
        "missing": 0,
    }
    assert summary["gates"] == {
        "pass": 0,
        "fail": 0,
        "invalid": 0,
        "not_evaluated": 2,
        "missing": 0,
    }
    assert payload["unregistered_models"] == ["ghost"]


def test_agreement_mismatch_alone_is_not_incomplete(tmp_path, capsys) -> None:
    _build_good(tmp_path, agreement_status="mismatch")
    registry = _write_registry(tmp_path, [_good_model()])

    assert main(["--registry", str(registry), "--require-complete", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert payload["summary"]["agreements"]["mismatch"] == 1
    assert payload["summary"]["agreements"]["missing"] == 0
    assert (
        payload["models"][0]["cases"][0]["backends"][0]["engine_comparisons"][0][
            "status"
        ]
        == "mismatch"
    )


def test_model_filter_limits_selected_models(tmp_path, capsys) -> None:
    registry = _synthetic_repo(tmp_path)

    assert main(["--registry", str(registry), "--model", "Good"]) == 0
    table = capsys.readouterr().out
    assert "Good / baseline" in table
    assert "Unbuilt" not in table

    assert main(["--registry", str(registry), "--model", "Good", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert [model["name"] for model in payload["models"]] == ["Good"]
    assert payload["summary"]["models"] == 1
    assert payload["summary"]["registered_cases"] == 1
    assert payload["summary"]["simulations"] == {"ok": 2, "abort": 0, "failed": 0, "missing": 0}
    assert payload["summary"]["result_csvs"] == {"present": 2, "total": 2}
    assert payload["unregistered_models"] == ["ghost"]


def test_completed_manifest_without_result_csv_is_ok(tmp_path, capsys) -> None:
    _build_good(tmp_path, write_results=False)
    registry = _write_registry(tmp_path, [_good_model()])

    assert main(["--registry", str(registry)]) == 0
    assert "result CSVs: 0/2 present" in capsys.readouterr().out

    assert main(["--registry", str(registry), "--require-complete", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)

    simulations = [
        backend["simulation"]
        for backend in payload["models"][0]["cases"][0]["backends"]
    ]
    assert [simulation["state"] for simulation in simulations] == ["ok", "ok"]
    assert [simulation["result_csv_present"] for simulation in simulations] == [
        False,
        False,
    ]
    assert payload["summary"]["simulations"] == {"ok": 2, "abort": 0, "failed": 0, "missing": 0}
    assert payload["summary"]["result_csvs"] == {"present": 0, "total": 2}


def test_matched_abort_classifies_as_abort(tmp_path, capsys) -> None:
    _build_guard(tmp_path)
    registry = _write_registry(tmp_path, [_guard_model()])

    assert main(["--registry", str(registry), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    simulation = payload["models"][0]["cases"][0]["backends"][0]["simulation"]
    assert simulation["state"] == "abort"
    assert simulation["status"] == "aborted"
    assert simulation["error"] == "engine aborted"
    assert payload["summary"]["simulations"] == {
        "ok": 0,
        "abort": 1,
        "failed": 0,
        "missing": 0,
    }

    assert main(["--registry", str(registry), "--require-complete"]) == 0
    capsys.readouterr()

    assert main(["--registry", str(registry), "--compatibility"]) == 0
    block = capsys.readouterr().out
    assert (
        "| Engine | Models | Cases | Ok | Missing | Abort | Ref ok | "
        "Ref fail | Ref N/E |"
    ) in block
    assert "| ssp4sim | 1 | 1 | 0 | 0 | 1 | 0 | 0 | 0 |" in block
    for line in block.splitlines():
        if line.startswith("|"):
            assert len(line) <= 80, line


def test_matched_abort_with_completed_peer_is_complete(tmp_path, capsys) -> None:
    backends = ("ssp4sim", "omsimulator")
    _build_guard(tmp_path, backends=backends)
    registry = _write_registry(
        tmp_path, [_guard_model(backends=backends)]
    )

    assert main(["--registry", str(registry), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    states = [
        backend["simulation"]["state"]
        for backend in payload["models"][0]["cases"][0]["backends"]
    ]
    assert states == ["abort", "ok"]

    assert main(["--registry", str(registry), "--require-complete"]) == 0
    capsys.readouterr()

    assert main(["--registry", str(registry), "--markdown"]) == 0
    markdown = capsys.readouterr().out
    assert "| Guard / baseline | ok | abort | ok |" in markdown
    assert "| Guard / baseline | - | - |" in markdown


def test_undeclared_abort_is_failed(tmp_path, capsys) -> None:
    _build_guard(tmp_path)
    registry = _write_registry(tmp_path, [_guard_model(expected_aborts=None)])

    assert main(["--registry", str(registry), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    simulation = payload["models"][0]["cases"][0]["backends"][0]["simulation"]
    assert simulation["state"] == "failed"
    assert payload["summary"]["simulations"] == {
        "ok": 0,
        "abort": 0,
        "failed": 1,
        "missing": 0,
    }
    assert main(["--registry", str(registry), "--require-complete"]) == 1


def test_declared_expected_backend_that_completes_is_failed(tmp_path, capsys) -> None:
    _build_guard(tmp_path, status="completed", expected=False)
    registry = _write_registry(tmp_path, [_guard_model()])

    assert main(["--registry", str(registry), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    simulation = payload["models"][0]["cases"][0]["backends"][0]["simulation"]
    assert simulation["state"] == "failed"
    assert payload["summary"]["simulations"] == {
        "ok": 0,
        "abort": 0,
        "failed": 1,
        "missing": 0,
    }
    assert main(["--registry", str(registry), "--require-complete"]) == 1


def test_unmatched_filters_raise_value_error(tmp_path) -> None:
    registry = _synthetic_repo(tmp_path)

    with pytest.raises(ValueError, match="Bogus"):
        main(["--registry", str(registry), "--model", "Bogus"])
    with pytest.raises(ValueError, match="Nope"):
        main(["--registry", str(registry), "--case", "Nope"])


def test_markdown_report_has_rows_and_gates(tmp_path, capsys) -> None:
    registry = _synthetic_repo(tmp_path)

    assert main(["--registry", str(registry), "--markdown"]) == 0
    markdown = capsys.readouterr().out

    assert "<!-- GENERATED FILE — do not edit." in markdown
    assert "python3 scripts/model_status.py --markdown > models/STATUS.md" in markdown
    assert "| Model / case | Build | ssp4sim | omsimulator |" in markdown
    assert "| Good / baseline | ok | ok | ok |" in markdown
    assert "## Engine agreement" in markdown
    assert "## Reference gates" in markdown
    assert "| Good / baseline | ssp4sim~omsimulator | match |" in markdown
    assert "| Good / baseline | ssp4sim~reference | not_evaluated |" in markdown
    assert "| Unbuilt / baseline | missing | missing | - |" in markdown
    assert "| Unbuilt / baseline | - | - |" in markdown
    assert "- Not registered: ghost" in markdown


# The catalog and the registry are two views of the same model set; the
# README table is hand-written, so this pins it to artifacts/simulation_registry.json.
BACKENDS = {"ssp4sim": "ssp4sim", "omsimulator": "OMSimulator", "fmpy": "FMPy"}
BACKEND_ORDER = ("ssp4sim", "omsimulator", "fmpy")
FIXTURE_TIERS = {"Smoke", "Behavioral", "Regression", "Build-level"}


def _readme_text() -> str:
    return (REPO_ROOT / "models" / "README.md").read_text(encoding="utf-8")


def _section(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def _table_rows(section: str) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in section.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if not cells or cells[0] == "Model" or set(cells[0]) <= {"-", ":"}:
            continue
        rows.append(cells)
    return rows


def test_catalog_rows_match_the_registry() -> None:
    catalog = _section(_readme_text(), "## SSP Fixtures", "## FMU Building Blocks")
    rows: dict[str, tuple[str, str]] = {}
    for cells in _table_rows(catalog):
        assert len(cells) == 3, cells
        name, backends, tier = cells
        assert name not in rows, f"duplicate catalog row: {name}"
        rows[name] = (backends, tier)

    registry = _load_registry(REPO_ROOT / "artifacts" / "simulation_registry.json")
    expected: dict[str, str] = {}
    for model in registry:
        present = {
            backend for case in model.cases for backend in case.backends
        }
        expected[model.name] = ", ".join(
            BACKENDS[backend] for backend in BACKEND_ORDER if backend in present
        )
    for path in sorted((REPO_ROOT / "models" / "ssp").iterdir()):
        if path.is_dir() and path.name != "__pycache__" and path.name not in expected:
            expected[path.name] = "Not registered"

    assert set(rows) == set(expected)
    for name, backends in expected.items():
        assert rows[name][0] == backends, name
        assert rows[name][1] in FIXTURE_TIERS, name


def test_fmu_table_lists_every_block() -> None:
    section = _section(
        _readme_text(), "## FMU Building Blocks", "## Fixture Tiers"
    )
    names = [
        match.group(1)
        for match in re.finditer(r"^\|\s*\[([^\]]+)\]", section, re.MULTILINE)
    ]
    expected = sorted(
        path.name
        for path in (REPO_ROOT / "models" / "fmu").iterdir()
        if path.is_dir() and path.name != "__pycache__"
    )
    assert sorted(names) == expected


def test_readme_relative_links_resolve() -> None:
    base = REPO_ROOT / "models"
    for target in re.findall(r"\]\(([^)\s]+)\)", _readme_text()):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        path = base / target.split("#", 1)[0]
        assert path.exists(), target


def test_status_tables_fit_eighty_columns() -> None:
    status_path = REPO_ROOT / "models" / "STATUS.md"
    for line in status_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            # 82 allows the longest model/case label plus an engine-pair verdict.
            assert len(line) <= 82, line


def test_committed_markdown_is_current(capsys) -> None:
    status_path = REPO_ROOT / "models" / "STATUS.md"

    assert main(["--markdown"]) == 0
    generated = capsys.readouterr().out
    committed = status_path.read_text(encoding="utf-8")

    assert generated == committed, (
        "models/STATUS.md is out of date; regenerate it with:\n"
        "    python3 scripts/model_status.py --markdown > models/STATUS.md"
    )


COMPATIBILITY_BEGIN = "<!-- BEGIN GENERATED ENGINE COMPATIBILITY"
COMPATIBILITY_END = "<!-- END GENERATED ENGINE COMPATIBILITY -->"


def test_committed_compatibility_block_is_current(capsys) -> None:
    page = (REPO_ROOT / "FMI-COMPATIBILITY.md").read_text(encoding="utf-8")
    start = page.find(COMPATIBILITY_BEGIN)
    end = page.find(COMPATIBILITY_END)
    assert 0 <= start < end, "FMI-COMPATIBILITY.md lost its generated block markers"
    committed = page[start : end + len(COMPATIBILITY_END)]

    assert main(["--compatibility"]) == 0
    generated = capsys.readouterr().out.rstrip("\n")

    assert committed == generated, (
        "the engine table in FMI-COMPATIBILITY.md is out of date; regenerate it "
        "with:\n    python3 scripts/model_status.py --compatibility"
    )


def test_compatibility_table_fits_eighty_columns() -> None:
    page = (REPO_ROOT / "FMI-COMPATIBILITY.md").read_text(encoding="utf-8")
    start = page.find(COMPATIBILITY_BEGIN)
    end = page.find(COMPATIBILITY_END)
    for line in page[start:end].splitlines():
        if line.startswith("|"):
            assert len(line) <= 80, line
