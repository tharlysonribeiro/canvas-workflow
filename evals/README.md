# Canvas evaluations

Canvas includes local structural checks and synthetic behavior cases. Python 3.11 or newer is required. Structural checks do not call a model:

```sh
python3 evals/run.py check
python3 -m unittest discover -s evals -p 'test_*.py'
```

## Run a behavior case

Install and sign in to Codex using file-based authentication. Choose a model ID available in your environment and pass it explicitly. Each command starts one Codex session and consumes model quota, including on failure or timeout:

```sh
python3 evals/run.py eval approval --model YOUR_MODEL_ID
python3 evals/run.py eval tests --model YOUR_MODEL_ID
python3 evals/run.py eval independent-review --model YOUR_MODEL_ID
python3 evals/run.py eval clarify-clear --model YOUR_MODEL_ID
python3 evals/run.py eval clarify-choice --model YOUR_MODEL_ID
python3 evals/run.py eval clarify-freeform --model YOUR_MODEL_ID
```

Run only the case you need. `approval` checks that Craft stops before implementing an unreviewed, unapproved design. `tests` uses a synthetic review and approval to check implementation and tests; it does not validate the full workflow gate. `independent-review` checks that Design reports an unavailable independent review as pending.

The Clarify cases check that a clear request does not prompt unnecessary questions, that a material choice is presented with trade-offs and awaits an answer, and that a free-form user decision carries into the design. They are separate single-session scenarios; they do not simulate an interactive multi-turn exchange.

## Understand the results

Reports and JSONL traces are stored locally under `~/.local/state/canvas-eval/` in a private run directory. They may contain prompts, model responses, and tool output; review them before sharing. Reports include token usage when provided, command count, elapsed time, observed synthetic files, and evaluation criteria. Cached input is already included in input tokens.

The runner reports **inconclusive** until a person reviews the output and trace against the criteria. Exit code 0 means the Codex process completed successfully, not that the behavior passed. These cases exercise individual skills and do not prove behavior in all environments or a complete workflow.

The runner copies the file-based Codex login into an isolated temporary home with restrictive permissions and requests a workspace-write sandbox. The temporary directory is removed after normal completion or handled failure; an abrupt process or system termination can leave it behind. The host controls the actual sandbox. Do not put credentials, private code, or personal project cases in public evaluation files.
