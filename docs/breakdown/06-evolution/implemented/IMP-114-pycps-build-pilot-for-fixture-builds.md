---
id: IMP-114
type: imp
title: pycps_build pilot for fixture builds
summary: pycps_build drives simple non-variation fixture builds and DD-025 records the adoption boundary
date: 2026-12-22
status: implemented
---

# pycps_build pilot for fixture builds

## Purpose

Fixture authors and build-pipeline maintainers use this item to decide whether `pycps_build` should drive fixture builds, and the failure to avoid is an unproven builder integration that quietly changes artifacts or stays optional.

---

`pycps_build` should be tested end to end on `ssp_references` fixtures, starting from `pyfmi_csv_source_sink`, so the repository can judge whether the builder graph replaces the CLI shell-out and ad hoc post-build attachment without weakening the built artifact.

The problem this item owns: fixture builds rely on SysML-authored models but construct artifacts through a split path — in-process `pyfmi_sysml` wrappers for FMU shape, shell-out to the `pyssp` CLI through `pyssp_workflow` for SSP/analysis, plus fixture-local `build.py` post-processing. `pycps_build` is the added decoupling layer whose graph can order leaves and composites deterministically, but its fitness in this repository is unproven.

Evidence established during the pilot:

- `pycps_sysml` already exposes both read paths through `effective_members`, `is_fmu_model`, and `fmu_metadata`; inherited `FmuModel` content is reachable from a builder node, so `FmuModel` stays the shared location marker.
- 79 of 80 FmuModel definitions in the 33 SSP fixtures resolve to an existing FMU through `target_for_part`; only the CSV source had none.
- `pyfmi_csv_source_sink` now declares explicit `CsvSourceFmu.source` into its `artifacts/build/` output; the built export packages the generated FMU from that declared path, the `ssp` builder produces an SSD byte-equivalent to the baseline build, and `pytest -q tests/test_sysml_fixtures.py tests/test_artifact_corpus.py` passes 58 with 1 skip.
- Buildable supertypes used to make a local producer marker derived from `FmuModel` a build node. The pilot now exempts definitions supplied by an included root and adds inheritance-rank selection, so common-vocabulary markers can specialize `FmuModel`; locally declared empty markers still become nodes and should remain standalone until the common vocabulary is moved.
- `pyfmi_sysml` now registers `fmu`, an `FmuModel` validator that returns an `fmu` receipt for the declared source. It accepts an FMU zip or extracted FMU directory, and producer builders validate their outputs with the same shared FMU-shape check.
- A scratch graph for `pyfmi_csv_source_sink` selected `csv`, `fmu`, and `ssp` for `CsvSource`, `Gain`, and `System`; the emitted SSD was byte-identical to the baseline. The shared helper `scripts/graph_fixture.py` now builds the same fixture through `pycps_build` into a temporary output, unpacks and strips it into the `build_fixture` layout, and reproduces the committed SSD, SSV, and `analysis.json` byte-for-byte under `tmp_path`; `tests/test_graph_fixture.py` covers it. The live `pyfmi_csv_source_sink/build.py` now uses that helper, and the rebuilt tracked model/analysis artifacts remain unchanged.
- `signal_step_gain` now uses the same helper, with its committed Step and Gain FMUs and the post-build external SSV+SSM binding left as-is. A graph-route build plus `bind()` reproduces the committed SSD, `ScenarioSet.ssv`, and `analysis.json` byte-for-byte under `tmp_path`; the live fixture rebuild leaves tracked artifacts unchanged.
- `pyssp_sysml.generate_analysis` produced `analysis.json` identical to the checked-in baseline, so an in-process analysis builder is viable.

The item is complete. DD-025 adopts `pycps_build` for simple non-variation fixture builds through `scripts/graph_fixture.py`; `pyfmi_csv_source_sink` and `signal_step_gain` are migrated. Variation planning, scenario-fixture migration, analysis-builder registration, and release installation wiring remain separate decisions.

Owning leaves: `INFO-008` for the build/analysis/runtime workflow boundary; `DD-025` records the adoption decision. Follow-up boundaries: variation redefinition planning, registering an `analysis` builder in `pyssp_sysml`, and `ssp_references` fixture build migration are separate decisions once this pilot proves or rejects the route.
