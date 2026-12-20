"""Read-only inspection of the saved production scene and import test for the GLB."""
import bpy,os,json,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[2]);sc=bpy.context.scene
sc.frame_set(1501)
checks=dict(objects=len(sc.objects),camera=sc.camera.name,frames=sc.frame_end,groups=[c.name for c in sc.collection.children])
images={n.image.name for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
checks['packed_images']=sorted(images)
checks['unpacked']=[n for n in images if not bpy.data.images[n].packed_file]
checks['finale_cast']=[o.name for o in sc.objects if o.get('kind')=='hero' or (o.get('kind')=='cast' and o['reprise'])]
checks['sculpture_vertices']={o.name:len(o.data.vertices) for o in sc.objects if o.get('kind') in ['cast','hero']}
assert all(count>50000 for count in checks['sculpture_vertices'].values())
assert not checks['unpacked']
checks['damped_yaw_tracks']=sum(bool(o.animation_data) for o in sc.objects if o.get('kind')=='cast')
if not json.loads(Path('config.json').read_text(encoding='utf-8-sig'))['camera'].get('billboard'):assert not checks['damped_yaw_tracks']
solids=[o for o in sc.objects if o.get('kind') in ('cast','hero')]
assert all(o['closed'] and not o.constraints and not o.active_material.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].is_linked for o in solids)
assert len({o.data.name for o in solids})==7
if '--still' in sys.argv:
    sc.render.resolution_percentage=20
    sc.render.use_motion_blur=False
    if hasattr(sc.eevee,'taa_render_samples'):sc.eevee.taa_render_samples=3
    sc.render.filepath=str(Path('cache/eevee.png').resolve())
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path('output/final/title_card_scene.glb').resolve()))
sc=bpy.context.scene
checks['imported_meshes']=sum(ob.type=='MESH' for ob in sc.objects)
checks['imported_cameras']=sum(ob.type=='CAMERA' for ob in sc.objects)
checks['animated_objects']=sum(bool(ob.animation_data) for ob in sc.objects)
assert checks['imported_cameras'] and checks['animated_objects'] and checks['imported_meshes']>100
Path('logs/scene_validation.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf8')

