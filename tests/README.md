# Tests

| Path | What it will cover |
|---|---|
| `foundation/` | This tree still contains the baseline documents and manifests. |
| `packages/` | Package builds and dependency transactions. |
| `upgrades/` | Install, upgrade, and rollback of a whole snapshot. |
| `boot/` | QEMU boot smoke tests for the ISO and installed system. |
| `installer/` | Installer runs against disposable virtual disks. |
| `hardware/` | Device-matrix results. The matrix itself is not defined yet. |
| `performance/` | Repeatable boot, memory, CPU, launch, input, frame, I/O, battery, and thermal measurements. |

`foundation/check.sh` is the only check that runs today. Performance numbers are published with the method, the hardware, and the full set of trials. A best single run is not a result.
