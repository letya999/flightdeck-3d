---
name: flightdeck-3d
description: "Produce an illustrated, animated, presenter-driven HTML presentation on any subject, in any genre, at any depth: a children's story, a mathematical lecture, a product or agent launch, an incident postmortem, a KPI report, a roadmap, a tutorial, an architecture or technical explainer, a data story. Runs a staged production: brief, research, references, concept model, narrative, art direction, assets, storyboard, a reviewed vertical slice, scene production, independent art and subject review, technical QA and an offline single-file bundle. Scenes may use DOM, SVG, Canvas or WebGL under one clock, with cameras, beats, transitions, charts, physical models and programmable explanatory animation. Также для русских запросов: презентация, доклад, объяснение, разбор, постмортем, дорожная карта, отчёт, сказка, лекция, демонстрация интерфейса. Produces a local single-file presentation and an editable project. Avoid for plain documents and editable PowerPoint requests."
license: MIT
metadata:
  version: "1.0.1"
---

# Flightdeck 3D

This skill follows the Agent Skills format. It needs access to the skill folder and a shell. Use Python 3.10+ for offline builds and a modern browser for playback. Browser QA needs Python 3.11+, Playwright, Pillow and Chrome or Chromium. `S` is this skill's directory, and `P` is a new presentation directory outside it. Quote paths.

You are the orchestrator. The work is staged, each stage leaves an artifact on disk, and a gate checks that artifact before the next stage opens. This exists because the expensive failure in this medium is scaling a mediocre decision across ten scenes before anyone looks at it.

## Start here

```sh
python "S/scripts/studio.py" doctor
python "S/scripts/studio.py" start "<title>" --genre <genre> --depth <depth> --lang <lang> --into "<presentations-directory>"
python "S/scripts/studio.py" status "P"
```

`start` creates the presentation in its own folder with the full artifact layout and a project `README.md` that explains it. `doctor` says what this machine can verify; without the browser packages you can still author, validate and build, and the release gate refuses rather than pretends.

`status` prints the stage table, what is missing, and the instructions for the current stage. Run it after every step. It is the table of contents: do not read all of `workflows/` up front, read what it gives you.

The starter is a disposable exercise. Replace it completely. Keep the engine in `S` unchanged, and never put the user's material inside the skill.

## Stages

| Stage | Artifact | Gate |
|---|---|---|
| brief | `brief.json` | genre, depth, goals, terms declared |
| research | `research.md`, `sources.json` | claims have sources; open questions recorded |
| references | `refs/` | references actually opened, or the gap recorded |
| knowledge | `knowledge.json` | concepts, prerequisites, semantic pattern, evidence |
| story | `story.json` | acts with a proof beat; the genre's ending |
| art | `direction.json`, `looks/` | three real style frames, compared fairly |
| assets | `assets/manifest.json` | every visual accounted for, with rights |
| storyboard | `storyboard.json` | per beat: entering state, leaving state, focus, transition |
| slice | `slice.json` | the hardest beat built with both neighbours |
| slice-review | `review/slice.json` | independent art review, no open blocker or major |
| production | `deck.json`, `show.js` | every storyboard beat implemented, and nothing else |
| qa | `qa/report.json` | browser checks, focus, contrast, empty frames, coverage |
| final-review | `review/art.json`, `review/subject.json` | art and subject review of this build |
| delivery | `dist/` | offline bundle, handoff with limitations |

A stage the brief genuinely does not need goes in `brief.skips` as `{stage: reason}` and is reported in the handoff. Some genres refuse some skips.

## Routing

- Genres, endings and their tests: `library/genres.json`
- Depth and its thresholds: `library/depth.json`
- Semantic patterns, proof frames and anti-patterns: `library/patterns.json`
- Kinds of knowledge and the treatment each needs: `library/knowledge-types.json`
- Diagram types, when each is wrong, connector discipline: `library/diagrams.json`
- Composition thresholds, type scale, word budgets: `library/composition.json`
- Transitions, what each carries and how it fails: `library/transitions.json`
- Camera grammar, shot sizes, which views read which surfaces: `library/camera.json`
- Motion vocabulary and the decoration test: `library/effects.json`
- Borrowing a visual language from a design document: `references/design-systems.md`
- Stage instructions: `workflows/` (delivered by `status`)
- Reviewer roles: `agents/`
- Worked frames with recipes and weakened twins: `gallery/golden/`
- Real failures with diagnosis and repair: `gallery/anti-patterns/`
- Runtime authoring contract: `references/runtime.md`
- Scenes in SVG, DOM or Canvas without WebGL, and the flat scene kit: `references/scene-2d.md`
- Worked examples: `assets/examples/incident` (postmortem, SVG), `assets/examples/attention` (lecture, matrices and formulas), `assets/examples/agent` (pitch, interface and a loop, dark palette)
- Kit, cameras, charts, metrics: `references/production.md`
- Deeper editorial, series, closeups, worlds, assets, evaluation: the rest of `references/`

