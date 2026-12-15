# Authoring contract

The project is a directory with `deck.json`, `show.js` and `style.css`. There is one permanent THREE scene, one camera, a presenter cursor and an optional ambient timer. Use separate Groups for sets. Keep a crossing object outside them in world space. For a cut, change set visibility exactly when the sample changes. The player owns inputs, rendering, holds and resizing. The author owns every visible shape, frame and transition.

## Score

Use UTF-8 JSON. See [the small working example](../assets/starter/deck.json). Top level needs `lang`, `title`, optional `assets` map and an ordered `beats` array. The first beat is an already staged cover. Every later beat owns the trip from its predecessor. Do not put a black loading frame at zero.

|Field|Meaning|
|---|---|
|id, scene|Unique lowercase ASCII slug for URL, and a label shared by related beats|
|title, sub, tag|Short title required. Optional secondary line and kicker. Pair stars around emphasis. Use JSON newline for an intentional break. All text is literal.|
|notes, source|Required spoken line and evidence or explicit fiction/model label. Links here are displayed as text.|
|action, focus|Required change and the one thing to watch. These stay in the score.|
|anchor|left, right, center, top or bottom. Custom CSS can position type anywhere.|
|cam|Eight numbers in order `[eyeX,eyeY,eyeZ, aimX,aimY,aimZ, verticalFovDegrees, rollDegrees]`. Y is up. Keep eye and aim apart. Avoid a straight-up pole.|
|via|Optional array of additional eight-number poses inside this flight. Camera interpolates all channels on a cubic spline. Check for overshoot and collisions. Use unwrapped roll.|
|window|Optional normalized camera travel range such as `[0.22,0.85]`. Reserve time before for the cause and after for settling.|
|edit|Default `fly`. `cut` switches the sampled state at halfway. `dip` hides a switch behind the ground color. Both switch world time discretely. For composed WebGL handoffs choose dissolve to blend aligned shapes or sweep for a soft moving boundary. These capture a single outgoing canvas and render the next location live. Keep the departing scene still. Text and HTML overlays fade separately. Hide custom DOM overlays when inactive. Test seek and reverse with the same ambient time.|
|ms, hold|Arrival duration required even on beat zero. Optional pause in auto mode, default 3400 ms.|
|hz, audio|Optional chord root in Hz or key of local sound file. Playback starts at departure, muted at launch.|

Extra JSON fields are available to the world code. Everything in this file ships to the viewer. Store private work separately.

## World

Define one function in plain JS. No package manager or imports. See [starter](../assets/starter/show.js). The function may be async. Await all media inside it. Return a synchronous function that computes the complete frame.

```js
function createShow({T, scene, track, smooth, gate, studio}) {
  studio()
  const hero = new T.Mesh(new T.TorusGeometry(1,.16,20,80),
    new T.MeshStandardMaterial({color:0xdda65d,metalness:.7,roughness:.28}))
  scene.add(hero)
  return ({x}) => {
    hero.rotation.y = track(x, [[0,0],[.62,1.4],[1,1.1]])
    hero.position.x = 2 * smooth(gate(x,.42,1))
  }
}
```

