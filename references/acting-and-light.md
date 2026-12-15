# Directing actors and reflected light

Use a human close-up only when the person does something legible or feels the consequence of the previous beat. For architecture or data stories a physical effect, instrument or chart may carry the entire explanation.

## Build a performance

1. Choose the observable decision. Stage where the eyes will go, what the body is resting on and what the hand must touch. Block the camera and test the silhouette at both ends of the flight. Use a reference for the pose, joint limits and body proportions.
2. For a close-up choose a licensed mesh or an original sculpt with usable eyelids and a coherent wrist. Check topology in profile and three-quarter views. Keep skin, eye, hair, fabric and jewellery distinct. A face that only works in silhouette requires a different shot or a better asset. Never assume a distribution right from a downloadable model. Record the source, permitted use and derivative work in the manifest. For user-supplied assets follow their authorizations.
3. Import a self-contained GLB via await glb('actor'). Read the named meshes and morphTargetDictionary. Bind names once. Check for missing targets, neutral pose, maximum contraction, texture seams and normals. Match the channels to the actual topology of the supplied model.
4. Put the main anticipation and reaction on the story clock. Add subtle deterministic breathing and blinking on the ambient clock. At a stop the audience must still see the evidence with ambient motion paused. Let the eyes arrive before the head. A blink closes quickly and releases, with no changes to eyeball size. A smile needs the mouth corners, surrounding cheek and a matching gaze. Decide whether a smile fits. Inspect a still before, during and after the gesture.
5. Express contact in the receiving object's local coordinates. Measure fingertip to surface at maximum travel and while the finger approaches. Keep the elbow connected as the forearm rotates. Before animating the rest of the body, inspect the join between the sleeve and wrist. If a prop obscures the action, move the camera. Do not hide the intersection in a bloom flash.
6. Render the facial reaction without the caption and play in reverse. For a human lead shown in a sustained portrait, sculpt or source high-resolution maps, test pupil convergence, tear line, lids, skin surface variation and a close profile. Use authored phonemes or a verified performance track for speech. Treat the supplied example as stylized. No automated score certifies realism.

```js
const actor = (await glb('actor')).scene;
const face = actor.getObjectByName('portrait');
const setPose = flightExpression(face, ['blink','brow','smile']);
// Attach the mesh to the character's head pivot. In the draw handler:
setPose([lidClosure, browLift, mouthCorners]);
```

Channels are normalized to 0–1. The flightExpression helper rejects missing, nonfinite or incomplete poses. Reconstruct normals for position-only morphs when needed. The example above assumes the user’s own licensed asset with those mesh and channel names. The music presentation uses a self-playing instrument.

## Light transfer

Use the smallest model appropriate to the shot. For a single bounce cue a motivated fill may be enough. For adjacent surfaces exchanging colour, describe each major reflector in **world coordinates**. Collect surfaces per location and register the table after building all scene meshes. For a high-end interior requiring accurate occlusion, use offline global illumination and bake the static result into lightmaps or a probe volume. Avoid counting the same bounced light twice.

```js
const draw = await sequence(env, shared);
const bounce = flightBounce(T, scene, {
  hall: [
    [[0,0,0], [0,1,0], 8, [.50,.18,.08], [4,3,2]],
    [[0,3,0], [0,-1,0], 12, [.68,.61,.52], [0,0,0]]
  ]
}, 3);
return frame => { bounce(frame.beat.scene); draw(frame) };
```

Each row contains centre, inward normal, area in squared world units, diffuse reflectance in linear RGB and estimated direct incident irradiance in linear RGB. The first patch above represents a lit wooden floor and the second is an unlit ceiling. Use 1–8 patches. The CPU precomputes 1–8 successive diffuse exchanges with normalized form factors. The shader projects their sum onto visible standard and physical materials at the current world position and normal. Shared materials take the selected room each frame. `bounce(id, level)` scales intensity, with an unknown location receiving zero. The model treats patches as mutually visible discs and does not infer hidden walls or a moving occluder. Use one table per enclosed room and direct shadows for the key. Inspect the same stop with intensity 0, one pass and the chosen pass count. Higher orders can be subtle. Report a negligible difference honestly.

For a flat water surface, create `const mirror = flightMirror(T, renderer, scene, camera, water, height)`. Assign `mirror.map` and `mirror.size` as texture and resolution uniforms. Sample the reflection at screen UV with Y flipped. Select `kit.shot={mirror}` for this frame. One extra half-size view renders with the receiver hidden. Keep geometry above the plane, check the horizon and avoid recursive views. This is a single specular reflection. The diffuse solver is separate. The mirror also renders without HDR, so measure the cost in draft mode.

## Review and regression

Run the lighting and browser integration tests listed in [evaluation](evaluation.md). Compare the instrument at cue 2, river at 14 and room at 29 with Flight.seek(cue,seconds). Inspect moving shadows, lighting reversibility and the cost of the slowest transition. For elective portrait work inspect a blink in isolation.
