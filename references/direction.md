# Direction and continuity

## Decide what the spectator will see

Open the reference if available. Study three consecutive frames spanning an action. Describe the size of the subject in frame, its silhouette and what survives the transition. Record the source and the observation in `direction.reference`. Do not pass off a description as a viewing. Never import the reference implementation.

Restate the talk in two sentences. What does this audience believe on entry? What will they be able to predict on exit? Voice the middle as an apparent contradiction and a physical test. Fill `audience`, `question`, `takeaway` and `pivot`. Write a spoken line per hold. A new shot can be a new view of the same set. Create as many beats as the explanation needs. If all scenes use exactly one hold or exactly three, examine why.

|Meaning|Physical test|Proof frame|
|---|---|---|
|Capacity|Lock the gate. Allow arrivals at a stated rate.|The queue grows while the other route stays clear.|
|Feedback|Have the receiver reject the same marked part.|Sender changes the marked defect. Receiver retests that part.|
|Scale|Track one recognizable unit as the camera pulls through successive populations.|The original unit is still findable against the whole.|
|Mechanism|Place the lens at the contact. Link angular motion to actual tooth counts.|The follower reverses as the driver turns.|
|Evidence|Encode values with a common linear baseline and units in an orthographic-looking front view.|Numbers agree with the source, including denominators.|
|Perspective|Hold the arrangement fixed and change viewing height.|The same object changes silhouette. Return and test again.|

Use time for inference. First let the viewer notice the anomaly. Show the cause, leave room for a prediction, then land the consequence. For example a 2.4 s pass can spend .35 s on anticipation, 1.25 s crossing the frame, .45 s on contact, .35 s settling. Break it into two beats if the speaker needs the moment before contact. A callback repeats a meaningful detail with a changed outcome.

## Art direction before rollout

Design three real views of the hardest action. Vary at least two of silhouette, medium, camera axis, negative space, material and light. One possible set is an extreme macro under a hard rim, a plan view of a paper model and a low spectator view through foreground objects. Take actual renders. A simple route is to make a separate disposable project with one hold per candidate, use each beat ID to switch lights and material as well as the pose, build it and run qa.py. Copy 001-00.jpg, 002-00.jpg and 003-00.jpg into the production project's looks folder. Keep this experiment out of the final score. Record paths and specific observations in `directions`. Choose one on the basis of which causal relation survives at thumbnail size. Record `choice`, `palette`, `continuity` (hero ID, scale, screen direction, accent meaning, materials, recurring sound and type rules) and `prototype` (the slice, flaw found and correction). Reuse geometry and authority of light across changes of shot. Change the compositional role of the screen between scenes.

Block first in neutral values. Add one motivated key, a softer bounce and deliberate edge separation. Show surface response with controlled roughness, bevels, ground contact and shadows. Check scale from foreground crossing speed and background parallax. A moving camera needs a reason for its origin, clearance and destination. A fixed camera can let an actor carry the beat. Consider a moment with no caption. Remove permanent HUD chrome unrelated to the talk. Avoid small repeating figures beside a large explanatory title.

For human stories, establish a character sheet with pose, silhouette and a distinctive prop. Plan gaze, reach, joint pivots, grip, handoff, release and reaction separately. Use original or licensed assets. If image tools are available use them for art development or static textures. Keep articulated motion in a rig or meshes, with deliberate occlusion. For a handoff, sample a single world-space prop through the two grips. Do not tween a flattened illustration and call that motion. For GLB animation verify skinning, clip names, unit scale and interpolation at 0, contact and release. Declare local asset rights before embedding.

## Example failures from eight rehearsals

- Nine scenes used an identical split layout. Removing the captions left the main incident trapped in a small region. Test at projector size with the copy hidden.
- A fix and successful retest ran together in under two seconds. Add a hold before the retest.
- A character remained on a still while the action ran on an unrelated strip. Move the consequence into the character's reach.
- A strong field of movement still gave the answer in its headline. Let the audience see the failure before naming it.
- A deck passed browser checks and still repeated its composition. Review the complete strip of hold frames next to one another.
