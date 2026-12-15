# Thin transition

**Frame:** the midpoint of a flight. Edge density 4.3% against 10.8% at the stops — the frame carries under half the information of the slides on either side.

**Diagnosis.** The copy fades during a flight by design, and a wide shot plus a pale world leaves almost nothing behind it. In the deck this came from, ten of thirty-six transition frames were in this state: roughly half the running time of the talk was close to empty.

**Why it survives review.** Reviewers look at stops. The board shows stops. Nobody watches the middle of a two-second move — until the audience does, on a six-metre screen.

**Repair.** Give the flight something to carry: start the next beat's subject before the camera arrives, keep a foreground element crossing the frame for parallax, or shorten the move and spend the time on the hold. If the middle of a transition has nothing in it, the cut was the right edit.

**Now checked automatically.** `qa.py` measures edge density per frame and compares it with the median of the deck's own stops. Below half: a warning. Below 30%: a failure, unless the beat is a declared masked edit.
