---
id: IMP-113
type: imp
title: Fail initialization on a divide-by-zero instead of warning
summary: Add reference evidence that an initialization-time divide-by-zero is a hard failure; decide whether loop-breaking may still evaluate at zero
date: 2026-12-01
status: suggested
---

# Fail initialization on a divide-by-zero instead of warning

## Purpose

The reference maintainer deciding what the suite must reject uses this candidate to require a hard failure for an initialization-time divide-by-zero, so a tolerated zero evaluation cannot pass as a warning.

---

## Objective And End State

The reference suite carries a fixture and expected result where an FMU divides by zero during initialization and the engine must abort with a clear diagnostic, not log a warning and continue. `signal_init_loop_guard` is updated to the chosen policy: either the enter-time zero evaluation is fatal, or the loop-breaking strategy is explicitly exempt and the exemption is declared in the fixture.

## Evidence

`signal_init_loop_guard` logs `division by zero at time 0, (a=100) / (b=0)` at enter-init yet completes. The engine's `write_real` discards the dummy `fmi2GetReal` status and checks only the setter (`ssp4sim src/lib/include/utils/fmi/fmi4c_adapter.cpp:675-681`); `read_real` logs "Trying to continue" on failure (`:600-614`). The fixture accepts either loop-breaking or a loud abort (`models/ssp/signal_init_loop_guard/FIXTURE.md`), so the suite cannot distinguish a tolerated zero evaluation from a fatal one.

## Rationale

A divide-by-zero hides a bad initialization frontier and trades a loud modeling error for a plausible trajectory. Loop-breaking intentionally evaluates the block at zero and then iterates, so a strict default needs a declared tolerant path rather than an implicit one.

## Owner And Blocker

`ssp4sim` owns status propagation and the initialization policy; this repository owns the fixture and the expected verdict. Blocker: the policy decision (strict by default versus opt-in) and whether loop-breaking may evaluate at zero.

## Traceability

- Fixtures: `models/ssp/signal_init_loop_guard`, `models/ssp/signal_init_chain_guard`.
- Sources: `ssp4sim` `src/lib/include/utils/fmi/fmi4c_adapter.cpp:675-681`; this repository's recorded run and `FIXTURE.md`.
