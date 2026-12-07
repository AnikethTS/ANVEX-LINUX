# Security

ANVEX treats signature checks, isolated builds, and recovery as part of the product. Benchmark numbers are not a reason to turn security features off.

## Baseline

- Package and repository metadata are signed, and clients verify those signatures.
- Package builds run in isolated workers with least privilege.
- Build credentials and release-signing authority are different keys.
- Private keys, keyrings, and signing tokens stay out of git. See `repositories/signing/README.md`.
- Published builds keep an SBOM, source revision, checksums, and artifact hashes.
- Critical security fixes ship between feature releases. They do not wait for the next six-month release.
- Encrypted installs use LUKS2 when the user selects encryption.
- Secure Boot is an open design: keys, enrollment, and the user trust model are not defined yet.
- Desktop applications do not run as root. Privileged work goes through a narrow system service with an authorization check.
- Launcher and settings services do not expose unrestricted command execution.
- D-Bus inputs are validated. Each operation has its own authorization rule.

## Reporting

A public security contact is not published yet. Until it is, report an undisclosed vulnerability directly to the maintainers in private. Do not open a public issue, pull request, or commit that includes the details.

Once a fix exists, the advisory belongs in `release/security-advisories/`.

## Recovery

A Btrfs snapshot is one input to rollback, together with the package database, boot entries, the EFI system partition, and user data. Restoring an old filesystem tree by itself is not a supported recovery.
