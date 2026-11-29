# Reference

Naming and dialect references used by fixture authors. Each page states
conventions already in force across `models/`; none introduces new rules.

| File | Use |
|---|---|
| [`sysml-naming.md`](sysml-naming.md) | conventions the fixtures under `models/` already follow |
| [`breakdown-naming.md`](breakdown-naming.md) | product-breakdown identifiers, record names, and archive conventions |
| [`port-dialect.md`](port-dialect.md) | how SysML-authored fixtures shape ports around FMU variable names with dots and array brackets |
| [`examples/signal_step_gain.architecture.sysml`](examples/signal_step_gain.architecture.sysml) | worked architecture excerpt starting `package RecoveredFromSSD` |

Read `sysml-naming.md` before authoring a fixture, and `port-dialect.md` when
a fixture touches FMU variables whose names a SysML identifier cannot carry.

Back to the documentation index [`../README.md`](../README.md) and the fixture catalog
[`../../models/README.md`](../../models/README.md).
