"""Graph-route fixture builds (IMP-114).

The shared helper replaces the ``pyssp generate ssp`` shell-out with an
in-process ``pycps_build`` graph and must reproduce the committed baseline
layout exactly. Reads committed models and baselines; writes only under
``tmp_path``."""


from __future__ import annotations

import shutil
from pathlib import Path

import pycps_build
import pycps_sysml
import pytest
from pycps_build import BuilderRegistry

import graph_fixture
from graph_fixture import build_graph_fixture
from pyssp_workflow.analysis import read_scenario
from pyssp_workflow.authoring import create_builder_registry, report_builds
from pyssp_workflow.binding import bind

REPO_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = REPO_ROOT / "models" / "ssp" / "pyfmi_csv_source_sink"
SIGNAL_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "signal_step_gain"
SCENARIO_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "scenario"
SCENARIO_ARCHITECTURE = SCENARIO_MODEL_DIR / "architecture"
VARIATION_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "variation_attribute_set"
BASELINE_MODEL_DIR = (
    REPO_ROOT / "artifacts" / "models" / "pyfmi_csv_source_sink" / "baseline" / "model"
)
SIGNAL_BASELINE_MODEL_DIR = (
    REPO_ROOT / "artifacts" / "models" / "signal_step_gain" / "baseline" / "model"
)
SCENARIO_BASELINE_MODEL_DIR = (
    REPO_ROOT / "artifacts" / "models" / "scenario" / "baseline" / "model"
)
BASELINE_ANALYSIS_JSON = (
    REPO_ROOT / "artifacts" / "analyses" / "pyfmi_csv_source_sink" / "baseline" / "analysis.json"
)
SIGNAL_BASELINE_ANALYSIS_JSON = (
    REPO_ROOT / "artifacts" / "analyses" / "signal_step_gain" / "baseline" / "analysis.json"
)
SCENARIO_BASELINE_ANALYSIS_JSON = (
    REPO_ROOT / "artifacts" / "analyses" / "scenario" / "baseline" / "analysis.json"
)
CSV_INPUT = MODEL_DIR / "input" / "signals.csv"
GAIN_FMU = REPO_ROOT / "models" / "fmu" / "Modelica.Blocks.Math.Gain" / "fmu"
STEP_FMU = REPO_ROOT / "models" / "fmu" / "Modelica.Blocks.Sources.Step" / "fmu"
SCENARIO_GUID = "9524b75e-dc71-47cd-a02f-e22b95a3f76d"
BUILDER_OPTIONS = {"CsvSource": {"csv_path": str(CSV_INPUT)}}


def _workspace(tmp_path: Path) -> tuple[Path, Path]:
    """Tmp fixture dir and fmu_root mirror with the Gain FMU linked in."""
    fixture_dir = tmp_path / "fixture"
    shutil.copytree(MODEL_DIR / "architecture", fixture_dir / "architecture")
    fmu_root = tmp_path / "fmu_root"
    gain = fmu_root / "models" / "fmu" / "Modelica.Blocks.Math.Gain"
    gain.mkdir(parents=True)
    (gain / "fmu").symlink_to(GAIN_FMU, target_is_directory=True)
    return fixture_dir, fmu_root


def _build(tmp_path: Path):
    fixture_dir, fmu_root = _workspace(tmp_path)
    return build_graph_fixture(
        model_dir=fixture_dir,
        repo_root=fmu_root,
        registry=create_builder_registry(),
        model_name="pyfmi_csv_source_sink",
        analyses=("baseline",),
        artifacts_root=tmp_path / "out",
        builder_options=BUILDER_OPTIONS,
    )


def _signal_workspace(tmp_path: Path) -> tuple[Path, Path]:
    """Tmp signal fixture and fmu_root mirror with shared FMUs linked in."""
    fixture_dir = tmp_path / "signal_fixture"
    shutil.copytree(SIGNAL_MODEL_DIR / "architecture", fixture_dir / "architecture")
    fmu_root = tmp_path / "fmu_root"
    for name, fmu in (("Modelica.Blocks.Sources.Step", STEP_FMU), ("Modelica.Blocks.Math.Gain", GAIN_FMU)):
        target = fmu_root / "models" / "fmu" / name
        target.mkdir(parents=True)
        (target / "fmu").symlink_to(fmu, target_is_directory=True)
    return fixture_dir, fmu_root


