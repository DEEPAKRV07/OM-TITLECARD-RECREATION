# DEEPAK  •  ASURAN

[Start here](INSTRUCTIONS.md) for playback, configuration and Windows launchers. [Production report](REPORT.md) gives file sizes, casting and checks. [Shot breakdown](analysis/SCENE_BREAKDOWN.md) records the source timings. [Comparison sheet](output/preview/side_by_side_qa.png) shows the reference beside the new shots.

## Build

Run from this folder with Python 3.11. The tested setup uses Blender 5.2 LTS with its Python 3.13, FFmpeg and FFprobe on PATH, and OpenGL on a laptop RTX 3050. If Blender is installed outside the usual location, set the BLENDER environment variable to the executable. Rebuild binary caches when changing operating systems or Python ABIs.

```powershell
python scripts/cli.py prep
python scripts/cli.py preview
python scripts/cli.py render
python scripts/cli.py export-glb
python scripts/cli.py all
```

Each action performs its own preparation. Use `--use-blend` with preview, render or export-glb to preserve saved object transforms and reuse existing maps. A normal rebuild saves the previous master to cache/before_rebuild.blend. Run the CLI once on a new system with internet access for missing dependencies. OpenGL is required for the movie pass. CUDA and OptiX are optional for experimenting with native renders.

## Pipeline

1. **common.py and analyze_reference.py** resolve the tools, decode the score, measure 5 ms spectral flux and low-frequency peaks, and save frame differences. **breakdown.py** adds reviewed shot boundaries. All reference pictures stay in analysis and comparison output. Only the score goes into production.
2. **scan.py and prepare_assets.py** extract originals without overwriting them, compare SHA-256 and perceptual hashes, run IS-Net masks through ONNX Runtime, then refine the masks for these specific poses. The fallback is GrabCut. Model weights are cached by the project. The role and cheek annotations were reviewed against the supplied images. New, unrelated poses may require new annotations. The slot map is stable across rebuilds.
3. **typography.py** checks HarfBuzz glyph coverage, rasterizes with Pillow RAQM, builds contours from masks over 4,096 pixels wide and shades a brushed surface. **weather.py** creates deterministic turbulence maps, mist and branched lightning geometry from a fixed seed. Graduate and Noto Serif Tamil are supplied under the licenses in assets/fonts. The introduction uses Windows Arial where available and the bundled display font as fallback.
4. **blender/build_scene.py** assembles eight sets along X. The native camera looks along positive Y with Z up. **environment.py** builds triangulatable relief cliffs, curved alpha planes and beveled meshes from the title contours. **materials_fx.py** provides EEVEE materials and area lights. **camera_rig.py** sets the camera, markers and focus target. **particles_vfx.py** adds native lightning and ash.
5. **blender/render.py** runs in Blender and submits evaluated transforms, normals, UVs and triangles to an offscreen ModernGL renderer. The GLSL passes handle depth layering, portrait relief, sweeping light, storm colors, lightning maps, particles, focus blur, metallic wipe, shutter sampling and bloom. The movie uses its own highlight roll-off and display grade. EEVEE uses AgX and a simplified preview of the effects. Each output frame is generated directly at its 60 Hz time. The 40∶17 production raster is slightly taller than the source.
6. **post_compose.py** streams raw frames once into FFmpeg. The two H.264 variants are encoded from the same uncompressed source. The 1920-wide image uses Lanczos scaling. **qa_compare.py** decodes the finished file, checks the color and codec metadata, measures audio lag and records small face samples, static pairs, exposure, end black and matte diagnostics. Face sample locations are specific to the original blocking.
7. **blender/export_glb.py** simplifies the materials and images in a temporary Blender process, exports a single baked animation and checks the binary container. **blender/verify.py** inspects packed files and reimports the GLB. Full-frame shader effects are delivered in the videos.

## Validation commands

```powershell
python scripts/qa_compare.py output/final/title_card_4k_master.mp4
python scripts/qa_compare.py output/final/title_card_universal_1080p.mp4
python scripts/qa_compare.py
```

For a fresh reference audit, place the supplied InShot video one directory above this folder and run `python scripts/analyze_reference.py` followed by `python scripts/breakdown.py`. The extracted WAV and reviewed timing data are already present. The preview and final commands can be run without the original ZIP or video.

The production cache includes Python native modules for two distinct interpreters, mask results and the segmentation model. Keep the cache for offline rebuilds. Logs contain the local environment report, scene checks and per-video measurements.

