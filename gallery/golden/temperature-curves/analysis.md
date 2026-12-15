# Temperature — one parameter, two shapes

**Pattern:** distribution. **Renderer:** svg. **Layout:** diagram.

The same scores under two temperatures, drawn as two curves over the same axis with the legend carrying the colour key.

Why it works: the comparison is controlled. Same data, same axis, same scale, one variable changed — which is the only way a viewer can attribute the difference to the variable. A bar chart of one of the two would have hidden the shape entirely.

Transferable: for "the same thing under a different setting", keep everything fixed and move one curve. Never redraw the axis between the two states.

**Recipe:** two `d2.curve({...})` handles sharing a box, redrawn each frame from `softmax(scores / T)`.
