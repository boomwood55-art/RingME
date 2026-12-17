# DrLi3d v3: Blueprint robot

**Idea:** v1's robot and story beats, filmed in v2's blueprint workshop style, with calm narration and monospace captions.
It's the A/B test between the two styles: if v3 beats v1, the style made the difference, not the project.
**Length:** 46.3 s. **Output:** 1080x1920 (rendered at 24 fps), -14 LUFS.

## Beats (from `timing.json`, seconds of the voice)

| Beat | Time | Line |
|---|---|---|
| hook | 0-3.7 | How to build a robot that balances on two wheels. |
| build / ESP32 | 3.7-8.9 | Start with the brain: an ESP32. It talks to your phone over Bluetooth. |
| motors | 9.0-12.4 | Bolt 2 gear motors under the base, one per wheel. |
| driver | 12.6-17.4 | Next, a small motor driver, so the ESP32 can control their speed. |
| battery | 17.4-21.4 | Strap on 2 lithium-ion cells for 7.4 volts. |
| wiring | 21.5-24.6 | Wire it up: power, ground, signal. |
| failure | 24.7-27.4 | Let go, and it tips over and crashes. |
| fix | 27.5-34.8 | So add the most important part: an MPU6050 gyro. It measures tilt hundreds of times a second. |
| catch | 34.9-37.8 | Lean it forward, and the wheels roll forward to catch it. |
| payoff | 37.9-42.0 | Now let go. It wobbles, catches itself, and stands. |
| CTA | 42.0-46.3 | Comment robot for the code. Follow DrLi3d. (DRLI3D plate + `Comment "ROBOT"`) |

## Look
- Same animation code as v1 (`scene.py`). `STYLE=blueprint` swaps in the workshop from `env_b.py`
  and the blueprint mat with the robot outline drawing.
- `TIMING=timing.json` re-times every beat and camera cut to this voiceover.
- Captions, ending and sound are the same as v2 (mono captions, ambient pad, whooshes, pops, whir, crash).

## Files

| Path | What |
|---|---|
| `video/DrLi3d_v3.mp4` | final video |
| `script.txt`, `words.json`, `timing.json` | script, word timings, beat timings |
| `audio/voice.mp3` | ElevenLabs voice (Ethan, eleven_v4, `[calm, clear]`). The script was shortened to fit the remaining credits. |
| `code/` | `scene.py`, `env_b.py`, `textures*.py`, `overlay.py`, `compose.py`, `align.py`, `run.sh` |
| `images/` | key frames + preview board |
