Write `brief.json`. This is the contract for everything after it.

- `genre` decides the shape of the argument and how it must end. Read `library/genres.json` and pick the one that matches what the viewer needs, not what the request sounds like. "How does X work" is `lecture`, not `pitch`.
- `depth` decides how much the viewer is assumed to know. Read `library/depth.json`. Resolve an ambiguous request (for example "very clear") toward the audience named in the request, not toward the shallowest option. Clear is not the same as shallow.
- `goals` are what the viewer can DO afterwards, each provable by one beat. Not "understand attention" but "predict which earlier word gets the most weight".
- `terms` are the words that must appear ON SCREEN. For a technical subject the terms are the content: if a term only lives in the speaker notes, it was not explained. The gate checks each term reaches a concept and then a beat.
- `materials` and `references` are what the user supplied. Empty arrays are an honest statement that nothing was given.
- `skips` is `{stage: reason}` for stages this brief genuinely does not need. Each skip is reported in the handoff.

Ask the user only what changes the outcome and cannot be recovered. Where the brief leaves room, choose, record the choice in `brief.json`, and say so in your reply.
