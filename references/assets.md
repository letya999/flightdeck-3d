# Make assets for a particular shot

Inventory the silhouette, scale, largest projected size, moving pieces and contact surfaces in the shot plan. For each asset record creator, permitted use, source, file, role and any rig or UV requirements. Choose the route that fits the camera and available rights.

|Demand|Production route|Check|
|---|---|---|
|Hundreds of far copies|Seeded instancing, atlas or merged geometry|Repetition, total triangles, silhouette at the far stop|
|Recognizable mechanical object|Shape/extrude/lathe geometry with separate pivots and named nodes|Test first, halfway and final articulation under the actual lens|
|Speaking or walking figure|Rigged model and authored animation or a clearly stylized articulated character|Ground contact, gaze, handoff, proportion, timing and expression|
|Hero close-up|Bespoke mesh, bevels, UVs, texture detail and baked light where appropriate|Inspect at the closest distance with the final exposure|
|Actual product interface|Authorized, redacted source frames or a labeled reconstruction inside a real display or DOM|Do not invent shipped features or confidential details|

## Local asset workshop

Write `models.js` with `function buildAssets(T)` returning an object keyed by the public asset IDs. Values may be Three.js objects with optional `animations` or HTML canvas elements. Bake only code you authored or reviewed. It runs in an offline browser. Use seeded procedural fields, licensed maps or supplied artwork.

```json
"assets": {
  "case": {"file":"media/case.glb","generated":true,"role":"Hinged shell","rights":"Original model for this talk"},
  "grain": {"file":"media/grain.png","generated":true,"role":"Shell finish","rights":"Original procedural texture"}
}
```

```sh
python "S/scripts/bake.py" "P"
```

The baker replaces only the generated targets declared in media. Use unique names and keep originals elsewhere. It writes `materials.json` with recipe and output hashes. Re-bake after recipe edits, check source rights and repeat rehearsal. The player uses the generated resources, without the exporter or authoring code. Load named models once with `await glb('case')`, inspect `model.scene.getObjectByName('lid')`. Clone with independent state for each location. Use sRGB for color maps, leave normals, roughness and occlusion linear.

## External models

A hero may require an external DCC tool, such as Blender, or a supplied rig. Fit scale, apply transforms deliberately, align pivots, retain clip names and supply UVs. Bake high-frequency details into appropriate maps. Export a GLB 2 file with all buffers and images embedded, ordinary PNG/JPEG and no external codecs. Put it under the project and declare `file` and `rights` in assets. Omit generated. The builder rejects remote buffers and unsupported required compression. Test in the final HTML. If rights or tooling block that route, use an original procedural substitute and disclose the difference in fidelity.

For the complete project measure the cost of every repeated shape and texture. The runtime constructs every location once and renders the active groups. Split large props into shared geometry and independently animated parts. Inspect the heaviest frame after the first shader compile, on a deep link, on a full run and on the intended hardware.
