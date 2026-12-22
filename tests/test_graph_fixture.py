"""Graph-route fixture builds and public build acceptance (IMP-114, IMP-001).

The prototype helper and the public API/CLI must reproduce committed baseline
layouts from the real fixtures. Reads committed models and baselines; writes
only under ``tmp_path``."""


from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pycps_build
import pycps_sysml
import pytest
from pycps_build import BuilderRegistry

import graph_fixture
from graph_fixture import build_graph_fixture
from pyssp_workflow.analysis import read_analysis_descriptor, read_scenario
from pyssp_workflow.authoring import (
    create_builder_registry,
    report_builds,
    unpack_ssp_archive,
)
from pyssp_workflow.binding import bind
from pyssp_workflow.fixture import BuiltFixture

REPO_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = REPO_ROOT / "models" / "ssp" / "pyfmi_csv_source_sink"
SIGNAL_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "signal_step_gain"
SCENARIO_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "scenario"
SCENARIO_ARCHITECTURE = SCENARIO_MODEL_DIR / "architecture"
VARIATION_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "variation_attribute_set"
SOURCE_VARIATION_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "variation_source_swap"
BODY_VARIATION_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "variation_body_gain"
GAIN_OFFSET_MODEL_DIR = REPO_ROOT / "models" / "ssp" / "GainOffset"
GAIN_OFFSET_FMU_ARCHITECTURE = (
    REPO_ROOT / "models" / "fmu" / "GainOffset" / "architecture"
)
GENERATOR_FMU = (
    REPO_ROOT
    / "artifacts"
    / "models"
    / "GainOffset"
    / "baseline"
    / "model"
    / "resources"
    / "Generator"
)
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
SINE_FMU = REPO_ROOT / "models" / "fmu" / "Modelica.Blocks.Sources.Sine" / "fmu"
PRODUCT_FMU = REPO_ROOT / "models" / "fmu" / "Modelica.Blocks.Math.Product" / "fmu"
SCENARIO_GUID = "9524b75e-dc71-47cd-a02f-e22b95a3f76d"
BUILDER_OPTIONS = {"CsvSource": {"csv_path": str(CSV_INPUT)}}
PRODUCER_CONFIG = {"CsvSource": "csv"}
CSV_BINARY = Path("resources/CsvSource/binaries/linux64/CsvSource.so")


def _linked_fmu_root(tmp_path: Path, *fmus: Path) -> Path:
    """Expose real FMUs through a test-owned root without copying them."""
    fmu_root = tmp_path / "fmu_root"
    for fmu in fmus:
        target = fmu_root / "models" / "fmu" / fmu.parent.name
        target.mkdir(parents=True)
        (target / "fmu").symlink_to(fmu, target_is_directory=True)
    return fmu_root


def _tree_state(*roots: Path) -> dict[str, tuple[str, str]]:
    """Capture entry types, link targets, and file hashes for an input oracle."""
    state: dict[str, tuple[str, str]] = {}
    for root in roots:
        paths = (root, *root.rglob("*")) if root.is_dir() else (root,)
        for path in paths:
            if path.is_symlink():
                value = ("link", os.readlink(path))
            elif path.is_dir():
                value = ("directory", "")
            else:
                value = ("file", hashlib.sha256(path.read_bytes()).hexdigest())
            state[str(path)] = value
    return state


def _files(root: Path) -> dict[Path, Path]:
    return {
        path.relative_to(root): path
        for path in root.rglob("*")
        if path.is_file()
    }


def _assert_baseline(
    model: Path, baseline: Path, *, ignore: frozenset[Path] = frozenset()
) -> None:
    """Require the baseline file set and every non-ignored byte to agree."""
    actual = _files(model)
    expected = _files(baseline)
    assert actual.keys() == expected.keys()
    for relative in sorted(expected):
        if relative not in ignore:
            assert actual[relative].read_bytes() == expected[relative].read_bytes(), (
                relative.as_posix()
            )


def _bind_signal_baseline(model: Path) -> None:
    """Apply the real fixture's existing external binding to a built model."""
    descriptor = read_analysis_descriptor(SIGNAL_BASELINE_ANALYSIS_JSON)
    scenario = read_scenario(descriptor)
    build = BuiltFixture(
        model_name="signal_step_gain",
        analysis="baseline",
        analysis_dir=descriptor.path.parent,
        model_dir=model,
        descriptor=descriptor,
    )
    bind(build, scenario.ssv_path, ssm=scenario.ssm_path)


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


