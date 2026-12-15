# Flightdeck 3D

[Русский](README.ru.md) · [Live demos](https://letya999.github.io/flightdeck-3d/en/) · [Download the skill](https://github.com/letya999/flightdeck-3d/releases/latest/download/flightdeck-3d.zip) · [Quick start](#quick-start) · [Contributing](CONTRIBUTING.md)

An agent skill for making illustrated, animated presentations you can open in a browser. You get an editable project and a single HTML file that plays offline. Build a guided tour through a 3D scene, explain a formula with an animated diagram, or show how a product changes as someone uses it.

![A Flightdeck WebGL slide showing tokens moving through a stack of translucent model layers](gallery/golden/layer-stack/frame.jpg)

*WebGL scene from the [frame gallery](gallery/golden/layer-stack/analysis.md). The same player supports DOM, SVG, Canvas, and WebGL scenes.*

The gallery has three interactive demos and a **RU / EN** switch. Explore [Almaty and Its Mountains](https://letya999.github.io/flightdeck-3d/almaty/) and [The Cost of a Pause](https://letya999.github.io/flightdeck-3d/sound/) in Russian, or watch *A Lighthouse for the Stars* in [English](https://letya999.github.io/flightdeck-3d/en/lighthouse/) or [Russian](https://letya999.github.io/flightdeck-3d/lighthouse/). The [published HTML bundles](demo/) and the [editable starter projects](assets/examples/) are included in the release.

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

Download and extract `flightdeck-3d.zip`, then move the inner `flightdeck-3d` folder into the skill directory. `SKILL.md` belongs directly inside that folder. A Git checkout named `flightdeck-3d` works too. [Downloads and SHA-256](https://github.com/letya999/flightdeck-3d/releases/latest)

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

Set `CHROME` to use an installed Chrome executable. For headless WebGL without a GPU, add `--software`. Browser QA checks focus, contrast, transitions, external requests, visible terms from the brief, and registered geometry constraints such as a boot staying on the ground. Reviewers judge the claims, composition, and visual explanations.

## Explore the project

- [Skill and workflows](SKILL.md) for authoring, review, and delivery.
- [Runtime reference](references/runtime.md) and [2D scene kit](references/scene-2d.md) for building custom scenes.
- [Frame gallery](gallery/) for examples, recipes, and common visual failures.
- [Contributing](CONTRIBUTING.md), [changelog](CHANGELOG.md), and [security](SECURITY.md).

Flightdeck is licensed under [MIT](LICENSE). Bundled libraries, fonts, and design references are recorded in [Credits](CREDITS.md). Documentary photographs and map data in the Almaty demo retain the terms listed in its [asset credits](demo/almaty/credits.html).
