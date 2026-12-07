# DESKTOP-002: Investigate Smithay for the compositor

- Status: Evaluation required
- Date: 2026-12-08

## Context

Writing Wayland protocol handling, DRM/KMS, and input from nothing would delay the desktop and create a long-term maintenance burden. A Rust compositor framework already exists.

## Decision

Smithay is the candidate framework for the ANVEX compositor. The project adopts it for production only after a proof of concept shows it can cover the session ANVEX needs.

The proof of concept must exercise:

- launching Wayland clients
- window management
- input through libinput
- display management through DRM/KMS
- a practical accelerated render path
- multi-monitor behavior
- session startup and shutdown

The starting render path is EGL/OpenGL through Mesa. Vulkan is reconsidered only with measurements. Frame scheduling follows the display refresh rate.

## Consequences

- No compositor crate is added until that proof of concept is the task being built.
- Protocol implementations stay inside Smithay and the upstream Wayland protocols.
- If the proof of concept fails, a replacement framework is a new ADR.
