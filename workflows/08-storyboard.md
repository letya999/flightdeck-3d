Plan every beat before implementing any of them.

Write `storyboard.json`. Per beat: `act`, `concepts`, `pattern`, `layout`, `renderer`, `enter`, `exit`, `focus`, `transition`.

- `enter` and `exit` are the state of the world before and after. If they are the same, the beat shows nothing happening.
- `focus` is the id you will register with `kit.focus()`. QA checks it is actually visible in a clear zone, so name the real subject.
- `layout` comes from the runtime's layouts. `diagram` gives the frame to the picture and moves text into callouts — use it when the subject is dense (a matrix, a state machine, an interface).
- `renderer` is per beat: `dom` for interfaces, `svg` for diagrams and mechanisms, `canvas` for texture and particles, `webgl` for real space. Mixing is allowed; one clock drives them all.
- `transition` says how the previous beat hands over and what stays legible across the join.

Before planning a diagram beat, read `library/diagrams.json` for the type and its connector rules, and `library/composition.json` for the numbers: safe zone, whitespace, spacing scale, word budgets. For transitions read `library/transitions.json`, which says what each edit carries across and how it fails. For camera work read `library/camera.json`.

Vary composition deliberately. Four consecutive beats sharing layout and renderer fail the gate: that is how a deck turns into a template.
