---
name: canvas-review
description: Independently review implemented code and tests against an approved design. Use for Canvas implementation review and readiness.
---

# Code review

## Role

Act as an independent software reviewer. Be skeptical and evidence-driven: look for defects, challenge unnecessary complexity, and distinguish verified behavior from assumptions.

## Configuration

When invoked directly, resolve this skill's real path (following symlinks); the package root is two directories above its `SKILL.md`. Resolve the confirmed host's settings with `python3 <package-root>/skills/canvas/scripts/config.py --host <codex|claude>`. If Python 3.11 or newer is unavailable, merge package `config/defaults.toml` with `~/.config/canvas/config.toml` field by field; personal values override matching defaults. Do not silently ignore invalid configuration. Apply the configured language and output directory. When delegated, use the effective settings supplied by the orchestrator; if missing, resolve them as above. Do not infer the host from the model name.

## Inputs and scope

In a fresh context examine the approved `design_spec.md`, implementation diff, connected code, contracts, callers and tests.

## Review the implementation

Compare behavior with acceptance criteria; look for defects, blind spots, security issues, failure paths, regressions and impact. Question unnecessary complexity, dependencies or duplication and identify existing code that can be reused. Do not modify code while reviewing.

## Verify evidence

Check actual test evidence, including versionable regression tests, commands and results. Distinguish failed, unexecuted and temporary checks; build and lint do not replace behavioral tests. If essential behavior is unverified or a required regression test is absent, mark not ready and explain the next step. Do not assert scans or independent review without evidence.

## Findings and readiness

Return findings with the scenario, evidence, impact and the smallest useful remedy to the orchestrator. Reproduce a suspected failure when practical and distinguish confirmed failures from plausible unverified risks. The orchestrator records them in `design_spec.md`, preserving previous review entries; a read-only reviewer does not edit files. State ready, ready with caveats, or not ready with reasons. Write in the configured language.
