---
id: INFO-006
type: info
title: Results Interpretation Guide
summary: How to read simulation and comparison artifacts.
date: 2026-10-23
status: current
pb_exempt: true
---

# Results Interpretation Guide

This document explains the output files produced by the comparison pipeline.
Use it to understand comparison metrics, interpret the gate verdict, and
diagnose mismatches between simulation backends.

## Artifact Layout

After running the full pipeline, comparison artifacts appear under:

```
artifacts/comparisons/<model>/<analysis>/<backend_a>_vs_<backend_b>/
├── comparison.json        # pairwise comparison manifest
└── metrics.csv            # per-signal comparison metrics

artifacts/comparisons/<model>/<analysis>/comparisons.json   # batch summary
```

## `metrics.csv` Schema

One row per signal per comparison. `run_a` is the reference, `run_b` the
candidate. Columns, in declared order:

- **Identity:** `signal`, `run_a_label`, `run_b_label`.
- **Pointwise error:** `max_abs_error`, `mean_abs_error`, `rmse`.
- **Shift-tolerant error:** `max_shift_abs_error`, `shift_samples`.
- **Normalised error:** `normalisation`, `denominator`,
  `normalised_max_abs_error`.
- **Range:** `run_a_min`, `run_a_max`, `run_b_min`, `run_b_max`.
- **Quality:** `coverage`, `undefined`.

The schema is `pyssp_vv.evidence.METRIC_COLUMNS`.

### Metric Interpretation

- **`max_abs_error`:** worst single-step deviation; a spike here with a low
  `mean_abs_error` points at a timing offset.
- **`max_shift_abs_error`:** the same maximum after searching the declared lag
  window; the gate judges this value.
- **`mean_abs_error`:** average per-step deviation; a broad difference.
- **`rmse`:** RMS of the errors; penalises large deviations.
- **`coverage`:** fraction of the grid where both series carry a value.
- **`undefined`:** reasons a derived value could not be computed.

## `comparison.json` Schema (pairwise)

- **Labels:** `reference_label`, `candidate_label` (written as `run_a_label`
  and `run_b_label` inside `summary`).
- **Paths:** `metrics` relative to the manifest.
- **Summary:** `time_points`, `compared_signal_count`, `max_abs_error`,
  `max_shift_abs_error`, `mean_abs_error`, `rmse`, `max_rel_error`,
  `min_coverage`.
- **Gate:** `gate.status` and `gate.reasons`.
- **Run status:** `status` and `error`.

## `comparisons.json` Schema (batch)

- **Request:** the compared runs and their manifests.
- **Comparisons:** each pair's record, manifest path, and gate.
- **Summary:** `backend_count`, `comparison_count`,
  `max_signal_invariant_abs_error`, `gate_result`.
- **Gate:** the pessimistic combination of the pair verdicts.

## Quick status snapshot

`scripts/model_status.py` prints the last recorded state of every registered
model and case without re-running anything. It reads only
`artifacts/simulation_registry.json` and the artifact manifests, so plain
`python3` is enough. `--registry` defaults to that registry file in the
repository regardless of the current directory, so the command runs from
anywhere; `--json` prints the same data for tooling, and `--require-complete`
exits nonzero when a build, run, or comparison artifact is missing; a matched
`abort` counts as a recorded run, not a missing artifact. An unmatched
`--model` or `--case` is an error, not an empty table.

A row shows a `BUILD` column (`ok`, `incomplete`, `missing`), one column per
backend (`ok`, `abort`, `failed`, `missing`, or `-` when that engine is not
registered for the case), an indented `agreements:` line with
`<engineA>~<engineB>=<match|mismatch|invalid|missing>` per engine pair, and an
indented `refs:` line for each configured reference gate. The footer counts
builds, simulations, agreements, and reference gates, prints a separate
`result CSVs: N/M present` line, and lists `models/ssp/*` fixtures that are not
in the registry.

`missing` is an absent artifact; `abort` is a recorded initialization abort on
a backend the case declares in `expected_aborts`. An undeclared abort propagates
as a run error and writes no manifest, so only a declared abort is recorded as
`abort`. The declaration schema and its failure rule are in
[`architecture.md` § simulation_registry.json](../02-architecture/architecture.md#simulation_registryjson).
`--require-complete` treats an absent build, run, or comparison artifact as
failure; a matched `abort` is recorded evidence, not a missing run, so it
satisfies the run requirement alongside `ok`. A completed run stays `ok` when
its `result.csv` is absent — result CSVs are git-ignored derived output in this
checkout — so a missing CSV does not change run status, and `--require-complete`
does not require one. A recorded `fail` or `invalid` is evidence, not a missing
artifact, so the option leaves it alone; read it against the fixture's
`FIXTURE.md` before calling it a regression. Status describes the last recorded
artifacts and is not a certification. The generated
[`models/STATUS.md`](../../../models/STATUS.md) is the repository's snapshot of
this same state.

## Criteria and Verdicts

Both checks apply the same comparison criteria, but they answer different
questions. An engine pair records `match`, `mismatch`, or `invalid`: equality
within tolerance, not correctness. A trusted reference records `pass`, `fail`,
or `invalid`: the only correctness gate. `invalid` means the comparison was not
fit to judge; it is not a `fail`.

- **Match / pass:** every judged signal meets `atol`/`rtol`; invariants hold.
- **Mismatch / fail:** a signal or invariant misses its criterion.
- **Invalid:** no measurement supported a judgment (no comparable samples,
  coverage below the minimum, non-finite reference range, or shift at the search
  boundary). A flat (constant) signal is judged with `flat_criterion`, not
  marked invalid.
- **Tolerance source:** the registry `criteria` entry, frozen into `setup.json`.

`run_comparisons.py` records verdicts without failing; `--fail-on-gate` exits
nonzero when a reference gate fails or is invalid, and
`--fail-on-disagreement` exits nonzero when an engine pair mismatches or is
invalid. It skips a manifest whose status is
not `completed`, printing
`Skipping aborted simulation for <model>/<case>: <backend>`; an aborted run
contributes no engine pair or reference comparison.

## Fixture-Specific Notes

- **Deterministic signal-propagation** models have algebraically predictable
  outputs, so the gate runs at tight tolerances.
- **Guard fixtures** (`signal_init_chain_guard`, `signal_init_loop_guard`) fail
  initialization by design. `signal_init_chain_guard` aborts on `ssp4sim` and
  runs on `OMSimulator`; `signal_init_loop_guard` aborts on both. Each declared
  abort records `simulation.json` with `status: aborted` and no `result.csv`, so
  its cell reads `abort`; those non-`ok` cells and the recorded error lines are
  the expected evidence. Each `FIXTURE.md` states the required engine behavior.
- **Simple reference models** show small solver-dependent drift.
- **Composite models** (dcmotor, ravs_v1, ravs_v2) show wider divergence from
  multi-FMU coupling and cross-component signal routing.

## Related

- `EVAL-001` - test strategy, fixture classes, and acceptance philosophy.
- `INFO-002` - runtime contract and artifact connection chain.
- `EVAL-005` - metric schema and gate rules.
- `scripts/model_status.py` - stdlib-only status snapshot over the registry and
  artifact manifests.
