# DESKTOP-003: Rust-first desktop implementation

- Status: Accepted
- Date: 2026-12-08

## Context

The compositor, session manager, and shell should share a language. A few large desktop surfaces may be better served by an existing toolkit.

## Decision

These components are Rust:

- compositor
- shell and session manager
- panel
- dock
- launcher
- control center
- notifications
- workspace overview

Settings is Rust, with Qt/C++ allowed where a prototype justifies it. Files may be Rust or Qt/C++. The choice is recorded before that application is started.

## Consequences

- The Arch development VM includes `rust` and `cargo`.
- A second UI toolkit needs the prototype described in ADR-004. It does not arrive one widget at a time.
