from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from pyssp_simulate import (
    BackendNotAvailableError,
    SimulationResult,
    SimulationSpec,
    simulate,
)

from utils.filesystem import reset_dir

from .io import read_json, relative_path, resolve_path, write_json
from .setup import SimulationSetup

#: OMSimulator command-line options this fixture suite requires. They keep
#: parameter values in the result CSV and tolerate the fixtures' initial
#: unknowns and input handling; the engine applies them process-wide.
OMS_OPTIONS = (
    "--ignoreInitialUnknowns=true",
    "--wallTime=true",
    "--emitEvents=false",
    "--inputExtrapolation=true",
    "--addParametersToCSV=true",
)

#: Engine scratch files ssp4sim leaves beside a run; the backend removes them
#: after a successful simulation, so an aborted run must not keep them either.
TRANSIENT_RUN_FILES = ("graph_output.dot", "model_graph.dot", "tree_output.txt")

#: Engines that reject a simulation request without an explicit tolerance.
#: ssp4sim refuses a configuration lacking ``simulation.tolerance``; it has no
#: engine default to fall back on. The analysis descriptor deliberately carries
#: no tolerance, so the composition layer names the value and records it in
#: the run manifest. OMSimulator and FMPy keep their own defaults.
BACKEND_REQUIRED_TOLERANCE = {"ssp4sim": 1e-4}


@dataclass(frozen=True)
class SimulationRequest:
    setup: SimulationSetup
    backend: str
    executor: str | None = None
    executor_options: Mapping[str, object] | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "backend", self.backend.lower())

    @property
    def run_dir(self) -> Path:
        return self.setup.layout.simulation_run_dir(self.backend)

    @property
    def manifest_path(self) -> Path:
        return self.setup.layout.simulation_manifest_path(self.backend)

    @property
    def result_path(self) -> Path:
        return self.setup.layout.simulation_result_path(self.backend)

    @property
    def config_path(self) -> Path:
        return self.setup.layout.simulation_config_path(self.backend)

    @property
    def log_path(self) -> Path:
        return self.setup.layout.simulation_log_path(self.backend)

    @property
    def stdout_path(self) -> Path:
        return self.setup.layout.simulation_stdout_path(self.backend)

    def to_dict(self) -> dict[str, object]:
        run_dir = self.run_dir
        data = {
            "model": self.setup.model_name,
            "case": self.setup.case_name,
            "backend": self.backend,
            "setup_manifest": relative_path(run_dir, self.setup.manifest_path),
        }
        if self.executor is not None:
            data["executor"] = self.executor
        if self.executor_options is not None:
            data["executor_options"] = dict(self.executor_options)
        return data

    @classmethod
    def from_manifest(cls, path: Path) -> "SimulationRequest":
        data = read_json(path)
        payload = data.get("request", data)
        setup = SimulationSetup.from_manifest(resolve_path(path.parent, payload["setup_manifest"]))
        return cls(
            setup=setup,
            backend=payload["backend"],
            executor=payload.get("executor"),
            executor_options=payload.get("executor_options"),
        )


@dataclass(frozen=True)
class SimulationRun:
    request: SimulationRequest
    result_path: Path
    status: str = "completed"
    runtime_s: float | None = None
    error: str | None = None
    artifacts: tuple[Path, ...] = field(default_factory=tuple)
    tolerance: float | None = None
    expected: bool = False

    @property
    def manifest_path(self) -> Path:
        return self.request.manifest_path

    @property
    def run_dir(self) -> Path:
        return self.request.run_dir

    def to_dict(self) -> dict[str, object]:
        run_dir = self.run_dir
        data: dict[str, object] = {
            "request": self.request.to_dict(),
            "result": relative_path(run_dir, self.result_path),
            "artifacts": [relative_path(run_dir, path) for path in self.artifacts],
            "status": self.status,
            "runtime_s": self.runtime_s,
            "error": self.error,
        }
        if self.tolerance is not None:
            data["tolerance"] = self.tolerance
        if self.expected:
            data["expected"] = True
        return data

    def write_manifest(self) -> Path:
        write_json(self.manifest_path, self.to_dict())
        return self.manifest_path

    @classmethod
    def from_manifest(cls, path: Path) -> "SimulationRun":
        data = read_json(path)
        request = SimulationRequest.from_manifest(path)
        artifacts = tuple(resolve_path(path.parent, artifact) for artifact in data.get("artifacts", []))
        return cls(
            request=request,
            result_path=resolve_path(path.parent, data["result"]),
            status=data.get("status", "completed"),
            runtime_s=data.get("runtime_s"),
            error=data.get("error"),
            artifacts=artifacts,
            tolerance=data.get("tolerance"),
            expected=bool(data.get("expected", False)),
        )


def _simulation_spec(request: SimulationRequest, ssp: Path) -> SimulationSpec:
    tolerance = request.setup.tolerance
    if tolerance is None:
        tolerance = BACKEND_REQUIRED_TOLERANCE.get(request.backend)
    return SimulationSpec(
        ssp=ssp,
        start_time=request.setup.window.start_time,
        stop_time=request.setup.window.stop_time,
        step_size=request.setup.window.interval,
        tolerance=tolerance,
        result_file=request.result_path,
        working_dir=request.run_dir,
        fixed_step=False,
        validate_ssd=False,
        omsimulator_options=OMS_OPTIONS,
        executor_method=request.executor or "jacobi",
        executor_options=request.executor_options,
    )


def simulate_backend(
    request: SimulationRequest, *, expected_abort: bool = False
) -> SimulationRun:
    """Run one backend against the built SSP.

    The analysis scenario is packaged into the SSP at build time, so the built
    artifact is the complete engine input; parameters are applied from the
    system definition only. A backend the registry declares as expected to
    abort still records a manifest, so the abort is visible evidence rather
    than an absent run; no result CSV is kept.
    """
    reset_dir(request.run_dir)
    spec = _simulation_spec(request, request.setup.ssp_root)
    try:
        result: SimulationResult = simulate(spec, backend=request.backend)
    except BackendNotAvailableError:
        raise
    except Exception as error:
        if not expected_abort:
            raise
        request.result_path.unlink(missing_ok=True)
        for name in TRANSIENT_RUN_FILES:
            (request.run_dir / name).unlink(missing_ok=True)
        message = str(error).strip()
        error_line = (
            message.splitlines()[0].strip() if message else error.__class__.__name__
        )
        run = SimulationRun(
            request=request,
            result_path=request.result_path,
            status="aborted",
            error=error_line,
            expected=True,
            tolerance=spec.tolerance,
        )
        run.write_manifest()
        return run

    artifacts = tuple(path for path in result.artifacts if path.is_file())
    run = SimulationRun(
        request=request,
        result_path=request.result_path,
        runtime_s=result.runtime_s,
        artifacts=artifacts,
        tolerance=spec.tolerance,
    )
    run.write_manifest()
    return run
