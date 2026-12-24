# Make your own version

## Choose a starting point

Use main for the finished V3 production. For the older workflows, clone the
archive branch into a separate directory. Do not merge archive branches into
main. Keep an untouched copy of the version you start from.

```powershell
git clone --single-branch --branch archive/v1 https://github.com/DEEPAKRV07/OM-TITLECARD-RECREATION.git om-v1
git clone --single-branch --branch archive/v2 https://github.com/DEEPAKRV07/OM-TITLECARD-RECREATION.git om-v2
```

V1's project is in `title_card_project` inside its archive. V2's project is at
the archive root. The branches have independent histories. Keep personal work
in a separate copy or branch and never merge either archive into main.

## Prepare

1. Install Python, Blender 5.2 and FFmpeg with FFprobe. Put the executables on
   PATH or set BLENDER to the Blender executable. See the V3 guide for details.
2. Copy `title_card_v3` to a new local project folder. Keep its relative paths.
   Install the packages in that folder with `python -m pip install -r requirements.txt`
   in a virtual environment. The launchers also prepare their local dependencies.
3. The repository excludes PNGs. The Blender master has packed copies of the
   character and scene textures. Restore them locally before any rebuild,
   preview or render. Run this from the repository root, with the copied
   project's master path in place of the example. Set `BLENDER` to your
   Blender executable if the command is not on PATH.

   ```powershell
   blender -b title_card_v3/blender_project/title_card_master.blend --python-exit-code 1 --python tools/restore_v3_textures.py
   ```

   For a project copied outside the repository, use the absolute path to
   `tools/restore_v3_textures.py`. The tool writes only the missing PNGs next
   to that master. Keep those restored files out of Git.
4. Decide on the title, language, pose list, timing and delivery format. Keep
   personal photographs and footage in a private local folder.

## Change the project

1. For text, lighting, camera and slot changes, edit the copied `config.json`.
   The V3 guide explains the fields and the effects of changing them.
2. For a new person or pose, collect front, side, back and full-body references
   you have permission to use. Use the prompt library with an image tool or
   make the artwork manually. Review proportions, hair, clothing and feet.
3. Prepare and fit new geometry. V3 uses registered mesh data in
   `assets/meshes` and registration in `assets/atelier/registration.json`.
   See `scripts/sculpt.py`, `scripts/variant.py` and the existing registration
   entries before replacing a pose. A new image alone does not update a
   closed mesh. Use Blender or a 3D tool to create and inspect the geometry.
4. Check the character from several angles, including the rear and foot
   contact. Review the camera path, lettering and colour transition in the
   copied scene. Preserve a separate copy before editing the Blender master.
5. From the copied project folder run `python scripts/cli.py preview`.
   Review the preview before `python scripts/cli.py render`. Use
   `python scripts/cli.py export-glb` for a portable scene. The Windows
   launchers provide the same operations.

## Which input takes precedence

For the creative brief, follow the latest explicit instructions from the
project owner, then the approved reference and pose choices, then the V3
defaults. Record any conflicts and the decision in your copy.

For execution, choose one source of geometry. The default rebuild uses the
configuration, registered assets and scripts. To keep manual edits to the
saved Blender master, use the documented `--use-blend` option for preview,
render or export. A normal rebuild can replace manual scene edits. Review
the V3 guide for the differences between native Blender lighting and the
movie renderer.

## Review and handoff

Use the checklist in [HANDOFF.md](HANDOFF.md). Keep experiments in your own
copy or feature branch. Archive branches remain historical snapshots.
