# A KPI chart doing a distribution's job

**Frame:** next-token probabilities as a four-row bar chart with a source line.

**Diagnosis.** Honest and readable, and still the wrong instrument. The real object is a distribution over tens of thousands of candidates with a long tail; four bars show a top-k list. Temperature, top-p and the shape of the tail — the things that explain why the same prompt answers differently — are invisible, because the chart kind cannot express them.

**Repair.** Use the pattern that matches the object: a distribution needs a shape and an axis, not four categories. Show the tail, then show what sampling does to it. Keep the bar chart for comparing a handful of named quantities, which is what it is for.
