# Metaphor without the mechanism

**Frame:** attention drawn as arcs of varying thickness from the last token back to earlier ones.

**Diagnosis.** The frame is handsome and it is not wrong. It shows *that* some earlier words matter more. It does not show *how* that is computed: there is no query, no key, no scalar product, no scaling, no softmax over a row, no weighted sum of values. A viewer leaves able to repeat the picture and unable to predict anything.

This is the characteristic failure of a toolkit whose vocabulary is bevelled objects and business charts. Attention is a relation between two sets, which is a matrix; the toolkit had no matrix, so the author reached for arcs.

**Repair.** Pick the semantic pattern before the visual metaphor. A relation between two sets is a heatmap or a matrix with a traceable cell. Keep the arcs as the *introduction* to the idea, then show the operation that produces the thicknesses. A metaphor may open a mechanism; it may not replace it.

**Also fixed upstream.** The brief now declares the terms that must appear on screen, and the gate fails when they do not.
