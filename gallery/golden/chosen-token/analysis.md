# The chosen one lands in the row

**Pattern:** transformation. **Renderer:** webgl. **Layout:** left.

The winning candidate has descended into the sequence as a gold block; the losing columns are gone.

Why it works: colour carries one meaning for the whole deck — terracotta is the hero, gold is "selected", teal is an external check — so a new gold object is read instantly without a legend. The block keeps the dimensions of every other token, which is what makes it read as having *joined* the row rather than landed on top of it.

Transferable: assign a semantic role to each colour and never reuse it. Keep a transformed object dimensionally identical to what it becomes.
