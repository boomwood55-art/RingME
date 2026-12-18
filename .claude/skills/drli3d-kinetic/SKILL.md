---
name: drli3d-kinetic
description: Make the next DrLi3d short in the approved "V1 kinetic" style. A 3D electronics build (robot, gadget, drone…) is put together part by part on a teal cutting mat in front of a monitor showing the DrLi3d logo, with bold orange kinetic captions, sticker labels, labels pinned to each part, the locked "Ethan" ElevenLabs voice, a sound-design bed, and a new hook every time. Use when the user asks for a new DrLi3d video, reel or short, "another one like version 1", or wants to improve this style.
---

# DrLi3d kinetic shorts (the V1 style)

This is the style the user picked: V1, the self-balancing robot. Watch the opening in
`images/opening_sequence.jpg` and the full video's key moments in `images/stills/`. Every new
video copies this look, voice and pacing exactly, but **gets a new hook** (see `HOOKS.md`) and a new
project. Improve one thing per video and log it in the changelog at the bottom.

What the user said about V1:
- **Loved:** the opening, the voice and its speed, the graphics (stickers, captions, colours), the background sound.
- **Didn't like:** parts and their printed names looked blurry, e.g. "ESP32-WROOM" was unreadable.
  This is fixed by the sharp-quality settings in section 4, the big part names in section 5 and the pinned callouts.
  See `images/quality/clear_part_names.jpg`.

## 1. What never changes

| Thing | Value |
|---|---|
| Voice | ElevenLabs **"Ethan – Energetic YouTube Narrator"**, voice_id `uB5dGadiIOtRLnqbQl9M`, model `eleven_v4`, 1 take, prompt prefix `[excited, fast-paced]`. **Locked; the user approved it.** Reference: `audio/voice_reference_v1.mp3` |
| Speed | about 2.6 words/s, no pauses beyond the "..." in the hook. 40–47 s total |
| Format | vertical 1080×1920 (Instagram max). For YouTube Shorts also export 4K 2160×3840 |
| Set | teal self-healing cutting mat (`images/textures/mat.png`), white desk, monitor with the DrLi3d logo (`monitor.png`), laptop with code (`laptop.png`), desk lamp, soldering iron. Soft key/fill/rim light, AgX "Medium High Contrast" |
| Captions | Inter Black, uppercase, 2–3 words per chunk, never across a sentence end, at y≈1330. Words not yet spoken are dim, the word being spoken gets an orange underline, keywords become a coloured tag (orange = part, green = good/works, yellow = danger, red = warning) |
| Top of screen | white channel pill "D DrLi3d" + orange title sticker (slightly tilted) + optional cream sub-sticker |
| Sound | voice (compressed, high-pass at 70 Hz), room tone at about −40 dB, a whoosh on every cut, a pop when a part lands, motor whir, a crash thump, a rewind sound, a ding on the payoff. −14 LUFS |
| Ending | follow card "DrLi3d · FOLLOW → FOLLOWING ✓" + yellow "BUILD YOURS WITH DRLI3D · LINK IN PROFILE" |

## 2. The story formula (V1 timings for a ~44 s voice)

| Time | Beat | V1 example | On screen |
|---|---|---|---|
| 0.0–4.0 s | **HOOK**: finished object, wide, slow push-in. Voice starts at frame 1 | "This robot stands on just two wheels... and it never falls. Let's build it." | pill + sticker with a size/price/time fact ("SMALLER THAN A MUG"), captions with the promise word in green ("STANDS", "FALLS") |
| 4.1 s | **Explode**: on "build it" everything flies apart, a whoosh, the bare base drops | | |
| 6–22 s | **Build**: one part per sentence. The part drops in with a bounce and a pop on the word that names it, plus one short "why" | "This is an ESP32. It's the brain…", "Add two tiny motors…", "…so the ESP32 can control their speed." | sticker with the part name + a sub-sticker for its role; **a callout pinned to the part** (section 5); the part name printed big on the part; optional mini graph panel (PWM) |
| 22–25 s | **Wire it up**: wires grow in, with zip sounds | "Power, ground, signal." | POWER / GROUND / SIGNAL tags pop one by one |
| 25–29 s | **Failure** (≈60 % of the runtime) | "But when we let go... it tips over, and crashes." | red "TIPS OVER ⚠", crash + shake, then "⏪ REWIND" |
| 30–40 s | **The fix**: one hero part, and why it works | "An MPU6050 gyro sensor. It feels every tilt…" | callout + sticker + gyro graph, a red "LEANING FORWARD ⚠", then a green "WHEELS CATCH IT ✓" |
| 40–44 s | **Payoff** | "We let go... it wobbles, catches itself, and stands." | green "STAYS UPRIGHT ✓", ding |
| 44–47 s | **CTA / outro** | (no voice, or "Comment ROBOT for the code") | follow card, camera pulls back to the wide shot |