@pytest.mark.level_integration
def test_public_build_ssp_generates_csv_and_reproduces_baseline(
    tmp_path: Path,
) -> None:
    """Public API must run the real CSV producer and package its new FMU."""
    if not BASELINE_MODEL_DIR.is_dir():
        pytest.skip(
            "committed baseline missing; run scripts/build_models.py run "
            "pyfmi_csv_source_sink"
        )
    from pyssp_workflow.authoring import build_ssp

    fmu_root = _linked_fmu_root(tmp_path, GAIN_FMU)
    source_target = (
        fmu_root
        / "artifacts"
        / "build"
        / "pyfmi_csv_source_sink"
        / "CsvSource.fmu"
    )
    inputs = (MODEL_DIR / "architecture", MODEL_DIR / "input", GAIN_FMU, fmu_root)
    before = _tree_state(*inputs)
    assert not source_target.exists()
    output_dir = tmp_path / "api_output"

    result = build_ssp(
        MODEL_DIR / "architecture",
        output_dir,
        "System",
        fmu_root=fmu_root,
        builder_options=BUILDER_OPTIONS,
    )

    archive = Path(result.ssp)
    assert archive == output_dir / "System.ssp"
    assert archive.is_file()
    assert archive.resolve().is_relative_to(tmp_path)
    assert {artifact.builder for artifact in result.artifacts} == {"csv", "fmu", "ssp"}
    csv_artifact = next(
        artifact
        for artifact in result.artifacts
        if artifact.builder == "csv" and artifact.kind == "fmu"
    )
    generated_fmu = Path(csv_artifact.path)
    assert generated_fmu == (
        output_dir
        / "artifacts"
        / "build"
        / "pyfmi_csv_source_sink"
        / "CsvSource.fmu"
    )
    assert generated_fmu.is_file()
    ssp_artifact = next(
        artifact for artifact in result.artifacts if artifact.builder == "ssp"
    )
    assert Path(ssp_artifact.path) == archive
    prebuilt_artifacts = [
        artifact for artifact in result.artifacts if artifact.builder == "fmu"
    ]
    assert len(prebuilt_artifacts) == 1
    prebuilt_fmu = Path(prebuilt_artifacts[0].path)
    assert prebuilt_fmu.resolve() == GAIN_FMU.resolve()
    assert not prebuilt_fmu.resolve().is_relative_to(output_dir.resolve())
    assert all(
        Path(artifact.path).resolve().is_relative_to(output_dir.resolve())
        for artifact in result.artifacts
        if artifact.builder in {"csv", "ssp"}
    )
    assert not source_target.exists()
    with ZipFile(archive) as bundle:
        names = set(bundle.namelist())
    assert {
        "SystemStructure.ssd",
        "resources/CsvSource.fmu",
        "resources/Gain.fmu",
        "resources/parameter_sets/ScenarioSet.ssv",
    } <= names

    model = unpack_ssp_archive(archive, tmp_path / "api_model")
    assert model.resolve().is_relative_to(tmp_path)
    assert (model / CSV_BINARY).stat().st_size > 0
    _assert_baseline(model, BASELINE_MODEL_DIR, ignore=frozenset({CSV_BINARY}))
    assert _tree_state(*inputs) == before


@pytest.mark.level_integration
def test_public_build_cli_uses_prebuilt_fmus_and_reproduces_signal_baseline(
    tmp_path: Path,
) -> None:
    """The real CLI must resolve Step/Gain and delegate a complete SSP build."""
    if (
        not SIGNAL_BASELINE_MODEL_DIR.is_dir()
        or not SIGNAL_BASELINE_ANALYSIS_JSON.is_file()
    ):
        pytest.skip(
            "committed baseline missing; run scripts/build_models.py run "
            "signal_step_gain"
        )
    fmu_root = _linked_fmu_root(tmp_path, STEP_FMU, GAIN_FMU)
    inputs = (
        SIGNAL_MODEL_DIR / "architecture",
        STEP_FMU,
        GAIN_FMU,
        SIGNAL_BASELINE_ANALYSIS_JSON.parent,
        fmu_root,
    )
    before = _tree_state(*inputs)
    output_dir = tmp_path / "cli_output"
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "pyssp_workflow.cli",
            "build",
            str(SIGNAL_MODEL_DIR / "architecture"),
            "--output-dir",
            str(output_dir),
            "--composition",
            "System",
            "--fmu-root",
            str(fmu_root),
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )

    assert completed.returncode == 0, (
        f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
    )
    archives = list(output_dir.rglob("*.ssp"))
    assert len(archives) == 1
    archive = archives[0]
    assert archive.resolve().is_relative_to(tmp_path)
    with ZipFile(archive) as bundle:
        names = set(bundle.namelist())
    assert {
        "SystemStructure.ssd",
        "resources/Step.fmu",
        "resources/Gain.fmu",
    } <= names

    model = unpack_ssp_archive(archive, tmp_path / "cli_model")
    assert model.resolve().is_relative_to(tmp_path)
    _bind_signal_baseline(model)
    _assert_baseline(model, SIGNAL_BASELINE_MODEL_DIR)
    assert _tree_state(*inputs) == before


