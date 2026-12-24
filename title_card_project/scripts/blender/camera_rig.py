from materials_fx import *
def keys(ob,field,pairs,fps):
    for t,val in pairs:
        setattr(ob,field,val);ob.keyframe_insert(data_path=field,frame=1+round(t*fps))
def curves(obj):
    if not obj.animation_data:return []
    act=obj.animation_data.action
    if hasattr(act,'layers'):
        return [c for l in act.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    return act.fcurves
def smooth(ob,tension=.22):
    for c in curves(ob):
        for k in c.keyframe_points:
            k.interpolation='BEZIER'; k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
        c.update()
        for k in c.keyframe_points:
            if tension!=.22:
                l,r=k.handle_left.copy(),k.handle_right.copy()
                k.handle_left_type=k.handle_right_type='FREE'
                k.handle_left=k.co+(l-k.co)*(1.22-tension);k.handle_right=k.co+(r-k.co)*(1.22-tension)
def rig(grp,config,stages):
    dat=bpy.data.cameras.new('Scope • 36 mm');dat.lens=36;dat.sensor_width=36;dat.sensor_fit='HORIZONTAL'
    cam=put('01 • Travelling camera',dat,grp);cam.rotation_euler.x=math.pi/2;scene.camera=cam
    focus=put('Focus • active portrait',None,grp);dat.dof.use_dof=True;dat.dof.focus_object=focus
    opt=config['camera'];dat.dof.aperture_fstop=opt['f_stop'];fps=config['project']['fps']
    b=config['audio']['beats']
    # Camera x, y, z, focus plane depth. Negative y is closer to viewer.
    tracks=[
    [(0,0,-23.53,5,0),(1,0,-23.53,5,0)],
    [(0,-6.3,-22,-3,-8),(.31,-3.4,-23,4.75,0),(.65,-.35,-21,4.99,0),(1,4.6,-17,4.95,1)],
    [(0,-6.8,-20,4.54,0),(.46,-.4,-23.8,5.56,3),(1,7.2,-18.4,4.7,-1)],
    [(0,-6.1,-20.8,5.5,0),(.48,-.6,-23,4.52,2),(1,6.9,-18,4.6,-1)],
    [(0,5.4,-24,4.34,3),(.47,1.05,-22,5.18,0),(1,-4.5,-17,5.4,-1.3)],
    [(0,-1.36,-17,5.88,0),(1,1.55,-13.8,6.45,0)],
    [(0,-1,-28.2,4.20,1),(.74,0,-22.85,4.72,1),(1,0,-21.5,4.8,1)],
    [(0,0,-18.7,5.04,0),(.12,0,-20.7,5.12,0),(.52,0,-23.55,5,0),(.84,0,-24.95,4.98,0),(1,0,-25.15,4.97,0)]]
    for j,(name,start,end,x0) in enumerate(stages):
        for u,x,y,z,d in tracks[j]:
            t=start+u*(end-start) if u!=1 else end-1/fps
            scale=opt['speed'] if j in [1,2,3,4,5] else 1
            keys(cam,'location',[(t,(x0+x*scale,y,z+opt['breathing']*math.sin(t*3)))],fps)
            keys(focus,'location',[(t,(x0+x*scale,d,z))],fps)
    smooth(cam,opt['tension']);smooth(focus)
    for name,v in b.items():
        if type(v) in (int,float):scene.timeline_markers.new(name,frame=round(v*fps)+1)
    for i,x in enumerate(b['letters']):scene.timeline_markers.new('Overture %d'%(i+1),frame=1+round(x*fps))
    return cam