Look at the opening frames in `images/opening/` before writing the hook scene.
- The object is small in frame, the monitor logo is big behind it, and the camera eases in.
- It wobbles a little on its own, so it looks alive.
- The sticker stays up for the whole hook.

## 3. Pipeline

```
HOOKS.md (pick an unused hook) → script.txt
   └─ ElevenLabs (Ethan) → voice.mp3 + words (timings) → words.json   [no timings? code/align.py]
spec.json  (beats T, labels, callouts, keyword colours, big tags; copy template/spec.json)
code/scene.py  (Blender bpy + Cycles; parts, animation, camera SHOTS keyed to T)
   ├─ --test 2.0,7.5,16.5  → check stills first!
   ├─ --anchors            → anchors.json (where each part is on screen, every frame)
   └─ --render 1-N         → frames/f_####.jpg
code/compose.py spec.json → captions + stickers + callouts + SFX + voice → out/DrLi3d_<name>[_4K].mp4
```
`code/make_video.sh videos/<name>` runs the anchors, render and compose steps. It is resumable: if the
container restarts, run it again and it continues from the first missing frame.

### Setup (once per machine)
```bash
python3 -m venv venv && venv/bin/pip install bpy                 # Blender 5.x as a Python module
apt-get install -y fonts-inter fonts-jetbrains-mono ffmpeg       # fonts used by the overlay (paths in code/overlay.py)
pip install pillow numpy pocketsphinx
ASSETS=assets bash code/fetch_assets.sh assets                   # Sketchfab: laptop, lamp, soldering iron (CC-BY, credit them)
python3 code/textures.py                                         # writes code/tex/*.png
```
- Sketchfab needs an API token for `api.sketchfab.com` (sent as the header `Authorization: Token …`).
  **Never use weapon or military models.**
- ElevenLabs costs about 1 credit per character, so a 44 s script is about 650 credits. **Check the balance first** and tell the user if it is low.

## 4. Quality (the fix for "blurry"): use `QUALITY=plus` or `hq`, never `std`

| QUALITY | render size | samples | depth of field | sec/frame (4 CPU) | 45 s @24 fps | use for |
|---|---|---|---|---|---|---|
| std | 540×960 → upscaled | 14 | V1 (shallow, blurry parts) | ~7 | ~2 h | quick drafts only |
| **plus** (default) | 810×1440 | 20 + motion blur | f-stop ×2 (whole object sharp) | ~30 | ~9 h | **normal videos** |
| hq | 1080×1920 native | 32 + motion blur | f-stop ×2 | ~70 | ~21 h | hero videos, or any machine with a GPU (much faster) |

- `OUT_SCALE=2` writes a 4K 2160×3840 file for YouTube. Instagram tops out at 1080×1920, so post the 1080p file there; `OUT_SCALE=1` is the default.
- `DOF_MULT` (default 2 for plus/hq) sets how much stays in focus. Keep it at 2 or more, so the part being explained is never soft.
- Render at 24 fps. compose.py writes 30 fps output.
- Always render 3–5 test stills at key beats first, look at them, then start the full render.

## 5. Part names must be clear (user requirement)
1. **Printed on the part**: `code/textures.py` makes each part's label at high resolution, with the name filling
   the free face (`fit()` + `ctext()`). The texture's aspect ratio must match the face, and the name must not sit under a chip.
   Shiny metal washes out text, so label materials use metallic ≤ 0.3 and roughness 0.5.
   For a new part, copy the `driver.png` block: dark coloured board, white Inter Black name, pads along the edges.
2. **Callout pinned to the part**: in `spec.json`, `"callouts": [[t0, t1, "<part key>", "TEXT", "orange"], …]`.
   The part keys come from `parts = {...}` in the `--anchors` block of scene.py; add your new parts there.
   A white dot sits on the part, a line runs to an orange tag, and the label follows the part as the camera moves.
   See `images/quality/part_callouts.jpg`.
3. **Sticker at the top** with the full name ("TB6612 MOTOR DRIVER") and a sub-sticker with its role.
4. A part name is never smaller than 44 px on the 1080×1920 canvas, and never sits on a busy background without a tag.

## 6. Make the next video (checklist)
1. **Hook:** open `HOOKS.md`. Pick a hook *type* not used in the last 3 videos, write a new line for the project,
   and add it to the "Used hooks" table. Write a matching top sticker (size, price or time fact).
2. **Script** (`videos/<name>/script.txt`): follow the formula in section 2. 95–115 words, one part per sentence,
   one failure, one fix, one payoff. Hook under 4 s.
