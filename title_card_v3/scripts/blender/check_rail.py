"""Inspect the baked Blender animation and project the real face anchors for the QA pass."""
import bpy,os,json,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np
os.chdir(Path(__file__).resolve().parents[2]);sc=bpy.context.scene;fps=sc.render.fps
cfg=json.loads(Path('config.json').read_text(encoding='utf-8-sig'))
cam=sc.camera
wave=np.zeros((sc.frame_end,8))
people=[o for o in sc.objects if o.get('kind') in ('cast','hero')]
def anchor(o):
    target=np.array([o['face'][0]*.5,1-o['face'][1]])
    st=np.empty(len(o.data.loops)*2,'f')
    o.data.uv_layers.active.data.foreach_get('uv',st)
    return int(np.square(st.reshape(-1,2)-target).sum(axis=1).argmin())
def name(o):return o['slot']+('_ridge' if o['reprise'] else '')
centers={o:o.data.vertices[o.data.loops[anchor(o)].vertex_index].co.copy() for o in people}
samples={};positions={}
watch=[8,9,9.4,9.5,9.8,10,10.5,12,12.8,14,14.5,15,15.4,16.5,17.4,17.8,18,18.22,18.65,19.25,20,21,22.75,23.6,24.8,26.1,26.6,27.5,28.35]
for i in range(sc.frame_end):
    sc.frame_set(i+1)
    wave[i]=[i/fps,*cam.matrix_world.translation,*[math.degrees(a) for a in cam.rotation_euler],cam.data.dof.focus_distance]
    if i not in [round(t*fps) for t in watch]:continue
    faces={};positions[i]={}
    for o in people:
        u=cam.matrix_world.inverted()@(o.matrix_world@centers[o])
        if -u.z<1 or (o['reprise'] and i/fps<17.5):continue
        x=.5-u.x/u.z*cam.data.lens/36;y=.5+u.y/u.z*cam.data.lens/36*40/17
        if not(.022<x<.978 and .04<y<.96):continue
        if -u.z>26 and o['slot']!='tower':continue
        faces[name(o)]=[round(x,4),round(y,4)]
    samples[i]=faces
def largest(m):return float(np.linalg.norm(m,axis=1).max())
xyz=wave[:,1:4];rot=wave[:,4:7]
checks=dict(frames=len(wave),fps=fps,one_camera=sum(o.type=='CAMERA'for o in sc.objects)==1,marker_cuts=sum(bool(s.camera) for s in sc.timeline_markers),lens_mm=cam.data.lens,max_translation=largest(np.diff(xyz,axis=0)),max_angular_step_degrees=largest(np.diff(rot,axis=0)),max_delta_velocity_per_frame=largest(np.diff(xyz,n=2,axis=0)),max_rotation_acceleration=largest(np.diff(rot,n=2,axis=0)),max_y=float(xyz[:,1].max()),final_y=float(xyz[-1,1]),cast=[name(o) for o in people])
np.savetxt('analysis/camera.csv',wave,fmt='%.7f',delimiter=',',header='seconds,x,y,z,pitch,roll,heading,focus')
print(checks,flush=True)
Path('analysis/face_samples.json').write_text(json.dumps(samples,indent=2))
Path('logs/continuity.json').write_text(json.dumps(checks,indent=2))
assert checks['one_camera'] and not checks['marker_cuts'] and checks['max_translation']<.25 and checks['max_angular_step_degrees']<.6 and checks['max_delta_velocity_per_frame']<.012
# Measure the low points of each shoe against the highest rock surface under its footprint.
sc.frame_set(1156)
v=[];polys=[]
for o in sc.objects:
    if o.get('kind')!='rock':continue
    offset=len(v)
    v.extend(o.matrix_world@p.co for p in o.data.vertices)
    polys.extend([offset+i for i in poly.vertices] for poly in o.data.polygons)
tree=BVHTree.FromPolygons(v,polys)
def diff(p):
    hit=tree.ray_cast(Vector((p.x,p.y,18)),Vector((0,0,-1)),45)[0]
    return round(p.z-hit.z,3) if hit else None
report={}
for o in people:
    v=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',v)
    v=v.reshape(-1,3)
    cut=.058 if o['slot']=='tower' else 0.
    sets=[v[v[:,0]<cut],v[v[:,0]>=cut]] if o['slot']!='seat' else [v]
    for i,part in enumerate(sets):
        level=np.min(part[:,2])
        feet=part[part[:,2]<level+.006]
        values=[diff(o.matrix_world@Vector(p)) for p in feet]
        report[name(o)+'_'+str(i)]=np.round(np.percentile(values,[10,50,90]),3).tolist()
Path('analysis/contacts.json').write_text(json.dumps(report,indent=2))
print(report,flush=True)
