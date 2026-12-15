# Embedding space — position carrying meaning

**Pattern:** space. **Renderer:** svg. **Layout:** diagram.

A projected point cloud with labelled points, grouped by colour role: three words for the animal, three for the place, three for the posture.

Why it works: the claim "similar words get similar vectors" is checkable in the frame — the clusters are visible and the labels name them. The caption says plainly that this is a projection of a space with thousands of dimensions, so the simplification is declared rather than hidden.

Transferable: when position is the argument, label enough points that a viewer can verify the grouping, and say what was projected away.

**Recipe:** `d2.cloud({points:[[x,y,'label',colour],…]})`.
