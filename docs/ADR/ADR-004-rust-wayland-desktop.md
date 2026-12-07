# ADR-004: Custom Wayland desktop in Rust, with selected C++

- Status: Accepted
- Date: 2026-12-08

## Context

The desktop is a primary part of the product. It needs one main implementation language so the compositor and the shell can share a design, and a narrow exception where an existing toolkit is the better fit.

## Decision

ANVEX builds a custom Wayland desktop. Rust is the language for the compositor and the shell. Selected Qt/C++ components are allowed where a prototype shows they are justified. The candidates for that exception are Settings and Files.

The shared widget toolkit is an open prototype. The project keeps one toolkit family once that prototype chooses it.

## Consequences

- Desktop crates will live under `desktop/`.
- Smithay is evaluated separately in DESKTOP-002.
- Process boundaries are DESKTOP-004.
