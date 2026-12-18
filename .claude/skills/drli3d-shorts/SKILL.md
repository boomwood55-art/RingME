---
name: drli3d-shorts
description: History and the blueprint (V2) style of DrLi3d shorts. For new videos in the approved V1 kinetic style use the drli3d-kinetic skill instead. Make a DrLi3d vertical short (YouTube Shorts / Reels / TikTok, 1080x1920, 40-80 s) in which a 3D-rendered electronics project (drone, robot, gadget) is built part by part on a workbench, with a fast voiceover, synced captions, sound design and an end call-to-action. Use when the user asks for a new DrLi3d video or short, a "build video", a video "like the reference", or wants to improve or retest one of the DrLi3d styles (v1 kinetic, v2 blueprint drone, v3 blueprint robot).
---

# DrLi3d shorts

> **For new videos in the V1 style the user chose, use `.claude/skills/drli3d-kinetic/`** (it has the clear-label and sharp-quality fixes and the hook bank).
> This file is the record of all three tested styles, and the reference for the V2 blueprint style.

Three styles were built and tested. Each one has its own folder, with its code, script, images, voiceover,
video and a style-guide PDF:

| Version | Folder | Look | Script style |
|---|---|---|---|
| v1 | `drli3d/v1-kinetic-robot/` | teal cutting mat, monitor and laptop, bold kinetic captions, orange stickers | punchy story: hook, build, failure, fix, payoff (reference 1) |
| v2 | `drli3d/v2-blueprint-drone/` | blue blueprint mat, workshop with pegboard, white monospace captions | calm how-to: "How to build X from scratch", step, why (reference 2) |
| v3 | `drli3d/v3-blueprint-robot/` | v2's look with v1's robot | short how-to with v1's story beats |

**Start by reading `drli3d/SCORECARD.md`.** It records which version performed best and what to change next.
Copy the winning version's folder, then change only what the scorecard asks for.

## 1. The formula (shared by every style)

1. **Hook, 0 to 3 s.** One surprising claim with the finished object on screen, filmed wide so the room is visible.
   - v1: "This robot stands on just two wheels… and it never falls. Let's build it."
   - v2: "How to build a drone from scratch."
2. **Build, one part per sentence.** Each part drops in from above with a small bounce and a pop sound,
   on the word that names it. Give one reason per part ("so the ESP32 can control their speed").
3. **Close-up on the detail being explained.** When the voice names a small thing (copper windings, a
   capacitor, a connector), cut to a macro shot with shallow depth of field and push in slowly.
4. **Failure around 55-65 % of the runtime.** It tips over, it flips, or there's a short circuit. Show a red warning label,
   a crash sound and a camera shake, then "⏪ REWIND" or a cut.
5. **The fix:** the one key part (gyro, capacitor, prop direction).
6. **Payoff:** it works. Show it wide again.
7. **Call to action, last 3-8 s:** "Comment ROBOT/DRONE and I'll send you the code / parts list. Follow DrLi3d."
   Show the follow card or the brand plate.

Pacing:

- v1 speaks about 2.6 words/s, 44 s in total.
- v2 speaks about 2.7 words/s, 80 s in total.
- Cut every 3-6 s, always on a sentence boundary. Each cut gets a whoosh.

## 2. Pipeline (all scripted, runs headless in a 4-core cloud container)

```
script.txt ──ElevenLabs TTS──> voice.mp3 + words.json (word timings)
                                   │  (no timings? -> code/align.py, offline pocketsphinx, ~0.14 s accuracy)
timing.json (beat -> seconds) <────┘
scene code (Blender bpy, Cycles CPU) ──render──> frames/*.jpg (540x960)
compose.py: upscale 1080x1920 + sharpen + vignette + captions/labels + synthesized SFX bed + voice
          ──ffmpeg x264 CRF18, AAC 192k, -14 LUFS──> DrLi3d_vN.mp4
```

### Setup (once per container)
```bash
python3 -m venv venv && venv/bin/pip install bpy            # Blender as a Python module (5.x)
apt-get install -y libegl1 libgl1-mesa-dri libegl-mesa0 libxi6 libxkbcommon0 libsm6
pip install pocketsphinx pillow numpy reportlab              # aligner, overlays, PDF
bash drli3d/fetch_assets.sh                                  # Sketchfab models (needs api.sketchfab.com token)
```
- **Sketchfab:** the API token is injected by the environment proxy (`Authorization: Token …`). Download with
  `GET /v3/models/{uid}/download`, then fetch the `glb.url`. Use CC-BY models only, and credit them in the description.
  **Never use weapon or military drone models.** Many "FPV drone" uploads carry warheads, so build the drone procedurally (`scene_b.py`).
- **ElevenLabs (LOCKED, the DrLi3d channel voice; the user approved it on 2026-12-18):** voice **"Ethan – Energetic YouTube Narrator"**,
  voice_id `uB5dGadiIOtRLnqbQl9M`, model `eleven_v4`, default speed, 1 take. Use it for every DrLi3d video.
  Don't swap or redesign it unless the user asks. A full 45–80 s script costs about 600–1,100 credits, so check the balance first.
  The prompt starts with `[excited, fast-paced]` (v1) or `[calm, clear, confident]` (v2, v3).
  It costs about 1 credit per character (a 44 s v1 script was 633 credits). **Check the balance first** with `estimate_only`.
  When the result has `words`, save them as `words.json`. If not, run `align.py`.