- `T` includes Three.js r175, RoundedBoxGeometry, RoomEnvironment and GLTFLoader. The player uses WebGL 2, ACES filmic, sRGB output, perspective 16∶9, near .025 and far 2000. For custom GLSL compute lighting in linear space, include tonemapping_fragment and colorspace_fragment exactly once unless deliberately authoring display values.
- `studio(blur)` sets an environment from RoomEnvironment. Add a directional key and controlled rim for sculpted highlights. `renderer`, `scene`, `camera`, `beats`, `stage`, `art`, `assets` are provided. Allocate resources once. One geometry per repeated type, instancing for crowds. Recompute instance bounds or disable culling for moving groups.
- Frame contains `x` (absolute beat coordinate, first hold 0, first trip .0→1), `raw` (continuous even for edits), `start`, `end`, `u` (trip fraction), `index` (nearest hold), `beat`, `alpha` (caption), `fade` and `camera` (pose array). At an integer, u is 1. Use x for continuous action. `track(x,[[x0,value0],[x1,value1],…])` uses increasing positions with eased interpolation and clamped ends. `mix(a,b,t)` is linear. `gate(value,start,end)` maps to 0…1. `smooth(t)` eases. `random(integerSeed)` returns a repeatable generator, use during construction.
- No incremental physics or external clock. Derive positions absolutely. Bake simulations at author time, interpolate samples. Set `mixer.setTime(seconds)` for animation clips. By default a hold sleeps. With `"production":{"ambient":true}`, frame.ambient measures active seconds. It advances during movement and holds while the tab is visible and the dialog is closed, with holds rendered at about 30 fps or less. Reduced motion disables it. L toggles ambient movement independently of the story. Never advance the story or camera on ambient time. See [worlds](worlds.md).
- `frame.holdSeconds` is the active time at the current stop. Start a local action when the shot lands and leave the presenter cursor fixed. The outgoing stop keeps its last value during the flight, and arrival starts at zero. Seeking an integer cue with `Flight.seek(i,seconds)` samples its hold at the given time. Seeking between cues samples the edit with zero hold time.
- `art` is a 1600×900 overlay for custom DOM, SVG or canvas. Set visible text via textContent. `place(element,worldVector)` positions an absolutely positioned label at a world point after camera updates. Add `data-safe` for bounds checks. Use `#stage[data-beat="slug"]` for custom composition and `#copy` for standard type, `#dim` for local contrast. Flight is Manrope in weights 600 and 800. Fillet is italic Literata 600. Supply local type for other scripts or test system fallback. Avoid CSS transitions on timeline content.
- Put relative files under the project. Example manifest entry `"rock":{"file":"media/ice.glb","rights":"Original sculpture, project team"}`. Use `const model=await glb('rock')` then `scene.add(model.scene)`. GLB 2 must contain its own buffers and images, no auxiliary codecs. Use `await new T.TextureLoader().loadAsync(assets.key)` and set sRGB for albedo. Also accepts PNG, JPEG, WebP, WOFF2, MP3, WAV and OGG. Load a custom font via FontFace using the embedded URI. CSS URL and import rules are rejected. Use only authorized material.
- `Flight.go(i)` jumps and updates the hash. `Flight.seek(1.5,2)` freezes at cue 1.5 and ambient time 2 s. Time defaults to 0. A seek leaves ambient paused even across go or manual steps for exact comparisons. `Flight.resume()` or L restores movement. `Flight.state()` returns camera, cursor, draw statistics and errors. `#id` deep-links a beat, `?auto` starts silent playback. Arrow keys, PageUp/Down, tap, swipe or space navigate. R replays the incoming trip. N, S, O open notes, sources and overview. A, M, F toggle automatic mode, sound and fullscreen. Esc closes dialogs. Reduced motion jumps. Text mode shows notes without WebGL.

Never hide an explanatory change in continuous decoration. If the effect only works while music is on or a mouse is moving, the speaker cannot rely on it.

## Geometry that moves

`kit.flexTube(radii, side, sides)` builds one capped mesh with shared rings. Use a radius or a `[width, depth]` pair per ring. `side` is a local reference vector and defaults to `+X`. `sides` defaults to 12. Build a mesh from the returned `geometry` and call `pose(centers)` with one distinct, ordered `Vector3` per ring in mesh coordinates. Put the end ring inside the adjoining part. Give a boot its pivot inside the ankle and use those same ankle coordinates for both parts. For a planted sole, sample the rendered support at the heel and toe. Seat rocks into the rendered ground using their transformed vertices.

`kit.checkGeometry(id, object, measure, [min, max])` registers a signed distance or another numeric constraint with finite bounds. The callback reads the current pose and returns a number. Return `null` when a contact is intentionally inactive, such as during the swing of a lifted foot. Descendants of hidden groups are skipped. Rehearsal checks each rendered transition sample and samples ambient-enabled holds every 125 ms. `Flight.geometryAudit()` reports registered and active counts and lists failures. Keep these callbacks free of scene mutations. Review the resulting frames for silhouette, contact and composition.
