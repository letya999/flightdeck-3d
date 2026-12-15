# Fault tree in SVG — a conjunction, not a root cause

**Pattern:** fault-tree. **Renderer:** svg, zero WebGL draw calls. **Layout:** corner.

Three conditions along the top, three curves converging on one outcome, the copy folded into a small plate in the bottom-left so the picture owns the frame.

Why it works: the convergence is the argument. Three separate curves arriving at one box say "all of these had to coincide" without a sentence. The next beat cuts one curve and labels the other two as mitigation, which is the distinction postmortems usually lose — what *excludes* a repeat versus what only shortens it.

Why it is here: this is the frame the previous version of the skill could not make. Its vocabulary was bevelled props and KPI charts, and WebGL was mandatory. Choosing the semantic pattern first, then a renderer that suits it, is what produced a readable diagram in a quarter of the code.

Transferable: when the subject is a relation between few labelled things, SVG beats 3D. Give the drawing the frame and shrink the copy to a corner plate.
