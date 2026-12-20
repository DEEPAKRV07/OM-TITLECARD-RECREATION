# DEEPAK · V3

Start with [the 1920 × 816 film](output/final/title_card_universal_1080p.mp4). Use [the 3840 × 1632 master](output/final/title_card_4k_master.mp4) for editing or projection. Both have a 40∶17 picture, 60 frames per second, Rec. 709 SDR colour, H.264 High and stereo AAC. A 16∶9 screen will normally show black bars above and below the picture.

## Review the take

Time | What to watch
---|---
0–6.60 s | Six individual crimson ASURAN letters on black
6.60–10.70 s | The camera clears the foreground rock. The glasses adjustment and the seated blazer frame the entrance.
10.70–15.80 s | A tilted head and hand behind the neck, followed by the sideways blazer and the jacket grip
15.80–18.50 s | The relaxed front view and the sunglasses figure with the weapon resting on the shoulder. Check the new portrait at 18 s.
18.50–22.13 s | The camera clears the foreground and rises towards the full-body hero on the two ledges.
22.13–26.43 s | Silver changes to crimson. ASURAN appears over DEEPAK.
26.43–28.46 s | அசுரன் appears over தீபக். Six figures return around the towering hero.
28.46–29.78 s | The picture and score fade out.

[Portrait comparison](analysis/portraits.jpg) shows the supplied artwork above crops from the master. [Seven models](analysis/cast.jpg) shows the geometry in studio light. [Shoulder detail](analysis/shoulder_detail.jpg) shows the new pose in the actual film. [V2 and V3](analysis/v2_v3.jpg) and [reference and V3](output/preview/side_by_side_qa.png) show matched times. The reference video supplied timing, composition cues and the score. Its pictures appear only on review sheets.

## Run on Windows

Open the folder containing this guide. Back up your edits first. Double-click one file and keep the command window open until it says Done.

Launcher | Action
---|---
[run_preview.bat](run_preview.bat) | Rebuilds from the settings and produces stills and [a 720p preview with sound](output/preview/preview_720p.mp4).
[run_final.bat](run_final.bat) | Rebuilds the Blender scene. Renders the 4K and 1920-wide films from the same 4K frame stream. Runs timing, decoding and picture checks.
[export_glb.bat](export_glb.bat) | Rebuilds and exports a portable GLB. Imports it again in Blender to check geometry, animation and camera.

The launchers overwrite their corresponding V3 outputs. The last native master before a rebuild is copied to cache/before_rebuild.blend. Keep personal edits in a separately named file. The original V2 project remains in its own folder.

PowerShell commands from this folder are equivalent.

```powershell
python scripts/cli.py preview
python scripts/cli.py render
python scripts/cli.py export-glb
```

Use `python scripts/cli.py prep` to rebuild the editable scene only. Use `python scripts/cli.py all` for the complete process. After manual changes to the master, use `python scripts/cli.py preview --use-blend` or `python scripts/cli.py render --use-blend` to keep the saved geometry. The same switch works for export-glb.

## Make changes without coding

Open [config.json](config.json) in a UTF-8 text editor and save a copy. Change one value, save, then run the preview. Keep double quotes around names and paths. Use forward slashes in paths.

