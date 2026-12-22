#!/usr/bin/env python3
"""Shared fixture build with the SysML -> SSP step run by ``pycps_build``.

Mirrors :func:`pyssp_workflow.authoring.build_fixture` with one change: the
model SSP is exported in-process through ``pycps_build`` (``build_graph`` +
``execute_graph``) instead of shelling out to ``pyssp generate ssp``. Analysis
generation stays on the existing ``build_analysis`` /
``derive_analysis_from_sysml`` path; no analysis builder is registered.

Included roots are structural. Producer parts in the model root are ordinary
graph nodes, so included definitions remain visible for cross-root analysis but
are not built directly.

Scope guard: non-variation fixtures only. ``selections`` and
``configurations`` are rejected outright, and an architecture that declares
variation points raises before any build step runs, so no selected or
redefined scope is silently built. Variation fixtures build through
``pyssp_workflow.authoring.build_fixture``.

Builder registry: the explicit ``csv``/``fmu``/``scenario``/``ssp`` builders
are registered when ``pyfmi_sysml`` and ``pyssp_sysml`` are importable.
Standalone release requirements (``requirements.txt``) do not install
``pyfmi-sysml``, so there the helper falls back to entry-point discovery
(``default_registry()``); producer leaves then fail loudly with
``BuilderSelectionError`` because no installed builder claims them.
Requirements are not edited by this module.

The exported SSP is written to a temporary directory that is never committed;
only the unpacked, model-exchange-stripped layout lands in
``<artifacts_root>/models/<model>/<analysis>/<build_name>``. The return value
is the same ``fixture.BuiltFixture`` records ``build_fixture`` produces, so
``report_builds`` consumes them unchanged.

``validate_fmus`` is not exposed: the ``ssp`` builder always validates, which
is the safe default. FMU-FMI implementation claims are out of scope.
"""

from __future__ import annotations

import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path

import pycps_sysml
import pycps_sysml_definitions
from pycps_build import (
    ArtifactReceipt,
    BuilderRegistry,
    BuildContext,
    build_graph,
    default_registry,
    execute_graph,
)
from pycps_sysml.parameters.variation import has_variation
from pyssp_standard import unpack_archive

from pyssp_workflow import fixture
from pyssp_workflow.analysis import read_analysis_descriptor
from pyssp_workflow.authoring import build_analysis
from pyssp_workflow.authoring._dirs import reset_dir
from pyssp_workflow.authoring._fmu import strip_model_exchange

__all__ = ["build_graph_fixture"]


def _builder_registry() -> BuilderRegistry:
    """Explicit producer/ssp builders when importable, else entry-point discovery."""
    try:
        from pyfmi_sysml.builders.csv import CsvBuilder
        from pyfmi_sysml.builders.fmu import FmuBuilder
    except ImportError:
        return default_registry()
    from pyssp_sysml.builder import SspBuilder

    registry = BuilderRegistry()
    registry.register(CsvBuilder())
    registry.register(FmuBuilder())
    try:
        from pyfmi_sysml.builders.scenario import ScenarioBuilder
    except ImportError:
        pass
    else:
        registry.register(ScenarioBuilder())
    registry.register(SspBuilder())
    return registry


def _ssp_archive(outputs: Mapping[str, ArtifactReceipt]) -> Path:
    archives = [receipt for receipt in outputs.values() if receipt.kind == "ssp"]
    if len(archives) != 1:
        raise RuntimeError(
            f"expected exactly one ssp receipt from the build graph, "
            f"got {len(archives)}"
        )
    return Path(archives[0].path)


