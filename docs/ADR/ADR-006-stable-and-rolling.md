# ADR-006: Stable is the default edition; Rolling is optional

- Status: Accepted
- Date: 2026-12-08

## Context

Some users want a predictable desktop. Others want Arch's pace. Shipping those as two diverging distributions would double the maintenance.

## Decision

ANVEX Stable is the default edition. Rolling is an optional channel. Testing is the channel for release candidates and contributors.

The channel names are promotion policies. They share package provenance and snapshot identity. ANVEX does not keep three independently edited copies of each package.

## Consequences

- `distribution/defaults/baseline.toml` sets `default_channel` to `stable`.
- Install profiles subscribe to stable unless the user chooses otherwise.
- Channel behavior is specified further in `docs/REPOSITORIES.md`.
