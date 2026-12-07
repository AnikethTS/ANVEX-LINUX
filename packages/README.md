# Packages

PKGBUILDs live in `core/`, `desktop/`, `applications/`, and `kernel/`. `manifests/repositories.toml` names the repository groups those recipes publish into.

No recipes exist yet. The first packages wait until the Arch development VM and the archiso profile are in place.

Build rules:

- Recipes stay compatible with `makepkg` and produce `.pkg.tar.zst`.
- ANVEX carries a patch only when it delivers a clear product benefit.
- Each recipe records its upstream license, source checksums, and the repository it belongs to.
