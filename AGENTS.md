# Repository guidance

- Keep Canvas portable across supported agent hosts; do not claim that prompts or configuration enforce permissions or model selection.
- Maintain the skills, configuration, templates, documentation and relevant evaluations together when their behavior changes.
- Preserve user approval gates and existing project changes. Never commit, push or take external actions without explicit authorization.
- Keep repository instructions and documentation in English.
- Run `python3 evals/run.py check` and `python3 -m unittest discover -s evals -p 'test_*.py'` for code changes. Use behavior evals only when needed, select only relevant cases, and use `gpt-6-luna`.
- Review relevant changes and verification before merging. Get explicit approval before merging, publishing or releasing.