Load only what the current stage needs.

## Semantic first

Diagnose the kind of knowledge, then the pattern, then the picture. `library/knowledge-types.json` names six kinds and, for each, the treatment that looks like teaching and is not: a definition with no example, five steps with no order, a story in three bullets, a static arrow between two boxes, a lecture on how to think, a table of raw numbers.

Choose what must be understood before choosing how it looks. A relation between two sets is a matrix, not a bundle of arrows. A spread of values is a distribution, not an average. A limit is proved by what falls outside it. `library/patterns.json` holds the pattern, the frame that proves it and the way it usually fails.

A metaphor may open a mechanism. It may not replace it. Before drawing a diagram at all, check `library/diagrams.json`: a list is a list, a before and after differing only in attributes is a table, and a single shape is a sentence. If the brief declares a term, that term appears on screen with something that shows what it means — the gate checks this against the real rendered text, and speaker notes do not count.

## Composition and renderers

Pick the renderer per beat: `dom` for interfaces, `svg` for diagrams and mechanisms, `canvas` for texture, `webgl` for real space. A beat that declares a 2D renderer hides the canvas, so a deck can contain no 3D at all. One clock drives every layer and every state is reachable by `seek`, so QA and the presenter can land on any moment. See `references/scene-2d.md`.

Register the subject of each beat with `kit.focus(object, 'id')` matching `storyboard.focus`, and baked text with `kit.label(...)`. QA then checks that the declared subject is on screen, large enough and not behind the copy block, and that the text is readable at its real angle. Text on a horizontal surface needs elevation above roughly 15 degrees whatever its size.

Keep bending surfaces connected and place scenery against the surface the audience sees. Use `kit.flexTube` for an unbroken bent sleeve or hose. Register important seams and contacts with `kit.checkGeometry`. Rehearsal samples them between key poses and through active holds. Inspect the rendered samples for ground contact, shoreline edges and unexpected crops. See [the runtime contract](references/runtime.md#geometry-that-moves).

`library/composition.json` holds the numbers: safe zone, whitespace share, spacing scale, type floors, contrast floors, word budgets, one accent per deck. The word budget is enforced against the brief's depth. Vary composition deliberately: four stops sharing a layout raise a warning, five fail. The copy block occupies a fixed part of the frame: plan the shot around it, or change the layout rather than pushing the subject behind a scrim.

## Build, rehearse, review

```sh
python "S/scripts/studio.py" shot "P" --cue 3 3.5 4      # zero-based beat positions
python "S/scripts/studio.py" looks "P" --index 3         # three style frames
python "S/scripts/deck.py"  build "P"
python "S/scripts/studio.py" rehearse "P" --width 1280   # full pass, board, stills
python "S/scripts/qa.py" "P/dist/index.html" "P/qa" --first-pass --width 1280
python "S/scripts/deck.py" release "P" -o "P/dist/talk.html"
```

`studio.py frame` prints what each camera covers, how high it sits and how much of the view the copy block eats — text on a horizontal surface dies below about fifteen degrees. Use `shot` while composing and `rehearse` to judge. Read the quarter frames, not only the stops: most decks are empty in the middle of their transitions and that is where the audience spends half the talk.

Two review loops, both with fresh context and real frames, never the code: art (`agents/art-critic.md`) and subject (`agents/subject-critic.md`).

```sh
python "S/scripts/studio.py" calibrate                   # four unlabelled pairs and the key
python "S/scripts/studio.py" review "P" --kind art       # scaffold the review against this build
python "S/scripts/studio.py" repair "P" --advance        # route findings back, count the round
```

Calibrate the art reviewer on four pairs from `gallery/golden/` first; an uncalibrated review is rejected. Findings carry a severity and the stage they come from, and repair happens in that stage — a hole in the story is not patched in the renderer. Self-review is allowed when nothing independent exists: mark it, and say so in the handoff.

Fix causes. Never weaken a check to obtain a pass.

## Hand off

Give the single HTML first, then the editable project, the controls, what was checked, and the limitations in plain words: declared skips, self-review, invented examples, unverified numbers, untested hardware. No publishing or external transfer unless asked.

`python evals/run.py` exercises every genre's gates and checks the regression fixture still fails. It measures the harness, not the art: beauty and truth need the two reviewers. `references/evaluation.md` covers engine comparison between versions.
