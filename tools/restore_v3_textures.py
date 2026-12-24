"""Restore V3's packed PNG textures into a local project copy using Blender.

Open the V3 master with Blender's --python option.
Existing files are left alone. Use --check to inspect without writing.
"""
from pathlib import Path
import sys
import bpy


def main():
    root = Path(bpy.data.filepath).resolve().parent.parent
    if not (root / 'config.json').is_file() or not (root / 'assets/meshes').is_dir():
        raise RuntimeError('Open the V3 master from its project directory')
    check = '--check' in sys.argv
    mesh_names = {'calm', 'hand', 'seat', 'shade', 'shoulder', 'suit', 'tower'}
    fx_names = {'en', 'ensub', 'ta', 'tasub', 'turbulence', 'veil0', 'veil1'}
    fx_names.update(f'letter{i}' for i in range(6))
    for image in bpy.data.images:
        name = Path(image.name).stem
        folder = 'meshes' if name in mesh_names else 'fx' if name in fx_names else None
        if not folder:
            continue
        if not image.packed_file:
            raise RuntimeError(f'Missing packed texture {image.name}')
        data = bytes(image.packed_file.data)
        if not data.startswith(b'\x89PNG\r\n\x1a\n'):
            raise RuntimeError(f'Expected PNG data for {image.name}')
        target = root / 'assets' / folder / (name + '.png')
        if check or target.exists():
            print('Inspect' if check else 'Keep', target)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        print('Restored', target)


main()
