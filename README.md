<h1 align="center">Canvas Workflow</h1>

<p align="center">
  <img src="assets/monet-ships-seine.jpg" alt="Sailing ships on the Seine at Rouen, painted by Claude Monet" width="420">
  <br>
  <sub><em>Ships Riding on the Seine at Rouen</em> (1872–1873), Claude Monet · <a href="https://www.nga.gov/artworks/52187-ships-riding-seine-rouen">National Gallery of Art</a></sub>
  <br>
  <sub><em>Like ships sharing a river, Canvas guides each step from an idea to a well-crafted change.</em></sub>
</p>

<table align="center"><tr>
  <td><a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-475569?style=flat-square" alt="License: MIT"></a></td>
  <td><a href="#get-started"><img src="https://img.shields.io/badge/Codex-plugin-2563eb?style=flat-square" alt="Codex plugin"></a></td>
  <td><a href="#get-started"><img src="https://img.shields.io/badge/Claude%20Code-plugin-d97757?style=flat-square" alt="Claude Code plugin"></a></td>
  <td><a href="evals/README.md"><img src="https://img.shields.io/badge/tests-Python%203.11%2B-475569?style=flat-square&logo=python&logoColor=white" alt="Local tests: Python 3.11 or newer"></a></td>
  <td><a href="#skills"><img src="https://img.shields.io/badge/workflow-Agent%20Skills-7c3aed?style=flat-square" alt="Workflow based on agent skills"></a></td>
  <td><a href="#workflow"><img src="https://img.shields.io/badge/approval-human%20review-0f766e?style=flat-square" alt="Human approval before implementation"></a></td>
</tr></table>

**A lightweight workflow for building software with coding agents.**

Canvas takes a change from an initial request to a reviewed design, implementation, and handoff. It combines focused skills, independent review, automated tests, and human decisions in a workflow that adapts to the size of the task.

[Get started](#get-started) · [Workflow](#workflow) · [Skills](#skills) · [Configuration](#configuration) · [Evaluations](evals/README.md)

## Why Canvas?

Coding agents can move quickly, but a useful change also needs clear requirements, an understanding of existing code, and evidence that it works. Canvas helps keep those pieces connected:

- **Understand before changing.** Explore the project, clarify business rules, and reuse existing patterns.
- **Design for the real impact.** Document the affected code and contracts, including the blast radius of the proposed change.
- **Review independently.** Give the reviewer a fresh context and resolve blocking findings before implementation.
- **Build with evidence.** Implement against the approved design, test the affected layers, and report what was and was not verified.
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

```mermaid
flowchart LR
    request([Request]) --> clarify["Clarify"]
    clarify --> design["Design & specification"]
    design --> design_review["Independent design review"]
    design_review --> approval{"Human approval"}
    approval -->|Approved| craft["Implementation & tests"]
    approval -->|Changes requested| design
    craft --> code_review["Independent code review"]
    code_review --> handoff([Handoff])
```

The workflow scales its investigation, design detail, and verification to the change. The user approves the independently reviewed design specification before implementation. Material changes to the approved package require a new review and approval. Each subagent call requires explicit approval; independent tasks can run in parallel after individual approvals.

Clarify is part of Design: Canvas investigates the request and asks only about consequential unresolved decisions. Each question offers distinct choices with benefits and trade-offs, a recommendation with its reasoning, and room for a different answer. If the task is clear, there may be no questions. Relevant answers and assumptions are recorded in the design for later stages.

A read-only reviewer returns findings to the orchestrator, which records them in the same document. If a separate review context or sufficient source material is unavailable, Canvas reports the limitation rather than claiming an independent review took place.

By default, each change has a directory under `docs/canvas/`. A supplied card ID is included in the directory name:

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
| [`canvas-craft`](skills/canvas-craft/SKILL.md) | Implement and test an approved change. |
| [`canvas-review`](skills/canvas-review/SKILL.md) | Independently review implementation and tests against the approved design. |

## Configuration

Canvas uses the model chosen by your agent host by default. To configure model preferences after installation, ask your agent:

```text
$canvas configure models
```

Canvas will show the proposed settings and ask before writing `~/.config/canvas/config.toml`. You can also edit that file yourself:

```toml
language = "en"
output_dir = "docs/canvas"

[models.codex]
orchestrator = "gpt-6.1-terra"
default = "gpt-6-luna"
canvas-design = "gpt-6-luna"
canvas-craft = "gpt-6-luna"
canvas-review = "gpt-6-luna"

[models.claude]
orchestrator = "claude-opus-5-5"
default = "claude-sonnet-5-5"
canvas-design = "claude-sonnet-5-5"
canvas-craft = "claude-sonnet-5-5"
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

## Privacy and evaluation

Task artifacts are stored locally by default, but the agent host, model, tools, and evaluation provider may process data according to their own settings. Do not put credentials in configuration or artifacts. See [PRIVACY.md](PRIVACY.md) for details.

Canvas includes an experimental local evaluator. Structural checks run without a model; behavior cases each start one Codex session using a model you select and require manual assessment. See [evals/README.md](evals/README.md) for setup, execution, token usage, and limitations.

## Releases

Releases are prepared manually with Release Please:

1. Run **Release Please** from GitHub Actions on `master`. It runs the local checks and proposes a release pull request based on Conventional Commits.
2. Review the version, changelog, and both plugin manifests. Run the **CI** workflow manually on the release branch before merging; pull requests created with the default GitHub token do not automatically trigger CI.
3. After merging, run **Release Please** again on `master` to create a draft release. Review and publish the draft when ready.

GitHub Actions must be allowed to create pull requests in the repository settings. This workflow uses the built-in GitHub token and does not need model credentials.

## License

Canvas is available under the [MIT License](LICENSE).
