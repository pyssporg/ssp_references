"""Component tests for the read-only model status entry point.

The module is exercised against synthetic artifacts under ``tmp_path``; no
engine runs and no pyssp import is involved.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from model_status import main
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
    root: Path, *, gate_status: str = "pass", write_results: bool = True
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
        {"gate": {"status": gate_status, "reasons": []}},
    )
    for backend in ("ssp4sim", "omsimulator"):
        _write_json(
            comparison_root
            / "references"
            / f"{backend}_vs_reference"
            / "comparison.json",
            {"gate": {"status": "not_evaluated", "reasons": []}},
        )


def _synthetic_repo(root: Path, *, gate_status: str = "pass") -> Path:
    _build_good(root, gate_status=gate_status)
    registry = _write_registry(root, [_good_model(), _unbuilt_model()])
    (root / "models" / "ssp" / "ghost").mkdir(parents=True, exist_ok=True)
    return registry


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
            "reference": "ssp4sim",
            "candidate": "omsimulator",
            "state": "ok",
            "status": "pass",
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
    assert summary["simulations"] == {"ok": 2, "failed": 0, "missing": 1}
    assert summary["result_csvs"] == {"present": 2, "total": 2}
    assert summary["gates"] == {
        "pass": 1,
        "fail": 0,
        "invalid": 0,
        "not_evaluated": 0,
        "missing": 0,
    }
    assert summary["references"] == {
        "pass": 0,
        "fail": 0,
        "invalid": 0,
        "not_evaluated": 2,
        "missing": 0,
    }
    assert payload["unregistered_models"] == ["ghost"]


def test_gate_fail_alone_is_not_incomplete(tmp_path, capsys) -> None:
    _build_good(tmp_path, gate_status="fail")
    registry = _write_registry(tmp_path, [_good_model()])

    assert main(["--registry", str(registry), "--require-complete", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert payload["summary"]["gates"]["fail"] == 1
    assert payload["summary"]["gates"]["missing"] == 0
    assert (
        payload["models"][0]["cases"][0]["backends"][0]["engine_comparisons"][0][
            "status"
        ]
        == "fail"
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
    assert payload["summary"]["simulations"] == {"ok": 2, "failed": 0, "missing": 0}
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
    assert payload["summary"]["simulations"] == {"ok": 2, "failed": 0, "missing": 0}
    assert payload["summary"]["result_csvs"] == {"present": 0, "total": 2}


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
    assert "| Good / baseline | ssp4sim~omsimulator=pass |" in markdown
    assert "ssp4sim~reference=not_evaluated" in markdown
    assert "| Unbuilt / baseline | missing | missing | - |" in markdown
    assert "- Not registered: ghost" in markdown


def test_committed_markdown_is_current(capsys) -> None:
    status_path = REPO_ROOT / "models" / "STATUS.md"

    assert main(["--markdown"]) == 0
    generated = capsys.readouterr().out
    committed = status_path.read_text(encoding="utf-8")

    assert generated == committed, (
        "models/STATUS.md is out of date; regenerate it with:\n"
        "    python3 scripts/model_status.py --markdown > models/STATUS.md"
    )
