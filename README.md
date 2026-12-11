# ssp_references

A curated corpus of SSP fixtures for checking how co-simulation engines behave.
Each fixture is reproducible, documented, and compared against trusted baselines
on `ssp4sim`, `OMSimulator`, and `FMPy`. The product is evidence, not a framework
or an SSP conformance suite: a gate records agreement with references and does
not certify an engine. Target: Linux `x86_64`.

The corpus is 33 SSP fixture directories in four classes, 30 registered models
across 38 cases, and a set of reusable FMU building blocks. It serves engine and
tool developers, fixture authors, and validation engineers.

Start here:

- [Quick start](#quick-start) — install, then build, simulate, compare, and
  report `BouncingBall`.
- [Model catalog](models/README.md) — choose a fixture and find its contract and
  reference baselines.
- [Status snapshot](models/STATUS.md) — which engines have run each model,
  including recorded expected aborts, and how the comparison gates stand.
- [FMI compatibility](FMI-COMPATIBILITY.md) — engine compatibility summary,
  which tools import our FMUs, and what is not covered yet.
- [Documentation index](docs/README.md) — every guide and reference, routed by
  task.

## Quick start

Prerequisites: Python 3.11+ and Linux `x86_64`; `OMSimulator` and `FMPy` are
optional backends (see [Environment](#environment)). Commands below run from
this repository's root.

Clone, create one virtual environment, and install the release-wheel stack:

```bash
git clone <repo-url> ssp_references
cd ssp_references
python3.11 -m venv venv   # use any 3.11+ interpreter; stock python3 may be older
source venv/bin/activate
pip install -r requirements.txt
```

Build, simulate, compare, and report one model:

```bash
python3 scripts/build_models.py run BouncingBall
python3 scripts/run_simulations.py --model BouncingBall
python3 scripts/run_comparisons.py --model BouncingBall
python3 scripts/model_status.py --model BouncingBall
```

The build writes the runnable SSP under `artifacts/models/BouncingBall/`, the
engine results under `artifacts/simulation/BouncingBall/`, and metrics and gate
verdicts under `artifacts/comparisons/BouncingBall/`. The last command prints the
model's status row with its build, per-engine runs (`ok`, `abort`, `failed`,
`missing`), gates, and reference verdicts.

## Find a model

Start at the [model catalog](models/README.md), then check observed state in the
generated [`models/STATUS.md`](models/STATUS.md).

A catalog row gives the model's purpose, the engines it is registered for, its
fixture tier, and a link to its `FIXTURE.md`. The `Backends` column is registration
intent; STATUS is what the last recorded artifacts show. `FIXTURE.md` is the
contract: provenance, architecture, analyses, expected behavior, and the failures
the fixture targets.

The four SSP classes, plus the FMU layer beneath them:

- **Simple reference models** — one-FMU SSPs for smoke checks and basic dynamics.
- **Deterministic signal-propagation fixtures** — algebraically predictable
  outputs, including closed algebraic loops, for cross-engine comparison.
- **Composite SSPs** — several FMUs wired into one system.
- **Special-purpose SSPs** — narrow cases such as scenario handling and legacy
  bodies.
- **FMU building blocks** under `models/fmu/` — prepared FMUs, Modelica blocks,
  and SysML-authored FMUs that the SSPs consume.

An expected failure belongs to its fixture: read the cell and gate semantics in
[Results Interpretation](docs/breakdown/05-operation/results-interpretation.md#quick-status-snapshot)
before calling a failed run a regression. Provenance is recorded in each
`FIXTURE.md`; reference baselines are the CSVs under
`models/ssp/<model>/references/*.csv` registered for that case.

Three SSP fixtures are not registered and therefore have no status row:
`signal_nested_parameter_bindings`, `variation_body_gain`, and `variation_nested`.

## Work with one model

Replace `<model>` with a name from the catalog. This is the full per-model path:

```bash
python3 scripts/build_models.py run <model>
python3 scripts/run_simulations.py --model <model>
python3 scripts/run_comparisons.py --model <model>
python3 scripts/model_status.py --model <model>
python3 scripts/generate_comparative_plots.py --model <model>
```

A model with several cases builds and simulates all of them; add `--case <case>`
to the simulate, compare, status, and plot commands to narrow the run. Build
again only after authored SysML or C sources change — built artifacts persist,
and simulation reads the built SSP as-is.
Artifacts land in `artifacts/models/<model>/`, `artifacts/simulation/<model>/`,
`artifacts/comparisons/<model>/`, and `artifacts/plots/<model>/`.

## Run the full matrix

Simulate every registered case, compare it, and inspect the recorded state:

```bash
python3 scripts/run_simulations.py
python3 scripts/run_comparisons.py
python3 scripts/model_status.py
```

Comparisons record verdicts without failing the command. Two flags separate the
checks:

```bash
# Reference gate only: a trusted baseline fails or is invalid.
python3 scripts/run_comparisons.py --fail-on-gate
# Engine equality only: two backends mismatch or the comparison is invalid.
python3 scripts/run_comparisons.py --fail-on-disagreement
```

For an audited, parallel campaign over the same entry points:

```bash
python3 scripts/run_campaign.py --model BouncingBall
python3 scripts/run_campaign.py --model BouncingBall --fail-on-gate
python3 scripts/run_campaign.py --model BouncingBall --max-workers 8
```

The campaign writes one JSONL log per run to `artifacts/runs/<run_id>.jsonl`. It
needs `sequence_extensions` and Python 3.11+, both satisfied by the default
install; see [Environment](#environment) for the editable development variant.

## Read results

Each engine pair gets an agreement verdict; each configured reference gets a
gate verdict:

- `match` — the two engines produce equal trajectories within `atol`/`rtol`.
- `mismatch` — the engines differ. This is not a correctness judgment.
- `pass` / `fail` — the run does or does not match the trusted reference.
- `invalid` — no measurement supported a judgment; this is not a mismatch/fail.

An agreement verdict is not correctness evidence. Only a reference `pass` says
the trajectory matches a trusted baseline; the repository does not certify
either engine.
Expected failure and guard models exist on purpose: their `FIXTURE.md` states the
outcome to expect.

Result CSVs are derived, git-ignored output. `model_status.py` reports them as
`result CSVs: N/M present`; a missing CSV does not change a completed run's
status, and a declared expected abort is `abort`, not `missing`. Metrics
schemas, cell values, and tolerance sources are in
[Results Interpretation](docs/breakdown/05-operation/results-interpretation.md).

## Environment

One virtual environment per checkout, built from `requirements.txt`.
That file is the single third-party source: one `pyssp-workflow` reference pulls
the eight pyssp and SysML distributions from tagged GitHub release wheels. The
stack is not part of this checkout; edits belong in its own repositories. A
missing release tag makes the install fail with a 404.

For development, install `requirements-dev.txt` and then the sibling checkouts
editable on top of the release-wheel runtime, from this repository's root:

```bash
pip install -r requirements-dev.txt
pip install -e ../pyssp_workflow
```

The remaining siblings (`pyssp_standard_exp`, `pyssp_simulate`, `pyssp_sysml`,
`pyssp_vv`, `sequence_extensions`, `pycps_sysml`, `pyfmi_interfaces`,
`pyfmi_sysml`, `pyfmi_scenario`) follow the same pattern; the notes at the top of
`requirements-dev.txt` list them.

`OMSimulator` and `FMPy` are optional backends: without them their tests skip and
their cases cannot run. The campaign runner's engine,
`sequence-extensions-flow`, is a base dependency of the bundle; the
`requirements-dev.txt` notes recommend installing it editable for campaign work.

This repository is a submodule of the `pyssp_dev` workspace superproject. Run its
scripts and tests from this directory; the one exception is the minimal example,
which runs from the workspace root.

## Repository layout

```text
.
├── models/
│   ├── README.md               # catalog: purpose, backends, fixture tier, FIXTURE.md
│   ├── STATUS.md               # generated build/run/gate snapshot
│   ├── fmu/                    # FMU building blocks, 15 directories
│   │   ├── BouncingBall/       # prepared FMUs: fmu/ only
│   │   ├── Dahlquist/          #   (also Resource, Stair, VanDerPol)
│   │   ├── DivideGuard/        # Modelica blocks: build.py + .mo + fmu/
│   │   ├── Modelica.Blocks.*/  #   Add, Gain, Product, Sine, Step
│   │   ├── GainOffset/         # SysML-authored: architecture/ + src/
│   │   └── scenario/           # SysML-authored: architecture/ + scenario.txt
│   └── ssp/                    # 33 fixture directories; dcmotor keeps ssp/
│       └── <model>/            # architecture/ or ssp/, build.py, FIXTURE.md,
│                               #   references/*.csv on 5 models
├── scripts/                    # build_models.py, run_simulations.py,
│                               #   run_comparisons.py, model_status.py,
│                               #   generate_comparative_plots.py, run_campaign.py,
│                               #   check_sysml_roundtrip.py, clean_python_caches.py
│                               #   plus workflow/ and utils/
├── tests/                      # leveled pytest suite
├── examples/simple_chain/      # minimal architecture -> SSP -> simulation
├── docs/
│   ├── README.md               # documentation index, routed by task
│   ├── breakdown/              # seven current-state layers + index
│   ├── archive/                # dated decision archive and generated registers
│   └── reference/              # naming and dialect references
├── artifacts/                  # generated: build, models, analyses, simulation,
│                               #   comparisons, plots, runs, registry
├── requirements.txt            # single third-party source (release wheels)
├── requirements-dev.txt        # development install; editable siblings listed
├── pytest.ini                  # test paths and level markers
└── ruff.toml                   # shared lint exemptions
```

Only `dcmotor` keeps a checked-in SSP body under `models/ssp/dcmotor/ssp/`; the
other fixtures author or generate their composition. Reference CSVs exist for
`BouncingBall`, `Dahlquist`, `GainOffset`, `Stair`, and `VanDerPol`.

## Tests and lint

```bash
python3 -m pytest tests/
python3 -m pytest tests/ -m level_contract
SSP_REQUIRE_ARTIFACTS=1 python3 -m pytest tests/
ruff check tests scripts
```

The markers are defined in `pytest.ini`: `level_static`, `level_unit`,
`level_component`, `level_contract`, `level_integration`, `level_system`, and
`level_acceptance`. Strict corpus mode (`SSP_REQUIRE_ARTIFACTS=1`, or `CI`)
additionally requires the generated build, analysis, and setup manifests for
every registry case. `ruff.toml` supplies the shared ignore list; ruff is not in
either requirements file, so install it in the venv separately.

## Documentation map

| Task | Read |
| --- | --- |
| Everything, by task | [docs/README.md](docs/README.md) |
| Choose a model | [models/README.md](models/README.md) |
| Observed state | [models/STATUS.md](models/STATUS.md) |
| Read metrics and gates | [docs/breakdown/05-operation/results-interpretation.md](docs/breakdown/05-operation/results-interpretation.md) |
| Architecture | [docs/breakdown/02-architecture/README.md](docs/breakdown/02-architecture/README.md) |
| Build and runtime workflow | [docs/breakdown/03-implementation/workflow.md](docs/breakdown/03-implementation/workflow.md) |
| Add a model | [docs/reference/add-a-model.md](docs/reference/add-a-model.md) |
| Simulation registry and schema | [artifacts/simulation_registry.json](artifacts/simulation_registry.json) and [runtime contract](docs/breakdown/02-architecture/architecture.md#simulation_registryjson) |
| What changed recently | [CHANGELOG.md](CHANGELOG.md) |
| Verification | [tests/README.md](tests/README.md) and [docs/breakdown/04-verification/README.md](docs/breakdown/04-verification/README.md) |
| Minimal example | [examples/simple_chain/README.md](examples/simple_chain/README.md) (command runs from the workspace root) |
| Agent and contributor rules | [AGENTS.md](AGENTS.md) |

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `pip install` fails with 404 for a wheel | The `v<version>` release tag does not exist | Check the reference in `requirements.txt`; use a released version |
| `Unknown workflow(s)` from `build_models.py run` | The name has no `build.py` | `python3 scripts/build_models.py list` shows buildable names |
| `argument command: invalid choice` | Wrong subcommand | Use `list`, `run <model>`, or `run-all` |
| `No simulation cases matched the selected registry filters` | A `--model`, `--case`, or `--backend` filter matched nothing | Check names in `artifacts/simulation_registry.json` or via `model_status.py` |
| `Backends [...] are not listed` during comparison | `--backend` names a backend not in that case's `setup.json` | Simulate that backend for the case, or drop `--backend` |
| `ModuleNotFoundError` for a pyssp package | The virtual environment is not active or incomplete | Activate `venv` and reinstall `requirements.txt` |
