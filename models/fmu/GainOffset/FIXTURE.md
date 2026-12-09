# GainOffset — FMU architecture and source

## Origin

Authored in this repository on 2026-11-05; no upstream fixture was imported.
`architecture/GainOffset.sysml` declares the FMI 2.0 CoSimulation interface and
marks the `Generator` definition `:> FmuModel`; `src/GainOffset.c` implements
it. The system that embeds the FMU, its `baseline` analysis, and the end-to-end
provenance live in `models/ssp/GainOffset/FIXTURE.md`.

## Overview

This directory holds the FMU half of the minimal end-to-end SysML → FMI → SSP
fixture. The architecture declares one component — three parameters and one
output — and the build emits its C interface headers and
`modelDescription.xml`, compiles `src/GainOffset.c` into `Generator.so`, and
packages `Generator.fmu`. The physics is the closed form
`y(t) = offset + gain * sin(2 * pi * frequency * t)`, so a trajectory
difference is a pipeline defect, not a numerical one.

## Architecture Source

- `architecture/GainOffset.sysml` is the canonical FMU architecture. It
  declares only the FMU — ports, `GeneratorParameters`, `FmuMetadata`, and
  `Generator :> FmuModel` — and refers to no embedding system. The system
  fixture consumes this directory as an include root; it holds no copy and no
  symlink.
- `Generator` is the FMU definition. The `FmuModel` marker declares it as the
  export unit, so the generators export this definition directly instead of
  selecting leaf components below a container root.
- `src/GainOffset.c` implements the generated FMI 2.0 CoSimulation interface;
  its `MODEL_NAME` is `"Generator"`.
- There is no binary and no definition text here, so this directory is not
  loadable as an FMU on its own. The committed
  `artifacts/build/GainOffset/Generator.fmu` archive is the definition copy
  consumers read.

## Strategy Role

- Pipeline half: proves the emitted C interface, `modelDescription.xml`, and
  compiled binary agree on one variable set.
- Regression anchor for FMI emission and archive packaging.
- Reproduction check: the definition set and the archive must be byte-stable
  across reruns.

## Rebuild

`./venv/bin/python scripts/build_models.py run GainOffset`

`models/fmu/GainOffset/build.py` builds the FMU:

1. `pyfmi_sysml.generate_c_headers` and
   `generate_model_description` (both `composition="Generator"`) write the C
   interface headers and
   `modelDescription.xml` to `artifacts/build/GainOffset/`.
2. `gcc -std=c11 -O2 -fPIC -shared` compiles `src/GainOffset.c` into
   `artifacts/build/GainOffset/Generator.so`.
3. `pyssp_standard.FMU.package` writes
   `artifacts/build/GainOffset/Generator.fmu`.

The SSP build then runs `models/ssp/GainOffset/build.py`, which derives the SSP
and the `baseline` analysis from the system architecture (`System`) and embeds
the archive.

## Determinism

`generation_time` is injected as `2026-01-01T00:00:00Z`, and the `guid` is the
uuid5 derived from the exported model name `Generator`; `modelName` and
`modelIdentifier` are both `"Generator"`. The definition records
`generationTool="pyfmi_interfaces tooling"` and emits real starts in shortest
form (`2`, `1`). Two consecutive rebuilds produce an identical definition set
(headers and `modelDescription.xml`, `sha256sum` per file) and a byte-identical
archive on the same toolchain.

Producing packages: `pyfmi_interfaces 0.6.0`, `pyfmi_sysml 0.2.0`,
`pycps_sysml 0.4.0`, `pyssp_standard 0.9.4.dev0`.

Recorded hashes with `gcc (Ubuntu 13.4.0-6ubuntu1~22~ppa2) 13.4.0`:

- `Generator.fmu`: `90bfbe3b032a320eec6d4d86ef2a61e448500e23b0c46251e953943a1647bb12`
- `Generator.so`: `cbe3e128eb676ba0518904096ec6d6b8c841f075ac1a471e46c7c85f0e416aa8`
- `modelDescription.xml`: `e42fd07252a093b06b01811b2ca9ed9d0edea3943e743d652a8946af38800cc1`
- `sources/GainOffset_Generator.h`: `523ae42919fc3bd2778451e5ae36bab0659c548068a6970e9d439655dfccfda5`
- `sources/GainOffset_InterfaceCommon.h`: `040ca49f9a62f3e46fa9ce197ee449612d6dc9d98bfd25b3c434d8799339ae9d`
