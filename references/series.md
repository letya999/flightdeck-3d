# Plan the entire talk, then direct one change at a time

Use this for multiple locations, scales or chapters. A location may have one, two, six or more stops. Start each new project with a fresh argument.

## 1. Read the brief and build the ending first

Identify who is listening, their current belief, what they should be able to predict and the closing decision. Keep private analysis in the project. Mark simulated data. If the user supplied material, record the usable visual observations and limits. Draw a short causal arc. Walk backward from the evidence for the last line to the opening question. Drop a location if deleting it changes neither understanding nor emotional stakes.

## 2. Write the entire score before building the scenery

Use one source of truth for each decision. `deck.json` carries public content; `plan.json` holds private production decisions.

- Set top-level `series` to true and provide `story`, `production` and `beats`. Write the speaker track all the way through, then screen copy. Use the usual score fields. Add `framing` as one sentence saying why the camera is placed here. Define `because` and `result` as concise state descriptions. The next beat consumes the exact previous result in `because`. Give each new location a unique lowercase scene slug. Use a new slug when revisiting a place and reuse its factory or geometry.
- In `plan.json` set `audience`, `thesis`, `reference`, `prototype` (a location ID), `style` with `palette materials type motion motif` and an ordered `stages` array. Pick a treatment and a contrast test from [treatments](treatments.md). Record when the rules may bend. Plan the asset list and the simplest way to make each asset read at its largest size.
- Each stage has `id name place purpose props motion join from to file ids`. `ids` is the ordered list of beat IDs in that stage. `file` is `scenes/<id>.js`. `from` equals the first beat's because. `to` equals the final result and the next stage's from. `join` explains what object, number, motion or question crosses the boundary. Each location must actually enact the link. Assign a visual mode per beat depending on the inference. A graphic may occupy the entire frame.
- Run `python "S/scripts/series.py" plan "P"` before writing the scene modules. Read `storyboard.html` in order. Check the silent argument from headings and actions. Then read only the notes. Repair missing steps in both passes. If clocks restart, values change units or the point of view changes, orient the audience explicitly.

For new talks use the [editorial draft](editorial.md) before the plan command. It renders without models, includes the headline and speech readings, and identifies the specific evidence for each act. Test the graphic again in both directions before moving on.

## 3. Prototype the most difficult interaction

Create the material sources and [bake](assets.md) the required models. Use `show.js` for project-wide helpers, lighting conventions and shared resources, and `style.css` for typography, safe areas and overlays. Call `return sequence(env, helpers)` from `async function createShow(env)`. Write one module as a JavaScript function expression with no outer semicolon. It can be async.

```js
({T,root,start,length,gate,smooth})=>{
  const gateArm=new T.Mesh(new T.BoxGeometry(2,.08,.12).translate(1,0,0),
    new T.MeshStandardMaterial({color:0xffac4c}))
  root.add(gateArm)
  return ({k,ambient,active})=>{
    gateArm.rotation.z=smooth(gate(k,.25,.83))*1.42
  }
}
```

`root` is an isolated group in shared world space. Attach lights, geometry and particles under it. `k` runs from zero to length minus one locally. `x` remains absolute. `active` identifies the current owner of shared fog, background or captions. On an incoming fly, both locations render during travel. Place them apart in one coordinate system with compatible light and an unobstructed rail. For other joins use intentional matched cuts or motivated masks. Keep DOM layers scoped by `#stage[data-scene]` to avoid leaks. Creation occurs once at startup. Budget total memory including invisible groups.

1. Compare and record three actual looks via `studio.py looks`. Supply the chosen pilot's zero-based index. Look selection takes place inside the brief.
2. Run `python "S/scripts/series.py" pilot "P"` once. It renders the chosen module even if later modules do not exist, preserves proof and writes an **unapproved** `prototype.json`. Keep planned assets outside the public manifest until available. For a one-stop static shot include another real viewpoint or a tested adjacent beat as evidence if the ambient frames match.
3. When authorized, give a fresh reviewer just the brief, observations from the reference, real frames and the visible sequence. Ask what happened, why, the weakest moment and a correction. Record their role and limitations. If alone, identify the self-review. Separate blockers, material issues and optional refinements. Correct and render again. Complete reviewer, observation and revision in the pilot record and remove blockers only after verifying the repair. Preserve the original proof. Keep direction.json's prototype and choice meaningful.

## 4. Direct the next beat

Before each beat, restate the prior outcome and what the audience must recognize in the next location. Keep the repeated object identifiable. Build the current action, update the entrance and exit. Then run

```sh
python "S/scripts/series.py" preview "P" beat-id
```

Preview captures the beat, both available neighbours and quarter frames on their transitions. A short list of adjacent IDs is accepted. Compare the preceding hold, departure, contact, landing and following hold. Check what a sustained pause does. Fix drift in scale, state, light and eye line. Check the same passage in reverse. Never infer approval from a render. Maintain short notes keyed by beat ID. After each chapter, inspect the full strip so far to catch repeated compositions and unexplained time jumps. Once a neighbouring module exists, revisit the boundary. Full builds reject missing modules.

## 5. Rehearse and release

Run `studio.py rehearse` on the entire project. Then run

```sh
python "S/scripts/series.py" status "P"
```

Read the updated storyboard. Status compares affected code, score entries, neighbours and actual frames, and writes a blank `qa/pending.json` only for a fresh successful run. Copy it to `decisions.json` outside qa. Inspect each hold and the incoming and outgoing movement. Record an actual reviewer, a specific observation and either pass or revise. Keep the frame fingerprint. You may submit a subset at a time.

```sh
python "S/scripts/series.py" record "P" --file "P/decisions.json"
python "S/scripts/series.py" status "P"
```

A framing change invalidates the edited beat and adjacent checks. A module change invalidates its chapter and touching beats. A shared style or helper change affects all beats. A stale build still requires rehearsal, even if status reports no pending visual notes. Reinspect, never blindly refresh checks. Fill review.json from the new QA hash. After successful rehearsal, status and record also write direction.html for projects with plan.editorial. Check the full sheet, then inspect the incoming transitions. Complete edit-review.json against the current draft. The normal release command also checks the pilot evidence, material inventory and per-beat review. Hand off the HTML, optional storyboard, complete editable project and known limits. Keep user-specific files out of the installed skill.
