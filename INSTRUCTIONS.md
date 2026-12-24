# DEEPAK • Title sequence V2

Start with [the 1920 × 816 film](output/final/title_card_universal_1080p.mp4). The [3840 × 1632 master](output/final/title_card_4k_master.mp4) is the high-resolution source for editing and projection. Both are 60 fps, SDR Rec. 709, H.264 High with stereo AAC, and play for 29.783 seconds. The 40∶17 picture occupies the full encoded frame. Letterboxing depends on the display.

## Review the take

Time | What to look for
---|---
0–6.60 s | Six isolated red ASURAN beats on black.
7.63–10.7 s | The figure adjusting his glasses and the seated figure frame the valley. Look at the support under the shoe and the seat.
11–17.9 s | The camera moves between the raised arm, tailored jacket and forward-facing shirt. The lower bodies extend to the rocks.
18.4–21.9 s | A broad view of the profile, two separate footings and six smaller figures, followed by a continuous crane toward the face.
22.13–26.43 s | The red storm reveals ASURAN above DEEPAK. The outside figures leave the frame as the camera approaches its closest position.
26.43–28.46 s | அசுரன் above தீபக். The camera backs away to reveal the cast again.
28.46–29.78 s | Picture and music fade out.

The [reference comparison](output/preview/side_by_side_qa.png) is for shot review only. The animation uses the original score and the supplied images. No reference footage enters the render. The [contact sheet](analysis/flight.jpg) and [contact details](analysis/feet.jpg) show the new staging.

## Run it from Windows

Open the folder that contains this guide and double-click a launcher.

File | What it does
---|---
[run_preview.bat](run_preview.bat) | Rebuilds the scene, the still proofs, the side-by-side sheet and a 720-pixel-tall review film.
[run_final.bat](run_final.bat) | Rebuilds and renders both final MP4s together, then checks each encode.
[export_glb.bat](export_glb.bat) | Rebuilds, exports and reimports the portable scene for a validation check.

The launchers regenerate the Blender file from the configuration. Save hand edits as a separate copy before running one. Rebuilds keep one previous file in `cache/before_rebuild.blend`. The V1 project and backup remain separate.

The equivalent PowerShell commands from the project folder are

```powershell
python scripts/cli.py preview
python scripts/cli.py render
python scripts/cli.py export-glb
```

For a full rebuild in one run use `python scripts/cli.py all`. To render the current saved Blender scene after manual changes, use `python scripts/cli.py render --use-blend`. The same switch works with preview and export-glb. Use `python scripts/cli.py prep` to build the scene alone. Only the final render command makes both the 1920-wide and 3840-wide movies from one 4K image stream. A separate 1920-only pass is unnecessary.

## Edit the configuration

Open [config.json](config.json) in a UTF-8 editor, save a copy and change one setting at a time. Use plain double quotes. Test with the preview launcher after each change.

- Under `project`, edit `title_primary`, `subtitle_top`, `title_secondary` and `subtitle_secondary`. Changing the top line changes the opening letters too. Set `enable_tamil` to `false` to keep the English title. Set `keep_english_subtitle_on_tamil_swap` to `true` to retain ASURAN above தீபக். The Tamil font and its license are bundled. Shaping and glyph checks happen before Blender builds the letter contours. Unusually long names will need new dimensions in the titles function.
- Under `lighting`, a slightly higher `exposure_ev` brightens the beauty pass. Adjust `face_key_intensity`, `rim_intensity`, `crimson_sky_intensity`, `lightning_strength` and `fog_density` independently. `assets.face_smooth_strength` ranges from 0 to 1. `assets.face_lift` adjusts the broad face mask. `assets.relief` controls the strength of the moving light response and `assets.depth_scale` changes the actual displacement.
- Under `camera`, `billboard` switches the small baked horizontal tracking motion on and off. The camera rail uses rows of seconds, X, Y, Z, heading, pitch, bank and focus distance. Keep increasing times. Dramatic side or rear angles expose the limited source coverage. The fixed horizontal 36 mm lens is the framing used for the supplied shot.
- Under `assets`, each cast row contains the pose name, horizontal position, distance down the valley, height of the head, total figure height and brightness. The lower-body geometry for partial poses is fitted individually. To return to a solo hero, replace the complete value of `finale_flank_slots` with `[]` and rebuild. This also removes those figures from the approach to the peak.
- The locked hero is `tower`. All seven source PNGs have checksums in [assets/priority.json](assets/priority.json). For a replacement, keep the source files intact. Put a prepared transparent 8-bit RGBA PNG in `assets/raw`. In `assets.portrait_overrides`, enter a slot with the path and a face anchor. The three numbers are face center X, face center Y and approximate face radius, measured from the top left as fractions of width, height and width. For example, a similar full-length right-facing replacement could use the following object.

