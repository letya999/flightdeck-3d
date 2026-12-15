Model the meaning before the picture. This is the stage that decides whether the deck explains anything.

Diagnose the kind of knowledge first in `library/knowledge-types.json`: conceptual, procedural, narrative, relational, metacognitive or quantitative. Each names what the viewer must be able to do and the treatment that merely looks like teaching.

Then write `knowledge.json`: every concept the deck must deliver, in dependency order.

- `says` is one sentence the viewer could repeat afterwards.
- `requires` lists concepts that must come first. A concept whose prerequisite appears later is a hole in the explanation.
- `pattern` is chosen from `library/patterns.json` — the semantic shape of the idea, picked before any visual metaphor. A relation between two sets is a matrix, not a bundle of arrows. A spread of values is a distribution, not an average.
- `evidence` is what on screen proves the concept. Required at `practitioner` and `expert`.
- `simplification` records what you deliberately leave out, so the subject reviewer can judge it.

Every term in `brief.terms` must appear here. Decompose the subject honestly: if explaining it properly needs five mechanisms, list five concepts. One beat per mechanism is a warning sign, not an achievement.
