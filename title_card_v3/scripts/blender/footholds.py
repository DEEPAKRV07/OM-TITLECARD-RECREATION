"""Carve irregular supporting stone directly under each standing sculpture's soles."""
from environment import mesh,grid,noise
import numpy as np, math

def bedrock(rock_group,actors,stone):
    rocks=[o for o in rock_group.objects if o.get('kind')=='rock']
    shoes=[]
    for o in actors.objects:
        if o.get('kind')!='cast' or o.get('slot')=='seat':continue
        h=o.scale.x
        q=np.empty(len(o.data.vertices)*3,'f')
        o.data.vertices.foreach_get('co',q)
        q=q.reshape(-1,3)
        p=q[q[:,2]<.017]
        c,s=math.cos(o.rotation_euler.z),math.sin(o.rotation_euler.z)
        xy=p[:,:2]@np.array([[c,s],[-s,c]])*h+np.array(o.location)[:2]
        b=(xy.max(0)+xy.min(0))*.5
        rx,ry=(xy.max(0)-xy.min(0))*.5
        shoes.append((b[0],b[1],o.location.z,h,rx+.039*h,ry+.04*h,o.name))
    # First lower high points under the boots, then cut an irregular shelf with a flatter crown.
    for ob in rocks:
        c,s=math.cos(ob.rotation_euler.z),math.sin(ob.rotation_euler.z)
        orig=np.array(ob.location)
        candidates=[a for a in shoes if abs(a[0]-orig[0])<10 and abs(a[1]-orig[1])<10 or 'floor' in ob.name]
        if not candidates:continue
        me=ob.data
        arr=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',arr)
        v=arr.reshape(-1,3)
        x=v[:,0]*c-v[:,1]*s+orig[0];y=v[:,0]*s+v[:,1]*c+orig[1]
        for cx,cy,z,h,rx,ry,_ in candidates:
            inside=((x-cx)/(rx+.06*h))**4+((y-cy)/(ry+.084*h))**4
            visible=np.where((inside<5.) & (v[:,2]+orig[2]>z-.053*h))[0]
            if len(visible)==0:continue
            t=np.clip((inside[visible]-.65)/4.1,0.,1.)
            lid=z+h*(.004+1.4*t*t+.0024*noise(x[visible]*6,y[visible]*6,41))
            v[visible,2]=np.minimum(v[visible,2],lid-orig[2])
        me.vertices.foreach_set('co',v.ravel());me.update()
    for j,(cx,cy,z,h,rx,ry,name) in enumerate(shoes):
        u,v=np.mgrid[-1:1:32j,-1:1:46j]
        n=noise(u*3,v*3,49+j)
        x=v*rx*1.74;y=u*ry*2.06
        radial=np.abs(u)**3.4+np.abs(v)**3.4
        x+=h*.038*radial*noise(u*1.4,v*2.1,32+j)
        y+=h*.024*radial*n
        t=np.maximum(0.,radial+.19*n-.38)
        elev=h*(.008+.0035*n+.002*noise(x*12,y*11,13)-t**1.48*.24)
        pts=np.stack((x,y,elev),axis=-1).reshape(-1,3)
        ob=mesh('Footing | '+name,rock_group,(cx,cy,z),pts.tolist(),grid(46,32),stone)
        ob['kind']='rock';ob['texture']='';ob['power']=1.

