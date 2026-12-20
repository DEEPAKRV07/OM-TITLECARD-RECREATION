"""Fit a closed sculpture to one view by sweeping an anatomical armature in a 3D field.
No planes, alpha test, billboard or mirror of the face on the back."""
from common import *
from anatomy import poses
import cv2,numpy as np,math,time
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
import trimesh
from PIL import Image
from tailor import smooth
cv2.setNumThreads(4)
def blur(a,r):return cv2.GaussianBlur(a,(0,0),r)
def cubic(a,x,y):
    return cv2.remap(a,x.astype('f'),y.astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def shape(tag,res=550,triangles=140000):
    start=time.time()
    spec=poses[tag];x0,y0,H=spec.origin
    meta=load('assets/atelier/registration.json')[tag]
    w,h=meta['size'];a=meta['aspect']
    base='assets/atelier/'+tag
    silver=cv2.imread(base+'_silver.png',0);matte=cv2.imread(base+'_silhouette.png',0)
    assert silver.shape==(h,w)
    scale=H/res
    W=round(res*a);P=5
    J,I=np.mgrid[-P:res+P,-P:W+P].astype('f');X=I*scale+x0;Y=J*scale+y0
    # Keep the feet at the same supporting height in the coordinate system of the set.
    crop_m=cv2.resize(matte,(W,res),interpolation=cv2.INTER_AREA)>112
    crop_m=np.pad(crop_m,P)
    if tag=='tower':
        crop_m[(Y>617)&(Y<652)&(X>1532)&(X<1554)&(Y>646-(X-1532)*.69)]=False
    # Reject very fine unsupported fragments of the matte.
    _,lm,stats,_=cv2.connectedComponentsWithStats(crop_m.astype('uint8'))
    crop_m=lm==(1+np.argmax(stats[1:,4]))
    mask=(distance_transform_edt(crop_m)-distance_transform_edt(~crop_m)).astype('f')*scale
    mask=blur(mask,.66)
    if tag=='shoulder':
        # Soft tailoring curve across both thighs, independent of the change in fabric coordinates.
        inset=smooth(355,380,Y)*(1-smooth(398,431,Y))
        mask+=inset*(gaussian_filter(mask,(11/scale,1.2/scale))-mask)
        mask-=1.58*inset*smooth(206,221,X)
    lum=cubic(silver,I*w/W,J*h/res).astype('f')/255
    # Each spine, arm, thigh and foot has its own 3D centerline and changing elliptical radius.
    # Keep separated layers where a wrist or knee projects over the torso.
    rd=1.36*scale
    D=np.arange(-128,222 if tag=='seat' else 166,rd,dtype='f')
    S=np.full((*X.shape,len(D)),-100,dtype='f')
    def sweep(knots):
        # Closest approach to a swept 3D elliptical cross section, including depth.
        for a1,b1 in zip(knots,knots[1:]):
            x,y,z,r,s=a1;dx,dy,dz,dr,ds=np.subtract(b1,a1).tolist()
            reach=max(r,r+dr)+19;far=max(s,s+ds)+19
            rr,cc=np.where((X>=min(x,x+dx)-reach)&(X<=max(x,x+dx)+reach)&(Y>=min(y,y+dy)-reach)&(Y<=max(y,y+dy)+reach))
            dd=np.where((D>min(z,z+dz)-far)&(D<max(z,z+dz)+far))[0]
            sl=np.s_[rr.min():rr.max()+1,cc.min():cc.max()+1];sd=np.s_[dd.min():dd.max()+1]
            rx=(X[sl]-x)[:,:,None];ry=(Y[sl]-y)[:,:,None];rz=D[sd]-z
            ratio=(r+.5*dr)/(s+.5*ds)
            t=np.clip((rx*dx+ry*dy+rz*(dz*ratio**2))/max(.01,dx*dx+dy*dy+(dz*ratio)**2),0.,1.)
            rr=r+dr*t
            val=rr-np.sqrt((rx-dx*t)**2+(ry-dy*t)**2+((rz-dz*t)*rr/(s+ds*t))**2)
            target=S[sl][:,:,sd]
            b=4.7 if knots in spec.legs+spec.shoes else 6.2
            target[:]=np.maximum(target,val)+np.maximum(0,b-abs(target-val))**2/(4*b)
    for knots in [spec.spine,spec.head]+spec.legs+spec.shoes+spec.arms:sweep(knots)
    if tag=='tower':
        # The profile's bent arm passes the hip. Continue the waist cloth beneath the wrist.
        sweep([(1504,283,-3,45,51),(1509,326,-3,51,53),(1515,360,5,48,46)])
    # Redistribute silhouette errors in 3D. Do not flatten a hidden limb where two overlap in projection.
    proj=S.max(axis=2)
    shift=blur(mask-proj,1.45/scale)
    shift=np.clip(shift,-16,16)
    local=mask-proj-shift
    delta=shift*np.exp(-(np.maximum(0,mask)/17)**2)+np.clip(local,-4.,4.)*np.exp(-(np.maximum(0,mask)/9)**2)
    center_idx=np.argmax(S,axis=2)
    for k in range(len(D)):
        # The silhouette constrains the tangent, leaving the hidden side round.
        S[:,:,k]+=delta*np.exp(-np.square((D[k]-D[center_idx])/27.))
    n=(S>0)
    i=np.clip(len(D)-1-np.argmax(n[:,:,::-1],2),1,len(D)-2)
    del n
    first= np.take_along_axis(S,i[...,None],axis=2)[:,:,0]
    last=np.take_along_axis(S,(i+1)[...,None],axis=2)[:,:,0]
    top=D[i]+rd*np.clip(first/np.maximum(.001,first-last),0,1)
    top=np.where(S.max(2)>=0,top,0)
    middle=D[center_idx]
    # Calibrate volume and fold relief to single-view inverse depth. Never emboss silhouettes or background.
    dep=cv2.imread('assets/depth/'+tag+'.png',-1).astype('f')/65535
    ux,uy=meta['origin']
    inv=cubic(dep,I*w/W-ux,J*h/res-uy)
    inv=(inv-blur(inv,18/scale))*18.*(1.-smooth(meta['upper_height']*.84,meta['upper_height'],J/res))
    # Anatomical landmarks: brow arc, orbital sockets, bridge, cheeks, chin, lip, hairline and temple.
    nx,ny,side,tilt,f=spec.face
    xu=((X-nx)*np.cos(tilt)+(Y-ny)*np.sin(tilt))/f
    yu=(-(X-nx)*np.sin(tilt)+(Y-ny)*np.cos(tilt))/f
    def gauss(x,y,w,h):return np.exp(-.5*((xu-x)/w)**2-.5*((yu-y)/h)**2)
    sn=max(0.,1.-abs(side))
    face=sn*(10.5*gauss(0,0,4.3,5)+6*gauss(0,-6,3.2,10)+3.9*gauss(0,11,11,4)+5.5*gauss(0,22,11,6))
    for sign in [-1,1]:
        face+=sn*(4.7*gauss(sign*12,-14,9,3.2)-3.4*gauss(sign*12,-8,7,4)+4.2*gauss(sign*15,1,8,5.4))
    if tag=='tower':face+=6*gauss(-25,-12,12,5)+3*gauss(-16,3,15,12)
    if tag=='shade':face*=.49
    micro=(blur(lum,.7)-blur(lum,3.1/scale))*4.6

    lm=load('assets/atelier/landmarks.json')
    # Reject the failed profile fit. The side view needs a separate ear, temple and shades.
    if tag not in ['tower'] and tag in lm:
        from scipy.interpolate import griddata
        pts=np.float32(lm[tag])
        raw=griddata(pts[:,:2],pts[:,2],(X,Y),method='linear')
        domain=np.isfinite(raw)
        avg=blur(domain.astype('f'),3./scale)
        tface=blur(np.nan_to_num(raw).astype('f'),.9/scale)/np.maximum(.01,blur(domain.astype('f'),.9/scale))
        center={'calm':57,'shoulder':60,'shade':92,'suit':44,'seat':73,'hand':52}[tag]
        fit=(tface*1.16+center-top)
        face=.16*face+np.clip(fit,-15.,16.)*domain*smooth(.21,.92,avg)
    if tag=='tower':
        face+=4*gauss(-46,-2,6,11)-3*gauss(-45,-2,3,7)+3*gauss(-21,9,7,8)
    tone=np.clip(blur(inv,.8),-3.8,3.8)+np.clip(micro,-1.65,1.65)+face
    tone*=smooth(1.5,9.,mask)
    # Hand-sculpted ridges at shoulder blades, spine, scapula and natural diagonal folds on the reverse.
    cx=np.interp(Y,[v[1]for v in spec.spine],[v[0]for v in spec.spine]).astype('f')
    if tag in ('seat','tower'):cx=np.full_like(X,x0+H*a*.48)
    dx=X-cx
    rear=(4*np.exp(-((abs(dx)-30)/19)**2)-3.*np.exp(-(dx/9)**2))*np.exp(-((Y-y0-H*.27)/(H*.112))**2)
    rear+=1.9*np.sin(.23*Y+.043*dx+np.sin(X*.093)*.8)*np.exp(-((Y-y0-H*.409)/(H*.066))**2)
    rear+=1.05*np.sin(.35*Y-.08*X)*np.exp(-((Y-487)/32)**2)
    rear+=np.sin(X*.5+np.sin(Y*.25))*np.exp(-((Y-65)/34)**2)
    angle=blur(middle,3./scale)
    for k,d in enumerate(D):
        v=S[:,:,k]
        frontMix=smooth(0.,14.,d-angle)
        v+=frontMix*tone+(1-frontMix)*rear*smooth(2,11,mask)
        # Keep the silhouette accurate, rounding through the maximum of each swept volume.
        v[:]=np.minimum(v,mask*1.55+1.1)
    if tag=='shoulder':
        from boots import boot_field
        boot_field(S,X,Y,D)
    S=gaussian_filter(S,sigma=(.96,.96,.91),mode='nearest',output=S)
    # Blend broad surfaces at grazing angles, keeping high-frequency facial relief.
    side_field=gaussian_filter(S,(2.58,1.62,1.53),mode='nearest')
    for k,d in enumerate(D):
        influence=(1-smooth(-5,18,d-angle))*.76
        S[:,:,k]+=influence*(side_field[:,:,k]-S[:,:,k])
    del side_field
    S[0]=S[-1]=-30;S[:,0]=S[:,-1]=-30
    S[:,:,0]=S[:,:,-1]=-30
    # Use marching cubes on the actual volume. QEM retains the face and clothing detail.
    print(tag,'volume',S.shape,flush=True)
    pts,tri,_,_=marching_cubes(S,level=0,allow_degenerate=False)
    del S
    pts[:,0]=(pts[:,0]-P)*scale;pts[:,1]=(pts[:,1]-P)*scale;pts[:,2]=pts[:,2]*rd+D[0]
    axis=pts[:,0].copy();depth=pts[:,2].copy()
    pts[:]=np.stack((pts[:,1]-H*a*.5,-depth,H-axis),axis=1)/H
    mo=trimesh.Trimesh(pts,tri,process=False)
    if not mo.is_volume and mo.volume<0:mo.invert()
    mo=sorted(mo.split(only_watertight=False),key=lambda o:len(o.faces))[-1]
    if mo.volume<0:mo.invert()
    if not mo.is_watertight:trimesh.repair.fill_holes(mo)
    print(tag,'surface',len(mo.faces),'volume',round(mo.volume,5),mo.is_watertight,flush=True)
    if len(mo.faces)>triangles:
        pts,tri=fs.simplify(mo.vertices.copy(),np.array(mo.faces,dtype=np.int32),target_count=triangles,agg=4.)
        model=trimesh.Trimesh(pts,tri,process=False)
        if model.is_watertight:mo=model
        else:
            trimesh.repair.fill_holes(model)
            if model.is_watertight:mo=model
    if not mo.is_watertight:raise ValueError(tag+' has an open edge')
    # Small Taubin steps smooth the voxel sampling without erasing cloth or facial landmarks.
    trimesh.smoothing.filter_taubin(mo,lamb=.44,nu=.445,iterations=6)
    v=np.asarray(mo.vertices).copy();tri=np.array(mo.faces,np.int32)
    u=v[:,0]/a+.5;t=1-v[:,2]
    coord=[t*res+P,u*W+P]
    offset=map_coordinates(angle,coord,order=1,mode='nearest')
    backface=(-v[:,1]*H-offset)[tri].mean(1)<0
    uv=np.column_stack((u,1-t))
    # Bind the front and reverse to distinct material charts. Color never provides opacity.
    bake(tag,silver,lum,mask,res,X,Y,H,uv,v)
    # Correct inferred height by fitted leg proportions. Preserve foot dimensions and shoulder width.
    adjust=load('config.json')['sculpture']['proportions'].get(tag,[0.,0.])
    down=t*H+y0
    v[:,2]+=(-adjust[0]*np.clip(down-191,0,121)+adjust[1]*np.clip(down-367,0,278))/H
    full=float(np.ptp(v[:,2]));v[:,2]-=v[:,2].min()
    v/=full
    # Compensate perspective at feature distance while keeping true volume under the moving camera.
    zref=.66 if tag!='tower' else .745
    focus=2.24 if tag not in ['tower','seat'] else (1.33 if tag=='tower' else 2.75)
    c=1+np.clip(v[:,1]/focus,-.145,.145)*.78
        # Maintain a stable stance while shifting the focal point in perspective.
    c=1.+(c-1)*smooth(.025,.42,v[:,2])
    v[:,0]*=c;v[:,2]=(v[:,2]-zref)*c+zref
    # Ground the soles and preserve the raised sandal.
    if tag not in ['seat','tower']:
        for select in [u<.5,u>=.5]:
            val=v[select&(t>.86),2].min()
            v[select,2]-=val*smooth(.72,.985,t[select])
    v[:,2]-=v[:,2].min();v/=v[:,2].max()
    from stance import align
    align(tag,v,uv)
    from portrait import finish
    finish(tag,v,uv,tri,backface)
    mo.vertices=v
    if mo.volume<0:mo.invert()
    assert mo.is_watertight and mo.is_winding_consistent and mo.volume>0
    tri=np.array(mo.faces,np.int32)
    np.savez('assets/meshes/'+tag+'.npz',positions=np.float32(v),indices=tri,uv=np.float32(uv),back=backface)
    values={'closed':bool(mo.is_watertight),'consistent_normals':bool(mo.is_winding_consistent),'normalized_volume':round(float(mo.volume),5),'dimensions':np.round(mo.extents,4).tolist(),'triangles':len(mo.faces),'vertices':len(mo.vertices),'height_factor':full,'genus':int((2-mo.euler_number)/2)}
    save('assets/meshes/'+tag+'.json',values)
    print(tag,values,'seconds',round(time.time()-start,1),flush=True)
def bake(tag,silver,lum,mask,res,X,Y,H,uv,v):
    # Diffuse and height charts for the two hemispheres. The unseen side is patinated dark metal.
    h,w=silver.shape
    rng=np.random.default_rng(sum(map(ord,tag)))
    z=(Y-poses[tag].origin[1])/H
    grain=rng.normal(0,1,size=lum.shape).astype('f')
    broad=blur(grain,3.8)
    flow=np.sin(.226*Y+.064*X+4.*broad)
    hair=.5+.5*np.sin(X*.63+np.sin(Y*.34)+broad)
    band=np.exp(-((z-.418)/.151)**2)+np.exp(-((z-.695)/.043)**2)+np.exp(-((z-.892)/.063)**2)
    back=43+34*broad+4*grain+(8+9*band)*flow
    back+=np.where(z<.145,16*hair-13,0)
    back+=np.where(np.abs(z-.176)<.006,18,0)
    rear=cv2.resize(np.uint8(np.clip(back[5:-5,5:-5],11,120)),(w,h),interpolation=cv2.INTER_CUBIC)
    tex=np.hstack([silver,rear])
    if tag=='shoulder':
        from boots import unwrap
        tex=unwrap(uv,v,tex)
    from silver import register
    cv2.imwrite('assets/meshes/'+tag+'.png',register(tag,tex))
def main():
    for tag in sys.argv[1:] or list(poses):shape(tag,580 if tag in ('seat','tower') else 512,171000 if tag in ('seat','tower') else 124000)
if __name__=='__main__':main()

