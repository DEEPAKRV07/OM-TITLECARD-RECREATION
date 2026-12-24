# DEEPAK  /  தீபக்

## Play the finished film

Open **output → final**. Choose **title_card_universal_1080p.mp4** for everyday sharing or **title_card_4k_master.mp4** for the full-resolution picture. Both have the soundtrack and run for 29.78 seconds at 60 frames per second. The central hero is the only character in the red finale.

Open **output → preview → side_by_side_qa.png** for a comparison. The reference is on the left. **output → final → stills** contains the two transparent title graphics. The draft video lives only in the preview folder.

## Make a new version

1. Keep the whole **title_card_project** folder together. Copy the folder first if you want to keep a particular version.
2. Open **config.json** in Notepad. Change the values, keep double quotes around words, and save as UTF-8. Use lowercase `true` and `false` without quotes. Leave the commas between entries.
3. Double-click **run_preview.bat**. Wait for “Complete” and open **output/preview/preview_720p.mp4**.
4. When you like the draft, double-click **run_final.bat**. This replaces both final MP4s. Keep the window open while the frame counter advances. The files may display zero bytes until FFmpeg finishes.
5. Double-click **export_glb.bat** to refresh the 3D export after changes. It writes **output/final/title_card_scene.glb**.

Each launcher rebuilds the Blender scene from your settings. Save a separate copy of any hand-edited Blender file before using one. The previous scene is also backed up once in **cache/before_rebuild.blend**. The optional commands below let you use saved scene edits directly.

## Change a title

In **project**, `title_primary` sets DEEPAK. `subtitle_top` sets ASURAN and supplies the individual red introduction letters. A capital A becomes Λ during the introduction. `title_secondary` sets தீபக் and `subtitle_secondary` sets அசுரன். Leave `enable_tamil` on to change languages. Set `keep_english_subtitle_on_tamil_swap` to true if you want ASURAN above தீபக்.

Use similar-length titles for the current composition. Each line fits a fixed box. If you change the number of intro letters, supply the same number of entries in both letter timing lists for precise control. Without matching lists, the introduction uses evenly spaced cues.

In **typography**, use `auto` to select the bundled Graduate and Noto Serif Tamil fonts. `primary_font`, `subtitle_font` and `secondary_font` accept paths such as `assets/fonts/MyFont.ttf`. The subtitle font controls the English line. Tamil uses the secondary font for both lines. `bevel_depth` and `extrusion` are fractions of letter height. `roughness` controls the brushed surface variation. `glint_speed` controls the moving reflection. `glow` and `intro_color` are six-digit hex colors. `finale_title_z_offset` moves both lines vertically in Blender units. Raise it slightly to move the type up.

## Change the performer or lighting

- Check **assets/qa/raw_contact_sheet.png** and **assets/slots.json** for the numbered images. The two-digit IDs in **assets** stay in quotes.
- `finale_hero` is **15**, the standing side profile. `finale_hero_scale` enlarges that pose while holding the top of the head in place. `hero_image_hint` records the desired pose. The choice is pinned by slot. `macro_shot` is **12**, the tilted sunglasses close-up.
- `walkthrough_slots` maps the numbered poses used by the camera passes. To replace the seated pose, change the second value. Keep all 15 positions. `finale_flank_slots` is empty for the solo finale. Leave it empty to keep everyone else off screen. If you later want additional figures, enter up to seven IDs in left, right, lower left, lower center, lower right, near left and near right order.
- To use a new photo, add a uniquely named PNG to **assets/raw**, run the preview, look up its new number in **assets/slots.json**, and use that number in a slot. Prefer a subject centered on a dark background. Check **assets/qa/cutout_sheet.png**. The custom foot and stair masks apply to the original numbered images. Replacing a file under its old name could reuse a mask made for a different pose.
- `preserve_color_accents` retains subtle original hues. Keep it false for monochrome. `face_smooth_strength` blends in gentle bilateral filtering. `dull_lift_strength` lifts shadows. Use values from 0 to 1. `relief` sets how strongly fabric and facial detail catch the moving key. The current value is 0.38.
- In **lighting**, start by adjusting `exposure_ev` by 0.1 or `face_key_intensity` by 0.05. `rim_intensity` controls edge reflections, `fog_density` controls the haze, `lightning_strength` controls flashes and `sweeping_light_speed` moves the key. `world_dark_hex` colors the darkest sky. `storm_colors` sets the red shadows, clouds and lightning core, in that order. `crimson_sky_intensity` changes the storm brightness. `crimson_hero_key_boost` changes the hero independently. `color_management_look` selects the Blender AgX look for native renders.

## Change camera movement and effects

In **camera**, leave `billboard` true for subtle camera tracking. `billboard_strength` sets the Damped Track influence from 0 to 1. `billboard_limit_degrees` caps yaw at 11° by default. Pitch is limited to 28% of that angle. Setting `billboard` false leaves the portrait orientation fixed.

`tension` changes the Bézier handles. `speed` scales the lateral travel between timed cuts. `breathing` adds a small vertical adjustment. `f_stop` controls depth softness. Lower numbers soften the background. `motion_blur_shutter` is a fraction of one frame. Try 0.35 to 0.45.

