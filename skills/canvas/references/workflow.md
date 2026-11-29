# Workflow details

## Short path

For an authorized localized change, the orchestrator can implement and verify directly without a design artifact. Use the structured path for public contracts, migrations, unresolved product decisions, or when the user asks for design or approval.

## Artifacts and resumption

Clarify is part of Design. Record relevant user decisions and assumptions in the design document; consult them on resumption and revisit clarification if a material decision remains open.

Use `<output_dir>/<card>-<slug>/` when a card identifier is supplied, otherwise `<output_dir>/<slug>/`; use a safe slug. Inspect existing artifacts before writing and resume matching work without overwriting it; ask if identity is unclear. The default artifact is `design_spec.md`; separate supporting documents only when they make a large change easier to understand. Append review rounds in the same document. No run-state file is required.

Use `draft` while authoring or after material changes, `review` when ready for review or approval, and `done` only after explicit approval of the current independently reviewed document. Status alone is not proof of approval or completed implementation: consult review evidence and user conversation. On resumption inspect existing documents and approval evidence before repeating work. Record reviews, approval and actual verification without implying that approved design means tested implementation.

## Delegation

Propose each call separately with task, expected result, requested model, minimum context, access, workspace and purpose; request approval and end the turn. Independent calls may run in parallel after individual approvals. Confirm host capabilities; instructions are not a sandbox. If the worker cannot read files, include necessary content. A fresh design review receives the current document, request and relevant project instructions, without authoring history or prior opinions. A code review receives the approved design, diff and relevant code and tests. Read-only reviewers return findings; the orchestrator records them in the existing document. Never claim independence without a separate context. Avoid retries without a meaningful change in approach.

## Verification

Test changed behavior in each affected layer. Prefer focused unit tests, add other automation when needed and plan prerequisites and versionable test paths. Record commands and results; temporary checks do not replace regression tests. Mark essential unverified behavior as not ready. Record token usage only if attributable measurements are available; never estimate or log credentials or code.
