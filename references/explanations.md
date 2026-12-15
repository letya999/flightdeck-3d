# Complex ideas and business reports

Choose one audience decision. Write the short version before the implementation. Break the explanation along changes in what the audience can now predict. Carry one named actor or record across layers. Keep a glossary of unfamiliar terms in the notes and use one term per concept. Use `story` and put `because` and `result` on every beat. Use the rehearsal board as a continuity table.

## Architecture, migration or incident

Start with an observable failure, introduce the smallest model that reproduces it, then add one constraint at a time. Draw a boundary around each owner. Label reads versus writes, durable state versus in-flight messages and expected versus actual paths. Keep an identity and timestamp ledger for transactions. Render the happy path, a counterexample, the intervention and the same counterexample replayed. During a retry say what is safe to repeat and where the guarantee ends. For a migration show cutover, data ownership, observability and the rollback decision. The reviewer should be able to answer what happens when the second step fails. If only narration answers, restage it.

## Product change

Place a real user goal first. Keep the same device, task, input and viewport for before and after. Let the control change, the system react and a new state persist. Show a meaningful boundary such as expired access, bad input, a failed save or delay. Preserve the old behavior until the actual change is visible. For a rollout give an owner, eligible cohort, explicit threshold and reversible next action where the brief supplies them. Keep invented details clearly marked as examples. Never manufacture approval or results. Treat mock UI as a prototype. Make it large enough to read the decisive line.

## Performance or management report

Separate observations, explanations and proposals. Identify the numerator, denominator, unit, cohort, date window, source and method. Compare like with like. Decompose a change into volume and mix when available. For experiments distinguish association from causal estimates. State missing controls, uncertainty and the countermetric that may worsen. A good close says which observation would change the recommendation. In a live presentation, reveal baseline, result and tradeoff in distinct holds. In the notes include the arithmetic. Use a zero baseline for length. Use a dot plot for signed values, slope for two periods, a line only for ordered observations with real spacing, and waterfall for additive changes. Keep the primary measure readable from the far row. Use units and data labels. Do not encode the only difference by hue.

## Gates

1. Remove the headline and try to reconstruct the event. Remove the picture and try to identify the evidence. Correct both failures.
2. Follow the same actor backwards. No missing states, arbitrary duplicate or disappearing record. Freeze at contact and at the handoff between scenes.
3. Inspect three unrelated frames together. Colors, key direction, units, type and scale conventions must agree. Vary shot size and point of view. Preserve a stable view for controlled comparisons.
4. Ask what else explains the data. Show the unresolved condition before the call to action. Keep mechanical certainty separate from business uncertainty.
5. For a long deck group beats into chapters with recaps. Include maps at genuine orientation changes only. Reuse the hero or a signature motion for the callback.
