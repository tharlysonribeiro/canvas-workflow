# Development guidelines

## Project organization

- `skills/` contains the Canvas coordinator and its design, implementation and review skills.
- `config/defaults.toml` contains package defaults; personal overrides belong in `~/.config/canvas/config.toml`.
- `evals/` contains model-free local checks and optional behavior evaluations.
- `assets/workflow-loop.svg` is the workflow diagram displayed in the README.

When a skill or workflow changes, update its references, documentation and relevant evaluations together. Preserve the design approval gate and keep host permission and model-selection limits clear.

## Validate changes

Run from the repository root:

```sh
python3 evals/run.py check
python3 -m unittest discover -s evals -p 'test_*.py'
```

Behavior evaluations use `gpt-6-luna` and consume model quota. Run only the cases needed to check a behavior change; see [evals/README.md](evals/README.md).

## Commit messages

Use Conventional Commit prefixes such as `feat`, `fix`, `docs`, `refactor`, `test` and `chore`. Commits do not publish or release this repository.
