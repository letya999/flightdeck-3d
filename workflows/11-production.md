Implement the remaining beats in the approved visual language.

Every storyboard beat must exist in `deck.json` with the same id, and nothing extra may appear. The gate compares the two sets.

Work one beat at a time and inspect it against both neighbours. Register the subject of every beat with `kit.focus(object, 'id')` matching `storyboard.focus`, and every piece of baked text with `kit.label(...)` so the readability pass can measure it.

Reuse geometry, materials and motion vocabulary across beats. Change the composition when the argument changes, and keep one visible link across every boundary.
