# Production toolkit

Use the core runtime contract with these project-level additions. Keep the existing score fields for holds, notes, provenance, action and focus. The player detects a top-level `production` object. Without one it loads the legacy core only. The catalogue is optional. For expensive multi-location cuts, [profile the first run](evaluation.md#first-play) and consider enabling `production.preload` in projects with deterministic draw handlers. Use [worlds](worlds.md) for a custom set, actors and lights. Read [library.json](../assets/library.json) for preset values. Run `python S/scripts/deck.py new P`, replace the exercise, then use the following minimal setup.

```json
"production": {"palette":"linen","light":"softbox","quality":"balanced","ambient":false},
"story": {"question":"What changed?","mechanism":"One key represents one intent","tradeoff":"Longer storage","decision":"Test at 10%"},
"looks": [
  {"palette":"linen","light":"softbox","shot":{"view":"hero","at":[0,1,0],"shift":[-1,0]}},
  {"palette":"graphite","light":"raking","view":"oblique"},
  {"palette":"paper","light":"gallery","view":"diagram"}
]
```

If `story` exists, every beat also needs `because` and `result`. Document the incoming condition and visible outcome. Do not conflate an observation with a cause. Set a named `shot` in place of `cam`, never both. Example beat fragment follows.

```json
"shot":{"view":"hero","at":[1,1,0],"shift":[-1.8,0],"distance":6.5,"lens":36},
"move":"orbit","ease":"quint","window":[0.12,0.9]
```

The target `at` is world XYZ. Optional overrides are `az`, `el`, `distance`, `lens` (vertical FOV), `roll`. Angles are degrees. Shift translates the rig along the screen axes before roll, in world units. Negative X shift leaves space on the left for text. A sphere of radius R fits vertically at distance R/sin(FOV/2) plus breathing room. A direct front view keeps UI text square. Use diagram or plan to resolve crossing paths, isometric to reveal stacks, macro at contact, bridge to follow a handoff, and reverse only if the actor maintains its identity across the cut. The 24 poses are starting points, not guarantees of framing.

- `move` defaults to rail. Pass `via` using pose arrays or named shot objects to steer a custom path. Other move types require a previous beat, no via and edit fly. Orbit uses a short arc around the moving target. Crane lifts, truck slides laterally, bow pulls out, rush changes radius exponentially, dolly compensates FOV for a push-pull. Easing supports smooth, sine, quint, in, out and linear. Keep the last three for continuous handoffs.
- `edit` can be fly, cut, dip, iris, wipe, shutter or flare. Masked changes switch the set at full cover. For a continuous flight use a single set, well-timed movement and a clear subject. Do not hide a missing inference behind a mask. Link scenes using the same number, object, contour or screen direction. A wider shot alone is rarely the reveal.
- The six palettes expose `ground ink body accent good gold paper trim base`. Override any role with six hex digits under `production.colors`. Maintain one semantic use per role. Stage, kit and charts share the same values. Inspect original and custom materials together. Avoid global CSS colors when comparing looks.

## Workshop API

```js
function createShow({T,kit,scene,track}) {
  const rig=kit.light({radius:9})
  const lab=kit.set('request','fork')
  const letter=kit.model('mail')
  letter.scale.setScalar(.28)
  lab.group.add(letter)
  scene.add(lab.group)
  return ({x})=>{
    lab.paths[0].userData.place(letter,track(x,[[0,0],[1,1]]))
    letter.position.y+=1.9
  }
}
```

Models are fresh Mesh instances with shared merged local geometry and a vertex-colored material. Origin at the base, Y up, +Z front. Do not mutate shared materials, geometry or textures. Clone for unique edits. They are stage props. Build the central product interaction specifically for the talk.

`kit.model(name,tint='accent')` accepts a palette role or CSS color. Names by family follow.

- phone laptop monitor tablet watch keyboard camera router
- rack database cloud chip switch pod drive cluster
- mail file folder ticket carton cart calendar receipt
- lock key shield search bell clock flag check
- person team counter gate crane conveyor depot tower
- bars pie trend target coin gauge bulb pin

Register each critical rigid prop with `kit.protect(meshOrGroup,'label')`. At presenter stops QA projects visible child bounding boxes, checks the stage edges and intersects them with actual title, caption and chart text. Keep labels, ground pads and intentionally cropped scenery out of the protected group. This conservative test may flag empty corners around diagonal shapes. Inspect the frame, register the decisive submesh and check again. Use manual review for skinning, instanced crowds, mesh occlusion, inter-flight frames, text baked into textures and contrast.

`kit.crowd(name,count,tint)` returns an InstancedMesh. Set each matrix then mark instanceMatrix.needsUpdate. `kit.solid(w,h,d,role,radius)` makes a bevelled part. `kit.contact(w,d,opacity)` adds a grounding shadow at y=.006. `kit.decal(uniqueKey,w,h,(ctx,pxW,pxH)=>{},resolution=512)` paints a cached face once, for example a native-language UI screen. Place just above the surface. Something with separate moving parts needs a Group with authored pivots.

`kit.set(name,layout,optionalFourNames)` returns group, items and paths. Add group to the scene. Use row for sequence, fork for parallel options, tiers for accumulation, loop for feedback and arc for a conversation. The arrays below are casting suggestions. Paths connect objects spatially. Author the time, capacity, branches and failure states yourself.

 - checkout → phone · cart · gate · receipt
 - request → laptop · router · rack · database
 - release → file · chip · gate · flag
 - message → mail · switch · counter · phone
 - review → person · file · team · check
 - stock → carton · conveyor · depot · cart
 - security → key · gate · lock · shield
 - latency → watch · switch · drive · clock
 - incident → bell · search · rack · check
 - budget → receipt · coin · bars · target
 - team → team · monitor · calendar · flag
 - telemetry → chip · database · gauge · trend
 - cloud → laptop · cloud · cluster · database
 - experiment → person · tablet · phone · target
 - platform → switch · pod · pod · drive
 - recovery → drive · database · cloud · check

`kit.path([[x,y,z],...],role,width)` builds a tube. Its userData.place(mesh,t) assigns a point at arc-length fraction t. Keep objects in the same parent space. `kit.light({floor:true,radius:11,at:[0,0,0],shadow:true})` returns key, hemi, edge, target and ground. Call once per world. Size the shadow frustum around the action. Use raking for surface texture, gallery or softbox for readable UI, noir for silhouettes. Inspect detached shadows, clipping and flicker at contact. Draft caps resolution and uses contact pads only. Balanced includes a 1024 shadow map, cinema uses 2048. Test ?quality=draft on slow devices before changing the delivery profile.

## Binding numbers

```json
"metrics": {"rate":{
  "name":"Successful requests","definition":"Successful / attempted","period":"Q1 → Q2",
  "source":"Synthetic example","unit":"%","digits":1,"labels":["Q1","Q2"],"values":[80,87]
}}
```

Alternatively add `"csv":"data/rate.csv"` in place of labels and values. Supply UTF-8 columns `label,value` with distinct labels, numeric values with a decimal point, no thousands separators. Declare rate denominators, sample scope, time zone where relevant and known changes in mix. Separate rate change in points (`{{rate.delta}}`) from relative percent change (`{{rate.relative}}`). Insert placeholders into title, sub, tag or notes. Other operations are first, last, v0, v1, … and sum for additive quantities. Format rounding uses digits. The source panel automatically includes referenced measures. Do not put private raw records in an HTML file.

On a beat add `"chart":{"kind":"slope","metric":"rate","box":[805,200,675,510]}`. Box is [left,top,width,height] in stage pixels. Reserve free space around it. Available kinds are bars, dot, line, slope (two endpoints), waterfall (signed contributions plus total), split (parts of a whole), funnel (ordered levels), ring (one percentage). Bars, line, dot and funnel accept `reveal` as the number of observations shown while retaining the full domain. For comparable charts set a common `limit` on bars, dot, line or slope. Use few categories, short labels and concise source names. Put long URLs in beat.source. An optional numeric `threshold` on a metric draws a labeled rule for bars or dots and can be referenced as `{{rate.threshold}}`. Increase limit to accommodate it. Successive bar, dot and funnel reveals with identical metric, box and domain retain the old values and introduce only the changed rows. A line assumes equally spaced observations. Never interpolate missing dates silently. For precise comparisons keep charts planar. Never use the decorative bars, pie or gauge mesh to present measured values.

## Production commands

Use a disposable slice first and real project second. Paths below stand for absolute paths.

```sh
python S/scripts/studio.py looks P --index 0
python S/scripts/studio.py rehearse P --width 1280
python S/scripts/deck.py release P -o P/dist/talk.html
```

Looks renders the same zero-based beat with three cameras and light settings to looks/A.jpg, B.jpg, C.jpg. Adjust for your composition and fill direction.json. Rehearse compiles, runs the full offline pass and saves qa/board.html, report.json and stills. Read the board, inspect transitions, correct the cause and repeat. Fill review.json per [review](review.md) before release. The hash must match the exact reviewed build.

The default backend is local Chromium, with the actual adapter recorded. Pass --software if necessary. For a target machine supply an optional limits.json in P keyed by maximum p95_ms, worst_ms, over_50ms, startup_ms, bytes, calls, triangles, textures or geometries. Start with an explicit venue target or measure first. If it fails, inspect report.flights for the expensive shot, cull hidden worlds, reduce fill rate, batch repeated meshes or lower shadow resolution. Recheck at the intended width. Report warmed frame pacing and startup separately. The measured intervals are animation-frame timestamps for active transitions. A long stop and screenshot overhead between transitions are excluded. This is browser scheduling rather than a GPU timer. Distinguish display refresh from panel output and the cost of a single frame. Samples below four frames per move are flagged. Compare like viewport, backend and quality profile. A headless measurement is not a guarantee of on-stage frame rate.
