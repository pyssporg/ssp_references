#!/usr/bin/env python3
"""Report what is built, simulated, and gated without running anything.

Reads the simulation registry and the artifacts on disk. It is deliberately
stdlib-only (plus the repo-local :mod:`workflow.layout` and
:mod:`utils.config`): status is a filesystem and JSON question, so a bare
``python3`` can answer it even when the pyssp/SysML stack is not installed.

The registry schema is re-declared locally because :mod:`workflow.registry`
imports :mod:`workflow.criteria`, which imports the pyssp stack. This module reads
the same JSON with a stdlib-only view.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from utils.config import REPO_ROOT
from workflow.layout import ArtifactLayout


@dataclass(frozen=True)
class RegistryReference:
    label: str
    gate: bool = True


@dataclass(frozen=True)
class RegistryCase:
    name: str
    backends: tuple[str, ...]
    analysis: str | None = None
    references: tuple[RegistryReference, ...] = ()
    expected_aborts: tuple[str, ...] = ()


@dataclass(frozen=True)
class RegistryModel:
    name: str
    build: str | None
    cases: tuple[RegistryCase, ...]


@dataclass(frozen=True)
class BuildStatus:
    state: str
    ssp_root: Path
    analysis_root: Path | None


@dataclass(frozen=True)
class SimulationStatus:
    state: str
    status: str | None
    runtime_s: float | None
    result_csv: Path
    result_csv_present: bool
    error: str | None


@dataclass(frozen=True)
class EngineComparison:
    engine_a: str
    engine_b: str
    manifest: Path
    status: str | None
    reasons: tuple[str, ...] = ()

    @property
    def state(self) -> str:
        # ``ok`` means the comparison was recorded; the gate verdict is
        # ``status``. A missing manifest is a completion failure, a recorded
        # fail/invalid verdict is evidence and is not (see --require-complete).
        return "missing" if self.status is None else "ok"


@dataclass(frozen=True)
class ReferenceComparison:
    backend: str
    label: str
    manifest: Path
    status: str | None
    reasons: tuple[str, ...] = ()

    @property
    def state(self) -> str:
        return "missing" if self.status is None else "ok"


@dataclass(frozen=True)
class BackendStatus:
    name: str
    simulation: SimulationStatus
    engine_comparisons: tuple[EngineComparison, ...] = ()
    reference_comparisons: tuple[ReferenceComparison, ...] = ()


@dataclass(frozen=True)
class CaseStatus:
    name: str
    analysis: str | None
    references: tuple[RegistryReference, ...]
    build: BuildStatus
    backends: tuple[BackendStatus, ...]


@dataclass(frozen=True)
class ModelStatus:
    name: str
    cases: tuple[CaseStatus, ...]


def _read_json(path: Path) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _load_registry(path: Path) -> tuple[RegistryModel, ...]:
    data = _read_json(path)
    if data is None:
        raise FileNotFoundError(f"Registry not found or unreadable: {path}")

    models: list[RegistryModel] = []
    for raw_model in data.get("models", []):
        cases: list[RegistryCase] = []
        for raw_case in raw_model.get("cases", []):
            # The loader lowercases backend names as well (registry.py:38-40).
            backends = tuple(
                str(backend).lower() for backend in raw_case.get("backends", [])
            )
            expected_aborts = tuple(
                str(backend).lower()
                for backend in raw_case.get("expected_aborts", [])
            )
            references = tuple(
                RegistryReference(
                    label=str(reference["label"]),
                    gate=bool(reference.get("gate", True)),
                )
                for reference in raw_case.get("reference_csvs", [])
            )
            cases.append(
                RegistryCase(
                    name=str(raw_case["name"]),
                    backends=backends,
                    analysis=(
                        str(raw_case["analysis"])
                        if raw_case.get("analysis") is not None
                        else None
                    ),
                    references=references,
                    expected_aborts=expected_aborts,
                )
            )
        models.append(
            RegistryModel(
                name=str(raw_model["name"]),
                build=(
                    str(raw_model["build"])
                    if raw_model.get("build") is not None
                    else None
                ),
                cases=tuple(cases),
            )
        )
    return tuple(models)


def _select(
    models: tuple[RegistryModel, ...],
    model_names: Sequence[str] | None,
    case_names: Sequence[str] | None,
) -> tuple[RegistryModel, ...]:
    model_filter = set(model_names or ())
    case_filter = set(case_names or ())
    selected: list[RegistryModel] = []
    for model in models:
        if model_filter and model.name not in model_filter:
            continue
        cases = tuple(
            case
            for case in model.cases
            if not case_filter or case.name in case_filter
        )
        if cases:
            selected.append(RegistryModel(model.name, model.build, cases))
    return tuple(selected)


def _layout(
    model: RegistryModel, case: RegistryCase, artifacts_root: Path
) -> ArtifactLayout:
    return ArtifactLayout.for_case(
        model.name,
        case.name,
        artifacts_root=artifacts_root,
        build_name=model.build,
        analysis_name=case.analysis,
    )


def _build_status(case: RegistryCase, layout: ArtifactLayout) -> BuildStatus:
    state = "missing"
    if layout.system_structure_path.is_file():
        descriptor = layout.analysis_descriptor_path
        # Only a registered analysis needs its descriptor; a model build alone
        # still has an analyses directory but does not require one.
        if case.analysis is not None and descriptor is not None and not descriptor.is_file():
            state = "incomplete"
        else:
            state = "ok"
    return BuildStatus(
        state=state,
        ssp_root=layout.ssp_root,
        analysis_root=layout.analysis_root,
    )


def _simulation_status(
    layout: ArtifactLayout, backend: str, expected_aborts: tuple[str, ...]
) -> SimulationStatus:
    manifest = layout.simulation_manifest_path(backend)
    result_path = layout.simulation_result_path(backend)
    if not manifest.is_file():
        return SimulationStatus(
            "missing", None, None, result_path, result_path.is_file(), None
        )

    data = _read_json(manifest)
    if data is None:
        return SimulationStatus(
            "failed",
            None,
            None,
            result_path,
            result_path.is_file(),
            "unreadable simulation manifest",
        )

    status = str(data.get("status", "completed"))
    error = data.get("error")
    runtime_s = data.get("runtime_s")
    recorded_result = data.get("result")
    if recorded_result:
        candidate = Path(str(recorded_result))
        result_path = candidate if candidate.is_absolute() else manifest.parent / candidate

    declared_abort = backend in expected_aborts
    if status == "aborted" and declared_abort:
        state = "abort"
    elif status == "completed" and not error and not declared_abort:
        state = "ok"
    else:
        state = "failed"
    return SimulationStatus(
        state, status, runtime_s, result_path, result_path.is_file(), error
    )


def _comparison_status(
    manifest: Path, key: str
) -> tuple[str | None, tuple[str, ...]]:
    if not manifest.is_file():
        return None, ()
    data = _read_json(manifest)
    if data is None:
        return None, ()
    verdict = data.get(key) or {}
    status = verdict.get("status")
    reasons = tuple(str(reason) for reason in verdict.get("reasons", []))
    return (str(status) if status is not None else "not_evaluated"), reasons


def _backend_order(case: RegistryCase, layout: ArtifactLayout) -> tuple[str, ...]:
    registered = case.backends
    setup = _read_json(layout.setup_manifest_path)
    if setup is not None:
        setup_backends = tuple(
            str(backend).lower() for backend in setup.get("backends", [])
        )
        if setup_backends:
            ordered = [backend for backend in setup_backends if backend in registered]
            ordered.extend(
                backend for backend in registered if backend not in ordered
            )
            return tuple(ordered)
    return registered


def _case_status(
    model: RegistryModel, case: RegistryCase, artifacts_root: Path
) -> CaseStatus:
    layout = _layout(model, case, artifacts_root)
    ordered = _backend_order(case, layout)
    simulations = {
        backend: _simulation_status(layout, backend, case.expected_aborts)
        for backend in ordered
    }
    ran = tuple(
        backend
        for backend in ordered
        if layout.simulation_manifest_path(backend).is_file()
        and simulations[backend].state != "abort"
    )

    engine_comparisons: list[EngineComparison] = []
    for index, reference in enumerate(ran):
        for candidate in ran[index + 1:]:
            manifest = layout.comparison_manifest_path(reference, candidate)
            status, reasons = _comparison_status(manifest, "agreement")
            engine_comparisons.append(
                EngineComparison(
                    engine_a=reference,
                    engine_b=candidate,
                    manifest=manifest,
                    status=status,
                    reasons=reasons,
                )
            )

    reference_comparisons: dict[str, list[ReferenceComparison]] = {}
    for backend in ran:
        entries: list[ReferenceComparison] = []
        for reference in case.references:
            manifest = layout.reference_comparison_manifest_path(
                backend, reference.label
            )
            status, reasons = _comparison_status(manifest, "gate")
            entries.append(
                ReferenceComparison(
                    backend=backend,
                    label=reference.label,
                    manifest=manifest,
                    status=status,
                    reasons=reasons,
                )
            )
        reference_comparisons[backend] = entries

    backends = tuple(
        BackendStatus(
            name=backend,
            simulation=simulations[backend],
            engine_comparisons=tuple(
                comparison
                for comparison in engine_comparisons
                if comparison.engine_a == backend
            ),
            reference_comparisons=tuple(
                reference_comparisons.get(backend, ())
            ),
        )
        for backend in ordered
    )
    return CaseStatus(
        name=case.name,
        analysis=case.analysis,
        references=case.references,
        build=_build_status(case, layout),
        backends=backends,
    )


def _summary(
    model_statuses: tuple[ModelStatus, ...],
    unregistered_models: tuple[str, ...],
) -> dict[str, object]:
    cases = [case for model in model_statuses for case in model.cases]
    simulations = {"ok": 0, "abort": 0, "failed": 0, "missing": 0}
    result_csvs = {"present": 0, "total": 0}
    agreements = {
        "match": 0,
        "mismatch": 0,
        "invalid": 0,
        "not_evaluated": 0,
        "missing": 0,
    }
    gates = {"pass": 0, "fail": 0, "invalid": 0, "not_evaluated": 0, "missing": 0}

    for case in cases:
        for backend in case.backends:
            simulations[backend.simulation.state] += 1
            if backend.simulation.state != "missing":
                result_csvs["total"] += 1
                if backend.simulation.result_csv_present:
                    result_csvs["present"] += 1
            for comparison in backend.engine_comparisons:
                agreements[comparison.status or "missing"] += 1
            for comparison in backend.reference_comparisons:
                gates[comparison.status or "missing"] += 1

    return {
        "models": len(model_statuses),
        "registered_cases": len(cases),
        "builds": {
            "ok": sum(1 for case in cases if case.build.state == "ok"),
            "total": len(cases),
        },
        "simulations": simulations,
        "result_csvs": result_csvs,
        "agreements": agreements,
        "gates": gates,
        "unregistered_models": list(unregistered_models),
    }


def _unregistered_models(
    repo_root: Path, registry_models: tuple[RegistryModel, ...]
) -> tuple[str, ...]:
    ssp_root = repo_root / "models" / "ssp"
    if not ssp_root.is_dir():
        return ()
    registered = {model.name for model in registry_models}
    return tuple(
        sorted(
            path.name
            for path in ssp_root.iterdir()
            if path.is_dir() and path.name not in registered
        )
    )


def _is_complete(model_statuses: tuple[ModelStatus, ...]) -> bool:
    for model in model_statuses:
        for case in model.cases:
            if case.build.state != "ok":
                return False
            for backend in case.backends:
                if backend.simulation.state not in ("ok", "abort"):
                    return False
                if any(
                    comparison.state == "missing"
                    for comparison in backend.engine_comparisons
                ):
                    return False
                if any(
                    comparison.state == "missing"
                    for comparison in backend.reference_comparisons
                ):
                    return False
    return True


def _relative(repo_root: Path, path: Path) -> str:
    try:
        return path.relative_to(repo_root).as_posix()
    except ValueError:
        return path.as_posix()


def _display_rows(
    model_statuses: tuple[ModelStatus, ...],
) -> tuple[tuple[str, ...], list[tuple[str, str, dict[str, str], str | None, str | None]]]:
    columns: list[str] = []
    rows: list[tuple[str, str, dict[str, str], str | None, str | None]] = []
    for model in model_statuses:
        for case in model.cases:
            for backend in case.backends:
                if backend.name not in columns:
                    columns.append(backend.name)
    for model in model_statuses:
        for case in model.cases:
            cells = {backend.name: backend.simulation.state for backend in case.backends}
            build = case.build.state
            gates: str | None = None
            if len(case.backends) >= 2:
                entries = [
                    comparison
                    for backend in case.backends
                    for comparison in backend.engine_comparisons
                ]
                gates = ", ".join(
                    f"{comparison.engine_a}~{comparison.engine_b}="
                    f"{comparison.status or 'missing'}"
                    for comparison in entries
                ) or "-"
            references: str | None = None
            if case.references:
                entries = [
                    comparison
                    for backend in case.backends
                    for comparison in backend.reference_comparisons
                ]
                references = ", ".join(
                    f"{comparison.backend}~{comparison.label}="
                    f"{comparison.status or 'missing'}"
                    for comparison in entries
                ) or "-"
            rows.append(
                (
                    f"{model.name} / {case.name}",
                    build,
                    cells,
                    gates,
                    references,
                )
            )
    return tuple(columns), rows


def _print_table(
    model_statuses: tuple[ModelStatus, ...], summary: dict[str, object]
) -> None:
    columns, rows = _display_rows(model_statuses)
    label_width = max([len("MODEL / CASE")] + [len(row[0]) for row in rows])
    build_width = max([len("BUILD")] + [len(row[1]) for row in rows])
    widths = {
        column: max(
            [len(column)]
            + [len(row[2].get(column, "-")) for row in rows]
        )
        for column in columns
    }

    header = [f"{'MODEL / CASE':<{label_width}}", f"{'BUILD':<{build_width}}"]
    header.extend(f"{column:<{widths[column]}}" for column in columns)
    print("  ".join(header).rstrip())

    for label, build, cells, gates, references in rows:
        line = [f"{label:<{label_width}}", f"{build:<{build_width}}"]
        line.extend(
            f"{cells.get(column, '-'):<{widths[column]}}" for column in columns
        )
        print("  ".join(line).rstrip())
        if gates is not None:
            print(f"    gates: {gates}")
        if references is not None:
            print(f"    refs:  {references}")

    print()
    print(
        f"{summary['models']} models, {summary['registered_cases']} registered cases"
    )
    builds = summary["builds"]
    print(f"builds: {builds['ok']}/{builds['total']} ok")
    simulations = summary["simulations"]
    print(
        f"simulations: {simulations['ok']} ok, {simulations['abort']} abort, "
        f"{simulations['failed']} failed, {simulations['missing']} missing"
    )
    result_csvs = summary["result_csvs"]
    print(f"result CSVs: {result_csvs['present']}/{result_csvs['total']} present")
    agreements = summary["agreements"]
    print(
        f"agreements: {agreements['match']} match, "
        f"{agreements['mismatch']} mismatch, {agreements['invalid']} invalid, "
        f"{agreements['not_evaluated']} not-evaluated, "
        f"{agreements['missing']} missing"
    )
    gates = summary["gates"]
    print(
        f"gates: {gates['pass']} pass, {gates['fail']} fail, "
        f"{gates['invalid']} invalid, {gates['not_evaluated']} not-evaluated, "
        f"{gates['missing']} missing"
    )
    unregistered = summary["unregistered_models"]
    if unregistered:
        print(f"not registered: {', '.join(unregistered)}")


def _verdict_rows(
    model_statuses: tuple[ModelStatus, ...],
) -> tuple[list[tuple[str, str, str]], list[tuple[str, str, str]]]:
    """Agreement and gate tables as one row per comparison.

    The wide two-column form put every engine pair and every reference verdict
    in one cell, which produced 285-character rows. One row per comparison
    keeps a verdict readable at 80 columns and loses no pair.
    """
    engine_rows: list[tuple[str, str, str]] = []
    reference_rows: list[tuple[str, str, str]] = []
    for model in model_statuses:
        for case in model.cases:
            label = f"{model.name} / {case.name}"
            pairs = [
                comparison
                for backend in case.backends
                for comparison in backend.engine_comparisons
            ]
            if pairs:
                engine_rows.extend(
                    (
                        label,
                        f"{comparison.engine_a}~{comparison.engine_b}",
                        comparison.status or "missing",
                    )
                    for comparison in pairs
                )
            else:
                engine_rows.append((label, "-", "-"))

            references = [
                comparison
                for backend in case.backends
                for comparison in backend.reference_comparisons
            ]
            if references:
                reference_rows.extend(
                    (
                        label,
                        f"{comparison.backend}~{comparison.label}",
                        comparison.status or "missing",
                    )
                    for comparison in references
                )
            elif case.references:
                reference_rows.append((label, "-", "-"))
    return engine_rows, reference_rows


_ENGINE_ORDER = ("ssp4sim", "omsimulator", "fmpy")


def _engine_key(name: str) -> tuple[int, str]:
    return (
        _ENGINE_ORDER.index(name) if name in _ENGINE_ORDER else len(_ENGINE_ORDER),
        name,
    )


def _engine_rows(
    model_statuses: tuple[ModelStatus, ...],
) -> tuple[
    list[tuple[str, int, int, int, int, int, int, int, int]],
    list[tuple[str, int, int, int]],
]:
    """Per-engine and per-pair totals, for the compatibility page.

    Compatibility is reported at engine level: how many registered cases each
    engine ran, and how the reference gates and engine-to-engine comparisons
    stand. Per-model detail stays in models/STATUS.md.
    """
    engines: dict[str, dict[str, object]] = {}
    pairs: dict[tuple[str, str], dict[str, int]] = {}
    for model in model_statuses:
        for case in model.cases:
            for backend in case.backends:
                engine = engines.setdefault(
                    backend.name,
                    {
                        "models": set(),
                        "cases": 0,
                        "ok": 0,
                        "abort": 0,
                        "failed": 0,
                        "missing": 0,
                        "refs": {},
                    },
                )
                engine["models"].add(model.name)
                engine["cases"] += 1
                state = backend.simulation.state
                if state in ("ok", "abort", "failed", "missing"):
                    engine[state] += 1
                refs = engine["refs"]
                for comparison in backend.reference_comparisons:
                    verdict = comparison.status or "missing"
                    refs[verdict] = refs.get(verdict, 0) + 1
                for comparison in backend.engine_comparisons:
                    pair = pairs.setdefault(
                        (comparison.engine_a, comparison.engine_b),
                        {"match": 0, "mismatch": 0, "invalid": 0},
                    )
                    verdict = comparison.status or "missing"
                    if verdict in pair:
                        pair[verdict] += 1

    engine_rows = []
    for name in sorted(engines, key=_engine_key):
        engine = engines[name]
        refs = engine["refs"]
        engine_rows.append(
            (
                name,
                len(engine["models"]),
                engine["cases"],
                engine["ok"],
                engine["missing"],
                engine["abort"],
                refs.get("pass", 0),
                refs.get("fail", 0),
                refs.get("not_evaluated", 0),
            )
        )
    pair_rows = [
        (
            f"{reference} ~ {candidate}",
            verdicts["match"],
            verdicts["mismatch"],
            verdicts["invalid"],
        )
        for (reference, candidate), verdicts in sorted(
            pairs.items(), key=lambda item: (_engine_key(item[0][0]), _engine_key(item[0][1]))
        )
    ]
    return engine_rows, pair_rows


def _print_compatibility(model_statuses: tuple[ModelStatus, ...]) -> None:
    engine_rows, pair_rows = _engine_rows(model_statuses)
    lines = [
        "<!-- BEGIN GENERATED ENGINE COMPATIBILITY",
        "     (regenerate: python3 scripts/model_status.py --compatibility) -->",
        "",
    ]
    lines.extend(
        _markdown_table(
            [
                "Engine",
                "Models",
                "Cases",
                "Ok",
                "Missing",
                "Abort",
                "Ref ok",
                "Ref fail",
                "Ref N/E",
            ],
            engine_rows,
        )
    )
    lines.extend(
        [
            "",
            "Engine-to-engine agreement, only where a comparison was recorded",
            "(reference ~ candidate; match/mismatch is equality, not correctness):",
            "",
        ]
    )
    lines.extend(
        _markdown_table(["Pair", "Match", "Mismatch", "Invalid"], pair_rows)
    )
    lines.extend(["", "<!-- END GENERATED ENGINE COMPATIBILITY -->"])
    print("\n".join(lines))


def _markdown_cell(value: str) -> str:
    return str(value).replace("|", "\\|")


def _markdown_table(
    header: Sequence[str], rows: Sequence[Sequence[str]]
) -> list[str]:
    lines = ["| " + " | ".join(_markdown_cell(cell) for cell in header) + " |"]
    lines.append("|" + "|".join("---" for _ in header) + "|")
    for row in rows:
        lines.append("| " + " | ".join(_markdown_cell(cell) for cell in row) + " |")
    return lines


def _print_markdown(
    model_statuses: tuple[ModelStatus, ...], summary: dict[str, object]
) -> None:
    columns, rows = _display_rows(model_statuses)
    lines = [
        "<!-- GENERATED FILE — do not edit. Regenerate after build/simulate/compare:",
        "     python3 scripts/model_status.py --markdown > models/STATUS.md -->",
        "",
        "# Model status and engine compatibility",
        "",
        "Part of the [model catalog](README.md) and the "
        "[documentation index](../docs/README.md).",
        "",
        "Observed from the last recorded artifacts under `artifacts/`; it is a",
        "snapshot, not a certification. `ok` is a recorded completed run, `abort` a",
        "declared expected abort, `failed` a recorded error, `missing` an absent",
        "artifact, and `-` means the engine is not",
        "registered for that case. A run can be `ok` on two engines and still",
        "disagree: engine-to-engine `match`/`mismatch` is an equality check, not a",
        "correctness verdict. Only a trusted-reference `gate` pass/fail is evidence",
        "about correctness; read both against the fixture's `FIXTURE.md`.",
        "",
        "## Engine runs",
        "",
    ]
    lines.extend(
        _markdown_table(
            ["Model / case", "Build", *columns],
            [
                [label, build, *(cells.get(column, "-") for column in columns)]
                for label, build, cells, _, _ in rows
            ],
        )
    )
    lines.extend(["", "## Engine agreement", ""])
    engine_rows, reference_rows = _verdict_rows(model_statuses)
    lines.extend(
        [
            "Engine-pair equality; `-` marks a case with no engine pair to compare.",
            "`match`/`mismatch` says only whether the trajectories are equal.",
            "",
        ]
    )
    lines.extend(_markdown_table(["Model / case", "Pair", "Verdict"], engine_rows))
    lines.extend(
        [
            "",
            "## Reference gates",
            "",
            "Trusted-reference verdicts; `-` marks a registered reference whose",
            "backend did not run. Cases without a registered reference have no row.",
            "",
        ]
    )
    lines.extend(
        _markdown_table(
            ["Model / case", "Backend~reference", "Verdict"], reference_rows
        )
    )
    lines.append("")

    lines.append(
        f"- {summary['models']} models, "
        f"{summary['registered_cases']} registered cases"
    )
    builds = summary["builds"]
    lines.append(f"- builds: {builds['ok']}/{builds['total']} ok")
    simulations = summary["simulations"]
    lines.append(
        f"- simulations: {simulations['ok']} ok, {simulations['abort']} abort, "
        f"{simulations['failed']} failed, {simulations['missing']} missing"
    )
    result_csvs = summary["result_csvs"]
    lines.append(
        f"- result CSVs: {result_csvs['present']}/{result_csvs['total']} present"
    )
    agreements = summary["agreements"]
    lines.append(
        f"- agreements: {agreements['match']} match, "
        f"{agreements['mismatch']} mismatch, {agreements['invalid']} invalid, "
        f"{agreements['not_evaluated']} not-evaluated, "
        f"{agreements['missing']} missing"
    )
    gates = summary["gates"]
    lines.append(
        f"- gates: {gates['pass']} pass, {gates['fail']} fail, "
        f"{gates['invalid']} invalid, {gates['not_evaluated']} not-evaluated, "
        f"{gates['missing']} missing"
    )
    unregistered = summary["unregistered_models"]
    if unregistered:
        lines.append(f"- Not registered: {', '.join(unregistered)}")

    print("\n".join(lines))


def _model_payload(model: ModelStatus, repo_root: Path) -> dict[str, object]:
    return {
        "name": model.name,
        "cases": [
            {
                "name": case.name,
                "analysis": case.analysis,
                "build": {
                    "state": case.build.state,
                    "ssp_root": _relative(repo_root, case.build.ssp_root),
                    "analysis_root": (
                        _relative(repo_root, case.build.analysis_root)
                        if case.build.analysis_root is not None
                        else None
                    ),
                },
                "backends": [
                    {
                        "name": backend.name,
                        "simulation": {
                            "state": backend.simulation.state,
                            "status": backend.simulation.status,
                            "runtime_s": backend.simulation.runtime_s,
                            "result_csv": _relative(
                                repo_root, backend.simulation.result_csv
                            ),
                            "result_csv_present": backend.simulation.result_csv_present,
                            "error": backend.simulation.error,
                        },
                        "engine_comparisons": [
                            {
                                "engine_a": comparison.engine_a,
                                "engine_b": comparison.engine_b,
                                "state": comparison.state,
                                "status": comparison.status,
                                "reasons": list(comparison.reasons),
                                "manifest": _relative(repo_root, comparison.manifest),
                            }
                            for comparison in backend.engine_comparisons
                        ],
                        "reference_comparisons": [
                            {
                                "backend": comparison.backend,
                                "label": comparison.label,
                                "state": comparison.state,
                                "status": comparison.status,
                                "reasons": list(comparison.reasons),
                                "manifest": _relative(repo_root, comparison.manifest),
                            }
                            for comparison in backend.reference_comparisons
                        ],
                    }
                    for backend in case.backends
                ],
            }
            for case in model.cases
        ],
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Report which models are built, which engines ran them, and "
            "whether their comparison gates passed. Read-only; no engine run."
        )
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=REPO_ROOT / "artifacts" / "simulation_registry.json",
        help="Path to the simulation registry JSON.",
    )
    parser.add_argument(
        "--model",
        dest="models",
        action="append",
        help="Limit status to the named model. Repeat to select multiple models.",
    )
    parser.add_argument(
        "--case",
        dest="cases",
        action="append",
        help="Limit status to the named case. Repeat to select multiple cases.",
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON instead of the table.",
    )
    output.add_argument(
        "--markdown",
        action="store_true",
        help=(
            "Emit one Markdown document (for models/STATUS.md) instead of the "
            "table. Read-only; redirect stdout to regenerate the file."
        ),
    )
    output.add_argument(
        "--compatibility",
        action="store_true",
        help=(
            "Emit the engine-compatibility block for FMI-COMPATIBILITY.md: "
            "per-engine run and reference totals plus engine-to-engine "
            "agreement. Honours --model and --case."
        ),
    )
    parser.add_argument(
        "--require-complete",
        action="store_true",
        help=(
            "Exit 1 when a selected registered case is not built, a registered "
            "backend has no successful simulation or matched expected abort, or "
            "an expected comparison manifest is missing. Recorded gate verdicts "
            "(pass, fail, invalid) and diagnostic reference verdicts are "
            "evidence, not completion failures. A result CSV is derived output "
            "and is not required."
        ),
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    registry_path = Path(args.registry)
    if not registry_path.is_absolute():
        registry_path = Path.cwd() / registry_path
    registry_path = registry_path.resolve()

    # The registry sits at the root of the artifacts tree, so its parent is the
    # artifacts root and its grandparent the repository root
    # (registry.py:14-16).
    artifacts_root = registry_path.parent
    repo_root = artifacts_root.parent

    registry = _load_registry(registry_path)
    selected = _select(registry, args.models, args.cases)
    if not selected and (args.models or args.cases):
        filters = []
        if args.models:
            filters.append(f"models={', '.join(args.models)}")
        if args.cases:
            filters.append(f"cases={', '.join(args.cases)}")
        raise ValueError(
            "No registry models or cases matched the selected filters: "
            + "; ".join(filters)
        )
    model_statuses = tuple(
        ModelStatus(
            name=model.name,
            cases=tuple(
                _case_status(model, case, artifacts_root) for case in model.cases
            ),
        )
        for model in selected
    )
    unregistered = _unregistered_models(repo_root, registry)
    summary = _summary(model_statuses, unregistered)

    if args.markdown:
        _print_markdown(model_statuses, summary)
    elif args.json:
        payload = {
            "schema": 1,
            "models": [
                _model_payload(model, repo_root) for model in model_statuses
            ],
            "summary": summary,
            "unregistered_models": list(unregistered),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
    elif args.compatibility:
        _print_compatibility(model_statuses)
    else:
        _print_table(model_statuses, summary)

    if args.require_complete and not _is_complete(model_statuses):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
