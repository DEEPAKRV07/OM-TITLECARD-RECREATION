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
def rail(grp,cfg):
    import numpy as np
    p=cfg['camera'];fps=cfg['project']['fps']
    dat=bpy.data.cameras.new('Scope prime');dat.lens=p['lens'];dat.sensor_width=36;dat.sensor_fit='HORIZONTAL'
    cam=put('01 • Continuous flight',dat,grp);scene.camera=cam
    dat.dof.use_dof=True;dat.dof.aperture_fstop=p['f_stop']
    knots=np.array(p['rail'],float);t=np.rint(knots[:,0]*fps)+1
    vals=knots[:,[1,2,3,5,6,4,7]].copy()
    vals[:,3:6]=np.radians(vals[:,3:6]);vals[:,3]+=math.pi/2;vals[:,5]*=-1
    # Natural cubic interpolant, converted exactly to Blender Bezier handles.
    n=len(t);h=np.diff(t);A=np.eye(n);b=np.zeros_like(vals)
    for j in range(1,n-1):
        A[j,j-1:j+2]=[h[j-1],2*(h[j-1]+h[j]),h[j]]
        b[j]=6*((vals[j+1]-vals[j])/h[j]-(vals[j]-vals[j-1])/h[j-1])
    m=np.linalg.solve(A,b)
    slopes=np.diff(vals,axis=0)/h[:,None]
    tangents=np.vstack([slopes-h[:,None]*(2*m[:-1]+m[1:])/6,slopes[-1]+h[-1]*(m[-2]+2*m[-1])/6])
    for i,k in enumerate(t):
        cam.location=vals[i,:3];cam.rotation_euler=vals[i,3:6];dat.dof.focus_distance=vals[i,6]
        for ob,field in [(cam,'location'),(cam,'rotation_euler'),(dat,'dof.focus_distance')]:
            ob.keyframe_insert(data_path=field,frame=k)
    for ob in [cam,dat]:
        for c in curves(ob):
            column={'location':0,'rotation_euler':3,'dof.focus_distance':6}[c.data_path]+c.array_index
            for i,k in enumerate(c.keyframe_points):
                k.interpolation='BEZIER';k.handle_left_type='FREE';k.handle_right_type='FREE'
                a=h[max(0,i-1)]/3;b=h[min(i,n-2)]/3;rate=tangents[i,column]
                k.handle_left=(t[i]-a,vals[i,column]-rate*a);k.handle_right=(t[i]+b,vals[i,column]+rate*b)
            c.update()
    for k,t in cfg['audio']['beats'].items():
        if isinstance(t,(int,float)):scene.timeline_markers.new(k,frame=1+round(t*fps))
    return cam
