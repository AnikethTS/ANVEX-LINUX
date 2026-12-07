# Signing

Repository metadata and packages are signed. Clients refuse unsigned ANVEX repositories.

- Release-signing keys are separate from build-worker credentials.
- Private keys, owner trusts, and keyrings do not belong in this repository. `.gitignore` rejects `*.key`, `*.pem`, `*.gpg`, and `repositories/signing/dev-snapshot.homedir/`.
- `dev-snapshot.pub.asc` is a development key used to sign snapshot manifests in this repository. It is not the release key users will trust for a stable channel. The private half stays in the gitignored homedir on the machine that created it.
- The production key ceremony, distribution, and revocation steps are still open. Stable promotion does not happen with the development key alone: the snapshot must already be on testing, and a named approval has to be passed to `release/promotion/snapshot.py promote`.
