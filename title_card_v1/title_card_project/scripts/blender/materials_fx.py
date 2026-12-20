import bpy, math
from mathutils import Vector
from pathlib import Path
scene=bpy.context.scene
def rgb(s):
    return tuple(int(s[i:i+2],16)/255 for i in (1,3,5))
def put(name,data,group,location=(0,0,0)):
    ob=bpy.data.objects.new(name,data); ob.location=location
    group.objects.link(ob)
    return ob
def node(nt,kind,x,y):
    p=nt.nodes.new('ShaderNode'+kind);p.location=(x,y);return p
def pbr(name,color,metal,rough):
    mat=bpy.data.materials.new(name);mat.use_nodes=True;mat.diffuse_color=(*color,1)
    p=mat.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough)]:p.inputs[k].default_value=v
    return mat,p
def image_mat(path,metal=False,glow=.65,transparent=True):
    name=Path(path).stem+(' • metal' if metal else ' • silver')
    if name in bpy.data.materials:return bpy.data.materials[name]
    mat,p=pbr(name,(.64,.61,.57),.68 if metal else .13,.34 if metal else .51)
    nt=mat.node_tree;link=nt.links.new;tex=node(nt,'TexImage',-710,170)
    tex.image=bpy.data.images.load(str(Path(path).resolve()),check_existing=True)
    link(tex.outputs['Color'],p.inputs['Base Color']);link(tex.outputs['Color'],p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value=glow
    if transparent:
        link(tex.outputs['Alpha'],p.inputs['Alpha']);mat.surface_render_method='BLENDED'
        if hasattr(mat,'use_transparency_overlap'):mat.use_transparency_overlap=False
    bump=node(nt,'Bump',-340,-305);bump.inputs['Strength'].default_value=.17;bump.inputs['Distance'].default_value=.027
    link(tex.outputs[0],bump.inputs['Height']);link(bump.outputs['Normal'],p.inputs['Normal'])
    return mat
def slate():
    mat,p=pbr('Faulted basalt',(.034,.042,.061),.3,.34)
    nt=mat.node_tree;tex=node(nt,'TexNoise',-760,-10);tex.inputs['Scale'].default_value=41;tex.inputs['Detail'].default_value=6
    b=node(nt,'Bump',-340,-170);b.inputs['Strength'].default_value=.78;b.inputs['Distance'].default_value=.09
    nt.links.new(tex.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
    return mat
def light(name,grp,pos,target,energy,color,width):
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.color=color;data.shape='DISK';data.size=width
    ob=put(name,data,grp,pos);ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    if hasattr(data,'use_shadow'):data.use_shadow=False
    return ob
def studio(name,grp,x,y,z,h,l,red):
    target=(x,y,z)
    key=light('Key • '+name,grp,(x-h*.52,y-h*.62,z+h*.31),target,h*h*5*l['face_key_intensity'],(.77,.87,1) if not red else (1,.86,.77),h*.54)
    rim=light('Edge • '+name,grp,(x+h*.25,y+h*.33,z+h*.23),target,h*h*11*l['rim_intensity'],(.72,.82,1) if not red else (1,.05,.035),h*.26)
    return key,rim

