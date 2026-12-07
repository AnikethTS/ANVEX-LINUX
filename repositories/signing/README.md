# Signing

Repository metadata and packages are signed. Clients refuse unsigned ANVEX repositories.

- Release-signing keys are separate from build-worker credentials.
- Private keys, owner trusts, and keyrings do not belong in this repository. `.gitignore` rejects `*.key`, `*.pem`, and `*.gpg`.
- The key ceremony, public-key distribution, and revocation steps are not specified yet. They land with the repository snapshot work.
