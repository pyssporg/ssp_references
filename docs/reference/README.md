# Reference

Naming and dialect references used by fixture authors. Each page states
conventions already in force across `models/`; none introduces new rules.

| File | Use |
|---|---|
| [`add-a-model.md`](add-a-model.md) | end-to-end route from a new `models/ssp/<name>/` directory to registered, built, simulated, and compared evidence |
| [`sysml-naming.md`](sysml-naming.md) | conventions the fixtures under `models/` already follow |
| [`breakdown-naming.md`](breakdown-naming.md) | product-breakdown identifiers, record names, and archive conventions |
| [`port-dialect.md`](port-dialect.md) | how SysML-authored fixtures shape ports around FMU variable names with dots and array brackets |
| [`examples/signal_step_gain.architecture.sysml`](examples/signal_step_gain.architecture.sysml) | worked architecture excerpt starting `package RecoveredFromSSD` |

Read `add-a-model.md` to add a fixture end to end, `sysml-naming.md` before
authoring one, and `port-dialect.md` when a fixture touches FMU variables whose
names a SysML identifier cannot carry.

Back to the documentation index [`../README.md`](../README.md) and the fixture catalog
[`../../models/README.md`](../../models/README.md).