def _signal_build(tmp_path: Path):
    fixture_dir, fmu_root = _signal_workspace(tmp_path)
    builds = build_graph_fixture(
        model_dir=fixture_dir,
        repo_root=fmu_root,
        registry=create_builder_registry(),
        model_name="signal_step_gain",
        analyses=("baseline",),
        artifacts_root=tmp_path / "signal_out",
    )
    scenario = read_scenario(builds["baseline"].descriptor)
    bind(builds["baseline"], scenario.ssv_path, ssm=scenario.ssm_path)
    return builds


def _scenario_workspace(tmp_path: Path) -> tuple[Path, Path]:
    """Tmp scenario fixture with the producer input in its architecture root."""
    fixture_dir = tmp_path / "scenario_fixture"
    shutil.copytree(SCENARIO_ARCHITECTURE, fixture_dir / "architecture")
    return fixture_dir, tmp_path / "fmu_root"


def _scenario_build(tmp_path: Path):
    fixture_dir, fmu_root = _scenario_workspace(tmp_path)
    return build_graph_fixture(
        model_dir=fixture_dir,
        repo_root=fmu_root,
        registry=create_builder_registry(),
        model_name="scenario",
        analyses=("baseline",),
        artifacts_root=tmp_path / "scenario_out",
        builder_options={
            "Scenario": {
                "scenario_path": str(fixture_dir / "architecture" / "scenario.txt"),
                "guid": SCENARIO_GUID,
            }
        },
    )


class _AddonBuilder:
    id = "addon"

    def rank(self, part, architecture):
        return None

    def handles(self, part, architecture):
        return False

    def build(self, node, context):
        raise NotImplementedError


class _StopBuild(Exception):
    pass


def _stop_before_build(*_args: object) -> None:
    raise _StopBuild


