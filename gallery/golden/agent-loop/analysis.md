# Loop with a boundary — orthogonal routing, masked labels

**Pattern:** feedback-loop plus state-machine. **Renderer:** svg. **Layout:** corner.

Four nodes closing a cycle, one request travelling it, and two paths leaving the acting step: one it takes alone, one that stops at confirmation.

Why it works: the cycle is proved by a token that actually travels it. The boundary is drawn where the real rule lies — reversibility, not importance — and the two outcomes are different shapes, not two shades of the same one. Every edge leaves a side at a right angle, turns at a rounded elbow and carries its label on an opaque mask, so nothing crosses a box it does not belong to.

Transferable: a circle of arrows with nothing moving on it proves nothing. Put one marked thing on the path.

**Recipe:** `d2.nodes([...])` then `d2.edges([{from,to,label}])`, which routes orthogonally and masks labels for you. Node type shrinks to fit its box.
