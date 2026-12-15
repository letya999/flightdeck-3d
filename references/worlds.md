# Direct a place with consequences

A cinematic talk starts with an event. Put the camera down while designing it. Write a line like “the ferry enters the fog, the keeper signals, the ferry answers and the quay lights up.” An audience should be able to point to the evidence for each verb. Keep a quiet side of each composition for the argument.

## Before modelling

1. In direction.json describe the location, scale, ground or support, weather or interior light, actors and one physical rule. Sketch a top view with positions, sight lines and a passage for the camera. For a room, mark its floor, openings and actual sources of light. For a landscape, mark its horizon, depth bands, landmarks and routes.
2. In each beat write the prerequisite in `because`, a visible verb in `action` and the changed state in `result`. Direct a response by another actor or by the environment. A pulse, star field or camera angle by itself cannot show that an operation succeeded.
3. List what must remain after the motion. In a retry story, keep the original request ID visible, let the reply disappear, send the same ID again and show only one committed record. Only use data supplied or identified as illustrative. Keep the diagram readable with every loop paused.
4. Assign a location to each part of a long talk. A warehouse at human scale might transition through a scanner to its queue, then return to the exact parcel. Use distinct groups for different sets. Share a recurring prop, color meaning and time of day. A gallery of unrelated locations loses cause and effect.

## Build the set in show.js

Start a clean project. `T` is the bundled Three.js namespace. A camera, renderer and scene already exist. The catalogue is optional. Choose assets to fit the new topic.

- Shape the architecture or terrain as walkable volumes. Build near edges that sweep past the camera, a readable action plane, and a receding world that explains where things go. Use openings and partially occluded layers. Inspect depth with text hidden. If an establishing shot is empty after hiding the hero, reconsider the set.
- Model signature objects by hand in the project or embed a rights-cleared GLB with its materials, skeleton and clips. Use authored shape, wear, silhouette and joints for close-ups. Give background copies seeded variation, scale and density appropriate to the place. Instance or merge static scenery and keep moving parts separate. Only spend triangles where they affect a frame.
- Match directional light to its visible source. Use shadow receivers, selective casters, occlusion at feet and color bounce. In a large set, fit the shadow frustum to the acting area. Bake static detail into UV textures or vertex colors. In an interior let the shape of an opening explain the patch of light on the floor. For a moving signal, change emitter, illumination on a nearby surface and the receiving actor separately.
- Couple the motion. Align the wake with the tangent of the path. Keep wheels in contact with the ground. Offset foliage by position across a gust. Make a decision change a route or an actor, then leave evidence. Use atmosphere for depth separation. Limit contrast, shimmer and bright points behind type.
- Prototype the hardest exchange before filling other scenes. Pick a wide view that establishes both parties, follow the meaningful crossing, get close for the contact, and pull back far enough to see the consequence. Include a pause. Cut when a physical flight has no readable route. A continuous flight must survive quarter and midpoint inspection.

### Two time scales

Enable `"ambient":true` inside `production` for active narration holds. The engine advances `ambient` in seconds. `x` stays with the presenter. Wind, blinking or a gentle idle clip may follow ambient. Deliveries, counts, chart labels, door states, causal clips and camera positions follow x. All properties must be functions of the current sample. Reversing, jumping and replaying must work. Use one engine loop.

For a local GLB, add `"assets":{"gate":{"file":"assets/gate.glb","rights":"…"}}` to deck.json. Replace the sample rights and clip name. This fragment assumes a nonzero clip named Open that should hold its last pose.

```js
async function createShow({T, scene, glb, gate, smooth}) {
  const model = await glb('gate')
  const clip = T.AnimationClip.findByName(model.animations, 'Open')
  if (!clip || clip.duration <= 0) throw Error('Missing Open animation')
  scene.add(model.scene)
  const mixer = new T.AnimationMixer(model.scene)
  const action = mixer.clipAction(clip)
  action.play()
  action.paused = true
  // Add authored surroundings, lighting and the actors that cause and use this opening.
  return ({x}) => {
    action.time = clip.duration * smooth(gate(x, 1.1, 1.8))
    mixer.update(0)
  }
}
```

For a vessel, use the same course to place the hull, reflected light and foam. Project its navigation lights into screen space if a diagram needs them. For close photoreal work plan the geometry, PBR maps and baked illumination around the intended viewpoint.

## Review at rest and in motion

1. Start on an unlit state. Wait, then press L. Check the camera, data and story stayed put while subtle environmental motion continued. In reduced motion the same meaning must survive.
2. Compare `Flight.seek(2,0)` and `Flight.seek(2,1.7)`. Compare two different story states at the same ambient time. For an additional test, temporarily copy one camera pose across two beats in a scratch variant and confirm that the meaningful change remains obvious. Use `Flight.resume()` when done.
3. Check collisions at the near plane, moving shadows, title contrast against the brightest part of a loop, moving label endpoints and the traversed route. Keep the hero readable at presentation size. Check at least one full-speed forward and reverse run. Conserve battery with quiet holds when motion adds nothing.
4. Run the regular rehearsal. For ambient work it also checks pause and resume, camera-independent pixel change and reproducible time samples. These tests can detect a frozen world. They cannot judge a believable response. State your visual findings and any omitted device classes in the handoff.