def test_producer_model_loads_once_through_public_composition(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """PyfmiProducers cannot trigger a consumer-side dialect reload."""
    caller_includes = (pycps_sysml.core_definitions(),)
    architecture_dir = MODEL_DIR / "architecture"
    architecture = graph_fixture.load_architecture(
        architecture_dir, includes=caller_includes
    )
    assert "PyfmiProducers" in architecture.imports
    public_calls: list[tuple[Path, tuple[Path | str, ...]]] = []

    def load_once(source: Path, *, includes=()) -> object:
        public_calls.append((source, tuple(includes)))
        return architecture

    def direct_load_forbidden(*_args: object) -> None:
        raise AssertionError("producer import triggered a direct dialect reload")

    monkeypatch.setattr(graph_fixture, "load_architecture", load_once)
    monkeypatch.setattr(graph_fixture.pycps_sysml, "load", direct_load_forbidden)
    monkeypatch.setattr(graph_fixture, "build_analysis", lambda *args, **kwargs: None)
    monkeypatch.setattr(graph_fixture, "execute_graph", _stop_before_build)

    with pytest.raises(_StopBuild):
        build_graph_fixture(
            model_dir=MODEL_DIR,
            repo_root=REPO_ROOT,
            registry=create_builder_registry(),
            analyses=("baseline",),
            artifacts_root=tmp_path / "out",
            includes=caller_includes,
        )

    assert public_calls == [(architecture_dir, caller_includes)]


def test_core_definitions_false_uses_only_caller_includes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Disabling bundled definitions leaves one direct, caller-only load."""
    architecture = graph_fixture.load_architecture(MODEL_DIR / "architecture")
    caller_includes = (tmp_path / "caller-vocabulary",)
    direct_calls: list[tuple[Path, tuple[Path | str, ...]]] = []

    def load_once(source: Path, *includes: Path | str) -> object:
        direct_calls.append((source, includes))
        return architecture

    def public_load_forbidden(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("core_definitions=False must bypass the bundled loader")

    monkeypatch.setattr(graph_fixture.pycps_sysml, "load", load_once)
    monkeypatch.setattr(graph_fixture, "load_architecture", public_load_forbidden)
    monkeypatch.setattr(graph_fixture, "build_analysis", lambda *args, **kwargs: None)
    monkeypatch.setattr(graph_fixture, "execute_graph", _stop_before_build)

    with pytest.raises(_StopBuild):
        build_graph_fixture(
            model_dir=MODEL_DIR,
            repo_root=REPO_ROOT,
            registry=create_builder_registry(),
            analyses=("baseline",),
            artifacts_root=tmp_path / "out",
            core_definitions=False,
            includes=caller_includes,
        )

    assert direct_calls == [(MODEL_DIR / "architecture", caller_includes)]


def test_caller_registry_reaches_execute_graph_without_discovery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def forbidden(*args, **kwargs):
        raise AssertionError("implicit builder discovery is forbidden")

    monkeypatch.setattr(pycps_build, "default_registry", forbidden)
    monkeypatch.setattr(BuilderRegistry, "discover", forbidden)
    monkeypatch.setattr(pycps_build.registry, "entry_points", forbidden)
    addon = _AddonBuilder()
    registry = create_builder_registry(addons=(addon,))

    monkeypatch.setattr(graph_fixture, "build_analysis", lambda *args, **kwargs: None)

    def stop_at_execute(graph, candidate, context):
        assert candidate is registry
        assert candidate.get(addon.id) is addon
        raise _StopBuild

    monkeypatch.setattr(graph_fixture, "execute_graph", stop_at_execute)

    with pytest.raises(_StopBuild):
        build_graph_fixture(
            model_dir=MODEL_DIR,
            repo_root=REPO_ROOT,
            registry=registry,
            analyses=("baseline",),
            artifacts_root=tmp_path / "out",
        )


def test_graph_build_reproduces_committed_baseline(tmp_path: Path) -> None:
    if not BASELINE_MODEL_DIR.is_dir():
        pytest.skip("committed baseline missing; run scripts/build_models.py run pyfmi_csv_source_sink")
    builds = _build(tmp_path)

    build = builds["baseline"]
    model = build.model_dir
    assert str(model).startswith(str(tmp_path))
    assert build.descriptor.model == "pyfmi_csv_source_sink"

    assert (model / "SystemStructure.ssd").read_bytes() == (
        BASELINE_MODEL_DIR / "SystemStructure.ssd"
    ).read_bytes()
    assert (tmp_path / "out" / "analyses" / "pyfmi_csv_source_sink" / "baseline" / "analysis.json").read_bytes() == (
        BASELINE_ANALYSIS_JSON.read_bytes()
    )
    assert (model / "resources" / "parameter_sets" / "ScenarioSet.ssv").read_bytes() == (
        BASELINE_MODEL_DIR / "resources" / "parameter_sets" / "ScenarioSet.ssv"
    ).read_bytes()

    expected = sorted(
        path.relative_to(BASELINE_MODEL_DIR) for path in BASELINE_MODEL_DIR.rglob("*") if path.is_file()
    )
    actual = sorted(
        path.relative_to(model) for path in model.rglob("*") if path.is_file()
    )
    assert actual == expected
    assert not list(model.rglob("*.ssp"))


def test_graph_build_reproduces_signal_step_gain_baseline(tmp_path: Path) -> None:
    if not SIGNAL_BASELINE_MODEL_DIR.is_dir():
        pytest.skip("committed baseline missing; run scripts/build_models.py run signal_step_gain")
    build = _signal_build(tmp_path)["baseline"]
    model = build.model_dir

    assert str(model).startswith(str(tmp_path))
    assert build.descriptor.model == "signal_step_gain"
    assert (model / "SystemStructure.ssd").read_bytes() == (
        SIGNAL_BASELINE_MODEL_DIR / "SystemStructure.ssd"
    ).read_bytes()
    assert (tmp_path / "signal_out" / "analyses" / "signal_step_gain" / "baseline" / "analysis.json").read_bytes() == (
        SIGNAL_BASELINE_ANALYSIS_JSON.read_bytes()
    )
    assert (model / "resources" / "ScenarioSet.ssv").read_bytes() == (
        SIGNAL_BASELINE_MODEL_DIR / "resources" / "ScenarioSet.ssv"
    ).read_bytes()

    expected = sorted(
        path.relative_to(SIGNAL_BASELINE_MODEL_DIR)
        for path in SIGNAL_BASELINE_MODEL_DIR.rglob("*")
        if path.is_file()
    )
    actual = sorted(path.relative_to(model) for path in model.rglob("*") if path.is_file())
    assert actual == expected
    assert not list(model.rglob("*.ssp"))


def test_graph_build_rebuilds_scenario_fmu(tmp_path: Path) -> None:
    if not SCENARIO_BASELINE_MODEL_DIR.is_dir():
        pytest.skip("committed baseline missing; run scripts/build_models.py run scenario")
    builds = _scenario_build(tmp_path)
    build = builds["baseline"]
    model = build.model_dir

    assert str(model).startswith(str(tmp_path))
    assert build.descriptor.model == "scenario"
    assert (model / "SystemStructure.ssd").read_bytes() == (
        SCENARIO_BASELINE_MODEL_DIR / "SystemStructure.ssd"
    ).read_bytes()
    assert (tmp_path / "scenario_out" / "analyses" / "scenario" / "baseline" / "analysis.json").read_bytes() == (
        SCENARIO_BASELINE_ANALYSIS_JSON.read_bytes()
    )
    assert (model / "resources" / "parameter_sets" / "ScenarioSet.ssv").read_bytes() == (
        SCENARIO_BASELINE_MODEL_DIR / "resources" / "parameter_sets" / "ScenarioSet.ssv"
    ).read_bytes()
    assert (model / "resources" / "Scenario" / "modelDescription.xml").read_bytes() == (
        SCENARIO_BASELINE_MODEL_DIR / "resources" / "Scenario" / "modelDescription.xml"
    ).read_bytes()
    assert (model / "resources" / "Scenario" / "binaries" / "linux64" / "scenario.so").is_file()

    expected = sorted(
        path.relative_to(SCENARIO_BASELINE_MODEL_DIR)
        for path in SCENARIO_BASELINE_MODEL_DIR.rglob("*")
        if path.is_file()
    )
    actual = sorted(path.relative_to(model) for path in model.rglob("*") if path.is_file())
    assert actual == expected
    assert not list(model.rglob("*.ssp"))


def test_graph_build_unpacks_and_strips_fmus(tmp_path: Path) -> None:
    if not BASELINE_MODEL_DIR.is_dir():
        pytest.skip("committed baseline missing; run scripts/build_models.py run pyfmi_csv_source_sink")
    build = _build(tmp_path)["baseline"]
    model = build.model_dir

    assert (model / "resources" / "CsvSource" / "binaries" / "linux64" / "CsvSource.so").is_file()
    assert (model / "resources" / "Gain" / "modelDescription.xml").is_file()
    descriptions = list(model.rglob("modelDescription.xml"))
    assert descriptions
    for description in descriptions:
        assert "ModelExchange" not in description.read_text(encoding="utf-8")


def test_graph_build_receipts_feed_report_builds(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    if not BASELINE_MODEL_DIR.is_dir():
        pytest.skip("committed baseline missing; run scripts/build_models.py run pyfmi_csv_source_sink")
    builds = _build(tmp_path)

    assert report_builds(builds) == 0
    out = capsys.readouterr().out
    assert "Built pyfmi_csv_source_sink baseline:" in out


def test_selections_are_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="non-variation"):
        build_graph_fixture(
            model_dir=MODEL_DIR,
            repo_root=REPO_ROOT,
            registry=create_builder_registry(),
            analyses=("baseline",),
            artifacts_root=tmp_path / "out",
            selections={"baseline": {"source": "stepImplementation"}},
            builder_options=BUILDER_OPTIONS,
        )
    assert not (tmp_path / "out").exists()


def test_configurations_are_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="non-variation"):
        build_graph_fixture(
            model_dir=MODEL_DIR,
            repo_root=REPO_ROOT,
            registry=create_builder_registry(),
            analyses=("baseline",),
            artifacts_root=tmp_path / "out",
            configurations={"baseline": "SomeConfiguration"},
            builder_options=BUILDER_OPTIONS,
        )
    assert not (tmp_path / "out").exists()


def test_variation_model_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="variation"):
        build_graph_fixture(
            model_dir=VARIATION_MODEL_DIR,
            repo_root=REPO_ROOT,
            registry=create_builder_registry(),
            analyses=("baseline",),
            artifacts_root=tmp_path / "out",
        )
    assert not (tmp_path / "out").exists()