```json
{
  "tower": {
    "path": "assets/raw/new_profile.png",
    "face": [0.58, 0.08, 0.18]
  }
}
```

The override should have similar proportions, foot positions, clothing and transparent edges. The original registration determines the ledge heights and the cloth detail sampled from the hero. A very different pose needs refitting. The other slot names are `seat`, `shade`, `hand`, `suit`, `calm` and `front`. The same slot on the final ridge inherits its replacement.

- Under `audio`, `path` set to `auto` uses the included uncompressed score extracted from the InShot video. Enter a project-relative path to a WAV or MP3 to replace it. Set `start_offset` and `fade_out` in seconds. The `beats` object schedules the opening flashes, reveal, storm, title, script change and fade. New music needs corresponding timing adjustments. Camera keys remain in `camera.rail`.

## Open the editable scene

Open [title_card_master.blend](blender_project/title_card_master.blend) in Blender 5.2. Press Numpad 0 to toggle camera view and Space to play. Frame 1 is time zero. Frame 1156 is the full group, frame 1417 is the English title and frame 1651 is the Tamil pullback. The Outliner organizes the meshes by purpose.

Collection | Editing notes
---|---
01_Environment | Continuous displaced terrain, basalt, the two fitted profile footings and the native sky.
02_Characters_Act2 | The valley and lower ridge figures. Select the matching trousers, shoes and projected relief together before moving a figure. The ridge copies carry a reprise property.
03_Hero_Finale | The towering profile. Moving the whole figure also requires checking both footings.
04_Title_3D | Extruded mesh letters and camera-attached opening. Rebuild text through the configuration. Location and scale are keyed.
05_Lights | Native key, rim and grazing lights. Adjust their power for the native EEVEE look.
06_VFX | Editable native mist, particle strokes and lightning curves.
07_Cameras | One animated prime lens on a smooth path. Use the Graph Editor to inspect or adjust keys.

Choose F12 for a native EEVEE proof. For the delivered appearance use the CLI. The film uses Blender's evaluated mesh geometry, camera, transforms and focus in a custom offline GPU pass. Its sky shading, key and rim response, shadow map, fog, particle depth, glints, grading and lens effects are calculated by the scripts. Native light edits affect EEVEE. For the movie, change the lighting settings in config.json. New arbitrary Blender objects need to be registered with the render pass to appear in the film. Keep the entire project for rerendering. The packed .blend alone is sufficient for the native scene.

The [GLB](output/final/title_card_scene.glb) is for inspecting geometry and the camera animation. In Blender choose File → Import → glTF 2.0. In Three.js use GLTFLoader, play the scene clip with AnimationMixer and use the imported camera. Use local viewers for personal images. The GLB has portable materials and smaller embedded textures. The soundtrack, storm compositor, fog, full lighting, glints, film grain and depth-of-field treatment belong to the MP4 render. The character surfaces do not include a complete back or a deformable facial rig.

## Troubleshooting

Symptom | What to do
---|---
Blender cannot be found | Install Blender 5.2 or point the BLENDER environment variable at blender.exe.
FFmpeg or FFprobe cannot be found | Add the folder containing both executables to PATH and reopen the terminal.
No OpenGL context | Run on a local desktop with the graphics driver active. In Windows graphics settings choose the high-performance GPU for Blender. Changing Cycles devices does not switch the custom renderer.
Missing Python module | Use 64-bit Python 3.11. The launcher checks requirements and installs missing wheels into the project cache. The first rebuild without the supplied cache requires network access for dependencies and the depth model.
Broken Tamil letters | Keep the bundled Tamil font or choose one with Tamil support. Check Pillow RAQM and uharfbuzz. Inspect the transparent title stills in output/final/stills.
Pink native texture | Use the packed file or the prep command to rebuild from the local assets. Keep the project folders together when moving them.
Timing or brightness changed | Check the configuration and the reports in logs. The preview and movie both run at 60 fps. A slow media player may drop frames, so test the 1920-wide version first.

