---
name: drli3d-reel-loops
description: Make a 25-second DrLi3d Instagram Reel in the "Chained Open & Closed Loops" format, made from bright, sunlit, realistic 3D scenes (real Sketchfab models: car, phone, Bambu Lab printer, Dubai skyline) rendered in Blender, with word-by-word captions, thermal and X-ray effects, labels pinned to parts, sound effects but no music, the locked "Ethan" ElevenLabs voice and a 0.8 s DrLi3d watermark loop at the end. The first finished topic is "Why your PLA car mount melts in a UAE summer". Use when the user asks for this PLA video, another 25 s DrLi3d reel, or the chained-loops format.
---

# DrLi3d 25 s reel: Chained Open & Closed Loops (sunlit 3D)

The first video: **"Printed solid. One Dubai afternoon later... it folded."** A PLA phone mount melts on a
Volvo dashboard in a Sharjah car park. An X-ray shows that 20 % and 100 % infill fail the same way. PETG
survives in the shade, and ASA survives in full sun. The video ends with "PLA or ASA… which side are you?".

- Full script, production table and audit: `scripts/pla-car-heat-25s.md`
- Format rules: `frameworks/chained-loops-25s.md`
- How the draft looks: `images/preview_sheet.jpg`

## What never changes
| Item | Value |
|---|---|
| Length | 25.3 s, 24 fps rendered (608 frames), exported at 30 fps |
| Size | 1080×1920 H.264 (Instagram's maximum). Text sits only between 25 % and 78 % of the height |
| Look | Bright midday sun: Nishita sky, sun energy 5.2, AgX Base Contrast, exposure +0.35. Never dark |
| Voice | ElevenLabs **"Ethan – Energetic YouTube Narrator"**, voice_id `uB5dGadiIOtRLnqbQl9M`, model `eleven_v4`, prefix `[excited, fast-paced]`, 1 take. Reference: `voice_reference_v1.mp3` |
| Music | None. Only sound effects from the scene (ambience, creak, thud, sizzle, whir, clicks), made in `compose_pla.py` |
| Faces | Never |
| Ending | 0.8 s semi-transparent DrLi3d watermark over the scene, then the reel loops to frame 1 |
| Credits | Sketchfab CC-BY credits go in the post caption, not in the video |

## Folder
```
drli3d-reel-loops/
  SKILL.md  PROMPT.md  voice_reference_v1.mp3
  code/   pla_scene.py      Blender scene: car park, Volvo interior, melting mounts, workshop, 16 camera shots
          compose_pla.py    text, labels, thermal/X-ray looks, sound effects, voice mix -> mp4
          overlay.py        caption and sticker drawing helpers
          fetch_assets.py   downloads the 6 Sketchfab models (needs a Sketchfab token)
          setup_windows.ps1 / render_windows.ps1 / render.sh
  fonts/  Inter (OFL)
  scripts/ frameworks/ images/
  assets/ (made by fetch_assets.py, not shipped)
```

## Run it on a laptop
1. Install **Python 3.13** and **ffmpeg** (Windows: `winget install Python.Python.3.13 Gyan.FFmpeg`).
2. Get a Sketchfab API token (sketchfab.com → Settings → Password & API), then in PowerShell:
   `$env:SKETCHFAB_TOKEN="..."; .\code\setup_windows.ps1`. This creates `venv`, installs `bpy==5.3.1 pillow numpy`
   and downloads the models. Do not paste the token into a chat.
3. Check the shots first: `..\venv\Scripts\python pla_scene.py --test 2.3,9.5,17.5,23.5` (from `code/`;
   stills go into `code/test/`). Look at them before a long render.
4. Draft (fast, every 2nd frame): `.\code\render_windows.ps1 -Draft` → `code/out/DrLi3d_PLA_car_heat_novoice.mp4`
5. Final: `.\code\render_windows.ps1` (plus quality, 810×1440, upscaled with sharpening). For 1080×1920 native use
   `-Quality hq`. With an NVIDIA/AMD GPU (`DEVICE=GPU` is set by the script) a frame takes a few seconds; on a 4-core
   CPU a frame takes about 60 s, so about 10 hours.
6. Voice: generate the voiceover (section 1 of the script) with Ethan, save it as `voice.mp3`, then
   `$env:VOICE="C:\path\voice.mp3"; ..\venv\Scripts\python compose_pla.py` (from `code/`). Only composing
   re-runs, which takes about 2 minutes. If a line is spoken early or late, edit its start and end times in
   `LINES` in `compose_pla.py`; the captions follow those windows.

Render settings (environment variables): `QUALITY std|plus|hq`, `DEVICE CPU|GPU`, `STEP 2` (draft),
`EXPOSURE` (brighter = higher, default 0.35), `OUTDIR`, `ASSETS`. The render resumes from the first missing
frame, so it is safe to stop and start again.

## How the scene is built (`pla_scene.py`)
- Timeline `T`: fold 1.5, thud 2.05, thermal 3.5, thermometer 5.5, workshop 7.0, X-ray 8.5, same 10.5, twist 12.0,
  spools 13.5, PETG 14.5, ASA drive 16.5, split 18.5, friend 20.0, choice 22.5, loop 24.5.
- `make_mount()` builds a mount from a pad, three ball joints, a cradle and a phone. `droop()` bends it **sideways**
  so the camera can see the sag; if it bends toward the camera, the melt is invisible.
- Cabin cameras must stay under the windscreen and roof line, or they end up outside the car.
- X-ray mounts have no phone, a 0.12 alpha shell and strong infill emission, in front of a navy lightbox panel.
- `--anchors` writes `anchors.json` (where each part is on screen in every frame), so the labels stick to the parts.

## Making a new topic in this format
1. Write the script with the framework (`frameworks/chained-loops-25s.md`). Run the audit: no answer in the first
   3 s, a new question every 3.5–5 s, the twist at 11–13 s, a camera change at least every 3.5 s.
2. Copy `pla_scene.py` and change the objects and `T`/`SHOTS`. Keep the sky, sun, exposure and render settings.
3. In `compose_pla.py` change `LINES` (captions), `KEY` (coloured words), `draw()` (pills, labels, buttons),
   `grade()` (thermal/X-ray windows) and the sound times in `sfx_bed()`.
4. Use a different opening hook every time. Write the hook you used in the changelog below.

## Checklist before posting
- [ ] Bright: no frame looks dark on a phone at half brightness
- [ ] Every part name and number is readable on a phone
- [ ] Nothing important in the bottom 22 % or the top 25 %
- [ ] Captions match the voice
- [ ] Loop: the last frame flows into the first
- [ ] Sketchfab credits in the post caption

## Changelog
- 2026-12-18: Created from the PLA car-heat reel. Hook used: "Printed solid. One Dubai afternoon later... it folded."
- 2026-12-18: Fix: render frame by frame (`frame_set` + still). With bpy as a module, `render(animation=True)` saved frame 1 for every frame. Fix: the thermal sweep crashed before 3.55 s. Always check a contact sheet of the draft before sending.
