# Regression and evaluation

Run from this skill's root. Use an empty scratch path for rehearsal.

```sh
python scripts/test_deck.py
python scripts/test_production.py
python scripts/test_series.py
python scripts/test_editorial.py  # Pillow
python scripts/test_playback.py  # browser playback and transition matrix
python scripts/test_optics.py  # optional extended fixture, Chrome and rehearsal dependencies
node --test scripts/test_clock.cjs scripts/test_lighting.cjs
python scripts/deck.py new rehearsal
python scripts/deck.py build rehearsal
python scripts/qa.py rehearsal/dist/index.html rehearsal/qa --live
```

Use the starter to test the compiler, autoplay and transition matrix offline. The extended suites use separately kept fixture projects under assets/examples. They skip the affected cases when the fixture projects are absent. Run the full suite in a scratch copy with the matching v8 fixtures when changing the renderer, release checks or editorial validation. Live timing measures rendered flights with ambient frozen for image comparison. Profile normal playback separately.

The fixture is a compiler and renderer check. It should never be released as an original talk. Test again after unpacking the distribution. Keep the actual CLI output and hashes. Check that changing a word invalidates review and that a missing asset or a remote URL fails before delivery.

## Does the skill help?

Use the same source pack, model, language, time allowance and reference frames for each pair. Run once without this skill and once with it, in fresh contexts. Change one design instruction at a time. Repeat pairs before claiming a general improvement. Compare the amount of work and defects as well as results. Keep old outputs intact.

|Brief for the author|What a reviewer must infer from the motion|
|---|---|
|Explain a validation failure and a fix to new developers. Stage a direct handoff between two people. Keep the client waiting until the retest succeeds.|Which item moved, who noticed the defect, exactly what changed and why the client finally received it.|
|Demonstrate a wheel driving a second wheel with twice as many teeth. Begin at the contact and return to the marked tooth.|At the end of one driving revolution the other marker has moved half a turn in the opposite direction. Check phase at contact.|
|For a conference audience, demonstrate a queue that receives three and processes two per minute for two minutes. Keep it one offline file.|Six items arrive, four exit, two remain. Check the evidence after the first minute.|
|Show why a broad thin ring can nearly vanish. Start close, change elevation and ask viewers for a prediction.|The ring remains in place while projected area collapses. The other side becomes visible.|

Assign random A/B labels. Give an independent reviewer only the question, permitted references and equal-length recordings or identical progress samples, with and without captions. Collect each verdict as `{case, pair, winner, visibleEvidence, blocker, changeToTest}`. Allow ties. A reviewer should reconstruct the causal chain, point to a frame, describe camera motivation and flag any reading problem. Only then reveal implementation details. Log technical failures separately, retain the losing examples and fix the instruction, engine or authoring technique that caused the observed defect.

## Vendor provenance

The included renderer is Three.js 0.175.0 bundled as a classic IIFE named THREE with GLTFLoader, RoomEnvironment, mergeGeometries and RoundedBoxGeometry from the same release. The three.js MIT and Manrope and Literata OFL licenses are in assets/vendor and embedded in each HTML. The engine, player, compiler and tests are authored separately. Update renderer and addons together and rehearse sample projects before accepting a change. Do not migrate material APIs on the assumption that advice for a different release is compatible.

## First play

Run `python scripts/qa.py P/dist/index.html P/qa --first-pass --width 1280` in a separate process after building. Allow the full running time. This plays from the beginning with ordinary ambient motion, records which stops landed, and writes first-pass.json without overwriting the rehearsal. Flight and hold gaps are browser animation callback intervals. They expose scheduling stalls, including while the camera is still. They are not GPU execution times or an ambient frame rate. A fresh browser may still benefit from driver caches. Compare the same HTML digest, viewport and graphics backend. Inspect the slowest transitions and prolonged reading stalls. When first-pass.json is present, release checks its HTML digest and the complete order of landings. Repeat it after changing the build. A passing navigation check alone does not establish smoothness.

For deterministic multi-location decks set `production.preload` to true when first-use shader compilation interrupts playback. The player renders the first shot of each location and the first masked sweep under a loading screen, then restores the requested opening shot. This trades a longer wait on open and GPU memory for fewer interruptions. Check startup_ms, live timing, direct links and the last shots in each location. Later shots may introduce other materials. For small projects leave this off. Keep scene handlers deterministic and free of audio triggers, requests and persistent effects. Move scanning indicators as geometry when an otherwise unchanged instrument texture would upload every frame.

## Release rehearsal

Run the browser matrix and the full project rehearsal separately so their GPU measurements do not interfere. Test the starter and the project offline in both directions. Audit the camera along each path, including the control points. Check every move and edit family in a real browser. Watch for an invisible copy layer, a truncated legend, a transition that masks the landing or a layout that leaks across locations. Look at the five-percent tail of local contrast and inspect text painted inside meshes manually. Verify all warning frames. A passing total does not certify performance on other hardware.

Unpack the skill and source into a clean folder. Verify archive integrity, license files, relative references and offline output. Run release with the unpacked tools and compare the SHA-256 with the rehearsed HTML. Review the installation diff. Keep project-specific approvals, caches, machine paths and test outputs out of the reusable skill.
