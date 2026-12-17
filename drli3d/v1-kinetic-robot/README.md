# DrLi3d v1: Kinetic robot short

**Reference:** video 1 ("Edge Tech Lab" style: tiny ESP32 drone built on a teal mat, bold kinetic captions).
**Project:** a self-balancing robot (ESP32, 2 × N20 gear motors, TB6612 driver, 2 × Li-ion cells, MPU6050 gyro).
**Length:** 47 s (voice 44.1 s + 2.7 s follow card). **Output:** 1080x1920, 30 fps, H.264 CRF 18, AAC 192k, -14 LUFS.

## Story beats (seconds come from the voice's word timings)

| Beat | Time | What happens on screen |
|---|---|---|
| Hook | 0-4.0 | Finished robot balancing with small wobbles, wide desk shot (monitor with DrLi3d logo, laptop, lamp), slow push-in |
| Let's build it | 4.1 | All parts fly apart, bare chassis drops to the mat |
| ESP32 / brain / Bluetooth | 6.2-10.8 | ESP32 drops onto the perfboard; blue Bluetooth rings pulse; macro push-in |
| Motors | 11.8-13.8 | Motors pop in, wheels slide in from both sides, chassis rises onto the wheels |
| Motor driver / speed | 15.4-18.9 | TB6612 drops in, wheels spin up, PWM graph panel |
| Batteries | 19.0-22.2 | Battery pack slides in from behind (camera shows the back), big yellow "3.7 V" sticker |
| Wire it up | 22.3-25.0 | Wires grow in (red, black, yellow); POWER / GROUND / SIGNAL stickers appear on each word |
| Failure | 25.4-28.9 | Let go, it tips forward and crashes (camera shake, crash sound, "TIPS OVER ⚠") |
| Rewind + fix | 28.9-33.6 | "⏪ REWIND", robot springs back up; MPU6050 drops on top |
| Feels every tilt | 33.7-36.8 | Small balanced rocking + live gyro graph |
| Catch | 36.8-40.0 | Leans forward, wheels drive forward and catch it ("WHEELS CATCH IT ✓") |
| Payoff | 40.0-44.3 | Wide hero: let go, damped wobble, stands ("STAYS UPRIGHT ✓") |
| CTA | 44.3-47.0 | Camera pulls back high; follow card FOLLOW → FOLLOWING ✓; yellow "BUILD YOURS WITH DRLI3D · LINK IN PROFILE" strip |

## Look

| Item | Value |
|---|---|
| Set | light maple desk, teal self-healing cutting mat (grid + 45° lines, "ESD SAFE WORK AREA · DRLI3D LAB"), black monitor with DrLi3d wallpaper, Sketchfab laptop with code on screen, desk lamp, soldering iron, solder spool, resistors, USB cable |
| Light | warm key area light (front-left), cool fill (right), warm rim (back), top light; world 0.25 grey-blue |
| Camera | 13 shots; each is one eased move with a tiny handheld noise; 32-50 mm; f/4-5.6 DOF focused on the robot |
| Render | Cycles CPU, 540x960, 14 samples, adaptive 0.03, OIDN denoise, AgX Medium High Contrast; upscaled 2x, unsharp mask, soft vignette |

## Captions and graphics (overlay.py + compose.py)
- Inter Black 84 px uppercase, 2-3 words per line, centered at y≈1330.
- Words not yet spoken are 50 % white; the spoken word gets an orange underline.
- Keyword tags (tilted ±2.5°): orange = part, green = good, yellow = danger, red = warning.
- Top: white "DrLi3d" pill, then an orange title sticker (part name) with an optional paper sub-sticker.
- Extra: PWM and gyro graph panels; the follow card at the end.

## Sound (compose.py → synth_audio)
- Voice: compressed 3:1, high-pass at 70 Hz.
- Room tone: about -40 dB.
- Whoosh on every cut; pop on each part landing; zip when wires grow.
- Motor whir while the wheels spin; crash thump; rewind sweep; ding when it stands.
- Loudness normalized to -14 LUFS.

## Files

| Path | What |
|---|---|
| `video/DrLi3d_v1.mp4` | final video |
| `script.txt`, `words.json` | voiceover text + exact word timings (from ElevenLabs) |
| `audio/voice.mp3` | ElevenLabs voice (Ethan – Energetic YouTube Narrator, eleven_v4, `[excited, fast-paced]`) |
| `code/` | `scene.py` (Blender scene + animation), `textures.py`, `overlay.py`, `compose.py`, `align.py`, `run.sh` |
| `images/` | key frames from the video + preview board |

## Re-run

```
bash code/run.sh        # textures -> 5 test stills -> full render -> compose
```