3. **Voice:** generate it with Ethan (section 1), then save `voice.mp3`. Save the word timings as `words.json`
   (`[{"w": "This", "s": 0.0, "e": 0.18}, …]`, keeping the punctuation). If the TTS gives no timings, run `code/align.py`.
4. **spec.json** (copy `template/spec.json`):
   - `T` is the beat → second where each beat's key word starts (build, esp, motors, …, end); the names must match those used in scene.py.
   - `end` is the voice length + 2.7 s. `fps` is 24.
   - `labels` are the top stickers `[t0, t1, title, sub|null, colour]`, and `keywords` maps caption words to colours.
   - `big_tags` are big centre tags ("3.7 V"), `graphs` are `[["pwm"|"gyro", t0, t1]]`, `callouts` are as in section 5, and `follow_t` is when the follow card appears.
   - `cuts` and `sfx` can be left out for the robot (they're derived from `T`). For a new project, list them yourself.
5. **Scene** (`code/scene.py`): for a new project, replace the robot section (from the `# ---- the robot` comment to the
   animation), keeping the helpers `box`, `cyl`, `wire`, `mat`, `vis`, `kf`, `drop_in`, `explode_out`.
   Keep the set, lights and camera SHOTS pattern (one eased move per shot, a hard cut on a sentence boundary;
   wide 30–36 mm for the hook and outro, 40–50 mm for close-ups).
   Every new part gets a clear label texture (section 5).
6. **Test:** `QUALITY=plus TIMING=videos/<name>/spec.json TESTDIR=test venv/bin/python -I code/scene.py --test 2.0,<part1>,<fix>`.
   Check that the parts are sharp and the names are readable, then preview the overlay with
   `python3 code/compose.py videos/<name>/spec.json --preview 2.0,10.0`.
7. **Render and compose:** `QUALITY=plus OUT_SCALE=1 bash code/make_video.sh videos/<name>`.
   If you need the 4K file too, run the compose step again with `OUT_SCALE=2`.
8. **Check the result:** look at 8 frames spread over the video, and check the loudness is about −14 LUFS.
   Then send the video to the user and add a changelog line.

## 7. Files in this skill
- `code/`:
  - `scene.py`: Blender scene, animation and camera. Flags `--test`, `--anchors`, `--render`. Env vars `QUALITY`, `DOF_MULT`, `FPS`, `TIMING`, `OUTDIR`, `ASSETS`.
  - `textures.py`: mat, monitor, laptop screen and part labels.
  - `overlay.py`: caption, sticker and pill drawing.
  - `compose.py`: captions, labels, callouts, SFX, mix and encode. Modes: `spec.json`, `--preview`, `--audio`.
  - `align.py`: offline word timings.
  - `make_video.sh`, `fetch_assets.sh`.
- `template/`: V1's `spec.json`, `script.txt` and `words.json`. These are the reference for the format.
- `audio/voice_reference_v1.mp3`: the voice and speed to match.
- `images/`:
  - `opening_sequence.jpg`, `opening/`: the hook frame by frame.
  - `stills/`: 10 key moments of V1.
  - `textures/`: the set and part textures.
  - `quality/`: before and after shots, and the callout example.
  - `reference_video_contact_sheet.jpg`: the reference short the style came from.
- `HOOKS.md`: the hook bank and the used-hooks log.
- `frameworks/chained-loops-25s.md`: the user's 25 s Chained Open & Closed Loops reel framework (rules, beats, required output and audit).

## 8. Gotchas
- bpy 5.x: `transform_apply(scale=True)` also moves objects; pass `location=False, rotation=False`.
- Copying an imported glTF needs a recursive duplicate; `obj.copy()` drops the grandchildren.
- Show and hide parts only through `vis()`/`apply_vis()`, which key `hide_render` in time order.
- Never name a scratch file after a stdlib module (`inspect.py` broke numpy).
- Captions break at the punctuation in `words.json`. If the TTS drops punctuation, re-attach it from the script.
- Parts that touch hide each other's labels. Leave about 1 mm of gap; the MPU had to sit above the ESP32's top edge.
- Long renders: run them with nohup, one at a time. The container can restart, so make_video.sh resumes.

## Changelog
- 2026-12-18: Skill created from V1. The user approved the V1 style, Ethan's voice and the opening.
  Fixed blurry parts and unreadable names:
  - Added the plus/hq quality tiers and DOF ×2.
  - Big part-name textures at high resolution, with a less reflective ESP32 shield.
  - Moved the MPU chip so it no longer covers the name, and raised the board above the ESP32.
  - Added callouts pinned to the parts (`--anchors`), `spec.json`-driven overlays, 4K output (`OUT_SCALE=2`) and the hook bank.
