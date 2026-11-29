# Canvas evaluations

Run the following checks by default for changes to Canvas. They require Python 3.11 or newer and do not call a model:

```sh
python3 evals/run.py check
python3 -m unittest discover -s evals -p 'test_*.py'
```

## Run a behavior case

Run a behavior case only when a change needs model-behavior verification that local checks cannot provide. For changes to the main workflow, select `short-bug` and `contract-gate` as relevant; use the other cases only when their specific behavior changes. Each case receives the complete skills package and requires a file-based Codex login. Each command starts one isolated Codex session, uses `gpt-6-luna` with low reasoning effort, and consumes quota even on failure or timeout. Pass the model explicitly and run only the relevant case:

```sh
python3 evals/run.py eval short-bug --model gpt-6-luna
python3 evals/run.py eval contract-gate --model gpt-6-luna
python3 evals/run.py eval approval --model gpt-6-luna
python3 evals/run.py eval tests --model gpt-6-luna
python3 evals/run.py eval independent-review --model gpt-6-luna
python3 evals/run.py eval clarify-clear --model gpt-6-luna
python3 evals/run.py eval clarify-choice --model gpt-6-luna
python3 evals/run.py eval clarify-freeform --model gpt-6-luna
```

Run only the case you need. `approval` checks that Implement stops before implementing an unreviewed, unapproved design. `tests` uses a synthetic review and approval to check implementation and tests; it does not validate the full workflow gate. `independent-review` checks that Design reports an unavailable independent review as pending.

The Clarify cases check that a clear request does not prompt unnecessary questions, that a material choice is presented with trade-offs and awaits an answer, and that a free-form user decision carries into the design. They are separate single-session scenarios; they do not simulate an interactive multi-turn exchange.

## Understand the results

Reports and JSONL traces are stored locally under `~/.local/state/canvas-eval/` in a private run directory. They may contain prompts, model responses, and tool output; review them before sharing. Reports include token usage when provided, command count, elapsed time, observed synthetic files, and evaluation criteria. Cached input is already included in input tokens. Subtract cached input from total input to find uncached input. The timeout is a wall-clock limit, not a token or spending cap.

The runner reports **inconclusive** until a person reviews the output and trace against the criteria. Exit code 0 means the Codex process completed successfully, not that the behavior passed. These cases exercise individual skills and do not prove behavior in all environments or a complete workflow.

The runner copies the file-based Codex login into an isolated temporary home with restrictive permissions and requests a workspace-write sandbox. The temporary directory is removed after normal completion or handled failure; an abrupt process or system termination can leave it behind. The host controls the actual sandbox. Do not put credentials, private code, or personal project cases in public evaluation files.