def build_graph_fixture(
    *,
    model_dir: Path | str,
    repo_root: Path | str,
    model_name: str | None = None,
    composition: str = "System",
    analyses: Sequence[str],
    build_name: str = "model",
    artifacts_root: Path | str | None = None,
    pyssp: str | Path | None = None,
    selections: Mapping[str, Mapping[str, str]] | None = None,
    configurations: Mapping[str, str | None] | None = None,
    core_definitions: bool = True,
    includes: Sequence[Path | str] = (),
    builder_options: Mapping[str, Mapping[str, object]] | None = None,
) -> dict[str, fixture.BuiltFixture]:
    """Build one analysis and one unpacked model SSP per analysis, by graph.

    ``builder_options`` maps a part name to that builder's build-only
    settings (for example ``{"CsvSource": {"csv_path": ...}}`` for the
    ``csv`` builder); it reaches ``BuildContext.builder_options`` unchanged.
    ``includes`` reaches the analysis CLI as repeated ``--architecture``
    roots and the graph load as additional merge roots, after the model
    root; ``core_definitions`` appends the dialect core after the caller's
    includes, mirroring the CLI's ``--core-definitions``. Included roots
    remain structural and are never built directly. The new SSP is
    written to a temporary directory and unpacked with
    :func:`pyssp_standard.unpack_archive` (``recursive_fmus=True``); the
    temporary archive is never committed.
    """
    if selections:
        raise ValueError(
            "selections are not supported by the graph helper: it builds "
            "non-variation fixtures only; use pyssp_workflow.authoring."
            "build_fixture for variation selections"
        )
    if configurations:
        raise ValueError(
            "configurations are not supported by the graph helper: it builds "
            "non-variation fixtures only; use pyssp_workflow.authoring."
            "build_fixture for variation configurations"
        )
    model = Path(model_dir)
    name = model_name or model.name
    artifacts = fixture.artifacts_root(repo_root, artifacts_root)
    architecture_dir = model / "architecture"
    load_roots = [*includes]
    if core_definitions:
        load_roots.append(pycps_sysml.core_definitions())
    architecture = pycps_sysml.load(architecture_dir, *load_roots)
    if "PyfmiProducers" in architecture.imports:
        producers_root = pycps_sysml_definitions.producers_definitions()
        present = {Path(root).resolve() for root in load_roots}
        if producers_root.resolve() not in present:
            # Compatibility shortcut: SspBuilder reloads from source, so pass
            # it the same roots until SSP assembly accepts a loaded Architecture.
            load_roots.append(producers_root)
            architecture = pycps_sysml.load(architecture_dir, *load_roots)
    if has_variation(architecture):
        raise ValueError(
            f"{name}: architecture declares variation points; the graph helper "
            "builds non-variation fixtures only; use pyssp_workflow.authoring."
            "build_fixture"
        )

    builds: dict[str, fixture.BuiltFixture] = {}
    for analysis in analyses:
        analysis_dir = fixture.analysis_dir(artifacts, name, analysis)
        model_build_dir = fixture.model_dir(artifacts, name, analysis, build_name)

        build_analysis(
            architecture_dir,
            analysis_dir,
            analysis,
            name,
            pyssp=pyssp,
            core_definitions=core_definitions,
            includes=includes,
        )
        reset_dir(model_build_dir)
        with tempfile.TemporaryDirectory(prefix=f"{model_build_dir.name}_") as temp:
            graph = build_graph(architecture, composition)
            context = BuildContext(
                architecture=architecture,
                composition=graph.composition,
                output_dir=Path(temp),
                architecture_path=architecture_dir,
                fmu_root=Path(repo_root),
                includes=tuple(load_roots),
                builder_options=builder_options or {},
            )
            result = execute_graph(graph, _builder_registry(), context)
            archive = _ssp_archive(result.outputs)
            unpack_archive(
                archive,
                model_build_dir,
                recursive_fmus=True,
                overwrite=True,
            )
        strip_model_exchange(model_build_dir)
        descriptor = read_analysis_descriptor(analysis_dir / "analysis.json")
        builds[analysis] = fixture.BuiltFixture(
            model_name=name,
            analysis=analysis,
            analysis_dir=analysis_dir,
            model_dir=model_build_dir,
            descriptor=descriptor,
        )
    return builds