@pytest.mark.parametrize(
    ("variant", "part_name", "selected_fmu"),
    (("step", "Step", STEP_FMU), ("sine", "Sine", SINE_FMU)),
)
def test_public_build_ssp_selected_typed_source_controls_graph_and_package(
    tmp_path: Path, variant: str, part_name: str, selected_fmu: Path
) -> None:
    """A typed source variant selects both the graph leaf and packaged FMU."""
    from pyssp_workflow.authoring import build_ssp

    fmu_root = _linked_fmu_root(tmp_path, STEP_FMU, SINE_FMU)
    inputs = (
        SOURCE_VARIATION_MODEL_DIR / "architecture",
        STEP_FMU,
        SINE_FMU,
        fmu_root,
    )
    before = _tree_state(*inputs)
    output_dir = tmp_path / f"selected_{variant}"

    result = build_ssp(
        SOURCE_VARIATION_MODEL_DIR / "architecture",
        output_dir,
        "System",
        fmu_root=fmu_root,
        selections={"source": variant},
    )

    assert result.ssp == output_dir / "System.ssp"
    assert {artifact.builder for artifact in result.artifacts} == {"fmu", "ssp"}
    assert {artifact.node.rsplit("::", 1)[-1] for artifact in result.artifacts} == {
        "System",
        part_name,
    }
    prebuilt = next(
        artifact for artifact in result.artifacts if artifact.builder == "fmu"
    )
    assert Path(prebuilt.path).resolve() == selected_fmu.resolve()
    assert not Path(prebuilt.path).resolve().is_relative_to(output_dir.resolve())
    with ZipFile(result.ssp) as bundle:
        packaged = {
            name
            for name in bundle.namelist()
            if name.startswith("resources/") and name.endswith(".fmu")
        }
    assert packaged == {f"resources/{part_name}.fmu"}
    assert _tree_state(*inputs) == before


@pytest.mark.parametrize(
    ("variant", "leaf_names"),
    (("oneStage", {"Sine", "Gain"}), ("twoStages", {"Sine", "Gain", "Product"})),
)
def test_public_build_ssp_selected_body_controls_graph_and_package(
    tmp_path: Path, variant: str, leaf_names: set[str]
) -> None:
    """A body variant adds exactly its authored leaves to graph and archive."""
    from pyssp_workflow.authoring import build_ssp

    fmu_root = _linked_fmu_root(tmp_path, SINE_FMU, GAIN_FMU, PRODUCT_FMU)
    inputs = (
        BODY_VARIATION_MODEL_DIR / "architecture",
        SINE_FMU,
        GAIN_FMU,
        PRODUCT_FMU,
        fmu_root,
    )
    before = _tree_state(*inputs)
    output_dir = tmp_path / f"selected_{variant}"
    sources = {"Sine": SINE_FMU, "Gain": GAIN_FMU, "Product": PRODUCT_FMU}

    result = build_ssp(
        BODY_VARIATION_MODEL_DIR / "architecture",
        output_dir,
        "System",
        fmu_root=fmu_root,
        selections={"path": variant},
    )

    assert result.ssp == output_dir / "System.ssp"
    assert {artifact.node.rsplit("::", 1)[-1] for artifact in result.artifacts} == (
        leaf_names | {"System"}
    )
    prebuilt = {
        artifact.node.rsplit("::", 1)[-1]: Path(artifact.path).resolve()
        for artifact in result.artifacts
        if artifact.builder == "fmu"
    }
    assert prebuilt == {name: sources[name].resolve() for name in leaf_names}
    with ZipFile(result.ssp) as bundle:
        packaged = {
            name
            for name in bundle.namelist()
            if name.startswith("resources/") and name.endswith(".fmu")
        }
    assert packaged == {f"resources/{name}.fmu" for name in leaf_names}
    assert _tree_state(*inputs) == before