### Render budget (4 CPU, no GPU)
- 540x960 Cycles takes about 5-9 s/frame (12-14 samples, OIDN denoise, AgX). A 45 s short at 24 fps is about 2 h.
- Render at 24 fps (v2, v3) or 30 fps (v1). compose.py writes 30 fps output either way.
- **Always render 5 test stills at key beats first** (`--test` / `--atest`), look at them, then render everything.
- Run long renders with `nohup`, one at a time (they share CPU). Queue them with the `queue_*.sh` pattern.

### Gotchas found while building
- In bpy 5.x, `transform_apply(scale=True)` also applies location. Always pass `location=False, rotation=False`.
- A local file named like a stdlib module (`inspect.py`) breaks numpy imports. Keep scratch files out of the code folders.
- Visibility: key `hide_render` with the `vis()` / `apply_vis()` helpers. They collect show/hide events, then key them in time order.
- Copying an imported glTF hierarchy needs `dup_tree()`. `obj.copy()` alone loses the grandchildren.
- When you edit a running `queue_*.sh` with `sed -i`, bash keeps running the old version. Restart it.

## 3. Style presets (exact values live in each version's README and PDF)
- **Captions, v1 (kinetic):** Inter Black 84 px, uppercase, 2-3 words per line, at y≈1330 of 1920.
  Words not yet spoken are 50 % white; the word being spoken gets an orange underline; keywords get a tilted tag
  (orange = part name, green = good result, yellow = danger, red = warning).
  A white channel pill sits at the top, with an orange title sticker and a paper sub-sticker under it.
- **Captions, v2/v3 (mono):** JetBrains Mono Bold 62 px, white with a soft shadow, at y≈1190, up to 4 words / 24 chars.
  No stickers. Small mono labels only ("6 × 3.7 V").
- **Camera:** each shot is one smooth eased move (push-in or arc) with a tiny handheld noise. Hard cuts between shots.
  Lenses: 26-35 mm wide, 40-50 mm macro. The f-stop sets the blur: 3.5-6.5 for macro, 8-11 for wide or top-down.
- **Light:** v1 uses soft key/fill/rim area lights. v2/v3 use window daylight, overhead strips and a soft front fill. View transform AgX.
- **Audio:** voice (compressed, high-pass at 70 Hz), room tone at about -40 dB, and a whoosh on every cut. Pops when parts land,
  motor whir when things spin, a crash thump, spark crackle and a ding on the payoff. v2/v3 add a soft ambient pad at about -30 dB.
  Loudness -14 LUFS, true peak -1.2 dB.

## 4. Make a new video (step by step)
1. Pick the style from `SCORECARD.md` and copy its folder to `drli3d/vN-<name>/`.
2. Write `script.txt` with the formula above. Keep the hook under 4 s and name one part per sentence.
3. Generate the voice, then save `voice.mp3` and `words.json`.
4. Fill in `timing.json`: map each beat (build, esp, motors, crash…) to the start of its word.
5. Change the model or parts in the scene code. Render 5 stills with `--test`, check them, fix, and render the frames.
6. Run `python3 code/compose.py vN` (adjust `CFG` and the label lists at the top) to get the mp4.
7. Run `python3 code/make_pdf.py` to update the style-guide PDF. Commit the folder and push.

## 5. Improving the skill (feedback loop)
- After posting, the user adds numbers to `drli3d/SCORECARD.md`: views at 48 h, average view duration, % viewed,
  likes, comments with the keyword, and follows.
- Change **one** variable per new video (hook line, caption style, voice speed, length, project type, color),
  so the scorecard shows what caused a difference.
- When something wins, write it into this SKILL.md (formula or presets) and add a line to the changelog below.
  Keep the losing variants' folders; they're the record of what was tested.

## Changelog
- 2026-12-18: **The user picked V1 (kinetic robot) and V2 (blueprint drone)** and is posting both. V3 is dropped as a style.
  Both V1 and V2 are approved presets; the next video picks one of them. The Ethan voice is locked as the channel voice.
- 2026-12-17: First version. Three variants made from two reference videos (an "Edge Tech Lab"-style
  kinetic short and a "Blueprint"-style how-to short). Waiting for the user's performance feedback.
- 2026-12-17: Captions must break at sentence ends. Keep punctuation in words.json (re-attach it from the script if the TTS strips it), or chunks run across sentences ("NEVER FALLS LET'S").
- 2026-12-17: Added `pipeline.sh` (resumable after a container restart: renders from the first missing frame) + `finalize.sh` flow: compose, then copy the video, 8 stills and code into the version folder, then rebuild the PDF.
- 2026-12-18: All three videos rendered and filed (v1 47 s, v3 46 s, v2 80.6 s; all about -14.5 LUFS). Cycles CPU at 540x960 runs about 7 s per frame, so the three took about 9 h in total. The container restarted twice; pipeline.sh resumed each time without losing frames.
