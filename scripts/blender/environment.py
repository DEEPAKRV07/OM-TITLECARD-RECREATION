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

def relief(grp,name,loc,h,mat,info,scale):
    from PIL import Image
    tag=info['id'];w=h*info['aspect']
    ny=249 if tag=='tower' else 163;nx=round(ny*w/h)
    d=np.array(Image.open('assets/depth/'+tag+'.png').resize((nx,ny),Image.Resampling.BILINEAR),dtype='f')[::-1]/65535
    alpha=np.asarray(Image.open('assets/cutouts/'+tag+'.png').getchannel('A').resize((nx,ny),Image.Resampling.BILINEAR))[::-1]
    t,u=np.mgrid[0:1:complex(ny),0:1:complex(nx)]
    depth=((.46-d)*h*scale)*(.255 if tag=='seat' else .162)
    # Project once from a central viewing position to preserve proportions at the feature beat.
    compensated=1.+depth/(h*2.25)
    x=(u-.5)*w*compensated
    if tag in ('hand','calm','shade'):
        tuck=np.clip((.27-t)/.27,0,1)**1.34
        edge=np.clip((u-.73)/.13,0,1)
        x-=w*(.115 if tag=='hand' else .107)*edge*tuck
        if tag=='calm':x+=w*.137*np.clip((.32-u)/.16,0,1)*tuck
    pts=np.stack((x,depth,(t-.5)*h*compensated),axis=-1).reshape(-1,3)
    polys=np.array(grid(nx,ny))
    polys=polys[np.max(alpha.ravel()[polys],axis=1)>4]
    ids,inv=np.unique(polys.ravel(),return_inverse=True)
    uv=np.stack((u,t),axis=-1).reshape(-1,2)
    o=mesh(name,grp,loc,pts[ids].tolist(),inv.reshape(-1,4).tolist(),mat,uv[ids])
    o.data.polygons.foreach_set('use_smooth',np.ones(len(polys),bool))
    o['depth_span']=float(np.ptp(depth));o['slot']=tag;o['face']=info['uv'];o['person_height']=h
    return o

def noise(x,y,seed):
    a=np.floor(x);b=np.floor(y);u=x-a;v=y-b
    u=u*u*(3-2*u);v=v*v*(3-2*v)
    def ha(i,j):return (np.sin(i*127.1+j*311.7+seed*79.31)*43758.5453)%1.-.5
    return (ha(a,b)*(1-u)+ha(a+1,b)*u)*(1-v)+(ha(a,b+1)*(1-u)+ha(a+1,b+1)*u)*v

def valley(grp,stone,cast):
    ny,nx=605,249
    y,x=np.mgrid[-9:144:complex(ny),-44:44:complex(nx)]
    x=44*np.sinh(2*x/44)/np.sinh(2)
    flank=np.abs(x-.95*np.sin(y*.219))
    z=-2.0+2.38*noise(x*.21,y*.19,1)+1.1*noise(x*.55,y*.45,3)
    z+=np.minimum(1.,(flank/11)**1.83)*(4.83+9*noise(x*.12,y*.086,8))
    z+=np.clip((y-94)/18,0,1)*(4.15+11*noise(x*.051,y*.083,21))
    z+=2.83*np.exp(-((y-1.)/1.75)**2-((x+1)/5)**2)
    for tag,a,b,top,h,_ in cast:
        base=top-h
        peak=base-.22
        if tag=='seat':peak=base-.12
        z=np.maximum(z,peak-.44*((y-b+.22)**2/3+(x-a)**2/5)+.27*noise(x*2,y*2,6))
    z+=1.12*np.exp(-((y-89.)/5.)**2-(x/4.2)**2)
    z+=.43*noise(x*2,y*2,9)+.29*noise(x*4,y*3,16)
    x+=.23*noise(x*3,y*4,3);y+=.23*noise(x*4,y*3,1)
    vertices=np.dstack((x,y,z)).reshape(-1,3)
    ob=mesh('Continuous valley floor',grp,(0,0,0),vertices.tolist(),grid(nx,ny),stone)
    ob['kind']='rock';ob['power']=1.;ob['texture']=''
    return ob
def boulder(grp,stone,idx,loc,radius,rot,seed):
    # Closed rounded superellipsoids, sheared and cleaved along planes of weakness.
    rng=np.random.default_rng(seed)
    n=32 if max(radius)>2.8 else 18;k=13 if n==32 else 9
    p,q=np.mgrid[-math.pi/2:math.pi/2:complex(k),0:2*math.pi:complex(n+1)]
    def fn(v):return np.sign(v)*np.abs(v)**.62
    a=fn(np.cos(p)*np.cos(q));b=fn(np.cos(p)*np.sin(q));c=fn(np.sin(p))
    shear=rng.uniform(-.35,.35)
    n1=noise(1.7*a+.85*c,b*2.3-c,seed);n2=noise(a*6+b,c*3+b*4,seed+4)
    fracture=np.sin(3.8*a-2*b+2*c+rot)
    a=a*(1+.18*n1+.085*n2)+c*shear
    b=b*(1+.18*n1+.095*n2)
    c=np.minimum(c,1.17+.29*a-.34*b)+.21*n1+.126*n2+.07*fracture
    v=np.dstack((a,b,c)).reshape(-1,3)*radius
    o=mesh('Basalt %03d'%idx,grp,loc,v.tolist(),grid(n+1,k),stone)
    o.rotation_euler.z=rot;o['kind']='rock';o['texture']='';o['power']=1.
    return o
