# Prompt to paste into a new Claude Code session on your laptop

Open Claude Code in the folder where you unzipped `drli3d-reel-loops` (put it at
`.claude/skills/drli3d-reel-loops` inside your project so it loads as a skill), then paste:

---

Use the drli3d-reel-loops skill. Make the DrLi3d 25-second Instagram Reel "Why your PLA car mount melts in a UAE
summer" on this laptop.

1. Check that Python 3.13 and ffmpeg are installed (install them if not). Run `code/setup_windows.ps1`: it makes
   the venv with bpy 5.3.1, pillow and numpy and downloads the Sketchfab models. My Sketchfab token is already set
   in the SKETCHFAB_TOKEN environment variable; never print it or write it into a file.
2. Render 4 test stills (2.3, 9.5, 17.5, 23.5 s) and show them to me. Check they are bright, sharp and sunlit and
   that the mount clearly melts.
3. Use my GPU if I have one (DEVICE=GPU). Render a draft with `render_windows.ps1 -Draft` and show me the video.
4. When I say OK, render the final at plus quality (or hq if the GPU is fast), resuming if it stops.
5. Voice: ElevenLabs "Ethan – Energetic YouTube Narrator" (voice_id uB5dGadiIOtRLnqbQl9M, model eleven_v4,
   prefix [excited, fast-paced], 1 take), reading section 1 of `scripts/pla-car-heat-25s.md`. Save it as voice.mp3
   and compose with VOICE set. Line up the caption times in `LINES` with the voice.
6. Give me the final mp4 and the post caption from section 4 of the script, with the Sketchfab credits filled in:
   Volvo S90 Recharge by lazercar, iPhone 13 Pro Max by DatSketch, Dubai UAE by jack.simmons,
   Bambu Lab A1 Mini by neilvfx, Low Poly cars by scailman (all CC BY 4.0).

Keep it bright, no music, no faces, all text inside the 25–78 % safe zone, and a different hook next time.
