# Product Breakdown - ssp_references

Canonical current state for the SSP reference fixture repository: why it exists, what it promises, how it is organized, and how it is checked.

This tree is the canonical current state. Getting started and the per-model
workflow live in the root [`README.md`](../../README.md); the task-based
documentation index is [`docs/README.md`](../README.md).

## The Seven Layers

- [00-intent/](00-intent/) - why the project exists, who it serves; start with [intent.md](00-intent/intent.md).
- [01-product/](01-product/) - promised capabilities and scope.
- [02-architecture/](02-architecture/) - how deliverables, evidence, and work are organized.
- [03-implementation/](03-implementation/) - concrete authoring, build, and runtime assets.
- [04-verification/](04-verification/) - how claims are checked.
- [05-operation/](05-operation/) - how authors run, maintain, and release.
- [06-evolution/](06-evolution/) - candidates for controlled change.
- the decision archive ([`../archive/archive.zip`](../archive/archive.zip)) - flat, dated history, read via `pb archive --root docs/breakdown`, never browsed.

## Boundary Rule

Current state lives in layer leaves. History lives in [`../archive/archive.zip`](../archive/archive.zip). Registers are generated ([`../archive/README.md`](../archive/README.md), [`../archive/design-choice-log.md`](../archive/design-choice-log.md), [`../archive/traceability-map.md`](../archive/traceability-map.md)) with `pb registers --root docs/breakdown`; never edit them by hand.

Information flows downward only: Intent, Product, Architecture, Implementation, Verification, Operation. Evolution holds candidates, never current state.

## Excludes

- Dated rationale in layer leaves: use `pb archive --root docs/breakdown`.
- Implementation detail in high layers: route to the owning layer.
- Hand-maintained decision logs or traceability maps: regenerate with `pb registers --root docs/breakdown`.
