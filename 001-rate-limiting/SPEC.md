# SPEC — 001 Rate Limiting ("The $4,800 morning")

```text
GOAL:    a non-technical builder ends knowing "every caller gets a speed limit", and why (bill, real users).
OUTPUT:  pure code: video.py draws every frame with Skia as a function of time; FFmpeg encodes 1920 x 1080, 30 fps,
         H.264 + AAC, mastered to -16 LUFS / -1.5 dBTP.
TIME:    ~56 s, set by the voice (Kokoro af_heart, speed 0.95); each narration phrase is a cue the motion lands on.

LOOK:    Conceptual Sketch (style-conceptual-sketch skill): an industrial-design concept sheet, drawn live.
         paper #FAFAF7 with paper tooth (sparse specks, 24% of a 70-alpha noise tile) and two soft grey smudges;
         graphite #4A4A4A line: silhouettes 6 px with a second lighter pass offset (1.6, -1.3), details 3 px,
         straight lines overshoot their corners by 6-14 px; discrete jitter 14 px / 0.9 px so nothing is ruler-straight;
         construction #B9BDC3 at 1.6 px: bounding guides, dash-dot centre lines, ellipse guides, left in on purpose;
         cool grey markers #C9CDD2 / #9EA3A9 / #6E737A in diagonal streaks, light from the top left: cast shadows
         and the hero's core shadow; white gouache highlight on the hero;
         ONE accent marker #FF6A2B (edge #C2471A): only tokens, limit rings, the checkpoint, blocked requests,
         and the bill's circle and strike;
         ballpoint #2F4BA8: annotations, dimension lines, leader arrows, and the real user and their bucket.
         lettering: Architects Daughter all caps (architect's hand), headings thickened by a 2-2.6 px stroke;
         Nunito ExtraBold only in the title block.
OBJECTS: phone; bill; runaway script (robot); "your app" in front elevation; lane; speed-limit sign;
         token bucket in three-quarter view (rim ellipse, tapered sides, near half of the base, handle) — the hero,
         the only object fully rendered in marker; faucet; real user; second bucket; three doors with limit rings;
         drawing-sheet title block; felt eraser.
MOTION:  per object: construction flicks in (ease-out 0.3 s), then the line is drawn over it (ease-in-out 0.3-0.6 s),
         then marker is swiped on left to right (0.3-0.45 s); lettering is written left to right at 0.035 s a letter;
         camera ease-in-out 0.6-1.0 s, one move per beat; requests 620 px/s; coins fly 0.25 s; drops fall 0.4 s.
SHOTS:   (cue = the narration phrase that starts it)
  hook-1   cam 2.0x on the phone, drawn with its construction and shadow from frame 0; the phone buzzes.
  hook-2   "$4,800.00" written beside it, circled in orange; "(EXAMPLE NUMBERS)" in ballpoint.
  cause-1  cam to the whole sheet; the bill and clock rewind; ground line, script, app, lane and title block drawn.
  cause-2  flood through the open door; dimension "10,000 REQUESTS / MIN" over the lane.
  cause-3  coins fly from the door to the bill; $4,800.00 at 7:00 AM.
  name-1   "RATE LIMITING" written top left, underlined twice in ballpoint.
  name-2   speed-limit sign: guides, post, orange ring, "1/SEC".
  bucket-1 cam 1.35x on (810,652); the bucket drawn and rendered; five tokens drop in; "CAP: 5 TOKENS" + arrow.
  bucket-2 two requests each take a token; "1 TOKEN PER REQUEST".
  bucket-3 faucet; drops become tokens; "+1 EVERY SECOND".
  replay-1 cam back to the sheet; the bill rewinds.
  replay-2 flood again; the bucket empties.
  replay-3 the rest recoil orange; "TOO MANY: TRY AGAIN IN 1 SECOND" + arrow; dimension "ABOUT 1 / SEC GETS IN".
  payoff-1 real user in ballpoint, with their dotted path.
  payoff-2 their own bucket ("YOU") beside the script's ("SCRIPT"); its token lets them in.
  payoff-3 $28.80, the old $4,800.00 above it struck in orange.
  where-1  cam 2.0x on (990,645); the bill and the cap note fade; two more doors.
  where-2  orange rings: 5/MIN log in, 3/HR sign up, $20/DAY AI call; "(EXAMPLE LIMITS)".
  close-1  cam to the sheet; the felt eraser wipes it; "EVERY CALLER GETS / A SPEED LIMIT." with an orange
           underline and a big sign with its construction square; holds 3 s.
BANNED:  over-rendering the whole sheet (marker only on the hero, shadows elsewhere); more than one accent colour;
         gibberish annotations; text cut by the frame edge mid-word; a line that shows before it is drawn;
         fade-and-slide-up entrances; a dark void; glow; three cards in a row; bullet slides.
QA:      t=0 (phone with construction, never empty); 5.4 (bill circled, label clear); 12.9 (flood + dimension);
         22.2 (bucket close-up whole, no stray lines at the edges); 31.4 (recoils + note); 38.3 (two buckets, user in);
         41.0 (strike + $28.80); 48.6 (three rings readable, no cut text); 55.9 (final line, 3 s hold).
```
