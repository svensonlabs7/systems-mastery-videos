# Storylines — 001 Rate Limiting

The one idea: **give every caller a speed limit, so one runaway caller can't take your app down or run up your bill.**
In the viewer's words: "anything public or paid in my app needs a per-user speed limit."
Source: `knowledge/systems/001-rate-limiting.md`. Dollar and request figures are illustrative and labelled so on screen.

## A. The $4,800 morning (recommended: built)
Reason: the pain is one this audience actually meets (a surprise AI bill), and the device is the real algorithm.

- **Device / form:** a moment in someone's day, then the object is the explanation; one whiteboard diagram that grows, with the camera pushing in and pulling back on it.
- **Sees and feels:** a phone at 7 a.m. shows a $4,800 AI bill; the night rewinds and a runaway script floods the app's open door. A token bucket is drawn at the door, the same night replays, the bucket drains, extra requests bounce, real users still get in, and the bill lands at $28.80.
- **First two seconds:** a marker-drawn phone, lock screen at 7:02, a notification sliding in; "$4,800.00" written beside it in red.
- **Beats:** hook (bill) → rewind (the flood through an open door) → name it (rate limiting, the speed sign) → the bucket (5 tokens, 1 per second) → replay (bucket drains, "try again") → payoff (own bucket per caller, $28.80) → where (log-in, sign-up, AI call) → the one line.
- **Look:** a whiteboard drawn live in marker: black ink, red for limits and money, blue for real users, highlighter yellow for tokens; Nunito.
- **Sound:** narration (local Kokoro voice) is the clock; a few exact effects (notification, pop, whoosh, error, chime); no music bed (no source signed in).

## B. Rush hour
- **Device / form:** a real-world rate limiter everyone has seen, the ramp-meter traffic light on a highway on-ramp; a flight across one map-like world.
- **Sees:** cars pile onto a jammed highway (your app); a ramp meter lets one car per green; the highway flows. Each caller gets its own lane meter.
- **Look:** flat transit-map style, road grey and signal colours. **Sound:** light traffic hum, a click per green.

## C. The open tap (bold)
- **Device / form:** the app as a water tank fed by taps (callers); an endless zoom into one tap that turns out to be a token bucket.
- **Sees:** one tap jammed fully open floods the tank and drowns the others; the zoom finds the valve, a bucket that refills drop by drop.
- **Look:** cut-paper layers with hard shadows. **Sound:** water textures, a drip on each refill.
