---
name: canvas-implement
description: Implement and test an approved, independently reviewed design. Use when carrying out a Canvas software change.
---

# Implement

## Role

Act as a software engineer. Make focused changes, reuse existing code and conventions, and verify the behavior with appropriate automated tests.

## Configuration

When invoked directly, resolve this skill's real path (following symlinks); the package root is two directories above its `SKILL.md`. Resolve the confirmed host's settings with `python3 <package-root>/skills/canvas/scripts/config.py --host <codex|claude>`. If Python 3.11 or newer is unavailable, merge package `config/defaults.toml` with `~/.config/canvas/config.toml` field by field; personal values override matching defaults. Do not silently ignore invalid configuration. Apply the configured language and output directory. When delegated, use the effective settings supplied by the orchestrator; if missing, resolve them as above. Do not infer the host from the model name.

## Preconditions

Require evidence that the current `design_spec.md` was independently reviewed and explicitly approved by the user and has no implementation blockers. Otherwise stop and explain what is missing.

## Task-specific verification

For bugs, reproduce the failure when feasible and verify the fix on the same surface. When a focused regression test is practical, run it before and after the fix. For features, exercise the observable behavior through the real interface when practical. For refactors, establish a baseline and compare behavior afterward. Record limitations when the original surface is unavailable.

## Implement

Read project instructions and the approved document, preserve existing changes, and reuse local conventions and components. Implement only the assigned scope and keep task progress visible.

## Test

Create or update meaningful, versionable automated behavioral tests for each affected layer, prioritizing unit tests where sufficient. Cover relevant failure and edge cases. Use project tools; use integration, browser or device tests when needed and available. Do not introduce infrastructure without a concrete need and required authorization. Check test prerequisites and ignore rules; resolve problems proportionately within authorized scope. A temporary check is not a reusable regression test.

## Report and completion

Run the relevant tests, report exact commands and results, and identify failures and unverified behavior. Build and lint do not replace behavioral tests. Pause affected work on material unresolved decisions. Do not claim readiness while essential behavior is unverified. Do not commit, push or take external action without explicit authorization.
