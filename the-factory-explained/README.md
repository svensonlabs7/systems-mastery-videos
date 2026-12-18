# The Factory, Explained

A 4-part explainer on how `the-factory` itself works, pitched at someone with no background in
software engineering. Same engine and style as `../` (Conceptual Sketch, Kokoro narration,
rendered from pure code) — see `../README.md` for the engine and render instructions.

| # | Chapter | Video | Length |
|---|---|---|---|
| 1 | The Whole Loop | [001-the-whole-loop.mp4](001-the-whole-loop/001-the-whole-loop.mp4) | 61s |
| 2 | Intake | [002-intake.mp4](002-intake/002-intake.mp4) | 62s |
| 3 | Build | [003-build.mp4](003-build/003-build.mp4) | 67s |
| 4 | QA & Shipping | [004-qa-and-shipping.mp4](004-qa-and-shipping/004-qa-and-shipping.mp4) | 62s |

Each chapter explains one real stage of the pipeline (`factory/intake/`, `factory/build/`,
`factory/qa/` + `.github/workflows/qa-gate.yml`) with no invented details — the HMAC signature
check, the OpenHands sandbox with no GitHub credentials inside it, and the four required checks
are all drawn from the actual code.
