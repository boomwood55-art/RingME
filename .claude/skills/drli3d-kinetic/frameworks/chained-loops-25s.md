# Chained Open & Closed Loops: 25-second reel framework (given by the user, 2026-12-18)

The user pasted this prompt and asked for scripts in this format. An example is
`drli3d/scripts/pla-car-heat-25s.md`. Use it for **25 s "explainer" reels** (the reel-engine style). Use SKILL.md section 2
(the 44 s build story) for build videos.

Fixed rules:
- **Voice:** English, fast and punchy, ~165 WPM, about 70 words for 25.3 s. No documentary tone.
- **Sound:** no music ever. Voice + crisp diegetic SFX only.
- **People:** no human faces. Faceless bodies seen from behind, over-the-shoulder shots and hands are fine.
- **Locations:** real, well-lit UAE settings only (Dubai/Sharjah car parks, Sheikh Zayed Road, Al Qudra or Mleiha dunes, a sunlit workshop with a skyline view, beaches). Never a black void.
- **Camera:** change angle every 3.5 s or less (macro, X-ray or thermal cutaway, over-the-shoulder, high 45°).
- **Safe zone:** captions, pills and buttons only between 25 % and 78 % of the height from the top. No white paragraph cards and no CC-BY credits in the frame.
- **Ending:** no dark outro. A 0.8 s semi-transparent watermark sting over the live scene, looping into 0:00.

Beats (each closes the previous question ✓ and opens a new one ?):
| # | Time | Job |
|---|---|---|
| 1 | 0:00–0:03.5 | Start mid-failure, with a visceral audio/visual trigger by 0:02. Open ?1. Don't spoil the answer |
| 2 | 0:03.5–0:08.5 | Part answer (✓1), then "and most beginners think…" opens ?2 |
| 3 | 0:08.5–0:14.5 | Visual cause and effect (✓2). **Twist at 0:11–0:13** (false closure, X-ray or thermal) opens ?3 |
| 4 | 0:14.5–0:20.0 | The exact fix in 3 fast cuts, comparison badges and a proof moment "ROCK-SOLID ✓". Opens ?4 |
| 5 | 0:20.0–0:24.5 | A "YOUR FRIEND" arrow tag + "Tag your friend who…" and two opposing UI buttons. Opens ?5 |
| 6 | 0:24.5–0:25.3 | Watermark sting over live motion, with audio that loops into the first word |

Output, every time:
1. The VO script by beat, with tone cues.
2. A second-by-second table: `Time | VO & captions | Loop chain | 3D lit UAE visual & camera (no faces) | Safe-zone HUD & SFX`.
3. A pre-render audit: (a) no spoiler in the first 3 s; (b) a new ? every 3.5–5 s; (c) the twist at 0:11–0:13; (d) a camera change every ≤ 3.5 s.

How this conflicts with the V1 defaults (apply the framework's rules when using it):
- **Top stickers and pill:** V1 puts them at y≈175 px (9 %). Move them to 25–30 % (y≈500–580).
- **Bottom tag:** V1's "BUILD YOURS…" tag at 88 % is not allowed. Drop it.
- **Follow card:** the end follow card is replaced by the 0.8 s watermark loop.
- **Set:** the teal-mat desk becomes a sunlit UAE workshop with a skyline window. That also fixes V1's "too dark" feedback.
