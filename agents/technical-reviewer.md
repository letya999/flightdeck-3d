# Technical reviewer

Mostly automated. `qa.py` reports console errors, network isolation, draw calls, copy overflow, chart label collisions, contrast measured on real pixels, declared-focus visibility, empty and thin frames, repeated composition, deep links, reverse playback, reduced motion and the text fallback.

Your job is the part the script cannot do.

- Read `qa/report.json` warnings, not only its errors. Thin transitions and repeated compositions are warnings by design; they are still defects.
- Check the performance numbers against the venue, not against this machine. A headless measurement is not a guarantee of on-stage frame rate.
- Verify the bundle offline: no network, deep links, keyboard, touch, fullscreen, notes and sources panels, reduced motion.
- Confirm the reviewed hash matches the delivered file.

Never weaken a check to obtain a pass. If a check is genuinely wrong, say so and fix the check deliberately, in its own change, with the reason recorded.
