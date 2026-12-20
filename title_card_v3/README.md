# DEEPAK · V3

[Watch the film](output/final/title_card_universal_1080p.mp4) · [4K master](output/final/title_card_4k_master.mp4) · [Editing guide](INSTRUCTIONS.md)

![Original portraits above the corresponding film crops](analysis/portraits.jpg)

The fourth figure in the lineup is the new sunglasses pose with the weapon resting on the shoulder. Its feet angle left. The upper body turns less so the glasses, nose and jaw remain visible as the camera passes. The cast includes the relaxed front pose once. V2 remains in a separate project. All 1,787 camera rows, including focus, match its recorded camera file. The reference film supplied choreography and timing cues. This is an authored camera path.

## Review material

- [Seven figures](analysis/cast.jpg) and [the new stance](analysis/shoulder_stance.jpg)
- [New portrait at 18 s](analysis/shoulder_detail.jpg) and [six frames sampled from the encode](analysis/review.jpg)
- [V2 alongside V3](analysis/v2_v3.jpg), [reference comparison](output/preview/side_by_side_qa.png) and [timing notes](analysis/SCENE_BREAKDOWN.md)
- [Blender master](blender_project/title_card_master.blend), [seven standalone figures in Blender](blender_project/cast/deepak_cast.blend) and [GLB](output/final/title_card_scene.glb)
- [Camera samples](analysis/camera.csv), [sole contact tests](analysis/contacts.json), [scene validation](logs/scene_validation.json) and [delivery inventory](analysis/DELIVERY.json)

## Source decisions

All 15 original files and the new sixteenth file have distinct SHA-256 values. Seven views were retained for their poses. The [source manifest](assets/assets_manifest.json) records the exact names, IDs, checksums and selection reasons.

Lineup | Key | Source ID | Pose
---|---|---|---
01 | shade | 03 | Adjusting sunglasses
02 | hand | 04 | Hand behind neck
03 | calm | 05 | Relaxed frontal stance
04 | shoulder | 16 | Sunglasses and weapon on shoulder, from c8722430357cd15f
05 | suit | 11 | Holding the blazer, looking sideways
06 | seat | 02 | Seated blazer
07 | tower | 15 | Full-body profile on the ridge, from e9c695a810452a49

Image 09 was retired at the fourth slot. Images 07, 10 and 13 were excluded following the markups. Images 01, 06, 08, 12 and 14 repeat gestures or compete with the lead. The optional personal photos are absent from the film. The new pose uses only the prop visible in the supplied art.

## Geometry and appearance

Each unique figure is a closed, consistently oriented triangle mesh. Together they contain 1,217,320 triangles before the six ridge instances. The source silhouettes guide a volumetric fit around separate anatomical paths for the spine, head, arms, legs and footwear. The camera sees solid surfaces with UV materials. The figures are static posed sculptures. Their reverse sides, obscured anatomy and clothing outside the source crop are estimates. The front and three-quarter views on this camera path carry the most likeness. A fully scanned digital double or a performance rig would require additional capture and modeling.

The [wardrobe plate](assets/atelier/wardrobe.png) was made with built-in ImageGen using the [recorded prompt](assets/atelier/PROMPT.md) as a clothing reference for cropped poses. The faces come from the seven supplied images. Six views use fitted landmarks. The full profile uses manually placed features. The production resources already include the fits. The optional landmark script uses [MediaPipe Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker?tab=Python).

- `scripts/anatomy.py`, `sculpt.py`, `stance.py`, `boots.py` and `portrait.py` define the solids and adjust proportions, footwear and head angle.
- `scripts/silver.py` registers source luminance to facial UVs. The renderer adds restrained reflections on the facial areas, with separate control of each pose.
- `scripts/blender/footholds.py` shapes the basalt below the actual shoe footprints. Negative distances in the contact report mean the rock overlaps the sole. The three values represent the 10th, 50th and 90th percentiles in scene units.
- The 3D valley, camera, lighting controls, plate typography and playback timings are driven by [config.json](config.json). The [guide](INSTRUCTIONS.md) describes the portable scene and custom film pass.

To change proportions, adjust the two fractions per standing figure under `sculpture.proportions`. The first extends the shirt region. The second shortens the long section of the leg. After editing, run `python scripts/sculpt.py shoulder` with the relevant key, followed by the preview launcher. The seven saved meshes are used directly on ordinary rebuilds. Regeneration from the registered materials uses the optional modeling dependencies in requirements.txt.

For a complete technical record, see [the environment](logs/env_report.txt), [V2 preservation check](logs/frozen_v2.json), [4K checks](logs/title_card_4k_master_qa.json) and [HD checks](logs/title_card_universal_1080p_qa.json).
