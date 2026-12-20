"""Export a portable copy without touching the native file on disk."""
import sys,os,bpy,json,struct
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[2])
sc=bpy.context.scene
for ob in list(sc.objects):
    if ob.type in ['LIGHT','CURVE','EMPTY'] or ob.get('kind')=='fog':
        bpy.data.objects.remove(ob,do_unlink=True)
sc.camera.data.dof.use_dof=False
# Standard PBR and UV map for all maps; strip Blender bumps and pack smaller web textures.
for mat in bpy.data.materials:
    if not mat.node_tree:continue
    nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    if not bs:continue
    for n in list(nt.nodes):
        if n.type in ['BUMP','TEX_NOISE']:nt.nodes.remove(n)
    if 'sky' in mat.name:
        for n in list(nt.nodes):
            if n.type=='TEX_IMAGE':nt.nodes.remove(n)
        bs.inputs['Emission Strength'].default_value=.65
    elif 'Faulted' in mat.name:
        bs.inputs['Emission Color'].default_value=(.018,.022,.034,1);bs.inputs['Emission Strength'].default_value=1.
for im in bpy.data.images:
    if im.name.endswith('.png') and im.size[0]>0:
        ratio=min(1.,(2048 if im.name.startswith(('en','ta','shoulder','shade','suit','seat','hand','calm','tower')) else 1024)/max(im.size))
        if ratio<1:im.scale(*[max(1,int(x*ratio)) for x in im.size]);im.pack()
sc.frame_set(1501)
out=Path('output/final/title_card_scene.glb')
opt=dict(filepath=str(out.resolve()),export_format='GLB',export_apply=True,export_cameras=True,export_lights=False,export_animations=True,export_frame_range=True,export_frame_step=1,export_force_sampling=True,export_bake_animation=True,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_anim_slide_to_zero=True,export_current_frame=True,export_skins=False,export_morph=False,export_yup=True,export_texcoords=True,export_image_format='AUTO',export_optimize_animation_size=True)
valid=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
assert 'FINISHED' in bpy.ops.export_scene.gltf(**{k:v for k,v in opt.items() if k in valid})
with out.open('rb') as f:
    magic,ver,size,js,kind=struct.unpack('<4s4I',f.read(20));d=json.loads(f.read(js))
    assert magic==b'glTF' and ver==2 and size==out.stat().st_size and d['animations'] and d['cameras']
    assert all('bufferView' in im for im in d['images'])
    print('GLB', {k:len(d[k]) for k in ['meshes','materials','cameras','animations','images']},size,flush=True)


