"""Open the master in background, arrange just its seven solids and save a separate packed study."""
from pathlib import Path
import bpy,os,math
from mathutils import Vector
os.chdir(Path(__file__).resolve().parents[2])
sc=bpy.context.scene;sc.frame_set(1)
order=['shade','hand','calm','shoulder','suit','seat','tower']
by_slot={o['slot']:o for o in sc.objects if o.get('kind') in ['cast','hero'] and not o['reprise']}
assert set(by_slot)==set(order)
grp=bpy.data.collections.new('DEEPAK • Cast');sc.collection.children.link(grp)
for i,k in enumerate(order):
    o=by_slot[k]
    grp.objects.link(o)
    for old in list(o.users_collection):
        if old!=grp:old.objects.unlink(o)
    o.animation_data_clear()
    o.scale=(1.82,)*3 if k!='seat' else (1.32,)*3
    o.rotation_euler.z=math.radians(-11 if k=='shoulder' else -10 if k=='suit' else 0)
    o.location=((i-3)*.96,0,0)
    o.name='%02d • '%(i+1)+k
    for prop in ('key','edge'):del o[prop]
    o.asset_mark()
    o.asset_data.description='Deepak | '+k+' | Fitted silver sculpture'
for o in list(bpy.data.objects):
    if o not in by_slot.values():bpy.data.objects.remove(o,do_unlink=True)
for sub in list(bpy.data.collections):
    if sub!=grp:bpy.data.collections.remove(sub)
def item(name,block,loc,aim):
    o=bpy.data.objects.new(name,block);grp.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
cam=item("Lineup",bpy.data.cameras.new('Lineup'),(0,-12,.91),(0,0,.91))
cam.data.type='ORTHO';cam.data.ortho_scale=7.16;sc.camera=cam
for title,location,power,color in [('Softbox',(-3,-5,5),560,(.89,.92,1)),('Rim',(3,2,3.5),760,(.7,.84,1)),('Bounce',(3,-4,2),190,(1,.82,.7))]:
    light=bpy.data.lights.new(title,'AREA')
    light.energy=power;light.shape='DISK';light.size=5.8;light.color=color
    item(title,light,location,(0,0,1))
sc.render.resolution_x=3200;sc.render.resolution_y=1100;sc.render.resolution_percentage=100
sc.render.use_motion_blur=False
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.024,.032,.046,1)
sc.frame_end=1
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active
        sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=14
        sp.shading.color_type='TEXTURE';sp.shading.light='STUDIO';sp.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(Path('blender_project/cast/deepak_cast.blend').resolve()))
bpy.ops.wm.open_mainfile(filepath=str(Path('blender_project/cast/deepak_cast.blend').resolve()))
cast=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert len(cast)==7 and all(o['closed'] for o in cast)
assert all(n.image.packed_file for o in cast for n in o.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
print('Seven packed sculptures verified',flush=True)
