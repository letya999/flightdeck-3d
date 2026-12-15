# Attention as a matrix — the frame the old vocabulary could not make

**Pattern:** matrix. **Renderer:** svg, zero draw calls. **Layout:** corner.

A 6 × 6 heatmap of `q·k/√d`, the last row framed, the upper triangle greyed out to show the causal mask, the operation itself set in MathML below.

Why it works: a relation between two sets has a canonical form, and it is a matrix. Any single cell is traceable to its row and its column, so the viewer can check the claim instead of trusting it. The mask is proved by removal: the cells that vanish are exactly the ones a token may not see.

What it replaces: the same idea drawn as arcs of varying thickness between tokens. That frame is handsome and shows *that* some words matter more; it cannot show the scalar product, the scaling, the softmax or the mask, so the viewer leaves unable to predict anything. See `gallery/anti-patterns/metaphor-without-mechanism`.

Transferable: choose the semantic pattern before the metaphor. A metaphor may open a mechanism; it may not replace it.

**Recipe:** `d2.heatmap({values, rows, cols, scale})`, then `grid.highlight(row, null)` for the framed row and per-cell opacity for the mask. Formula via `d2.formula('<math>…</math>')`, which renders native MathML and is measured by the contrast pass like any other text.
