# DrLi3d v2: Blueprint FPV drone how-to

**Reference:** video 2 ("Blueprint" style: 5-inch FPV drone built on a blue blueprint mat in a real-looking
workshop, calm narration, white monospace captions, macro close-ups such as the motor cutaway).
**Project:** a 5-inch FPV drone: carbon X frame, 4 brushless motors, 4-in-1 ESC, 1000 µF capacitor, flight controller,
3-blade props, 6S LiPo, XT60, receiver, transmitter.
**Length:** 80.6 s. **Output:** 1080x1920 (rendered at 24 fps, written at 30 fps), H.264 CRF 18, -14 LUFS.

## Shot list (times = voice)

| # | Time | Line | Shot |
|---|---|---|---|
| 1 | 0-2.35 | How to build a drone from scratch. | wide workshop (pegboard, scope, shelves, laptop), empty blueprint mat, push-in |
| 2 | 2.35-6.0 | Start with the frame… | high 3/4; carbon frame drops onto the mat |
| 3 | 6.0-12.2 | Keep bare wires… short circuit. | macro on a carbon arm; bare red wire touches it, then a spark |
| 4 | 12.2-15.85 | Bolt 4 brushless motors… | 3/4 top; motors drop onto the mounts one by one |
| 5 | 15.85-19.95 | Keep the screws short… | macro of the cutaway brushless motor (Sketchfab); a long screw slides in and sparks on the copper windings |
| 6 | 19.95-27.6 | Next is the 4-in-1 ESC… | ESC drops in; 12 motor wires and the battery leads grow in |
| 7 | 27.6-33.7 | Solder a 1000 µF capacitor… | macro; the capacitor drops onto the power pads |
| 8 | 33.7-40.6 | Stack the flight controller… | flight controller drops on soft-mounts; three gyro rings rotate around the drone |
| 9 | 40.6-45.6 | …which way is forward, or it flips. | top-down; white forward arrow; the drone flips over |
| 10 | 45.6-48.7 | Put the propellers on last… | props drop on one by one |
| 11 | 48.7-57.3 | Match 2 clockwise and 2 counter-clockwise… | top-down; CW/CCW arrow rings; props spin in opposite directions |
| 12 | 57.3-62.8 | Strap on the battery… 22.2 V. | low hero; top plate + 6S battery drop on; "6 × 3.7 V" label |
| 13 | 62.8-66.2 | Check for shorts with a multimeter… | macro on the XT60; red/black probes touch it; beep |
| 14 | 66.2-72.8 | Add a radio receiver, handheld transmitter… | wide; the transmitter slides onto the mat |
| 15 | 72.8-80.6 | Comment "drone"… Follow DrLi3d | big pull-back to the whole workshop; DRLI3D brand plate + `Comment "DRONE"` |

## Look

| Item | Value |
|---|---|
| Set | oak workbench, blue blueprint mat (5 mm grid, white outline drawing of the drone with 4 prop circles), pegboard with screwdrivers, pliers and wire spools, bench PSU + oscilloscope, metal shelving with boxes (Sketchfab), laptop showing DRLI3D, cardboard crates |
| Light | daylight area light from the window (cool), two overhead strip lights, soft front fill; AgX Base Contrast |
| Camera | 15 shots; eased push/arc moves with a small handheld drift; 26-35 mm wide, 40-50 mm macro, f/3.5-11 |
| Render | Cycles CPU, 540x960, 12 samples, adaptive 0.04, OIDN; upscaled to 1080x1920 |

## Captions and sound
- Captions: JetBrains Mono Bold 62 px, white, soft shadow, up to 4 words / 24 chars, centered at y≈1190. Small mono labels only.
- Ending: teal "D" logo + DRLI3D, then `Comment "DRONE"`.
- Sound:
  - Voice (calm, clear), room tone, a soft A-minor ambient pad at about -30 dB (like reference 2's constant bed).
  - Whoosh on cuts; pops when parts land; spark crackles; screw grind; flip whoosh; prop whir; multimeter beep.

## Files

| Path | What |
|---|---|
| `video/DrLi3d_v2.mp4` | final video |
| `script.txt`, `words.json` | script + word timings (offline forced alignment with `align.py`; ElevenLabs gave none for this take) |
| `audio/voice.mp3` | ElevenLabs voice (Ethan, eleven_v4, `[calm, clear, confident]`) |
| `code/` | `scene.py` (shared helpers + env switch), `scene_b.py` (drone model), `anim_b.py` (timeline + camera), `env_b.py` (workshop), `textures*.py`, `overlay.py`, `compose.py`, `align.py`, `run.sh` |
| `images/` | key frames + preview board |
