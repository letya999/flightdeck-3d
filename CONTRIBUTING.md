# Contributing to Flightdeck 3D

Small changes and reproducible examples are welcome. For a bug report, include the command, operating system, Python and browser versions, and a minimal synthetic project that shows the problem. For a visual change, include frames from the affected stops and transitions.

## Run the checks

Use Python 3.11 or newer and Node.js 22 or newer. Run these commands from the repository root, preferably in a Python virtual environment.

```sh
python -m pip install -r requirements-qa.txt
python -m playwright install chromium
python -m unittest discover -s scripts -p "test_*.py"
node --test scripts/test_clock.cjs scripts/test_lighting.cjs
python evals/run.py
```

Use `python -m playwright install --with-deps chromium` on Linux to install browser system dependencies. The browser tests use offline pages and exercise the bundled WebGL starter and the worked demos. Set `FLIGHTDECK_SOFTWARE=1` for browser tests on machines without a GPU.

## Where changes belong

- Skill entry point and authoring stages live in [SKILL.md](SKILL.md) and [workflows/](workflows/).
- Build tools, validation, and browser checks live in [scripts/](scripts/). Changes to a gate should explain which deck it was accepting or rejecting incorrectly.
- The player and scene kits live in [assets/](assets/). Keep builds playable as a single local HTML file.
- Worked examples use synthetic content. Keep real decks, rehearsal output, and private sources outside the tracked tree.
- Include the source, licence, and any required notice for reusable assets or material adapted from another project. Update [Credits](CREDITS.md) when relevant.

Keep the [English](README.md) and [Russian](README.ru.md) quick starts aligned when changing commands. For sensitive reports, follow [the security policy](SECURITY.md).

## Record the showcase

Install the browser tools above and make `ffmpeg` available on your path. From the repository root, run the showcase script after updating the demos.

```sh
python scripts/capture_showcase.py
```

The script opens the shipped HTML offline, samples camera and hold time in the WebGL player, and publishes the resulting GIF, MP4 and stills to `docs/demo/` and `demo/media/`. Add `--software` when capturing without a GPU.

## Package a release

Keep the version in `SKILL.md` and the changelog aligned with the release tag. Create the installable archive from that tag, with the skill directory at the top of the archive.

```sh
git archive --format=zip --prefix=flightdeck-3d/ --output=flightdeck-3d.zip v1.0.1
```

Extract the archive into a clean directory and follow the quick start before uploading the ZIP and its SHA-256 checksum to the GitHub release.
