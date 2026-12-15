# Flightdeck 3D

**[Open the live demos on GitHub Pages](https://letya999.github.io/flightdeck-3d/en/)** · [Install the skill](#install-the-skill) · [Download ZIP](https://github.com/letya999/flightdeck-3d/releases/latest/download/flightdeck-3d.zip) · [Русский](README.ru.md)

Flightdeck 3D is an open-source Agent Skill for cinematic browser presentations. Build real-time WebGL scenes with camera moves, presenter-controlled cues, and animation that continues while you speak. Ship one HTML file that plays offline and keep the editable project alongside it.

[![Flightdeck's English lighthouse demo in motion. The camera approaches a stone bridge, Varya follows a moth, and a sailboat crosses the bay.](docs/demo/lighthouse-preview.gif)](https://letya999.github.io/flightdeck-3d/en/lighthouse/#bridge)

*Recorded in the WebGL player from the [English lighthouse demo](https://letya999.github.io/flightdeck-3d/en/lighthouse/#bridge). Watch the camera move across the ravine, then see the boat approach the pier as the water and wake keep moving.*

## What it looks like

| Almaty and Its Mountains | The Cost of a Pause | A Lighthouse for the Stars |
| --- | --- | --- |
| [![A 3D relief model of the mountains above Almaty](demo/media/almaty.webp)](https://letya999.github.io/flightdeck-3d/almaty/#ridge) | [![A microphone diaphragm with expanding sound waves in a 3D recording booth](demo/media/sound.webp)](https://letya999.github.io/flightdeck-3d/sound/#membrane) | [![Varya and two neighbors meet by lantern light on a stone bridge](demo/media/lighthouse.webp)](https://letya999.github.io/flightdeck-3d/en/lighthouse/#return) |
| Fly from the city into the mountains and inspect the hiking routes. [Play in Russian](https://letya999.github.io/flightdeck-3d/almaty/) | Follow a piano note from the hammer through the microphone and digital audio chain. [Play in Russian](https://letya999.github.io/flightdeck-3d/sound/) | Follow Varya through the fog to restore the lighthouse. [Play in English](https://letya999.github.io/flightdeck-3d/en/lighthouse/) · [Russian](https://letya999.github.io/flightdeck-3d/lighthouse/) |

Each image comes from the actual demo. The published HTML is in [demo/](demo/). The same runtime also supports DOM, SVG, and Canvas scenes for explanatory graphics.

## Install the skill

Flightdeck uses the open [Agent Skills format](https://agentskills.io/specification). It runs in any compatible host with local file access, a shell, and Python. Hermes Agent, OpenCode, Cursor, GitHub Copilot, Codex, and Claude Code are among the installer targets. [Supported agents and skill folders](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

Run this from your project and choose your agent when prompted. The installer uses Node.js 22.20 or newer. [Installer documentation](https://github.com/vercel-labs/skills)

```sh
npx skills add letya999/flightdeck-3d --skill flightdeck-3d
```

Use `--agent hermes-agent` to select Hermes directly, or replace that name with another installer target. Add `--global` to install for your user across projects.

For a manual install, extract [flightdeck-3d.zip](https://github.com/letya999/flightdeck-3d/releases/latest/download/flightdeck-3d.zip) and copy the entire `flightdeck-3d` folder to your agent's skills directory. Keep `SKILL.md`, `scripts/`, and `assets/` together. If your agent has no skill loader, give it the path to `flightdeck-3d/SKILL.md` and access to the folder and shell. [Releases and SHA-256](https://github.com/letya999/flightdeck-3d/releases/latest)

Ask your agent to use Flightdeck 3D and give it a topic, an audience, and something the audience should be able to explain or do after the talk.

## Quick start

From the skill directory, use Python 3.10 or newer to build the English WebGL starter.

```sh
python scripts/deck.py new presentations/demo
python scripts/deck.py build presentations/demo
```

Open `presentations/demo/dist/index.html` in a modern browser. Use **← / →** to move, **R** to replay a transition, **A** for autoplay, **N** for notes, **S** for sources, and **F** for fullscreen. Use **?** to see the controls. Building and playback work offline.

The package also contains [editable technical examples](assets/examples/). Use `--example attention`, `--example agent`, or `--example incident` to build one of those projects.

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

### Inspiration

The original inspiration was *The Last Boring Slide* by **@fluxxrider**, particularly its use of presenter-controlled timing, moving cameras, and 3D transitions. [Original presentation](https://claude.ai/artifact/Cy2d8Vn63CnzCtonA1LSah) · [Technical write-up by Satyajit Ghana](https://ai.satyajit.si/articles/the-last-boring-slide)
