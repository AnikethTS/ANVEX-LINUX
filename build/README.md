# Build

Workers call `makepkg` in an isolated environment. This directory holds that automation once it exists.

| Path | Contents |
|---|---|
| `makepkg/` | Shared makepkg configuration for ANVEX builds. |
| `workers/` | Isolated build-worker entry points. |
| `dependency-check/` | Full-transaction dependency checks. A package that builds alone is not enough. |
| `reproducibility/` | Build-environment notes and reproducibility checks. |
| `sbom/` | SBOM generation for published artifacts. |

Provenance for a published package includes source revision, checksums, build environment, logs, SBOM, and artifact hashes.
