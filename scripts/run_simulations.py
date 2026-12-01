#!/usr/bin/env python3

from __future__ import annotations

import argparse
from pathlib import Path

from workflow.registry import default_registry_path, load_registry
from workflow.setup import SimulationSetup, prepare_setup
from workflow.simulate import SimulationRequest, simulate_backend


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run registered SSP simulation cases.")
    parser.add_argument(
        "--registry",
        type=Path,
        default=default_registry_path(),
        help="Path to the simulation registry JSON.",
    )
    parser.add_argument(
        "--model",
        dest="models",
        action="append",
        help="Limit execution to the named model. Repeat to select multiple models.",
    )
    parser.add_argument(
        "--case",
        dest="cases",
        action="append",
        help="Limit execution to the named case. Repeat to select multiple cases.",
    )
    parser.add_argument(
        "--backend",
        dest="backends",
        action="append",
        help="Limit execution to the named backend. Repeat to select multiple backends.",
    )
    manifest = parser.add_mutually_exclusive_group()
    manifest.add_argument(
        "--prepare-only",
        action="store_true",
        help="Prepare each selected setup, write its setup manifest, and exit.",
    )
    manifest.add_argument(
        "--skip-setup-manifest",
        action="store_true",
        help="Reuse the existing setup manifest instead of writing it.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    registry = load_registry(args.registry)
    specs = registry.expand(
        model_names=args.models,
        case_names=args.cases,
    )
    backend_filter = {str(name).lower() for name in (args.backends or ())}
    selected = [
        (spec, tuple(backend for backend in spec.backends if not backend_filter or backend in backend_filter))
        for spec in specs
    ]
    selected = [(spec, backends) for spec, backends in selected if backends]
    if not selected:
        raise ValueError("No simulation cases matched the selected registry filters")

    for spec, backends in selected:
        if args.skip_setup_manifest:
            manifest_path = spec.layout.setup_manifest_path
            if not manifest_path.is_file():
                raise FileNotFoundError(
                    f"Setup manifest not found: {manifest_path}; "
                    "run without --skip-setup-manifest first"
                )
            setup = SimulationSetup.from_manifest(manifest_path)
        else:
            setup = prepare_setup(spec)
            setup.write_manifest()

        if args.prepare_only:
            print(setup.manifest_path)
            continue

        for backend in backends:
            request = SimulationRequest(
                setup=setup,
                backend=backend,
                executor=spec.executor,
                executor_options=spec.executor_options,
            )
            run = simulate_backend(request, expected_abort=backend in spec.expected_aborts)
            print(run.manifest_path)
            if run.status == "aborted":
                print(f"expected abort: {backend} ({run.error})")
                continue
            print(run.result_path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
