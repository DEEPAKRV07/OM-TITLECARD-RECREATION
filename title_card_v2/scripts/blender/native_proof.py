"""Low-cost EEVEE proofs of the editable file. No changes saved to the file."""
from pathlib import Path
import bpy,os
os.chdir(Path(__file__).resolve().parents[2])
sc=bpy.context.scene
sc.render.resolution_percentage=25
sc.render.use_motion_blur=False
if hasattr(sc.eevee,'taa_render_samples'):sc.eevee.taa_render_samples=5
for frame in [481,751,1021,1156,1491,1651]:
    sc.frame_set(frame)
    sc.render.filepath=str(Path('analysis/native_%d.png'%frame).resolve())
    bpy.ops.render.render(write_still=True)
