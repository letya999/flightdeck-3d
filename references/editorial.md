# Direct the argument before producing shots

Use this from the first draft of every new talk. Reuse the existing project's data when revising a talk. Keep decisions private unless the user wants process artifacts.

## Paper cut

Start with three sentences in the audience's language. What is at stake? What observation would change their mind? What should they decide, including one condition that would change the answer? If the brief asks for understanding, choose a prediction they should be able to make. Put missing evidence in the draft as a question. Resolve it or qualify it before release.

Try two short outlines for an open brief. In one, start with the consequence and investigate why it happened. In the other, predict the result, change one variable and test it. Prefer the outline that needs fewer unexplained terms and makes the decision easier to defend. Omit a prologue that only decorates the subject. Give the first two beats a concrete tension. A chapter can span several locations or stay on one graph. Ignore the example's counts.

For each act, write its question, answer and a specific proof beat. For each beat, put the actual visual change in action, the new fact in result and the prior fact in because. Replace “show the dashboard” with an outcome such as “the error rate returned to baseline after rollback.” Write the headline so a silent viewer can follow the turn. Use the subtitle for the critical unit, denominator, assumption or exception. Let narration explain why it follows. Read headlines without notes, then read notes without headlines. If two neighbouring beats could be swapped without loss, merge them or repair the causal link.

- For a report, verify source, definition, baseline, period, denominator, rounding and uncertainty. Distinguish measured data, targets and simulations. Recompute the key delta independently. Keep a counterexample or a sensitivity case next to the recommendation.
- For a product change, show the same task before and after with one variable changed. Establish the old cost and explain what remains unresolved. Keep the same identifiers, crop and scale.
- For an architecture explanation, follow one request or object through the critical path. Show the failure case before the remedy. Label when a timeline resets or an object represents a new unit. Test a second path or boundary condition.

## Make the draft

In a multi-scene talk use the [series workflow](series.md). Add `readability: true` inside deck.production. Add an editorial object to plan.json. The first start must be the first beat ID. Every proof must be in its own act. For example, in a four-beat story ordered as arrival, gap, wait, limit.

```json
{
  "editorial": {
    "subject": "Follow packet 2, amber from departure to its slot. The clock stays fixed.",
    "acts": [
      {"start":"arrival","question":"Where is the gap?","answer":"Packet 2 is 27 ms late.","proof":"gap"},
      {"start":"wait","question":"What does waiting buy?","answer":"40 ms of waiting leaves 13 ms of headroom in this sample.","proof":"limit"}
    ]
  }
}
```

Run `python "S/scripts/series.py" draft "P"` before modelling. It uses the score, plan and any cited metric data. No scene JS, GLBs, audio, browser or GPU is needed. Read draft.html as headlines, speech and direction. Verify the links to evidence. A short one-set project can use the same three readings directly from the score. Set production.readability there as well.

Preserve edit-pending.json as a blank form. Copy it into edit-review.json for the reviewed version. Write the reviewer, reading (what a silent viewer could infer), proof (sources and independent calculation), transition (what stays legible across the hardest edit), revision and limitation. Keep the cut hash. Mark decision pass and clear blockers only after inspection. A changed score, metric, plan or style requires a new reading and a new review, even if frames match. Old projects without plan.editorial still build.

## Art direction in three passes

1. **Block the whole sequence.** Choose a nonhuman subject by default. Use a person only when requested or when a specific action or expression conveys essential evidence. Sketch a small strip of all locations with a bright mass, a quiet copy area and a point of attention per frame. Try the hardest exchange at thumbnail size. Assign meaning to colour and one other cue such as shape or a number. Write when palette, material, lens and tempo change and why. Reserve the brightest or closest shot for a story turn.
2. **Direct the joins.** Compare the last still, 25%, 50%, 75% and the next still. Look at eye position, direction of motion, change in scale, brightness and retained identity. Use fly in continuous space, dissolve for aligned shapes, sweep for a change of scale with competing labels, a cut for deliberate discontinuity. Watch it backwards. If two diagrams form a third false diagram while blending, remove the outgoing labels earlier or change the join. A dissolve holds one outgoing exposure, so it suits quiet departures. It can freeze obvious movement. Both blends mix the rendered canvas only. Keep essential DOM overlays on their own alpha envelope. Use a motionless camera for two numerical alternatives. Do not animate invented numbers between observations. Fade the labels and move the mark alone. Show settled values. Give viewers a pause to read.
3. **Run the pilot before scaling.** Compare three real treatments of a high-risk shot. Include an adjoining location if the problem spans a cut. Give the actual pictures to an authorized reviewer without the notes. Ask them to predict the next state and reconstruct the numbers. Record precisely where they hesitate. Save the original and revision. A technical pass cannot substitute for this reading. Review one beat and both neighbours at a time as you build.

## Causal continuity check

On each side of a join, point to the evidence for the headline without using the speaker notes. A promise to show a number requires a legible number. A queue needs a visible reason to wait. A received item must leave its route or be clearly identified as historical. Label a rewind before replaying earlier data. When changing medium, carry the same measured signal, shape or identifier through the change. Keep the underlying values in one function or data file. Recalculate rounded values and before/after deltas. Remove decorative animated values that might be mistaken for data.

For quiet copy reserve a low-detail area. If daytime or moving lights bleach individual words, reposition them or add a local gradient that leaves the illustrative evidence untouched. Test the longest rendered line at projection size. Include text on signs, screens and controls in the manual review. Give essential projected labels a matching DOM explanation if the lens or effects make them hard to read. Bound text by content and expected line count. Always inspect the final type with real data.

## Acceptance

Rehearse at the delivery resolution. With production.readability enabled the browser renders the normal image, bare background and black/white glyph masks at the same frozen instant. It measures the fifth percentile of local contrast over the solid strokes of each headline run, body, tag, counter, SVG chart label and visible element marked data-read. Internal review floors are 3 for headline runs and 4.5 for the remaining text. Ambient projects sample at 0 and 1.7 s. Treat these thresholds as internal heuristics. For essential annotations use real DOM text or a chart overlay. Verify lettering baked into the 3D world, small type, chart ticks, moving backgrounds and transitional text visually. If contrast fails, reframe or reserve a quiet local background before increasing the scrim. Avoid dimming the subject. Check foreground and colour-blind readability in a small window.

Read direction.html after series.py status or record. Inspect the sheet at thumbnail size for breaks in palette, repeated camera distance or a disappearing subject. Open the continuity view for each landing with its three incoming frames. Test a direct jump, autoplay and reverse. Keep the text visible for a measured read plus a short pause. Record what actually changed for the viewer. Review the conclusion against the opening question, the data and the strongest exception. Distinguish self-review, third-party comments, automatic tests and untested devices.