def test_public_build_ssp_resolves_include_only_fmu_from_metadata_fallback(
    tmp_path: Path,
) -> None:
    """Included FMU definitions need metadata resolution, not a graph receipt."""
    if not (GENERATOR_FMU / "modelDescription.xml").is_file():
        pytest.skip("committed GainOffset baseline missing; build GainOffset first")
    from pyssp_workflow.authoring import build_ssp

    fmu_root = tmp_path / "gain_offset_fmu_root"
    supplied = fmu_root / "artifacts" / "build" / "GainOffset" / "Generator.fmu"
    supplied.parent.mkdir(parents=True)
    supplied.symlink_to(GENERATOR_FMU, target_is_directory=True)
    inputs = (
        GAIN_OFFSET_MODEL_DIR / "architecture",
        GAIN_OFFSET_FMU_ARCHITECTURE,
        GENERATOR_FMU,
        fmu_root,
    )
    before = _tree_state(*inputs)
    output_dir = tmp_path / "gain_offset_output"

    result = build_ssp(
        GAIN_OFFSET_MODEL_DIR / "architecture",
        output_dir,
        "System",
        fmu_root=fmu_root,
        includes=(GAIN_OFFSET_FMU_ARCHITECTURE,),
    )

    assert result.ssp == output_dir / "System.ssp"
    assert len(result.artifacts) == 1
    receipt = result.artifacts[0]
    assert (receipt.node.rsplit("::", 1)[-1], receipt.builder, receipt.kind) == (
        "System",
        "ssp",
        "ssp",
    )
    assert Path(receipt.path) == result.ssp
    with ZipFile(result.ssp) as bundle:
        assert "resources/Generator.fmu" in bundle.namelist()
        packaged_fmu = BytesIO(bundle.read("resources/Generator.fmu"))
    with ZipFile(packaged_fmu) as fmu:
        assert fmu.read("modelDescription.xml") == (
            GENERATOR_FMU / "modelDescription.xml"
        ).read_bytes()
    assert _tree_state(*inputs) == before


def test_public_build_model_opt_in_forwards_real_csv_producer_options(
    tmp_path: Path,
) -> None:
    """Graph-backed build_model runs the CSV builder and keeps legacy layout."""
    if not BASELINE_MODEL_DIR.is_dir():
        pytest.skip("committed baseline missing; build pyfmi_csv_source_sink first")
    from pyssp_workflow.authoring import build_model

    fmu_root = _linked_fmu_root(tmp_path, GAIN_FMU)
    source_target = (
        fmu_root
        / "artifacts"
        / "build"
        / "pyfmi_csv_source_sink"
        / "CsvSource.fmu"
    )
    inputs = (MODEL_DIR / "architecture", CSV_INPUT, GAIN_FMU, fmu_root)
    before = _tree_state(*inputs)
    assert not source_target.exists()
    model = tmp_path / "build_model_output" / "model"

    returned = build_model(
        MODEL_DIR / "architecture",
        model,
        "System",
        fmu_root=fmu_root,
        registry=create_builder_registry(),
        producer_config=PRODUCER_CONFIG,
        builder_options=BUILDER_OPTIONS,
    )

    assert returned == model
    assert (model / CSV_BINARY).stat().st_size > 0
    _assert_baseline(model, BASELINE_MODEL_DIR, ignore=frozenset({CSV_BINARY}))
    assert not source_target.exists()
    assert not list(model.rglob("*.ssp"))
    assert _tree_state(*inputs) == before


def test_public_build_fixture_opt_in_preserves_layout_and_binding_separation(
    tmp_path: Path,
) -> None:
    """The opt-in fixture route builds without applying an external binding."""
    if not BASELINE_MODEL_DIR.is_dir() or not BASELINE_ANALYSIS_JSON.is_file():
        pytest.skip("committed baseline missing; build pyfmi_csv_source_sink first")
    from pyssp_workflow.authoring import build_fixture

    fmu_root = _linked_fmu_root(tmp_path, GAIN_FMU)
    source_target = (
        fmu_root
        / "artifacts"
        / "build"
        / "pyfmi_csv_source_sink"
        / "CsvSource.fmu"
    )
    inputs = (MODEL_DIR / "architecture", CSV_INPUT, GAIN_FMU, fmu_root)
    before = _tree_state(*inputs)
    assert not source_target.exists()
    artifacts_root = tmp_path / "build_fixture_output"

    builds = build_fixture(
        model_dir=MODEL_DIR,
        repo_root=fmu_root,
        model_name="pyfmi_csv_source_sink",
        analyses=("baseline",),
        artifacts_root=artifacts_root,
        registry=create_builder_registry(),
        producer_config=PRODUCER_CONFIG,
        builder_options=BUILDER_OPTIONS,
    )

    assert set(builds) == {"baseline"}
    build = builds["baseline"]
    assert isinstance(build, BuiltFixture)
    assert build.model_name == "pyfmi_csv_source_sink"
    assert build.analysis == "baseline"
    assert build.analysis_dir == (
        artifacts_root / "analyses" / "pyfmi_csv_source_sink" / "baseline"
    )
    assert build.model_dir == (
        artifacts_root
        / "models"
        / "pyfmi_csv_source_sink"
        / "baseline"
        / "model"
    )
    assert build.descriptor.path == build.analysis_dir / "analysis.json"
    assert build.descriptor.ssv_path is None
    assert (build.analysis_dir / "analysis.json").read_bytes() == (
        BASELINE_ANALYSIS_JSON.read_bytes()
    )
    assert (build.model_dir / CSV_BINARY).stat().st_size > 0
    _assert_baseline(
        build.model_dir, BASELINE_MODEL_DIR, ignore=frozenset({CSV_BINARY})
    )
    assert not source_target.exists()
    assert _tree_state(*inputs) == before