- **Titles.** In `project`, edit `title_primary`, `subtitle_top`, `title_secondary` and `subtitle_secondary`. The English subtitle also supplies the six opening letters. Set `enable_tamil` to false for an English-only finish. Set `keep_english_subtitle_on_tamil_swap` to true to leave ASURAN above தீபக். The automatic fonts are Graduate and Noto Tamil. Their licenses are bundled. HarfBuzz checks the glyphs and Pillow RAQM shapes the text before contour extrusion. Review longer words in [the transparent title stills](output/final/stills).
- **Portraits.** The pose keys are `shade`, `hand`, `calm`, `shoulder`, `suit`, `seat` and `tower`. Under `lighting.portrait_exposure`, 1.00 is neutral. Try changes of 0.03. `assets.face_lift` controls shadow lift, `assets.face_smooth_strength` controls fine skin filtering, and `assets.relief` controls the response of fine detail to moving light.
- **Position.** Each row in `assets.cast` and `assets.finale_flank_slots` contains the pose key, X, Y, top height, overall height and light multiplier. X moves across the valley, Y moves along it. Move the top by the same amount as the height to keep the feet in place. `sculpture.yaws` sets each standing direction in degrees. The shoulder figure has a separate lower-body turn. `camera.billboard` defaults to false. Enabling it adds up to 3.5 degrees of damped yaw to the supporting sculptures.
- **Hero.** `assets.finale_hero` chooses the figure and `finale_hero_scale` sets the size. For example, swap the key `tower` with `suit` in the hero, cast and ridge lists so each stays unique. The raised rock fits the profile pose specifically. Check both feet again if changing the hero, height or position.
- **Photo changes.** To replace the facial material with another treatment of the same photograph, keep the exact framing, dimensions and features. Place a copy in assets/raw and set `assets.portrait_overrides` to a mapping such as `{"shoulder":"assets/raw/alternate.png"}`. Restore `{}` to use the originals. A different pose or camera view requires new landmark and mesh fitting. The reference images used here are identified in [the asset list](assets/assets_manifest.json).
- **Light and weather.** Adjust `lighting.exposure_ev`, `face_key_intensity`, `rim_intensity`, `fog_density`, `crimson_sky_intensity` and `lightning_strength`. The `fx` values control embers, grain, vignette and bloom. Start with small changes.
- **Music.** `audio.path` set to `auto` uses the supplied score WAV. Replace it with a project-relative path to a WAV or MP3. Change `start_offset` and `fade_out` in seconds. The entries in `audio.beats` locate the opening, storm, title, script change and fade. Check the timing after a music change.
- **Camera.** Each `camera.rail` row gives seconds, X, Y, Z, heading, pitch, bank and focus distance. Keep times in increasing order. The single lens is 36 mm. The selected angles preserve the most detail from the supplied images.

## Edit in Blender

Open [the packed master](blender_project/title_card_master.blend) in Blender 5.2. Numpad 0 switches to the camera and Space starts playback. Frame 1 is time zero. Check 1081 for the new portrait, 1156 for the ridge, 1417 for English and 1651 for Tamil. To inspect the seven figures alone, open [the separate cast file](blender_project/cast/deepak_cast.blend).

Collection | Contents
---|---
01_Environment | Displaced ground, basalt and sculpted ledges. Recheck contact after moving a figure.
02_Characters_Act2 | Each figure is a single closed mesh. G moves it, R then Z turns it and S changes its size. A second instance on the ridge shares the mesh.
03_Hero_Finale | The profile hero. Both stone ledges are fitted to its sandals.
04_Title_3D | Extruded title contours and keyed opening letters. Use the configuration to change the words.
05_Lights | Area lights for native renders. Select a light and edit its power in Light Properties.
06_VFX | Native mist, lightning curves and particle strokes.
07_Cameras | One animated camera. The Graph Editor shows the smooth Bézier motion.

F12 renders a native EEVEE proof. The MP4 renderer reads Blender's geometry, transforms, camera and focus and uses a custom GPU pass for lighting, shadows, skin response, mist, lightning, particles, depth of field and colour. Use the configuration for these effects. Native light edits apply to EEVEE. Newly added arbitrary objects need a renderer material and role to enter the movie pass. Keep the full project folder for rerendering.

## Open the portable scene

Import [title_card_scene.glb](output/final/title_card_scene.glb) in Blender through File → Import → glTF 2.0. In Three.js use GLTFLoader, start the animation with AnimationMixer and select the imported camera. A browser glTF viewer also works. Check how it handles local files before opening personal portraits there. The GLB contains geometry, reduced embedded textures, a camera and baked animation. The music and the movie's atmospheric effects, highlights, grading and focus treatment are specific to the MP4s.

## Troubleshooting

Symptom | What to do
---|---
Blender missing | Install Blender 5.2 or set the BLENDER environment variable to the full blender.exe path.
FFmpeg or FFprobe missing | Put the folder containing both executables on PATH. Reopen PowerShell.
Missing Python dependencies | Use 64-bit Python 3.11. The launcher installs missing wheels under the project cache. Recreating that cache requires internet access.
No OpenGL context | Use the local desktop and current GPU driver. In Windows graphics settings set Blender to High performance. The Cycles device toggle applies to Cycles only.
Tamil letters broken | Keep the bundled font or choose a Tamil-capable font. Check RAQM and uharfbuzz, then inspect the transparent stills.
Pink textures | Open the packed master or rebuild with the prep command. Keep assets and scripts together.
Playback stutters | Try the 1920-wide copy first and use a local player with hardware H.264 decoding. The 4K copy requires substantially more decoder throughput.

