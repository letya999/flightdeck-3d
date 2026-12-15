# Secondary objects, scale and motion

Use this pass for every location that includes an identifiable place or process. A small element in the background can occupy the centre of the frame halfway through a camera move. Check its largest visible size across the complete approach, even when it leaves before the next stop.

## Block, promote, inspect

1. List the objects a viewer must recognise. Name the two or three physical features that make each one identifiable, its support, its movement and the effect it has on the environment. Decide which objects are literal and which are explanatory marks. Distinguish a packet marker from the traffic that establishes scale.
2. Start with simple volumes while blocking. Use a thumbnail to check mass, eye line, lighting and copy. Freeze the closest frame. Hide labels, reduce the view to grayscale and try to name the object. If it fails, change its profile before adding surface detail. Remove unimportant noise.
3. At the intended viewing size use a streak or glint for a distant light. At roughly 12–40 pixels keep a distinctive silhouette, contrast break and motion axis. Above that give the object recognisable parts and contact. If an establishing prop grows to occupy a close-up, build the near version first. Choose simpler shared geometry for distant copies. These sizes guide the eye and depend on the actual framing.
4. Ground each asset in its setting. Wheels touch the pavement, the hull sits at a waterline, the cable ends at a socket, the shutter casts a moving shadow. Check the underside and reflections. A row of identical cubes conveys a quantitative series only if that is the actual encoding. It cannot stand in for traffic, a population or an unexplained machine.
5. Look for intersecting instances, repeated patterns, oversized rain, rotating lights, flickering coplanar faces, vertical supports through the floor, floating terminals and camera paths through walls. Use deterministic variation and a repeat length longer than the visible corridor. Compare the last moment before wrap with the next frame. Freeze the presenter while the environment continues for several seconds. Check contrast again at a second ambient time.
6. Capture the ordinary shot, its nearest detail and an intermediate angle. Compare the camera moving in both directions with ambient motion paused. Rehearse the most expensive scene at the delivery resolution. Review geometry counts and frame times together. Thin luminous accents can usually use much simpler geometry than the near subject.

## Contact and movement

- A street needs a roof line, glazing, wheel contact and travel direction. Use the shared [traffic model](../assets/traffic.js) on a straight road.
- In a harbour, define the hull profile, cabin, trim, moorings, wake and lights. Check that nearby moving objects follow the same wind or water conditions.
- For a cable landing, remove the pulse from the line when the receiver registers it. Give ambient wildlife a distinct silhouette and rhythm so it reads as part of the environment.
- In a speaker cutaway, lead the wires from the moving coil to fixed contacts. Inspect both the exploded and assembled states. Present the numerical evidence before the cutaway.

### Street helper

Use inside a production scene factory. Position the root at the road surface. Local X follows a straight road, Y points up and the two lane centres are at Z ±0.34. Each vehicle is about 0.9 units long. Scale the whole group uniformly if needed. Keep both ends outside the shot. The group owns the fleet. Call update with absolute seconds to reconstruct wheel roll, headlight pools and pose on seek. For curves or stopping traffic use a path and authored offsets that preserve headway.

```js
const road = kit.traffic(root, {span: 52, count: 19})
road.root.position.set(0, 1.265, 3.1)
return ({ambient}) => road.update(ambient)
```

The count is per lane. Vary the material and roof profile to fit the story. The geometry uses three vehicle profiles and shared instanced passes. Use this level of detail for background traffic. Inspect close-ups separately. The lamps and reflections on the road are economical approximations.

