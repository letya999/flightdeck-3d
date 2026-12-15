Two independent reviews, each with a fresh context and real frames.

**Art review** (`review/slice.json`, later `review/art.json`, `kind: "art"`). The reviewer gets the brief, the chosen direction, the gallery pairs and an anonymous strip of frames: every hold plus the quarter points. The reviewer does not get the code, your rationale or how long it took.

Scaffold with `python scripts/studio.py review "<project>" --kind art|subject`, which records the build hash and the frame list for you.

Calibrate first with `python scripts/studio.py calibrate`: show the reviewer four `gallery/golden/<id>/` scenes against their `twin-bad/` counterparts. Record `{"calibrated": {"passed": true, "pairs": 4, "missed": 0}}`. A reviewer who cannot separate the pairs cannot grade the deck, and the gate rejects the review.

**Subject review** (`review/subject.json`, `kind: "subject"`): accuracy, wrong simplifications, missing prerequisites, coverage of `brief.goals` and `brief.terms`. For a postmortem also check the timeline against sources and the tone. For a pitch, that shipped and planned are visibly separated.

Findings are objects, not scores: `{frame, severity, category, observation, repair, stage}`. `stage` is where the defect originates — the gate sends work back there, so a story hole is repaired in `story.json`, not patched in the renderer. `python scripts/studio.py repair "<project>" --advance` lists the open findings in stage order and counts the round against a budget of three; when a finding spends its budget, stop and put the choice to the user.

Self-review is allowed when nothing independent is available: set `independent: false` and say so in the handoff. Never invent an outside reviewer or a score.
