# V2 production decision • recorded before the build

The verified archive is ../backups/title_card_v1.zip. SHA-256 e16fe20c4d4c842d8ba3ca327719575f798612acc2236f7b4384ed6e2c9ecddb. All 1,347 entries are listed in ../backups/v1_manifest.json. Cache and interpreter files are excluded. The original project stays read-only.

The previous take changed sets by about 130 scene units on a frame boundary. Each portrait had only two vertex rows. Only opaque rocks wrote depth, so the order of intersecting rock and portrait surfaces was approximate. Random background copies repeated the same pose. The stair mask and the extreme sunglasses insert made the collage visible. The reviewed source frames and 17 photos are in ../backups/v1_review.jpg and ../backups/source_audit.jpg. No Three.js or Vite route exists here. The three named annotations were unavailable at initial inspection.

Use one real valley with displaced ground, occluding outcrops, projected portraits with monocular relief, keyed light, atmospheric perspective and a single continuous dolly. Try original photos for the face passes. Use the existing sharp, full-body profile as the only finale character. If a pose breaks at an oblique angle, reduce the view angle, shift it farther away or omit it. An unobserved side or back of a face cannot be recovered reliably. Compare an EEVEE native proof to an offline GPU beauty pass in Blender. Prefer the version that retains likeness, coherent mist and legible typography at 60 Hz.

## V2 file plan

All paths are within title_card_v2. Numbered braces denote sets of outputs.

- PLAN.md, README.md, config.json, requirements.txt, run_preview.bat, run_final.bat and export_glb.bat
- scripts/{common,scan,portraits,typography,weather,post_compose,cli,qa}.py
- scripts/blender/{materials_fx,environment,camera_rig,particles_vfx,build_scene,render,export_glb,verify}.py
- scripts/blender/{geometry.vert,geometry.frag,screen.vert,sky.frag,sparks.vert,sparks.frag,post.frag}
- assets/audio/score.wav, assets/fonts/{Graduate-Regular.ttf,Tamil.ttf,Graduate-OFL.txt,Tamil-OFL.txt}, assets/fx/{en,ensub,ta,tasub}.{json,png}, assets/fx/{arc0,arc1,arc2}.json, assets/fx/{letter0..5,bolt0..2,turbulence,veil0,veil1}.png
- assets/raw/{selected portraits}, assets/cutouts/{slot}.png, assets/depth/{slot}.png, assets/manifest.json
- cache/{model weights,Python libraries,masks}, logs/{build,preview,render,export,validation and camera checks}, analysis/{portrait contact sheet,edge checks,shot samples,tracking and verification data}
- blender_project/title_card_master.blend, output/preview/{numbered proofs,comparison sheets,preview_720p.mp4}, output/final/{title_card_universal_1080p.mp4,title_card_4k_master.mp4,title_card_scene.glb}, output/final/stills/{en_title,ta_title}.png

Seal the delivered list with per-file hashes after validation.


## Decisions after the source review

The user supplied replacement annotations, then selected six mandatory PNGs and a seventh preferred jacket-and-shirt portrait. The two X-marked V1 faces, extreme glasses insert, patterned-shirt photo and last kneeling photograph were removed. The generated portraits won the direct comparison for matching surface texture, direction of light and wardrobe. A later request to test a full group on the pullback superseded the solo-only finale. The hero stays isolated during the closest title beat. The six smaller characters return when the camera pulls back.

Single-view torsos did break at the lower edge during the first valley test. The fallback combined individual alpha masks and inferred relief with trouser and shoe meshes, hand-fitted rock placement and a constrained viewing angle. This retains the supplied facial pixels and avoids guessing a 360-degree anatomy. The camera and terrain are 3D. These are rigid portrait sculptures for this shot.

The final pass runs from inside Blender on the evaluated scene. It offers more consistent atmosphere and focal control than the native EEVEE proof. The additional scripts are selection.py, inspection.py, check_blocks.py, reel_sheet.py, delivery.py and blender/{lower_body,check_rail,native_proof}.py. The final folder includes INSTRUCTIONS.md and render checks. See analysis/DELIVERY.json for the final inventory. Temporary caches and logs are excluded there.

The first high-resolution encode exposed 13 isolated pale blocks which did not occur in the lower-resolution proof. Limiting angular calculations and rejecting non-finite highlights before bloom cleared all 13 at their original pixel positions. logs/first_test_blocks.json and logs/bloom_retest.json are retrospective diagnostics. The separate master_blocks.json and universal_blocks.json cover the delivery encodes.
