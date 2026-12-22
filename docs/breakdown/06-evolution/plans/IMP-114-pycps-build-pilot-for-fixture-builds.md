# IMP-114 — pycps_build pilot for fixture builds

## Intent

Prove or reject `pycps_build` as the build mechanism for SysML-authored SSP fixtures in `ssp_references`, starting from `pyfmi_csv_source_sink`. The outcome is an artifact-identical build path plus a decision on migrating the next fixtures, not a general rewrite of the fixture corpus.

## Scope

Changes: `pyfmi_csv_source_sink` fixture build, `ssp_references` tests and notes, `pycps_build` naming, seeded-output skip, inheritance-rank selection, and the `pyfmi_sysml` FMU validator required by the pilot. The rank contract is an explicit user-approved scope expansion. The scenario fixture migrates only if the pilot passes. Variation fixtures, analysis-builder registration upstream, and release wiring are out of scope until the pilot decision is recorded.

## Steps

1. Survey SSP fixtures for buildable leaves and builder matches. Done. Finding: plain FMUs resolve to existing artifacts; producer leaves are the exception; markers must stay standalone.
2. Migrate `pyfmi_csv_source_sink` to explicit `fmu_meta.source` and remove the attach post-processing. Done. `build_fixture` packages `resources/CsvSource.fmu` from the declared path.
3. Exercise `pycps_build` end to end in a scratch run. Done. Plan and builders verify; generated SSD is byte-identical to the baseline; `analysis.json` matches `generate_analysis`.
4. Clean `pycps_build` naming so graph construction, graph execution, and outputs are not called plan/receipt. Done in `repos/pycps_build`; tests pass; seeded `BuildContext.outputs` are skipped.
5. Replace boolean-only selection with an inheritance-rank contract and add the `pyfmi_sysml` `fmu` validator. Done after explicit scope expansion. Markers stay standalone; `pycps_build` compares `Builder.rank`; included vocabulary definitions are not build nodes; producer outputs are validated through the shared FMU-shape check. `pycps_build` 21 not-slow tests and ruff pass; `pyfmi_sysml` 350 not-slow tests and ruff pass; a scratch graph for `pyfmi_csv_source_sink` built `CsvSource`/`Gain`/`System` with builders `csv`, `fmu`, and `ssp`, and the emitted SSD was byte-identical to the baseline.
6. Build a shared `ssp_references` helper that runs `build_graph` for non-variation fixtures, passes producer options, and replicates the committed unpack/strip layout. Not started. Artifact must stay identical.
7. Migrate one additional simple fixture and record the route as accepted or rejected. Not started.
8. Close: durable findings move to `INFO-008` (or the owning leaf), and any cross-repo decision record is filed. Not started.

## Acceptance

- `pyfmi_csv_source_sink` builds and the baseline artifacts match before/after for SSD and analysis.json.
- A migrated fixture passes `tests/test_sysml_fixtures.py` and `tests/test_artifact_corpus.py`.
- The pilot concludes with one decision: adopt `pycps_build` for simple fixtures, or keep the current path with documented reasons.

## Verification

- `cd repos/ssp_references && ../../.venv-experimental/bin/python scripts/build_models.py run pyfmi_csv_source_sink` — built baseline model; SSD diff vs baseline was empty; `analysis.json` identical to `generate_analysis`.
- `pytest -q tests/test_sysml_fixtures.py tests/test_artifact_corpus.py` — 58 passed, 1 skipped (strict artifact mode off).
- `pytest -q -m 'not slow'` in `repos/pycps_build` — 19 passed; `ruff check src tests examples` — all checks passed.

## Stop condition

Stop and re-plan if the builder path cannot reproduce a fixture byte-identically, if inheritance-rank selection cannot stay generic across producers, or if the helper would require fixture-specific shims instead of one shared route.
