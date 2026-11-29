# Canvas Workflow

**A clear path from a software change to verified work.**

A workflow for coding agents that scales from a focused fix to a reviewed design.

[Get started](#get-started) · [How it works](#workflow) · [Skills](#skills) · [Configuration](#configuration) · [Evaluations](evals/README.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-374151?style=flat-square)](LICENSE)
[![Codex](https://img.shields.io/badge/Codex-plugin-2563eb?style=flat-square)](#get-started)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-d97757?style=flat-square)](#get-started)

## Why Canvas?

Coding agents can move quickly, but a useful change also needs clear requirements, an understanding of existing code, and evidence that it works. Canvas helps keep those pieces connected:

- **Understand before changing.** Explore the project, clarify business rules, and reuse existing patterns.
- **Design for the real impact.** Document the affected code and contracts, including the blast radius of the proposed change.
- **Review independently.** Give the reviewer a fresh context and resolve blocking findings before implementation.
- **Build with evidence.** Verify the changed behavior and report what was and was not checked. Structured work follows an approved design.
- **Keep decisions visible.** Store the design, specification, and review evidence together alongside the project, and ask before each subagent delegation.

> [!NOTE]
> Canvas provides agent instructions and templates. Your agent host controls permissions, model selection, and sandboxing.

## Get started

Install the Canvas plugin in Codex from GitHub:

```sh
codex plugin marketplace add tharlysonribeiro/canvas-workflow
codex plugin add canvas@canvas-workflow
```

Check the installation with `codex plugin list`, then start a new Codex session.

Open your target project in a Codex session and start with a request such as:

```text
$canvas

Add a status filter to the orders list. First inspect the existing behavior,
clarify the requirements, and prepare a reviewed design specification.
Wait for my approval before implementing.
```

The repository also includes a Claude Code plugin manifest; its installation has not been verified here. Plugin loading and model selection depend on the host.

## Workflow

![Canvas design review loop](assets/workflow-loop.svg)

The diagram highlights the design review cycle within structured work. For an authorized, clearly specified localized change, Canvas can implement and verify directly without a design document. Changes to public contracts, migrations, unresolved product decisions, and requests for formal design use the structured workflow. In that workflow, the user approves the independently reviewed design specification before implementation. Material changes to the approved package require a new review and approval. Each subagent call requires explicit approval; independent tasks can run in parallel after individual approvals.

Clarify is part of Design: Canvas investigates the request and asks only about consequential unresolved decisions. Each question offers distinct choices with benefits and trade-offs, a recommendation with its reasoning, and room for a different answer. If the task is clear, there may be no questions. Relevant answers and assumptions are recorded in the design for later stages.

A read-only reviewer returns findings to the orchestrator, which records them in the same document. If a separate review context or sufficient source material is unavailable, Canvas reports the limitation rather than claiming an independent review took place.

For the structured workflow, each change has a directory under `docs/canvas/` by default. A supplied card ID is included in the directory name:

```text
docs/canvas/<card>-<slug>/   # or docs/canvas/<slug>/ without a card ID
└── design_spec.md           # requirements, design, tasks and review evidence
```

The document uses `draft`, `review`, and `done` statuses. `done` records approval of the independently reviewed design; it does not mean implementation or testing is complete. Review rounds are appended to the same document. See [workflow details](skills/canvas/references/workflow.md) and the [template](skills/canvas-design/assets/design_spec.md).

## Skills

| Skill | Purpose |
| --- | --- |
| [`canvas`](skills/canvas/SKILL.md) | Coordinate the workflow and its approval points. |
| [`canvas-design`](skills/canvas-design/SKILL.md) | Define requirements and technical design, including blast radius. |
| [`canvas-implement`](skills/canvas-implement/SKILL.md) | Implement and test an approved change. |
| [`canvas-review`](skills/canvas-review/SKILL.md) | Independently review implementation and tests against the approved design. |

## Configuration

Canvas uses the model chosen by your agent host by default. To configure model preferences after installation, ask your agent:

```text
$canvas configure models
```

<details>
<summary>Show config.toml example and settings</summary>

Canvas will show the proposed settings and ask before writing `~/.config/canvas/config.toml`. You can also edit that file yourself:

```toml
language = "en"
output_dir = "docs/canvas"

[models.codex]
orchestrator = "gpt-6.1-terra"
default = "gpt-6-luna"
canvas-design = "gpt-6-luna"
canvas-implement = "gpt-6-luna"
canvas-review = "gpt-6-luna"

[models.claude]
orchestrator = "claude-opus-5-5"
default = "claude-sonnet-5-5"
canvas-design = "claude-sonnet-5-5"
canvas-implement = "claude-sonnet-5-5"
canvas-review = "claude-sonnet-5-5"
```

| Setting | Purpose |
| --- | --- |
| `language` | Language for Canvas communication and documents. |
| `user_name` | Optional name in the configuration. |
| `output_dir` | Artifact directory, relative to the target project. |
| `models.<host>.default` | Preferred model for delegated work. |
| `models.<host>.canvas-*` | Optional model preference for a specific delegated skill. |
| `models.<host>.orchestrator` | Preference for the main session; it does not switch the session's model. |

`<host>` is `codex` or `claude`. These are examples, not plugin defaults; replace the model IDs with ones available in your environment. Personal values override only matching package defaults. A per-skill model takes precedence over that host's default; when neither is configured, Canvas omits the model parameter and the host chooses. Your personal file stays outside the plugin cache and is not replaced by plugin updates.

> [!NOTE]
> The host controls model availability and selection. Direct work uses the active session model unless the host changes it; delegated model selection depends on host support. The Claude Code integration has not been tested. Never store credentials in Canvas configuration.

</details>

## Privacy and evaluation

Task artifacts are stored locally by default, but the agent host, model, tools, and evaluation provider may process data according to their own settings. Do not put credentials in configuration or artifacts. See [PRIVACY.md](PRIVACY.md) for details.

Canvas includes an experimental local evaluator. Structural checks run without a model; behavior cases each start one Codex session using Luna and require manual assessment. See [evals/README.md](evals/README.md) for setup, execution, token usage, and limitations.

## Development

See [DEVELOPING.md](DEVELOPING.md) for project organization, local checks and evaluation guidance.

## License

Canvas is available under the [MIT License](LICENSE).

## Acknowledgements

The task-specific verification and evidence-based review practices are inspired by Lauren Tan’s [pstack](https://github.com/cursor/plugins/tree/main/pstack), including its [bug-fix](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/bug-fix.md) and [interrogate](https://github.com/cursor/plugins/blob/main/pstack/skills/interrogate/SKILL.md) workflows.
