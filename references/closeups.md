# Directing a close-up

Start from the audience's question. Work out what would convince a viewer on mute. Choose a focal point, a material whose changing highlight shows movement, an actor or mechanism that initiates it and an observable result. Keep any numbers and their units legible outside the render pass.

## Before production

For each demanding scene write a short line in the plan or direction record with the following observations. Reuse the location's existing fields for the description.

- **Reference and difference.** Inspect a frame before the event, one during and one after. Identify the source of the light, where it is blocked, the scale cue and the first responding part. Distinguish what you saw from a guess about the implementation. Design an original composition.
- **Light and surface.** Mark the key, bounce, negative space and what a moving object must occlude. Define the physical scale, base colour, roughness range, relief, edges, seams, wear and a contact shadow. Decide what is worth a geometry budget and what can be baked.
- **Acting.** Name the support points, attention target, initiating joint, contact time, delayed response and rest pose. Make an intermediate image that shows the cause of the reaction. Inspect the silhouette without particles and the contact with a stationary camera.
- **Why a flight.** Decide which spatial relationship the camera must reveal. Set the framing and the focus separately. Hold both still when comparing data. Record what carries the eye into the next shot. A simple cut can do this through a shared object.

For a new environment derive a characteristic interaction from its physics. A scan can traverse a polished part while its readout stays fixed. A conveyor can stop, making the last box tip against a guide. A data burst can change a real queue and the associated count. Avoid attaching arbitrary fog, animals or moving bodies to an unrelated report.

## Implementation

Use `production` and the bundled Three.js. In `createShow`, or in a location factory, destructure `kit`. Assign `kit.shot` during each frame of the shot. On crossing two locations only the `active` director assigns it. Keep DOM copy and charts independent. The player clears the selection before every draw, including a reverse seek. Ordinary views make no offscreen allocation.

```js
// In the frame handler. Aim at the object in world coordinates.
if (active) kit.shot = {
  key: sun, haze: .032, reach: 8,
  focus: [1.2, 1.5, .7], aperture: 7,
  exposure: 1, bloom: .12, grain: .02
}
```

- The single per-deck half-float target carries colour and depth. Keep one exposure through an exchange unless the light changes for a narrative reason. `focus` is a world point projected onto the camera axis. For a child of a rotated group call `getWorldPosition` first. `aperture` is approximate blur in pixels at 900 px, scaled by defocus and height. Use 0 for evidence, small type or moving gauges. Mip blur may bleed at occlusion edges. Inspect the silhouette at full size.
- Use `haze` only with a shadow-casting `DirectionalLight`, renderer shadows enabled and a basic or PCF packed-depth shadow map. Give window bars, shutters and other blockers real geometry. Fit the shadow camera to the performance area. Check both ends of the move and the moment of maximum occlusion. `reach` caps integration distance in scene units. Make haze follow key intensity explicitly when dimming. The balanced pass takes 26 samples, cinema takes 44. Avoid VSM here.
- Alternatively set `beams: [spot]` for one to three actual `SpotLight` objects with finite range and target transforms. The shaft integral stops at the first visible surface. It approximates scattering in the cone and does not trace secondary occluders from the spotlight. Check the underlying lit geometry in draft mode. `bloom` lifts highlights from wide mip levels. Trim it before changing exposure if a shaded face goes milky.
- Keep the default render good on its own. `?quality=draft` or lack of floating-point colour targets skips the optical pass. Inspect `Flight.state().film`, scene cost, background movement, copy and long pauses. `?quality=cinema` raises resolution limits. The post pass affects the canvas only. Keep transparent labels out of the depth buffer with `depthWrite:false` and give them a stable draw order above light sprites. Verify the printed values at both extremes.

For a procedural material call `flightSurface(T,w,h,sample,options)` once per shared material. The callback gets `(u,v,x,y)` and returns five normalized numbers in order, sRGB red, green, blue, linear height and linear roughness. Red and green of the data texture drive bump and roughness. `options` accepts a repeat pair, bumpScale and standard material settings. Use seeded variation. Make repeat boundaries continuous on exposed areas. For metal, let environment reflections reveal the shape. Relief does not change the outline. Use bevels where light catches an edge. For detailed recurring models, art-directed faces, hands, clothing or measured surfaces, follow [asset production](assets.md) for reviewed, licensed local assets or custom geometry. Include licences and keep media offline.

## Direct three physical effects

1. For a small mechanical action, isolate the active part while batching static meshes. Preserve the light direction as the camera moves from the trigger to its effect.
2. For an underwater set, sample one moving caustic pattern in world space so rocks, sand and plants receive it consistently. Bend stems from the base. Give swimming actors a heading along their path. Keep these ambient motions separate from the timeline.
3. For a room lit by a window, align surface grain with the material and use the opening as a motivated light source. Check contact shadows and view a character reaction on either side of its trigger. Use [acting and light](acting-and-light.md) for rigging and indirect light.

## Gate before release

Capture the same stop in draft and final lighting, then inspect a three-quarter view, moving contact, the widest frame, and the reverse. Check for disconnected joints, unsupported weight, an intersection at peak motion, missing shadows, labels behind highlights, a change of focus during reading, a light without a cause or a response before its trigger. Retake a failing shot before producing the next location. On an upgrade compare the previous release and the new result at the same narrative stop. Explicitly call out any changed composition.

Run `python "S/scripts/test_optics.py"` after changes to the optical path. Rehearse the delivered deck on the available GPU. Review warnings and the individual slowest flights even when the global budget passes. Preserve a direct, non-postprocessed route for other devices. Distinguish stylized animation from photoreal work and measured performance from expected performance.
