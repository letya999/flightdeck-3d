# Flightdeck 3D

[Русский](README.ru.md) · [Live demos](https://letya999.github.io/flightdeck-3d/) · [Quick start](#quick-start) · [Install the skill](#install-the-skill) · [Contributing](CONTRIBUTING.md)

An agent skill for making illustrated, animated presentations you can open in a browser. You get an editable project and a single HTML file that plays offline. Build a guided tour through a 3D scene, explain a formula with an animated diagram, or show how a product changes as someone uses it.

![A Flightdeck WebGL slide showing tokens moving through a stack of translucent model layers](gallery/golden/layer-stack/frame.jpg)

*WebGL scene from the [frame gallery](gallery/golden/layer-stack/analysis.md). The same player supports DOM, SVG, Canvas, and WebGL scenes.*

The [demo gallery](https://letya999.github.io/flightdeck-3d/) hosts three complete Russian-language talks. Fly across Almaty, follow a piano note through a digital audio system, or watch an illustrated story about a lighthouse. The site files live in [demo/](demo/).

## Quick start

From the repository root, with Python 3.10 or newer, build one of the bundled demos.

```sh
python scripts/deck.py new presentations/demo --example attention
python scripts/deck.py build presentations/demo
```

Open `presentations/demo/dist/index.html` in a modern browser. Use **← / →** to move, **R** to replay a transition, **A** for autoplay, **N** for notes, **S** for sources, and **F** for fullscreen. Use **?** to see the controls. Building and playback work offline.

| [Attention](assets/examples/attention) | [Proactive agent](assets/examples/agent) | [Incident review](assets/examples/incident) |
| --- | --- | --- |
| ![Attention weights illustrated as a heatmap](docs/demo/attention.jpg) | ![A simulated support queue with a proactive alert](docs/demo/agent.jpg) | ![Three contributing conditions converge on a service outage](docs/demo/incident.jpg) |
| `--example attention` | `--example agent` | `--example incident` |

The three demos above are in Russian. Run `deck.py new` without `--example` for an English-language WebGL assembly study.

## Install the skill

Place this checkout in a directory named `flightdeck-3d` under one of these skill folders.

| Agent | Skill folder |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` or `.agents/skills/` in your project |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` or `.claude/skills/` in your project |

In Codex, ask for `$flightdeck-3d`. In Claude Code, use `/flightdeck-3d`. You can also give any agent with file and shell access the path to [SKILL.md](SKILL.md). Give it a topic, an audience, and something the audience should be able to explain or do afterward.

## Start your own talk

```sh
python scripts/studio.py start "How attention works" --genre lecture --depth practitioner --lang en --into ../presentations
python scripts/studio.py status ../presentations/how-attention-works
```

`status` shows the open stage and the files it needs. Flightdeck takes a talk from the brief and sources through the storyboard, a working prototype of the hardest scene, production, rehearsal, and review. `build` creates a preview. `release` checks the evidence and reviews against that exact build.

Building uses the Python standard library. For browser rehearsal, frame capture, and visual measurements, use Python 3.11 or newer and install the optional tools in a virtual environment.

```sh
python -m pip install -r requirements-qa.txt
python -m playwright install chromium
python scripts/studio.py doctor
python scripts/studio.py shot presentations/demo --cue 0 1.5 2
python scripts/studio.py rehearse presentations/demo
```

Installed Chrome can also be used via the `CHROME` environment variable. For headless WebGL without a GPU, add `--software`. Browser QA checks rendered focus, contrast, transitions, external requests, and which brief terms are visible. Reviewers judge the claims, the composition, and whether the visual explanation works.

## Explore the project

- [Skill and workflows](SKILL.md) for authoring, review, and delivery.
- [Runtime reference](references/runtime.md) and [2D scene kit](references/scene-2d.md) for building custom scenes.
- [Frame gallery](gallery/) for examples, recipes, and common visual failures.
- [Contributing](CONTRIBUTING.md), [changelog](CHANGELOG.md), and [security](SECURITY.md).

Flightdeck is licensed under [MIT](LICENSE). Bundled libraries, fonts, and design references are recorded in [Credits](CREDITS.md). Documentary photographs and map data in the Almaty demo retain the terms listed in its [asset credits](demo/almaty/credits.html).
