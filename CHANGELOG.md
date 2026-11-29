# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `scripts/model_status.py` reports each registered model's build state, per-backend simulation status, and comparison gate verdicts, with a `--json` form for tooling.
- `FMI-COMPATIBILITY.md` documents which exporters' FMUs are imported and simulated here, which tools have imported pyssporg FMUs, and the FMI scope (FMI 2, Co-Simulation export).

### Changed

- README and documentation restructured around getting started, finding a model, and the per-model workflow; stale layout, package-provenance, and reference-path statements corrected.
