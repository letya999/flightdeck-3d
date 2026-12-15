# Flightdeck — entry point for agents

You are producing an illustrated, animated, presenter-driven HTML presentation.

**Read `SKILL.md` first.** It routes; it does not contain all the knowledge. Do not read every file in `library/` and `references/` up front — `scripts/studio.py status <project>` hands you the instructions for the stage you are actually on.

## The one rule that matters

Work is staged and each stage leaves a file. A stage is done when its artifact exists and its gate passes, not when you remember doing it. After a context reset, run `status` and carry on.

```sh
python scripts/studio.py doctor                 # what this machine can verify
python scripts/studio.py start "<title>" --genre <g> --depth <d> --lang <l>
python scripts/studio.py status <project>       # stage table + current instructions
```

## Working in this repository

If you are changing the skill itself rather than using it:

- `python scripts/test_pipeline.py` and the other `scripts/test_*.py` must stay green.
- `python evals/run.py` must stay green: it exercises every genre's gates and checks that the regression fixture still fails.
- Never weaken a check to make a deck pass. If a check is genuinely wrong, change it deliberately, in its own commit, with the reason recorded.
- Principles adapted from other projects go in `CREDITS.md` with their licence.
