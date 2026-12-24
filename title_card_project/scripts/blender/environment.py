from materials_fx import *
import numpy as np
def mesh(name,group,loc,vertices,faces,mat=None,uv=None):
    m=bpy.data.meshes.new(name);m.from_pydata(vertices,[],faces);m.update()
    o=put(name,m,group,loc)
    if mat:m.materials.append(mat)
    if uv is not None:
        layer=m.uv_layers.new()
        arr=np.array([uv[l.vertex_index] for l in m.loops],dtype='f')
        layer.data.foreach_set('uv',arr.ravel())
    return o
def grid(nx,ny):
    return [(i,i+1,i+1+nx,i+nx) for j in range(ny-1) for i in range(nx*j,nx*(j+1)-1)]
def panel(name,group,loc,w,h,mat,bow=0):
    n=17 if bow else 2
    uv=[(i/(n-1),j) for j in (0,1) for i in range(n)]
    v=[((u-.5)*w,(u-.5)**2*bow*h,(t-.5)*h)for u,t in uv]
    return mesh(name,group,loc,v,grid(n,2),mat,uv)
def cliff(grp,mat,name,x,y,z,w,h,seed):
    rng=np.random.default_rng(seed)
    nx,ny=75,35
    t,u=np.mgrid[0:1:complex(ny),-1:1:complex(nx)]
    def noise(f,g):
        table=rng.uniform(-1,1,(g+2,f+2))
        a=(u+1)*.5*f;b=t*g;i=a.astype(int);j=b.astype(int);a-=i;b-=j
        return (table[j,i]*(1-a)+table[j,i+1]*a)*(1-b)+(table[j+1,i]*(1-a)+table[j+1,i+1]*a)*b
    line=noise(12,2);warp=noise(25,9);fine=noise(64,25)
    ribs=np.sin(18*u+3*t+warp*.8+line)
    s=np.abs(u)**1.74
    xx=w*.5*(u*(1.12-.14*t)+.031*line+.009*warp+.006*fine)
    yy=h*(.28*t**12+.38*t**2+.15*s+.12*ribs+.12*line+.057*warp+.027*fine-.62)
    zz=h*(-(1-t)**1.6-.37*s-.58*np.abs(u)**7+.07*line+.032*warp+.011*fine+.02*ribs)
    pts=np.dstack((xx,yy,zz)).reshape(-1,3)
    return mesh(name,grp,(x,y,z),pts.tolist(),grid(nx,ny),mat)
def title(name,grp,loc,w,h,mat,metal,contours,cfg):
    curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='2D';curve.fill_mode='BOTH'
    curve.extrude=h*cfg['extrusion']*.52;curve.bevel_depth=h*cfg['bevel_depth']*.19;curve.bevel_resolution=2;curve.resolution_u=1
    for arr in contours:
        if len(arr)<3:continue
        s=curve.splines.new('POLY');s.points.add(len(arr)-1);s.use_cyclic_u=True
        s.points.foreach_set('co',np.array([(a*w,b*h,0,1)for a,b in arr],dtype='f').ravel())
    ob=put(name,curve,grp,loc)
    dep=bpy.context.evaluated_depsgraph_get()
    m=bpy.data.meshes.new_from_object(ob.evaluated_get(dep))
    bpy.data.objects.remove(ob,do_unlink=True)
    obj=put(name,m,grp,loc);obj.rotation_euler.x=math.pi/2
    m.materials.append(mat);m.materials.append(metal)
    lyr=m.uv_layers.active or m.uv_layers.new()
    for p in m.polygons:p.material_index=0 if p.normal.z>.98 else 1
    coords=np.asarray([(v.co.x/w+.5,v.co.y/h+.5) for v in m.vertices],dtype='f')
    lyr.data.foreach_set('uv',coords[[l.vertex_index for l in m.loops]].ravel())
    return obj