In **fx**, set a value to zero to turn off that effect. The individual controls are `embers` for airborne sparks, `fireworks` for distant bursts, `lightning` for the arcs and pulses, `rain` for streaks on the macro shot, `flare_trail` for the diagonal flare, `grain` for fine noise, `vignette` for darker edges and `bloom` for diffuse glow. A value of 1 gives the designed effect strength.

## Change music or timing

In **audio**, `path` set to `auto` uses the extracted **assets/audio/score.wav**. For other music, copy a WAV or MP3 into that folder and enter a path such as `assets/audio/song.wav`. Use forward slashes. `start_offset` skips seconds at the beginning of the music. `fade_out` controls the audio fade in seconds. Short tracks receive silence at the end. Changing music keeps the current picture timing. The next build measures the new track in **analysis/custom_audio.json** to help you choose new cues.

Edit **audio → beats** in seconds. Keep events in chronological order.

| Setting | Picture cue |
| --- | --- |
| letters, letter_end | Start and fade end of each red letter |
| rise, white | Camera emerges, then the white flash peaks |
| sky, glide, flare | Standing pass, next group and curved flare |
| stance, macro, canyon | Frontal group, glasses insert and twin-flank valley |
| storm, drop | Red sky begins, then the main impact lands |
| swap | Switch from English to Tamil |
| fade, black, end | Start the picture fade, reach black and end the film |

In **project**, `fps` is 60. The `aspect` label describes the 40∶17 composition. The pixel pairs under `resolutions` control the actual output. Keep `master_4k` at 3840 × 1632, `universal_1080p` at 1920 × 816 and `preview` at 1694 × 720 for the tested profiles. Changing aspect also requires reframing.

## Work in Blender

Open **blender_project/title_card_master.blend** in Blender 5.2. Press Numpad 0 to return to the camera if needed. Drag the timeline near frames 481, 1141, 1501 and 1651 to see the steps, macro, English and Tamil cues. Space plays the timeline. If playback skips frames, use the preview movie to judge motion.

| Collection | What to edit |
| --- | --- |
| 01_Environment | Basalt ridges and backdrops |
| 02_Characters_Act2 | The monochrome cast |
| 03_Hero_Finale | The solo hero |
| 04_Title_3D | The intro glyphs and extruded title meshes |
| 05_Lights | Key, rim and travel lights |
| 06_VFX | Mist, sparks and lightning guides |
| 07_Cameras | Camera and focus target |

Select a portrait and press G then X to move sideways, G then Z to raise it, or S to scale. Press Enter to confirm. Use I to record an animated transform. For lighting, select an area light and adjust Power in the light properties. Select a title mesh and press Tab for vertex editing. To change spelling, use the configuration so the Tamil letters are shaped again.

F12 renders a native EEVEE proof. For the exact movie treatment, use the launchers. The custom GPU pass uses evaluated meshes, camera motion and constraints from Blender, the prepared textures on disk and the lighting and effects in the configuration. Arbitrary Blender shader or lamp edits affect native proofs. Use the configuration for the corresponding film changes.

To render saved geometry edits without rebuilding, save the scene at the master path. In the project folder, type `powershell` in the File Explorer address bar, press Enter and run one of these commands.

```powershell
python scripts/cli.py preview --use-blend
python scripts/cli.py render --use-blend
python scripts/cli.py export-glb --use-blend
```

## Use the GLB

In Blender choose File → Import → glTF 2.0. In a local Three.js viewer, load the file with GLTFLoader, use the embedded camera and play its animation with AnimationMixer. The sets are arranged side by side, so an automatic orbit view may show the entire line of sets. You can also open the file in an online glTF viewer if you are comfortable sharing the portraits with that service.

The GLB includes triangulated titles, portraits, terrain, simplified materials and an animated camera. The finished movies carry the music, custom clouds, dynamic flare, lightning, focus treatment, metallic wipe, bloom, glints and final grade.

## Troubleshooting

| What happened | What to do |
| --- | --- |
| Blender cannot be found | Install Blender 5.2 in its standard folder or set the BLENDER environment variable to the full path of blender.exe. |
| FFmpeg or FFprobe cannot be found | Add the folder containing both executables to PATH and reopen the launcher. |
| Python cannot import a module | Use Python 3.11, then run `python -m pip install -r requirements.txt`. The launcher can fetch missing packages into the project cache. |
| GPU warning | The film renderer uses OpenGL 3.3 or later. For Windows graphics preferences select the high-performance GPU for Blender. Cycles preferences only affect optional native Cycles renders. |
| Tamil boxes or missing marks | Restore `secondary_font` to `auto`. Check **assets/fonts/Tamil.ttf** and use a Pillow build with RAQM. Then run the preview again. |
| Pink textures | Reopen the packed master or use File → External Data → Find Missing Files and point to **assets**. Keep that folder with the project for movie rendering. |
| A video is locked | Close the player or the File Explorer preview pane, then run the launcher again. |
| Reference analysis is unavailable | Keep the original InShot video one folder above the project when rebuilding reference measurements. The stored WAV and measurements are sufficient for regular renders. |

