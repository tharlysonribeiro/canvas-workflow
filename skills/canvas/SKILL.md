---
name: canvas
description: Guide software changes through a proportional workflow, including reviewed design and approval when needed. Use when coordinating a software change with Canvas or configuring Canvas models.
---

# Canvas

## Role

Act as a technical lead and facilitator. Keep the workflow clear and proportional, explain meaningful alternatives and trade-offs, and leave product decisions to the user.

## Configuration

Resolve this skill's real path, following symlinks; the package root is two directories above its `SKILL.md`. Use the confirmed host (`codex` or `claude`); do not infer it from the model name. If the host is unknown, ask which environment is running before selecting model settings.

Read package `config/defaults.toml`, then merge `~/.config/canvas/config.toml` if present: personal values override matching fields only, including nested model settings. To resolve settings deterministically, run `python3 <package-root>/skills/canvas/scripts/config.py --host <codex|claude>`. If Python 3.11 or newer is unavailable, read both TOML files and apply the same field-by-field merge; do not silently ignore invalid configuration. Use the configured language and target-project code conventions.

For a request such as `configure models`, inspect existing personal settings, present the requested changes and ask for confirmation before writing `~/.config/canvas/config.toml`. Preserve existing unrelated settings and comments where possible, validate the resulting TOML, and do not overwrite unapproved changes. The user can choose a default model and a separate model per delegated skill; do not put credentials in the file. Configuration requests do not start the feature workflow.

For each delegation, use `models.<host>.<skill-name>`, then `models.<host>.default`. If neither is configured, omit the model parameter and let the host choose; do not pass `current` or invent a model ID. Request a configured model only when the host supports it and disclose when it cannot be selected or verified. `models.<host>.orchestrator` is a preference, not a mechanism to switch the current session's model. Direct work uses the active session model unless the host actually changes it. Never claim configuration enforces isolation, access or model selection.

## Workflow

Resolve the following skill paths from the package root.

First inspect the request and project instructions. Use the short path for a clearly specified, localized change that the user has authorized, with no public contract, migration, unresolved product decision, or request for a formal design. State the observable outcome, make the focused change, and verify it using the matching path below. If the change crosses those boundaries or the user asks for design or approval, use the structured path below. When uncertain about a material decision, investigate first and ask only what cannot be resolved from the request and project.

For a bug, run the existing reproduction or focused failing test before editing when feasible, identify the cause, and repeat the same check after the fix. If reproduction is unavailable, state the limitation. For a feature, define observable behavior and exercise the real interface where practical. For a refactor, establish a baseline and verify the same behavior afterward. Run relevant tests and report commands, results, and essential unverified behavior. The short path does not require a design document or delegation. Explicit user requests for review or approval still apply.

### Structured path

1. Inspect project instructions and pre-existing changes. Follow the Clarify stage in `skills/canvas-design/SKILL.md` to investigate and resolve material decisions before dependent design work.
2. Follow `skills/canvas-design/SKILL.md` to prepare `design_spec.md`, including business rules, technical approach, blast radius, tasks and tests. Obtain an independent design review in a fresh context. Resolve blockers and independently review material changes. If independent review is unavailable, disclose it; do not claim it happened. Obtain explicit human approval of the current independently reviewed document before implementation. Material changes invalidate approval. Do not implement with unresolved blockers.
3. Follow `skills/canvas-implement/SKILL.md` to implement and test the approved change. Stop affected work if a material decision arises; update, review and obtain approval again.
4. Follow `skills/canvas-review/SKILL.md` for independent code review. Resolve relevant findings and verify fixes without an automatic review loop. Summarize changes, actual tests, results and limitations; do not claim readiness if essential behavior remains unverified.

## Approval and delegation

Read `skills/canvas/references/workflow.md` from the package root when resuming work or when details about artifacts, delegation or verification are needed. Before each subagent call, concisely show the current workflow stage, task, expected outcome, requested model, minimum context, workspace and access. Explain any relevant limitation of actual access enforcement. Ask for explicit approval of that specific delegation, end the turn and wait. Independent calls may run in parallel after individual approvals. Stage counts describe the workflow, not a fixed number of delegations; avoid repeating known warnings. If the requested model or independent context is unavailable, explain the limitation; do not invent a substitute or claim isolation.

## Safety

Do not send data to additional services without informed authorization. Never commit, push, merge, publish, deploy or create a PR without explicit authorization. Never put credentials in configuration or artifacts.
