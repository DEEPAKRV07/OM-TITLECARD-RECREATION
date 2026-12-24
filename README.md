# ASURAN • DEEPAK  /  அசுரன் • தீபக்

[Watch the 1920-wide version](output/final/title_card_universal_1080p.mp4) · [4K master](output/final/title_card_4k_master.mp4) · [Blender project](blender_project/title_card_master.blend) · [Portable GLB](output/final/title_card_scene.glb)

[Instructions and exact commands](INSTRUCTIONS.md) · [Cut and lighting review](analysis/universal_motion.jpg) · [Reference comparison](output/preview/side_by_side_qa.png) · [Detailed scene checks](logs/scene_validation.json) · [Delivery inventory](analysis/DELIVERY.json)

## Approach

A single Blender camera travels along a cubic path over a continuous basalt valley. The same prime lens stays active from the first red letter through the last fade. The shot changes elevation and focus along the route, slows at the English title and pulls back to reveal the supporting cast. The camera path is an interpretation of the supplied video. Its cuts and extreme insert have no continuous camera track to recover. Timing comes from the original score and the measured visual cues in [the shot notes](analysis/SCENE_BREAKDOWN.md).

The supplied PNGs already have a consistent metal surface and a closer match to the intended wardrobe and poses than the additional photos. The motorcycle, life jacket, obscured face and extra sunglasses shots would introduce new props or duplicate an existing action. The crossed-out patterned shirt, last kneeling photograph, V1 marked faces and diagonal sunglasses close-up are excluded. The direct front-facing figure used here is the requested 333ece image. The b19d image is the specifically preferred numbered version.

Each 3D portrait surface is displaced by a 16-bit depth field with silhouette curvature and luminance relief. Where the source ends above the shoes, the body continues into modeled trouser legs and footwear with fabric detail from the hero portrait. The seated pose uses the original shoe and a shaped 3D rock seat. Separate terrain surfaces match the heights of the two sandals. Small horizontal angle corrections keep the portraits within their useful view. These surfaces are suitable for this shot. A free orbit would require unseen geometry, matched side and rear views, and additional modeling.

A custom offline GPU pass inside Blender uses the scene meshes, evaluated transforms, lens and animated focus. It adds shadow mapping, screen-space contact shading, integrated ground mist, a sweeping key, storm lighting, depth-tested sparks and a finishing pass. The editable EEVEE scene and GLB are useful for checking geometry and motion. They have simplified lighting and effects. The two MP4s show the intended finish.

## Selected poses

All seven requested PNGs matched their corresponding copies in Downloads by SHA-256. The common prefix is Gemini_Generated_Image_ and all have the .png extension. [Full selection and exclusions](assets/assets_manifest.json) · [Portrait and relief sheet](analysis/relief.jpg)

File stem suffix | Scene slot | Use
---|---|---
2616289ad47bc6f7 (1) | seat | Seated in the opening pass and on the far right ridge
2616289ad47bc6f7 (2) | shade | Adjusting glasses on the left, avoiding an extreme crop
2616289ad47bc6f7 | hand | Raised-arm portrait on the left
333ece447251568d | calm | Frontal shirt near the last turn
b3cef7e2f6f6aacb | suit | Tailored jacket on the right
b19d01cfa6b981b5 (1) | front | Additional preferred portrait on the inner right ridge
e9c695a810452a49 | tower | The towering full-body profile and final title portrait

The closest title beat isolates the giant hero. The later pullback frames all seven poses as requested in the final revision. For a solo ending the instructions describe the single setting to change. The unmodified [V1 backup](../backups/title_card_v1.zip) has a [separate hash manifest](../backups/v1_manifest.json).

## Review files

- [Camera path sampled on every frame](analysis/camera.csv) and [motion statistics](logs/continuity.json)
- [Footing and edge crops](analysis/feet.jpg) and [contact measurements](analysis/contacts.json). Each entry reports the 10th, 50th and 90th percentile of sampled sole heights relative to nearby rock in scene units. Negative values indicate overlap. Some roots are deliberately recessed behind the uneven ridge.
- [Universal encode checks](logs/title_card_universal_1080p_qa.json) and [4K encode checks](logs/title_card_4k_master_qa.json). Face readings sample a small area at the projected anchor. Dark glasses, fog or an occluding surface can affect them.
- [Shot overview](analysis/flight.jpg) and [original frame comparisons](output/preview/side_by_side_qa.png) stored separately from the movies.
- [Reproducibility check](logs/reproducibility.json) for the 30 material and lettering files regenerated in a separate temporary directory.
- [Frozen baseline](logs/frozen_v1.json), [project files and checksums](analysis/DELIVERY.json) and [hardware and dependency log](logs/env_report.txt).

Run the launchers beside this file, or use `python scripts/cli.py render --use-blend` from this directory to render the saved scene.

