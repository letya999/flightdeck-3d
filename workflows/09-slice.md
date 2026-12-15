Build one complete beat before scaling anything.

Choose the hardest beat: the densest mechanism, the trickiest contact, the join that spans a scene change. Implement it with both neighbours so the entry and exit are real.

Render frames with `python scripts/studio.py shot "<project>" --cue <n-1> <n-0.5> <n> <n+0.5> <n+1>`. Inspect the midpoints, not only the holds: an empty or illegible mid-flight is a defect, and most of a talk's running time is mid-flight.

Record `slice.json`: `{"beat": "<id>", "why": "why this is the hardest", "frames": ["qa/shots/..."]}`.

Do not produce the remaining scenes until the slice has passed review. Scaling a mediocre treatment to ten scenes is the single most expensive mistake in this process.
